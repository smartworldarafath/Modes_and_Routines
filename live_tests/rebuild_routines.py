"""Fast iterative test APK rebuilder for Samsung Modes & Routines (uses shared scripts/routines_patcher.py)."""

import json
import os
import shutil
import subprocess
import sys
import time
import zipfile

BASE = os.environ.get("PORT_BASE_DIR", os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
RAW_APK = os.path.join(BASE, "raw_apks", "Samsung_Modes_and_Routines", "base.apk")
WORK_DIR = os.path.join(BASE, "work")
BUILD_DIR = os.path.join(WORK_DIR, "routines_iter_build")
SHIM_DEX = os.path.join(WORK_DIR, "shim_dex_out", "classes.dex")
KEYSTORE = os.environ.get("PORT_KEYSTORE_PATH", os.path.join(BASE, "scripts", "samsung_port.jks"))
KS_PASS = os.environ.get("PORT_KEYSTORE_PASS", "")
KS_ALIAS = os.environ.get("PORT_KEYSTORE_ALIAS", "samsungport")
OUT_APK = os.path.join(WORK_DIR, "live_test", "Samsung_Modes_and_Routines_Test.apk")

ZIPALIGN = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\build-tools\36.0.0\zipalign.exe")
APKSIGNER_JAR = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\build-tools\36.0.0\lib\apksigner.jar")
APKTOOL_JAR = r"C:\Users\HP Omnibook X Flip\AppData\Roaming\npm\apktool.jar"

sys.path.insert(0, os.path.join(BASE, "scripts"))
import axml_patcher
import analyze_apks as aa
import port_all_fast as paf
import routines_patcher


def build():
    t0 = time.time()
    if os.path.exists(BUILD_DIR):
        shutil.rmtree(BUILD_DIR, ignore_errors=True)
    os.makedirs(BUILD_DIR, exist_ok=True)

    bridge_map = json.load(open(os.path.join(WORK_DIR, "sembridge_map.json"), encoding="utf-8"))
    aosp_classes = aa.load_aosp_classes([aa.ANDROID_JAR, aa.ANDROID_JAR_36])
    bm = bridge_map["methods"]
    bfg = bridge_map["fields_get"]
    bfp = bridge_map["fields_put"]

    with zipfile.ZipFile(RAW_APK, "r") as zin:
        raw_manifest = zin.read("AndroidManifest.xml")
        all_dex_names = [zn for zn in zin.namelist() if zn.startswith("classes") and zn.endswith(".dex") and "/" not in zn]

    targets_file = os.path.join(WORK_DIR, "dirty_targets.txt")
    scripts_dir = os.path.join(BASE, "scripts")
    r_df = subprocess.run(
        ["java", "-Xmx1024M", "-cp", f"{scripts_dir};{APKTOOL_JAR}", "DirtyClassFinder", RAW_APK, targets_file],
        capture_output=True, text=True, check=True,
    )
    dirty_by_dex = {}
    for line in r_df.stdout.splitlines():
        if "|" in line:
            dn, cd = line.strip().split("|", 1)
            dirty_by_dex.setdefault(dn, []).append(cd)
    routines_patcher.merge_dirty_targets(dirty_by_dex)
    dirty_dex_names = sorted(dirty_by_dex.keys())
    print("Dirty DEXes:", dirty_dex_names)

    patched_manifest, axml_logs = axml_patcher.patch_axml(
        raw_manifest,
        app_name=routines_patcher.ROUTINES_APP_NAME,
        target_min_sdk=31,
        force_extract_native_libs=False,
        enable_launcher_components={"com.samsung.android.app.routines.ui.main.RoutineLaunchActivityDummy"},
        strip_widget_perms=True,
        extra_perms=routines_patcher.ROUTINES_EXTRA_PERMS,
        extra_activities=routines_patcher.ROUTINES_EXTRA_ACTIVITIES,
    )
    print("Manifest logs:", len(axml_logs))

    dex_only_apk = os.path.join(BUILD_DIR, "dex_only.apk")
    dex_dec_dir = os.path.join(BUILD_DIR, "dex_dec")
    dex_rebuilt_apk = os.path.join(BUILD_DIR, "dex_rebuilt.apk")

    seq_map = {}
    orig_to_sdir = {}
    with zipfile.ZipFile(RAW_APK, "r") as zin, zipfile.ZipFile(dex_only_apk, "w", zipfile.ZIP_STORED) as ztmp:
        ztmp.writestr("AndroidManifest.xml", raw_manifest)
        for idx, dname in enumerate(dirty_dex_names):
            seq_name = "classes.dex" if idx == 0 else f"classes{idx + 1}.dex"
            sdir = "smali" if idx == 0 else f"smali_classes{idx + 1}"
            seq_map[seq_name] = dname
            orig_to_sdir[dname] = sdir
            ztmp.writestr(seq_name, zin.read(dname))

    subprocess.run(
        ["java", "-Xmx1536M", "-jar", APKTOOL_JAR, "d", "-r", "-f", dex_only_apk, "-o", dex_dec_dir],
        check=True,
    )

    resolve_smali_candidates = routines_patcher.make_smali_resolver()
    patched_files = set()
    stats = {"methods": 0, "fields": 0, "spoof": 0, "skipped_mismatch": 0}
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
                    for k in stats:
                        stats[k] += st[k]
    print("SemBridge stats:", stats)

    routines_patcher.patch_routines_smali(dex_dec_dir, orig_to_sdir, resolve_smali_candidates)

    subprocess.run(
        ["java", "-Xmx2048M", "-jar", APKTOOL_JAR, "b", dex_dec_dir, "-o", dex_rebuilt_apk],
        check=True,
    )

    patched_dex_bytes = {}
    with zipfile.ZipFile(dex_rebuilt_apk, "r") as zrb:
        for seq_name, orig_name in seq_map.items():
            patched_dex_bytes[orig_name] = zrb.read(seq_name)

    unsigned_apk = os.path.join(BUILD_DIR, "unsigned.apk")
    with zipfile.ZipFile(RAW_APK, "r") as zin:
        patched_wwh, wwh_added, patched_contract = routines_patcher.patch_routines_resources(
            zin.read("res/wwh.xml"),
            zin.read("assets/provide_contract_items.xml"),
        )
        print("Patched res/wwh.xml added:", wwh_added)

    with zipfile.ZipFile(RAW_APK, "r") as zin, zipfile.ZipFile(unsigned_apk, "w", zipfile.ZIP_DEFLATED, compresslevel=1) as zout:
        for zi in zin.infolist():
            fn = zi.filename
            if fn.startswith("META-INF/") and (
                fn.endswith((".SF", ".RSA", ".DSA", ".EC")) or fn == "META-INF/MANIFEST.MF"
            ):
                continue
            if fn.startswith("assets/dexopt/baseline.prof"):
                continue
            if fn == "AndroidManifest.xml":
                zout.writestr("AndroidManifest.xml", patched_manifest, compress_type=zipfile.ZIP_DEFLATED)
            elif fn == "res/wwh.xml":
                zout.writestr("res/wwh.xml", patched_wwh, compress_type=zi.compress_type)
            elif fn == "assets/provide_contract_items.xml":
                zout.writestr("assets/provide_contract_items.xml", patched_contract, compress_type=zi.compress_type)
            elif fn in patched_dex_bytes:
                zout.writestr(fn, patched_dex_bytes[fn], compress_type=zipfile.ZIP_DEFLATED)
            else:
                ct = zipfile.ZIP_STORED if (zi.compress_type == zipfile.ZIP_STORED or fn == "resources.arsc" or fn.endswith(".so")) else zipfile.ZIP_DEFLATED
                zout.writestr(fn, zin.read(fn), compress_type=ct)

        used_dex = set(all_dex_names)

        def _next_dex():
            n = 2
            while f"classes{n}.dex" in used_dex:
                n += 1
            dn = f"classes{n}.dex"
            used_dex.add(dn)
            return dn

        with open(SHIM_DEX, "rb") as sf:
            zout.writestr(_next_dex(), sf.read(), compress_type=zipfile.ZIP_DEFLATED)
        extra_dex = routines_patcher.get_routines_extra_dex_path(BASE)
        assert os.path.exists(extra_dex), f"Missing Routines extra DEX: {extra_dex}"
        with open(extra_dex, "rb") as rf:
            zout.writestr(_next_dex(), rf.read(), compress_type=zipfile.ZIP_DEFLATED)

    aligned_apk = os.path.join(BUILD_DIR, "aligned.apk")
    subprocess.run([ZIPALIGN, "-p", "-f", "4", unsigned_apk, aligned_apk], check=True)
    assert KS_PASS, "PORT_KEYSTORE_PASS environment variable is not set"
    subprocess.run(
        [
            "java", "-jar", APKSIGNER_JAR, "sign",
            "--ks", KEYSTORE,
            "--ks-pass", f"pass:{KS_PASS}",
            "--ks-key-alias", KS_ALIAS,
            "--key-pass", f"pass:{KS_PASS}",
            "--v1-signing-enabled", "true",
            "--v2-signing-enabled", "true",
            "--v3-signing-enabled", "true",
            "--out", OUT_APK,
            aligned_apk,
        ],
        check=True,
    )
    ver = paf.verify_rebuilt_apk(OUT_APK, aosp_classes)
    print(f"Built {OUT_APK} in {time.time()-t0:.1f}s | verify={ver}")


if __name__ == "__main__":
    build()
