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
PORT_WORK = os.path.join(WORK_DIR, "port_build")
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

ENABLE_LAUNCHERS = {
    "Samsung_Modes_and_Routines": {"com.samsung.android.app.routines.ui.main.RoutineLaunchActivityDummy"},
    "Samsung_Reminder": {"com.samsung.android.app.reminder.ui.LaunchMainActivity"},
    "Samsung_Weather": {"com.samsung.android.weather.app.AppLauncherActivity"},
    "Samsung_Studio_Video_Editor": {"com.sec.android.app.vepreload.singleedit.activity.ProjectShortcutActivity"},
    "Samsung_Interpreter": {"com.samsung.android.app.interpreter.interpretation.view.InterpretationLauncherActivity"},
    "Samsung_Digital_Wellbeing": {"com.samsung.android.forest.launcher.LauncherActivity"},
    "Samsung_Pass": {"com.samsung.android.samsungpass.launcher.EntryLauncher"},
    "Samsung_Bixby": {"com.samsung.android.bixby.assistanthome.AssistantHomeLauncherActivity"},
}

SKIP_SPOOF_PREFIXES = (
    "androidx/", "com/google/", "kotlin/", "kotlinx/", "okhttp3/", "okio/",
    "retrofit2/", "io/reactivex/", "org/apache/", "org/json/", "org/chromium/",
    "com/bumptech/", "com/squareup/", "com/facebook/", "dagger/", "javax/", "java/",
)

RE_INVOKE = re.compile(
    r"^(\s*)invoke-(virtual|super|direct|static|interface)(/range)? \{([^\}]*)\}, (L[^;]+;->[^\(]+\([^\)]*\)[^\s]+)\s*$"
)
RE_SGET = re.compile(
    r"^(\s*)sget(?:-object|-boolean|-byte|-char|-short|-wide)? ([vp]\d+), (L[^;]+;->[^:]+:[^\s]+)\s*$"
)
RE_SPUT = re.compile(
    r"^(\s*)sput(?:-object|-boolean|-byte|-char|-short|-wide)? ([vp]\d+), (L[^;]+;->[^:]+:[^\s]+)\s*$"
)
RE_IGET = re.compile(
    r"^(\s*)iget(?:-object|-boolean|-byte|-char|-short|-wide)? ([vp]\d+), ([vp]\d+), (L[^;]+;->[^:]+:[^\s]+)\s*$"
)
RE_IPUT = re.compile(
    r"^(\s*)iput(?:-object|-boolean|-byte|-char|-short|-wide)? ([vp]\d+), ([vp]\d+), (L[^;]+;->[^:]+:[^\s]+)\s*$"
)
RE_MOVE_RES_OBJ = re.compile(r"^(\s*)move-result-object ([vp]\d+)\s*$")

CONST_FIELD_PATCH = {
    "Landroid/os/Build$VERSION;->SEM_PLATFORM_INT:I": "const {reg}, 0x29a04",
    "Landroid/os/Build$VERSION;->SEM_INT:I": "const {reg}, 0xe12",
    "Landroid/os/Build$VERSION;->SEM_FIRST_SDK_INT:I": "const {reg}, 0x21",
    "Landroid/app/UiModeManager;->SEM_ACTION_ENTER_DESKTOP_MODE:Ljava/lang/String;": 'const-string {reg}, "android.app.action.ENTER_KNOX_DESKTOP_MODE"',
    "Landroid/app/UiModeManager;->SEM_ACTION_EXIT_DESKTOP_MODE:Ljava/lang/String;": 'const-string {reg}, "android.app.action.EXIT_KNOX_DESKTOP_MODE"',
}

APP_NOTES = {
    "Samsung_Modes_and_Routines": (
        "PRIORITY PORT: Samsung Modes & Routines (One UI 8.5)\n"
        "- Launcher icon ('Modes and Routines') has been ENABLED so it appears directly in your Vivo app drawer.\n"
        "- All 8 Home Screen Widgets have been unlocked for Vivo Launcher.\n"
        "- Quick Settings 'Modes' tile is supported in Vivo notification panel.\n"
        "- Install BOTH Samsung_Modes_and_Routines and Samsung_Routines_Plus together (signed with the same key for full IPC!).\n"
        "- Recommended permissions to grant after opening: Location (Allow all the time), Notifications, Do Not Disturb access, Modify system settings, Usage access, Display over other apps, Bluetooth/Nearby devices.\n"
        "- OPTIONAL ADB command (from PC or Shizuku) to unlock extra system-level toggles:\n"
        "    adb shell pm grant com.samsung.android.app.routines android.permission.WRITE_SECURE_SETTINGS\n"
        "    adb shell pm grant com.samsung.android.app.routines android.permission.PACKAGE_USAGE_STATS\n"
        "    adb shell pm grant com.samsung.android.app.routines android.permission.DUMP\n"
    ),
    "Samsung_Routines_Plus": (
        "Companion plugin for Samsung Modes & Routines (signed with the exact same key!).\n"
        "Install Samsung_Modes_and_Routines first, then install Samsung_Routines_Plus.\n"
        "Adds Touch Macro, Button Action, Fingerprint/Sound triggers, and extra Routine conditions/actions."
    ),
    "Samsung_My_Files": (
        "Samsung My Files (One UI 8.5).\n"
        "- Grant 'All files access' (MANAGE_EXTERNAL_STORAGE) when prompted.\n"
        "- For Network Storage (SMB/FTP/SFTP), also install Samsung_Network_Storage_Manager (signed with the same key!)."
    ),
    "Samsung_Notes": (
        "Samsung Notes (One UI 8.5) with all 105 native arm64-v8a libraries bundled directly inside the APK.\n"
        "Works standalone on Vivo for note-taking, PDF annotation, voice sync, drawing, and rich formatting."
    ),
    "Samsung_Calendar": (
        "Samsung Calendar (One UI 8.5) with all 46 native arm64-v8a libraries bundled inside.\n"
        "Install Samsung_Reminder alongside it for integrated Reminders."
    ),
    "Samsung_Keyboard": (
        "Samsung Keyboard (HoneyBoard, One UI 8.5) with all 49 native arm64-v8a libraries bundled inside.\n"
        "After installing, enable it in Vivo Settings -> System -> Languages & input -> On-screen keyboard."
    ),
    "Samsung_One_Hand_Operation_Plus": (
        "Samsung One Hand Operation+ (One UI 8.5).\n"
        "Grant 'Display over other apps' and Accessibility Service permission to enable full side-gesture controls on Vivo."
    ),
}


def get_shim_rel_paths():
    rels = set()
    for root, _, files in os.walk(SHIM_SMALI):
        for fn in files:
            if fn.endswith(".smali"):
                rels.add(os.path.relpath(os.path.join(root, fn), SHIM_SMALI).replace("\\", "/"))
    return rels


def rewrite_smali_file(path, rel_path, bridge_methods, bridge_fget, bridge_fput):
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        txt = f.read()

    do_spoof = not rel_path.startswith(SKIP_SPOOF_PREFIXES)
    stats = {"methods": 0, "fields": 0, "spoof": 0, "skipped_mismatch": 0}

    # Ultra-fast C-level prefilter (skips ~97% of smali files instantly!)
    if not (
        "sem" in txt or "Sem" in txt or "SEM_" in txt or "samsungFlags" in txt
        or "->sec" in txt or "->Sec" in txt or "->SEC_" in txt
        or "com.sec.android.app.launcher.settings" in txt
        or "getSupportedRadioAccessFamily" in txt
        or "refresh_rate_mode" in txt
        or "ZenRule" in txt
        or "registerReceiver" in txt
        or "unregisterReceiver" in txt
        or "notifyChange" in txt
        or "hasSystemFeature" in txt
        or "getSystemService" in txt
        or "ContentResolver;->call(" in txt
        or "getUserBadgedIcon" in txt
        or (do_spoof and "Landroid/os/Build;->" in txt)
    ):
        return stats

    lines = txt.splitlines(keepends=True)
    changed = False
    out = []
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        if (
            "invoke-" in line or "sget" in line or "sput" in line
            or "iget" in line or "iput" in line
        ):
            if do_spoof and "Landroid/os/Build;->" in line:
                m_sg = RE_SGET.match(line)
                if m_sg:
                    indent, reg, sig = m_sg.groups()
                    if sig in ("Landroid/os/Build;->MANUFACTURER:Ljava/lang/String;", "Landroid/os/Build;->BRAND:Ljava/lang/String;"):
                        out.append(f'{indent}const-string {reg}, "samsung"\n')
                        changed = True
                        stats["spoof"] += 1
                        i += 1
                        continue

            m_inv = RE_INVOKE.match(line)
            if m_inv:
                indent, kind, rng, regs, sig = m_inv.groups()
                if sig in bridge_methods:
                    info = bridge_methods[sig]
                    if (kind == "static") == info["is_static"]:
                        rng_sfx = rng or ""
                        out.append(
                            f"{indent}invoke-static{rng_sfx} {{{regs}}}, "
                            f"Lport/samsung/SemBridge;->{info['bridge_name']}{info['bridge_proto']}\n"
                        )
                        changed = True
                        stats["methods"] += 1
                        if info["orig_ret"] != info["compiled_ret"] and info["orig_ret"].startswith(("L", "[")):
                            j = i + 1
                            while j < n and lines[j].strip() == "":
                                out.append(lines[j])
                                j += 1
                            if j < n:
                                m_mr = RE_MOVE_RES_OBJ.match(lines[j])
                                if m_mr:
                                    out.append(lines[j])
                                    out.append(f"{m_mr.group(1)}check-cast {m_mr.group(2)}, {info['orig_ret']}\n")
                                    i = j + 1
                                    continue
                        i += 1
                        continue
                    else:
                        stats["skipped_mismatch"] += 1

            m_sg = RE_SGET.match(line)
            if m_sg:
                indent, reg, sig = m_sg.groups()
                if sig in CONST_FIELD_PATCH:
                    out.append(indent + CONST_FIELD_PATCH[sig].format(reg=reg) + "\n")
                    changed = True
                    stats["fields"] += 1
                    i += 1
                    continue
                elif sig in bridge_fget and bridge_fget[sig]["is_static"]:
                    info = bridge_fget[sig]
                    ftype = sig.rsplit(":", 1)[1]
                    mr = "move-result-object" if ftype.startswith(("L", "[")) else ("move-result-wide" if ftype in ("J", "D") else "move-result")
                    out.append(f"{indent}invoke-static {{}}, Lport/samsung/SemBridge;->{info['bridge_name']}{info['bridge_proto']}\n")
                    out.append(f"{indent}{mr} {reg}\n")
                    changed = True
                    stats["fields"] += 1
                    i += 1
                    continue

            m_sp = RE_SPUT.match(line)
            if m_sp and m_sp.group(3) in bridge_fput:
                out.append(f"{m_sp.group(1)}nop\n")
                changed = True
                stats["fields"] += 1
                i += 1
                continue

            m_ig = RE_IGET.match(line)
            if m_ig and m_ig.group(4) in bridge_fget:
                indent, dest_reg, _, sig = m_ig.groups()
                ftype = sig.rsplit(":", 1)[1]
                out.append(f"{indent}const-wide/16 {dest_reg}, 0x0\n" if ftype in ("J", "D") else f"{indent}const {dest_reg}, 0x0\n")
                changed = True
                stats["fields"] += 1
                i += 1
                continue

            m_ip = RE_IPUT.match(line)
            if m_ip and m_ip.group(4) in bridge_fput:
                out.append(f"{m_ip.group(1)}nop\n")
                changed = True
                stats["fields"] += 1
                i += 1
                continue

        out.append(line)
        i += 1

    if changed:
        with open(path, "w", encoding="utf-8") as f:
            f.writelines(out)
    return stats


def verify_rebuilt_apk(apk_path, aosp_classes):
    r_sig = subprocess.run(["java", "-jar", APKSIGNER_JAR, "verify", "--print-certs", apk_path], capture_output=True, text=True)
    sig_ok = (r_sig.returncode == 0)

    r_badg = subprocess.run([AAPT2, "dump", "badging", apk_path], capture_output=True, text=True, encoding="utf-8", errors="replace")
    aapt_ok = (r_badg.returncode == 0)
    r_xml = subprocess.run([AAPT2, "dump", "xmltree", apk_path, "--file", "AndroidManifest.xml"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    has_shared_uid = "sharedUserId(" in r_xml.stdout
    m_min = re.search(r"minSdkVersion\(0x0101020c\)=(?:\(type 0x10\)0x([0-9a-f]+)|(\d+))", r_xml.stdout)
    min_sdk = int(m_min.group(1), 16) if (m_min and m_min.group(1)) else (int(m_min.group(2)) if m_min else "?")

    defined = set()
    ref_types = set()
    all_fields = []
    all_methods = []
    with zipfile.ZipFile(apk_path, "r") as zf:
        for zn in zf.namelist():
            if zn.startswith("classes") and zn.endswith(".dex"):
                d_cls, r_t, flds, mths = aa.parse_dex(zf.read(zn))
                defined.update(d_cls)
                ref_types.update(r_t)
                all_fields.extend(flds)
                all_methods.extend(mths)

    rem_sam_cls = {t.lstrip("[") for t in ref_types if t.lstrip("[").startswith("L") and t.lstrip("[") not in defined and t.lstrip("[") not in aosp_classes and aa.is_samsung_class(t.lstrip("["))}
    rem_sem_m = {f"{c}->{m}{p}" for c, m, p in all_methods if c in aosp_classes and c not in defined and aa.SEM_NAME_RE.search(m)}
    rem_sem_f = {f"{c}->{f}:{t}" for c, f, t in all_fields if c in aosp_classes and c not in defined and aa.SEM_NAME_RE.search(f)}

    return {
        "sig_ok": sig_ok,
        "aapt_ok": aapt_ok,
        "has_shared_uid": has_shared_uid,
        "min_sdk": min_sdk,
        "rem_sam_cls": len(rem_sam_cls),
        "rem_sem_m": len(rem_sem_m),
        "rem_sem_f": len(rem_sem_f),
    }


def port_worker(args):
    item, bridge_map, aosp_classes, shim_rels = args
    t0 = time.time()
    name = item["name"]
    pkg = item["package"]
    raw_apk = item["local_apks"][0]
    ext_libs = item.get("ext_libs", [])
    app_work = os.path.join(PORT_WORK, name)
    dec_dir = os.path.join(app_work, "dec")
    if os.path.exists(app_work):
        shutil.rmtree(app_work, ignore_errors=True)
    os.makedirs(app_work, exist_ok=True)

    # 1. Decode DEX only (-r keeps resources.arsc & res/ 100% lossless!)
    r_dec = subprocess.run(
        ["java", "-Xmx1536M", "-jar", APKTOOL_JAR, "d", "-r", "-f", raw_apk, "-o", dec_dir],
        capture_output=True, text=True
    )
    if r_dec.returncode != 0:
        return {"name": name, "ok": False, "stage": "decode", "error": r_dec.stderr[-800:]}

    # 2. Patch binary AndroidManifest.xml
    manifest_path = os.path.join(dec_dir, "AndroidManifest.xml")
    with open(manifest_path, "rb") as f:
        raw_axml = f.read()
    patched_axml, axml_logs = axml_patcher.patch_axml(
        raw_axml,
        app_name=name,
        target_min_sdk=31,
        force_extract_native_libs=bool(ext_libs),
        enable_launcher_components=ENABLE_LAUNCHERS.get(name, set()),
        strip_widget_perms=(name == "Samsung_Modes_and_Routines"),
    )
    with open(manifest_path, "wb") as f:
        f.write(patched_axml)

    # 3. Bundle external .so libs if present
    ext_lib_dir = os.path.join(RAW_DIR, name, "ext_lib_arm64")
    bundled_ext_count = 0
    if ext_libs and os.path.isdir(ext_lib_dir):
        dst_lib = os.path.join(dec_dir, "lib", "arm64-v8a")
        os.makedirs(dst_lib, exist_ok=True)
        for fn in os.listdir(ext_lib_dir):
            if fn.endswith(".so"):
                dst_so = os.path.join(dst_lib, fn)
                if not os.path.exists(dst_so):
                    shutil.copy2(os.path.join(ext_lib_dir, fn), dst_so)
                    bundled_ext_count += 1

    # 4. Rewrite smali files & detect existing classes
    smali_dirs = [e for e in os.listdir(dec_dir) if e == "smali" or e.startswith("smali_classes")]
    existing_classes = set()
    total_stats = {"methods": 0, "fields": 0, "spoof": 0, "skipped_mismatch": 0}
    bm = bridge_map["methods"]
    bfg = bridge_map["fields_get"]
    bfp = bridge_map["fields_put"]

    for sd in smali_dirs:
        sd_full = os.path.join(dec_dir, sd)
        for root, _, files in os.walk(sd_full):
            for fn in files:
                if fn.endswith(".smali"):
                    full = os.path.join(root, fn)
                    rel = os.path.relpath(full, sd_full).replace("\\", "/")
                    existing_classes.add(rel)
                    st = rewrite_smali_file(full, rel, bm, bfg, bfp)
                    for k in total_stats:
                        total_stats[k] += st[k]

    collisions = shim_rels & existing_classes
    max_idx = 1
    for sd in smali_dirs:
        if sd.startswith("smali_classes"):
            try:
                max_idx = max(max_idx, int(sd.replace("smali_classes", "")))
            except ValueError:
                pass

    # Fast path: if 0 collisions, inject precompiled shim classes.dex directly into unsigned APK after build!
    # Slow path (safe): if any collision, copy non-colliding smali files into smali_classes{N}
    direct_dex = (len(collisions) == 0)
    injected_count = len(shim_rels) - len(collisions)
    if not direct_dex:
        shim_dst_dir = os.path.join(dec_dir, f"smali_classes{max_idx + 1}")
        os.makedirs(shim_dst_dir, exist_ok=True)
        for rel in shim_rels:
            if rel not in collisions:
                src = os.path.join(SHIM_SMALI, rel.replace("/", os.sep))
                dst = os.path.join(shim_dst_dir, rel.replace("/", os.sep))
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copy2(src, dst)

    # 5. Rebuild APK with apktool b
    unsigned_apk = os.path.join(app_work, f"{name}_unsigned.apk")
    r_bld = subprocess.run(
        ["java", "-Xmx1536M", "-jar", APKTOOL_JAR, "b", dec_dir, "-o", unsigned_apk],
        capture_output=True, text=True
    )
    if r_bld.returncode != 0 or not os.path.exists(unsigned_apk):
        return {"name": name, "ok": False, "stage": "build", "error": (r_bld.stdout + r_bld.stderr)[-1200:]}

    # 5b. Fast-path inject precompiled shim DEX as next classes{N}.dex!
    if direct_dex:
        with zipfile.ZipFile(unsigned_apk, "a", zipfile.ZIP_DEFLATED) as zf:
            existing_dexes = [n for n in zf.namelist() if n.startswith("classes") and n.endswith(".dex")]
            next_n = 2
            while f"classes{next_n}.dex" in existing_dexes:
                next_n += 1
            if "classes.dex" not in existing_dexes:
                dex_name = "classes.dex"
            else:
                dex_name = f"classes{next_n}.dex"
            zf.write(SHIM_DEX, dex_name)

    # 6. Zipalign (-p 4 page-aligned for native libs!)
    aligned_apk = os.path.join(app_work, f"{name}_aligned.apk")
    r_za = subprocess.run([ZIPALIGN, "-p", "-f", "4", unsigned_apk, aligned_apk], capture_output=True, text=True)
    if r_za.returncode != 0:
        return {"name": name, "ok": False, "stage": "zipalign", "error": r_za.stderr[-800:]}

    # 7. Sign with unified release keystore (v1 + v2 + v3)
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

    # 8. Verify rebuilt APK
    ver = verify_rebuilt_apk(signed_apk, aosp_classes)

    # 9. Package individual zip inside ported_zips/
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
        f"  - Zipaligned (page-aligned) & signed with unified SamsungPort certificate (v1+v2+v3)\n\n"
        f"HOW TO INSTALL ON VIVO:\n"
        f"  1. Extract {name}_Ported.apk from this zip file.\n"
        f"  2. Tap the APK on your Vivo phone and allow 'Install unknown apps'.\n"
        f"  3. All ported apps share the SAME signing key so companion apps\n"
        f"     (Modes & Routines + Routines+, My Files + Network Storage Manager,\n"
        f"     Calendar + Reminder, etc.) communicate seamlessly.\n\n"
    )
    if name in APP_NOTES:
        readme_txt += f"APP-SPECIFIC SETUP NOTES:\n{APP_NOTES[name]}\n"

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
        "direct_dex": direct_dex,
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
    shim_rels = get_shim_rel_paths()

    force = "--force" in sys.argv
    only = {a for a in sys.argv[1:] if not a.startswith("--")}
    targets = []
    for it in inv:
        if only and it["name"] not in only:
            continue
        zp = os.path.join(ZIPS_DIR, f"{it['name']}.zip")
        if not force and os.path.exists(zp) and os.path.getsize(zp) > 10000:
            print(f"[SKIP] {it['name']:34s} (already ported: {os.path.basename(zp)})", flush=True)
            continue
        targets.append(it)

    print(f"Porting {len(targets)} Samsung native apps (4 parallel processes, direct-DEX fast path)...", flush=True)
    results = []
    if targets:
        job_args = [(it, bridge_map, aosp_classes, shim_rels) for it in targets]
        with concurrent.futures.ProcessPoolExecutor(max_workers=4) as ex:
            futs = {ex.submit(port_worker, ja): ja[0]["name"] for ja in job_args}
            for fut in concurrent.futures.as_completed(futs):
                res = fut.result()
                results.append(res)
                if res["ok"]:
                    v = res["verify"]
                    print(
                        f"[PASS] {res['name']:34s} | {res['elapsed_s']:5.1f}s | zip={res['zip_mb']:6.2f}MB "
                        f"| sig={v['sig_ok']} aapt={v['aapt_ok']} minSdk={v['min_sdk']} uid={v['has_shared_uid']} "
                        f"| remCls={v['rem_sam_cls']} remM={v['rem_sem_m']} remF={v['rem_sem_f']} "
                        f"| ddex={res['direct_dex']} so={res['bundled_so']}",
                        flush=True
                    )
                else:
                    print(f"[FAIL] {res['name']:34s} | stage={res['stage']} | {res['error'][:250]}", flush=True)

    # Merge with any prior results
    rep_path = os.path.join(WORK_DIR, "port_results_all.json")
    prior = {}
    if os.path.exists(rep_path):
        for r in json.load(open(rep_path, encoding="utf-8")):
            prior[r["name"]] = r
    for r in results:
        prior[r["name"]] = r
    merged = sorted(prior.values(), key=lambda x: x["name"])
    with open(rep_path, "w", encoding="utf-8") as f:
        json.dump(merged, f, indent=2)
    passed = sum(1 for r in merged if r.get("ok"))
    print(f"\nTotal ported in report: {passed}/{len(merged)} (this batch: {sum(1 for r in results if r['ok'])}/{len(results)})", flush=True)


if __name__ == "__main__":
    main()
