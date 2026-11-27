import json, os, subprocess, zipfile

BASE = r"C:\Users\HP Omnibook X Flip\.gemini\antigravity\scratch\samsung-apps-port"
AAPT2 = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\build-tools\36.0.0\aapt2.exe")

data = json.load(open(os.path.join(BASE, "work", "dependency_analysis.json"), encoding="utf-8"))
inv = json.load(open(os.path.join(BASE, "raw_apks", "inventory.json"), encoding="utf-8"))

print("=== ALL 17 AOSP SEM FIELDS ===")
for k, v in data["top_aosp_sem_fields"]:
    print(f"  {v:2d}x  {k}")

print("\n=== TOP 50 AOSP SEM METHODS ===")
for k, v in data["top_aosp_sem_methods"][:50]:
    print(f"  {v:2d}x  {k}")

print("\n=== TOP 50 MISSING SAMSUNG CLASSES ===")
for k, v in data["top_missing_classes"][:50]:
    print(f"  {v:2d}x  {k}")

print("\n=== SAMSUNG MODES & ROUTINES DETAILS ===")
for a in data["apps"]:
    if a["name"] in ("Samsung_Modes_and_Routines", "Samsung_Routines_Plus"):
        print(f"\n--- {a['name']} ---")
        print("  uses_libraries:", a["uses_libraries"])
        print("  ext_samsung_classes:", len(a["ext_samsung_classes"]))
        for c in a["ext_samsung_classes"]:
            print("    CLS:", c)
        print("  aosp_sem_methods:", len(a["aosp_sem_methods"]))
        for m in a["aosp_sem_methods"]:
            print("    MTH:", m)
        print("  aosp_sem_fields:", a["aosp_sem_fields"])

print("\n=== SDK VERSIONS & LIBRARIES PER APP ===")
unique_libs = set()
for a, it in zip(data["apps"], inv):
    out = subprocess.run([AAPT2, "dump", "badging", it["local_apks"][0]], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    minsdk = next((l for l in out.splitlines() if l.startswith("sdkVersion:")), "?")
    tgtsdk = next((l for l in out.splitlines() if l.startswith("targetSdkVersion:")), "?")
    libs = [l for l in out.splitlines() if "uses-library" in l]
    for l in libs:
        unique_libs.add(l)
    print(f"  {a['name']:34s} | {minsdk:18s} | {tgtsdk:24s} | libs={len(libs)}")

print("\n=== UNIQUE USES-LIBRARIES ACROSS ALL APPS ===")
for l in sorted(unique_libs):
    print(" ", l)
