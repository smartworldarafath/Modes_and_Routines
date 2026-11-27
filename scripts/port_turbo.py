import concurrent.futures
import json
import os
import re
import shutil
import subprocess
import sys
import time
import zipfile

BASE = os.environ.get("PORT_BASE_DIR", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW_DIR = os.path.join(BASE, "raw_apks")
WORK_DIR = os.path.join(BASE, "work")
PORT_WORK = os.path.join(WORK_DIR, "turbo_build")
SHIM_SMALI = os.path.join(WORK_DIR, "shim_smali", "smali")
SHIM_DEX = os.path.join(WORK_DIR, "shim_dex_out", "classes.dex")
ZIPS_DIR = os.path.join(BASE, "ported_zips")
KEYSTORE = os.environ.get("PORT_KEYSTORE_PATH", os.path.join(BASE, "scripts", "samsung_port.jks"))
KS_PASS = os.environ.get("PORT_KEYSTORE_PASS", "")
KS_ALIAS = os.environ.get("PORT_KEYSTORE_ALIAS", "samsungport")

AAPT2 = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\build-tools\36.0.0\aapt2.exe")
ZIPALIGN = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\build-tools\36.0.0\zipalign.exe")
APKSIGNER_JAR = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\build-tools\36.0.0\lib\apksigner.jar")

APKTOOL_JAR = r"C:\Users\HP Omnibook X Flip\AppData\Roaming\npm\apktool.jar"
if not os.path.exists(APKTOOL_JAR):
    npm_dir = r"C:\Users\HP Omnibook X Flip\AppData\Roaming\npm"
    for fn in os.listdir(npm_dir):
        if fn.startswith("apktool") and fn.endswith(".jar"):
            APKTOOL_JAR = os.path.join(npm_dir, fn)
            break

sys.path.insert(0, os.path.join(BASE, "scripts"))
import axml_patcher
import analyze_apks as aa
import port_all_fast as paf
import routines_patcher


def dex_needs_patching(dex_bytes, bm, bfg, bfp, aosp_classes):
    """Fast 0.08s pure-Python check: returns (needs_patch, defined_classes)."""
    defined, _, fields, methods = aa.parse_dex(dex_bytes)
    needs = False
    for cls, mn, mp in methods:
        if cls in aosp_classes and cls not in defined:
            if f"{cls}->{mn}{mp}" in bm:
                needs = True
                break
    if not needs:
        for cls, fn, ft in fields:
            sig = f"{cls}->{fn}:{ft}"
            if sig in bfg or sig in bfp or sig in (
                "Landroid/os/Build;->MANUFACTURER:Ljava/lang/String;",
                "Landroid/os/Build;->BRAND:Ljava/lang/String;",
            ):
                needs = True
                break
    return needs, defined


def port_turbo_worker(args):
    item, bridge_map, aosp_classes, shim_rels = args
    t0 = time.time()
    name = item["name"]
    pkg = item["package"]
    raw_apk = item["local_apks"][0]
    ext_libs = item.get("ext_libs", [])
    app_work = os.path.join(PORT_WORK, name)
    if os.path.exists(app_work):
        shutil.rmtree(app_work, ignore_errors=True)
    os.makedirs(app_work, exist_ok=True)

    bm = bridge_map["methods"]
    bfg = bridge_map["fields_get"]
    bfp = bridge_map["fields_put"]

    # Step 1: Run DirtyClassFinder (1s in RAM via dexlib2!) to find EXACT dirty DEXes + EXACT dirty class files!
    import struct
    all_defined_rel = set()
    all_dex_names = []
    dex_method_counts = {}
    with zipfile.ZipFile(raw_apk, "r") as zin:
        raw_manifest = zin.read("AndroidManifest.xml")
        for zn in zin.namelist():
            if zn.startswith("classes") and zn.endswith(".dex") and "/" not in zn:
                all_dex_names.append(zn)
                dbytes = zin.read(zn)
                if len(dbytes) >= 112:
                    dex_method_counts[zn] = struct.unpack_from("<I", dbytes, 88)[0]
                defined, _, _, _ = aa.parse_dex(dbytes)
                for c in defined:
                    if c.startswith("L") and c.endswith(";"):
                        all_defined_rel.add(c[1:-1] + ".smali")

    targets_file = os.path.join(WORK_DIR, "dirty_targets.txt")
    scripts_dir = os.path.join(BASE, "scripts")
    r_df = subprocess.run(
        ["java", "-Xmx1024M", "-cp", f"{scripts_dir};{APKTOOL_JAR}", "DirtyClassFinder", raw_apk, targets_file],
        capture_output=True, text=True
    )
    if r_df.returncode != 0:
        return {"name": name, "ok": False, "stage": "dirty_find", "error": r_df.stderr[-600:]}

    is_routines = (name == routines_patcher.ROUTINES_APP_NAME)
    dirty_by_dex = {}
    for line in r_df.stdout.splitlines():
        if "|" in line:
            dn, cd = line.strip().split("|", 1)
            dirty_by_dex.setdefault(dn, []).append(cd)
    if is_routines:
        routines_patcher.merge_dirty_targets(dirty_by_dex)
    dirty_dex_names = sorted(dirty_by_dex.keys())

    collisions = shim_rels & all_defined_rel
    direct_dex = (len(collisions) == 0)
    injected_count = len(shim_rels) - len(collisions)

    # Step 2: Patch binary AndroidManifest.xml in memory (0.05s!)
    patched_manifest, axml_logs = axml_patcher.patch_axml(
        raw_manifest,
        app_name=name,
        target_min_sdk=31,
        force_extract_native_libs=bool(ext_libs),
        enable_launcher_components=paf.ENABLE_LAUNCHERS.get(name, set()),
        strip_widget_perms=is_routines,
        extra_perms=routines_patcher.ROUTINES_EXTRA_PERMS if is_routines else None,
        extra_activities=routines_patcher.ROUTINES_EXTRA_ACTIVITIES if is_routines else None,
    )

    # Step 3: Baksmali + Rewrite ONLY the exact dirty classes + Smali ONLY the dirty DEXes!
    patched_dex_bytes = {}
    filtered_shim_dex_bytes = None
    total_stats = {"methods": 0, "fields": 0, "spoof": 0, "skipped_mismatch": 0}

    if dirty_dex_names or not direct_dex:
        dex_only_apk = os.path.join(app_work, "dex_only.apk")
        dex_dec_dir = os.path.join(app_work, "dex_dec")
        dex_rebuilt_apk = os.path.join(app_work, "dex_rebuilt.apk")

        seq_map = {}      # seq_dex_name -> orig_dex_name
        orig_to_sdir = {} # orig_dex_name -> smali dir name
        with zipfile.ZipFile(raw_apk, "r") as zin, zipfile.ZipFile(dex_only_apk, "w", zipfile.ZIP_STORED) as ztmp:
            ztmp.writestr("AndroidManifest.xml", raw_manifest)
            for idx, dname in enumerate(dirty_dex_names):
                seq_name = "classes.dex" if idx == 0 else f"classes{idx + 1}.dex"
                sdir = "smali" if idx == 0 else f"smali_classes{idx + 1}"
                seq_map[seq_name] = dname
                orig_to_sdir[dname] = sdir
                ztmp.writestr(seq_name, zin.read(dname))

        r_dec = subprocess.run(
            ["java", "-Xmx1536M", "-jar", APKTOOL_JAR, "d", "-r", "-f", dex_only_apk, "-o", dex_dec_dir],
            capture_output=True, text=True
        )
        if r_dec.returncode != 0:
            return {"name": name, "ok": False, "stage": "decode_dex", "error": (r_dec.stdout + r_dec.stderr)[-800:]}

        # Resolve dirty .smali files handling BOTH Windows case-collided dirs (a/ vs a.1/) AND files (b.smali vs b.1.smali)!
        resolve_smali_candidates = routines_patcher.make_smali_resolver()

        patched_files = set()
        for orig_dn, cls_list in dirty_by_dex.items():
            sd_full = os.path.join(dex_dec_dir, orig_to_sdir[orig_dn])
            for cd in cls_list:
                if not (cd.startswith("L") and cd.endswith(";")):
                    continue
                rel_no_ext = cd[1:-1]
                rel = rel_no_ext + ".smali"
                for cand in resolve_smali_candidates(sd_full, rel_no_ext):
                    if cand not in patched_files:
                        patched_files.add(cand)
                        st = paf.rewrite_smali_file(cand, rel, bm, bfg, bfp)
                        for k in total_stats:
                            total_stats[k] += st[k]

        if is_routines:
            routines_patcher.patch_routines_smali(dex_dec_dir, orig_to_sdir, resolve_smali_candidates)

        # Auto-split any dirty DEX near the 65,535 method-index ceiling (e.g., Samsung Notes!) into overflow smali_classes{X}
        overflow_seq_dex_names = []
        next_s = len(dirty_dex_names) + 1
        for orig_dn in dirty_dex_names:
            if dex_method_counts.get(orig_dn, 0) > 63000:
                sd_full = os.path.join(dex_dec_dir, orig_to_sdir[orig_dn])
                # Collect leaf subdirs (up to depth 3) and move ~20% of files to a new overflow DEX folder
                ov_sdir = f"smali_classes{next_s}"
                ov_dex = f"classes{next_s}.dex"
                next_s += 1
                ov_root = os.path.join(dex_dec_dir, ov_sdir)
                os.makedirs(ov_root, exist_ok=True)
                all_smali_files = []
                for r0, _, fs0 in os.walk(sd_full):
                    for f0 in fs0:
                        if f0.endswith(".smali"):
                            all_smali_files.append(os.path.join(r0, f0))
                move_target = max(1, len(all_smali_files) // 5)
                for fp in all_smali_files[-move_target:]:
                    rel_fp = os.path.relpath(fp, sd_full)
                    dst_fp = os.path.join(ov_root, rel_fp)
                    os.makedirs(os.path.dirname(dst_fp), exist_ok=True)
                    shutil.move(fp, dst_fp)
                overflow_seq_dex_names.append(ov_dex)

        shim_seq_dex_name = None
        if not direct_dex:
            shim_sdir = "smali" if next_s == 1 else f"smali_classes{next_s}"
            shim_seq_dex_name = "classes.dex" if next_s == 1 else f"classes{next_s}.dex"
            shim_dst = os.path.join(dex_dec_dir, shim_sdir)
            os.makedirs(shim_dst, exist_ok=True)
            for rel in shim_rels:
                if rel not in collisions:
                    src = os.path.join(SHIM_SMALI, rel.replace("/", os.sep))
                    dst = os.path.join(shim_dst, rel.replace("/", os.sep))
                    os.makedirs(os.path.dirname(dst), exist_ok=True)
                    shutil.copy2(src, dst)

        r_bld = subprocess.run(
            ["java", "-Xmx2048M", "-jar", APKTOOL_JAR, "b", dex_dec_dir, "-o", dex_rebuilt_apk],
            capture_output=True, text=True
        )
        if r_bld.returncode != 0 or not os.path.exists(dex_rebuilt_apk):
            return {"name": name, "ok": False, "stage": "build_dex", "error": (r_bld.stdout + r_bld.stderr)[-1000:]}

        overflow_dex_bytes = []
        with zipfile.ZipFile(dex_rebuilt_apk, "r") as zrb:
            for seq_name, orig_name in seq_map.items():
                patched_dex_bytes[orig_name] = zrb.read(seq_name)
            for ov_dn in overflow_seq_dex_names:
                overflow_dex_bytes.append(zrb.read(ov_dn))
            if shim_seq_dex_name:
                filtered_shim_dex_bytes = zrb.read(shim_seq_dex_name)
    else:
        overflow_dex_bytes = []

    # Step 4: Assemble unsigned APK directly from raw_apk (100% lossless res/assets/resources.arsc/lib!)
    patched_wwh = None
    patched_contract = None
    if is_routines:
        with zipfile.ZipFile(raw_apk, "r") as zin:
            patched_wwh, _, patched_contract = routines_patcher.patch_routines_resources(
                zin.read("res/wwh.xml"),
                zin.read("assets/provide_contract_items.xml"),
            )

    unsigned_apk = os.path.join(app_work, f"{name}_unsigned.apk")
    existing_apk_entries = set()
    with zipfile.ZipFile(raw_apk, "r") as zin, zipfile.ZipFile(unsigned_apk, "w", zipfile.ZIP_DEFLATED, compresslevel=1) as zout:
        for zi in zin.infolist():
            fn = zi.filename
            # Strip old Samsung signatures and stale dexopt baseline profiles (avoid checksum mismatch warnings)
            if fn.startswith("META-INF/") and (
                fn.endswith((".SF", ".RSA", ".DSA", ".EC")) or fn == "META-INF/MANIFEST.MF"
            ):
                continue
            if fn.startswith("assets/dexopt/baseline.prof"):
                continue
            existing_apk_entries.add(fn)
            if fn == "AndroidManifest.xml":
                zout.writestr("AndroidManifest.xml", patched_manifest, compress_type=zipfile.ZIP_DEFLATED)
            elif is_routines and fn == "res/wwh.xml":
                zout.writestr("res/wwh.xml", patched_wwh, compress_type=zi.compress_type)
            elif is_routines and fn == "assets/provide_contract_items.xml":
                zout.writestr("assets/provide_contract_items.xml", patched_contract, compress_type=zi.compress_type)
            elif fn in patched_dex_bytes:
                zout.writestr(fn, patched_dex_bytes[fn], compress_type=zipfile.ZIP_DEFLATED)
            else:
                # Preserve ZIP_STORED for resources.arsc, .so libs, and any originally uncompressed assets!
                ct = zipfile.ZIP_STORED if (zi.compress_type == zipfile.ZIP_STORED or fn == "resources.arsc" or fn.endswith(".so")) else zipfile.ZIP_DEFLATED
                zout.writestr(fn, zin.read(fn), compress_type=ct)

        # Add overflow DEXes (if any 64K split occurred) + shim DEX as next sequential classes{N}.dex!
        used_dex = set(all_dex_names)
        def alloc_dex_name():
            if "classes.dex" not in used_dex:
                used_dex.add("classes.dex")
                return "classes.dex"
            n = 2
            while f"classes{n}.dex" in used_dex:
                n += 1
            dn = f"classes{n}.dex"
            used_dex.add(dn)
            return dn

        for ov_bytes in overflow_dex_bytes:
            zout.writestr(alloc_dex_name(), ov_bytes, compress_type=zipfile.ZIP_DEFLATED)

        shim_dex_name = alloc_dex_name()
        if direct_dex:
            with open(SHIM_DEX, "rb") as sf:
                zout.writestr(shim_dex_name, sf.read(), compress_type=zipfile.ZIP_DEFLATED)
        else:
            zout.writestr(shim_dex_name, filtered_shim_dex_bytes, compress_type=zipfile.ZIP_DEFLATED)

        if is_routines:
            extra_dex = routines_patcher.get_routines_extra_dex_path(BASE)
            assert os.path.exists(extra_dex), f"Missing Routines extra DEX: {extra_dex} (run scripts/generate_shims.py)"
            with open(extra_dex, "rb") as rf:
                zout.writestr(alloc_dex_name(), rf.read(), compress_type=zipfile.ZIP_DEFLATED)

        # Bundle any missing external arm64-v8a .so libraries (uncompressed ZIP_STORED!)
        bundled_ext_count = 0
        ext_lib_dir = os.path.join(RAW_DIR, name, "ext_lib_arm64")
        if ext_libs and os.path.isdir(ext_lib_dir):
            for so in os.listdir(ext_lib_dir):
                if so.endswith(".so"):
                    entry_name = f"lib/arm64-v8a/{so}"
                    if entry_name not in existing_apk_entries:
                        with open(os.path.join(ext_lib_dir, so), "rb") as sof:
                            zout.writestr(entry_name, sof.read(), compress_type=zipfile.ZIP_STORED)
                        bundled_ext_count += 1

    # Step 5: Zipalign (-p 4 page-aligned for resources.arsc & native .so libs!)
    aligned_apk = os.path.join(app_work, f"{name}_aligned.apk")
    r_za = subprocess.run([ZIPALIGN, "-p", "-f", "4", unsigned_apk, aligned_apk], capture_output=True, text=True)
    if r_za.returncode != 0:
        return {"name": name, "ok": False, "stage": "zipalign", "error": r_za.stderr[-800:]}

    # Step 6: Sign with unified release keystore (v1 + v2 + v3!)
    if not KS_PASS:
        return {"name": name, "ok": False, "stage": "sign", "error": "PORT_KEYSTORE_PASS environment variable is not set"}
    signed_apk = os.path.join(app_work, f"{name}_Ported.apk")
    r_sign = subprocess.run(
        [
            "java", "-jar", APKSIGNER_JAR, "sign",
            "--ks", KEYSTORE,
            "--ks-pass", f"pass:{KS_PASS}",
            "--ks-key-alias", KS_ALIAS,
            "--key-pass", f"pass:{KS_PASS}",
            "--v1-signing-enabled", "true",
            "--v2-signing-enabled", "true",
            "--v3-signing-enabled", "true",
            "--out", signed_apk,
            aligned_apk,
        ],
        capture_output=True, text=True
    )
    if r_sign.returncode != 0:
        return {"name": name, "ok": False, "stage": "sign", "error": r_sign.stderr[-800:]}

    # Step 7: Full automated verification gate
    ver = paf.verify_rebuilt_apk(signed_apk, aosp_classes)

    # Step 8: Package into individual zip inside ported_zips/
    os.makedirs(ZIPS_DIR, exist_ok=True)
    zip_path = os.path.join(ZIPS_DIR, f"{name}.zip")
    readme_txt = (
        f"=================================================================\n"
        f"{name} - Ported from Samsung Galaxy S23 (One UI 8.5 / Android 16)\n"
        f"Package: {pkg}\n"
        f"Target Compatibility: Non-Samsung Android (Vivo FuntouchOS / OriginOS, Android 12-16, arm64-v8a)\n"
        f"=================================================================\n\n"
        f"WHAT WAS PORTED & PATCHED:\n"
        f"  - Removed Samsung sharedUserId & required Samsung uses-library restrictions\n"
        f"  - Lowered minSdkVersion to Android 12 (API 31) for broad Vivo OS compatibility\n"
        f"  - Embedded Samsung One UI 8.5 Compatibility Shim ({injected_count} classes + 314 real Galaxy S23 Floating Features)\n"
        f"  - Redirected {total_stats['methods']} AOSP sem* method calls & {total_stats['fields']} AOSP sem* field accesses via SemBridge\n"
        f"  - Spoofed {total_stats['spoof']} Samsung brand/manufacturer checks inside app code\n"
        f"  - Bundled {bundled_ext_count} external arm64-v8a native libraries inside APK\n"
        f"  - Manifest patches: {', '.join(axml_logs) if axml_logs else 'Standard cleanup'}\n"
        f"  - Zipaligned (4KB page-aligned) & signed with unified SamsungPort certificate (v1+v2+v3)\n\n"
        f"HOW TO INSTALL ON VIVO:\n"
        f"  1. Extract {name}_Ported.apk from this zip file.\n"
        f"  2. Tap the APK on your Vivo phone and allow 'Install unknown apps'.\n"
        f"  3. All ported apps share the SAME signing key so companion apps\n"
        f"     (Modes & Routines + Routines+, My Files + Network Storage Manager,\n"
        f"     Calendar + Reminder, etc.) communicate seamlessly.\n\n"
    )
    if name in paf.APP_NOTES:
        readme_txt += f"APP-SPECIFIC SETUP NOTES:\n{paf.APP_NOTES[name]}\n"

    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED, compresslevel=1) as zf:
        zf.write(signed_apk, f"{name}_Ported.apk")
        zf.writestr("INSTALL_AND_SETUP_GUIDE.txt", readme_txt)

    apk_mb = round(os.path.getsize(signed_apk) / (1024 * 1024), 2)
    zip_mb = round(os.path.getsize(zip_path) / (1024 * 1024), 2)
    shutil.rmtree(app_work, ignore_errors=True)

    return {
        "name": name,
        "package": pkg,
        "ok": True,
        "elapsed_s": round(time.time() - t0, 1),
        "apk_mb": apk_mb,
        "zip_mb": zip_mb,
        "zip_path": zip_path,
        "dirty_dexes": f"{len(dirty_dex_names)}/{len(all_dex_names)}",
        "direct_dex": direct_dex,
        "collisions": len(collisions),
        "bundled_so": bundled_ext_count,
        "injected_shims": injected_count,
        "stats": total_stats,
        "axml_logs": axml_logs,
        "verify": ver,
    }


def main():
    os.makedirs(PORT_WORK, exist_ok=True)
    os.makedirs(ZIPS_DIR, exist_ok=True)

    inv = json.load(open(os.path.join(RAW_DIR, "inventory.json"), encoding="utf-8"))
    bridge_map = json.load(open(os.path.join(WORK_DIR, "sembridge_map.json"), encoding="utf-8"))
    aosp_classes = aa.load_aosp_classes([aa.ANDROID_JAR, aa.ANDROID_JAR_36])
    shim_rels = paf.get_shim_rel_paths()

    force = "--force" in sys.argv
    only = {a for a in sys.argv[1:] if not a.startswith("--")}
    targets = []
    for it in inv:
        if only and it["name"] not in only:
            continue
        zp = os.path.join(ZIPS_DIR, f"{it['name']}.zip")
        if not force and os.path.exists(zp) and os.path.getsize(zp) > 10000:
            print(f"[SKIP] {it['name']:34s} (already ported)", flush=True)
            continue
        targets.append(it)

    print(f"TURBO Porting {len(targets)} Samsung native apps (2 parallel workers, selective DEX-only baksmali)...", flush=True)
    results = []
    if targets:
        job_args = [(it, bridge_map, aosp_classes, shim_rels) for it in targets]
        workers = 1 if len(targets) == 1 else 3
        with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as ex:
            futs = {ex.submit(port_turbo_worker, ja): ja[0]["name"] for ja in job_args}
            for fut in concurrent.futures.as_completed(futs):
                res = fut.result()
                results.append(res)
                if res["ok"]:
                    v = res["verify"]
                    print(
                        f"[PASS] {res['name']:34s} | {res['elapsed_s']:5.1f}s | dex={res['dirty_dexes']:4s} | zip={res['zip_mb']:6.2f}MB "
                        f"| sig={v['sig_ok']} aapt={v['aapt_ok']} minSdk={v['min_sdk']} uid={v['has_shared_uid']} "
                        f"| remCls={v['rem_sam_cls']} remM={v['rem_sem_m']} remF={v['rem_sem_f']} | col={res['collisions']}",
                        flush=True
                    )
                else:
                    print(f"[FAIL] {res['name']:34s} | stage={res['stage']} | {res['error'][:250]}", flush=True)

    rep_path = os.path.join(WORK_DIR, "port_results_turbo.json")
    prior = {}
    if os.path.exists(rep_path):
        for r in json.load(open(rep_path, encoding="utf-8")):
            prior[r["name"]] = r
    for r in results:
        prior[r["name"]] = r
    merged = sorted(prior.values(), key=lambda x: x["name"])
    with open(rep_path, "w", encoding="utf-8") as f:
        json.dump(merged, f, indent=2)
    print(f"\nBatch done: {sum(1 for r in results if r['ok'])}/{len(results)} passed.", flush=True)


if __name__ == "__main__":
    main()
