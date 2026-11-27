import json
import os
import subprocess
import sys

ADB = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe")
BASE_DIR = r"C:\Users\HP Omnibook X Flip\.gemini\antigravity\scratch\samsung-apps-port"
RAW_DIR = os.path.join(BASE_DIR, "raw_apks")
os.makedirs(RAW_DIR, exist_ok=True)

APPS = [
    ("Samsung_Modes_and_Routines", "com.samsung.android.app.routines"),
    ("Samsung_Routines_Plus", "com.samsung.android.app.routineplus"),
    ("Samsung_Calculator", "com.sec.android.app.popupcalculator"),
    ("Samsung_Clock", "com.sec.android.app.clockpackage"),
    ("Samsung_Calendar", "com.samsung.android.calendar"),
    ("Samsung_Reminder", "com.samsung.android.app.reminder"),
    ("Samsung_Notes", "com.samsung.android.app.notes"),
    ("Samsung_My_Files", "com.sec.android.app.myfiles"),
    ("Samsung_Network_Storage_Manager", "com.samsung.android.app.networkstoragemanager"),
    ("Samsung_Voice_Recorder", "com.sec.android.app.voicenote"),
    ("Samsung_Weather", "com.sec.android.daemonapp"),
    ("Samsung_Video_Player", "com.samsung.android.video"),
    ("Samsung_Studio_Video_Editor", "com.sec.android.app.vepreload"),
    ("Samsung_Video_Trimmer", "com.samsung.app.newtrim"),
    ("Samsung_Contacts", "com.samsung.android.app.contacts"),
    ("Samsung_Phone_Dialer", "com.samsung.android.dialer"),
    ("Samsung_Messages", "com.samsung.android.messaging"),
    ("Samsung_Keyboard", "com.samsung.android.honeyboard"),
    ("Samsung_One_Hand_Operation_Plus", "com.samsung.android.sidegesturepad"),
    ("Samsung_Sound_Picker", "com.samsung.android.app.soundpicker"),
    ("Samsung_Magnifier", "com.sec.android.app.magnifier"),
    ("Samsung_SketchBook", "com.samsung.android.app.sketchbook"),
    ("Samsung_Gaming_Hub", "com.samsung.android.game.gamehome"),
    ("Samsung_Interpreter", "com.samsung.android.app.interpreter"),
    ("Samsung_Good_Lock", "com.samsung.android.goodlock"),
    ("Samsung_Theme_Park", "com.samsung.android.themedesigner"),
    ("Samsung_Display_Assistant", "com.samsung.android.displayassistant"),
    ("Samsung_Camera_Assistant", "com.samsung.android.app.cameraassistant"),
    ("Samsung_ClockFace", "com.samsung.android.app.clockface"),
    ("Samsung_Digital_Wellbeing", "com.samsung.android.forest"),
    ("Samsung_Find", "com.samsung.android.fmm"),
    ("Samsung_Galaxy_Store", "com.sec.android.app.samsungapps"),
    ("Samsung_Camera", "com.sec.android.app.camera"),
    ("Samsung_Pass", "com.samsung.android.samsungpass"),
    ("Samsung_Bixby", "com.samsung.android.bixby.agent"),
    ("Samsung_One_UI_Home", "com.sec.android.app.launcher"),
    ("Samsung_SoundAlive", "com.sec.android.app.soundalive"),
]

def run_adb(*args):
    res = subprocess.run([ADB, *args], capture_output=True, text=True)
    return res.returncode, res.stdout.strip(), res.stderr.strip()

inventory = []

for name, pkg in APPS:
    rc, out, err = run_adb("shell", f"pm path {pkg}")
    if rc != 0 or not out:
        print(f"[SKIP] {name} ({pkg}) not found")
        continue
    paths = [line.replace("package:", "").strip() for line in out.splitlines() if line.startswith("package:")]
    app_dir = os.path.join(RAW_DIR, name)
    os.makedirs(app_dir, exist_ok=True)
    pulled_apks = []
    ext_libs = []

    for idx, p in enumerate(paths):
        fname = os.path.basename(p)
        if len(paths) == 1:
            local_path = os.path.join(app_dir, "base.apk")
        else:
            local_path = os.path.join(app_dir, fname)
        rc2, _, err2 = run_adb("pull", p, local_path)
        if rc2 == 0:
            pulled_apks.append(local_path)
        else:
            print(f"[ERR] pull {p}: {err2}")

        # Check sibling lib/ directory on device!
        parent = os.path.dirname(p).replace("\\", "/")
        rc3, lib_out, _ = run_adb("shell", f"ls {parent}/lib/arm64 2>/dev/null || ls {parent}/lib/arm64-v8a 2>/dev/null")
        if lib_out:
            lib_dir_local = os.path.join(app_dir, "ext_lib_arm64")
            os.makedirs(lib_dir_local, exist_ok=True)
            for subdir in ["arm64", "arm64-v8a"]:
                rc4, ls4, _ = run_adb("shell", f"ls {parent}/lib/{subdir} 2>/dev/null")
                if ls4:
                    for so in ls4.splitlines():
                        so = so.strip()
                        if so.endswith(".so"):
                            rpull, _, _ = run_adb("pull", f"{parent}/lib/{subdir}/{so}", os.path.join(lib_dir_local, so))
                            if rpull == 0:
                                ext_libs.append(so)

    rc_v, v_out, _ = run_adb("shell", f"dumpsys package {pkg} | grep -E 'versionName=|versionCode=' | head -n 3")
    size_mb = sum(os.path.getsize(f) for f in pulled_apks if os.path.exists(f)) / (1024 * 1024)
    print(f"[OK] {name:34s} | {pkg:45s} | {size_mb:6.2f} MB | ext_libs={len(ext_libs)}")
    inventory.append({
        "name": name,
        "package": pkg,
        "device_paths": paths,
        "local_apks": pulled_apks,
        "ext_libs": ext_libs,
        "version_info": v_out,
        "size_mb": round(size_mb, 2),
    })

with open(os.path.join(RAW_DIR, "inventory.json"), "w", encoding="utf-8") as f:
    json.dump(inventory, f, indent=2)

print(f"\nPulled {len(inventory)} apps successfully.")
