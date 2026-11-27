import glob, json, os, sys, zipfile
from collections import defaultdict

BASE = r"C:\Users\HP Omnibook X Flip\.gemini\antigravity\scratch\samsung-apps-port"
sys.path.insert(0, os.path.join(BASE, "scripts"))
import analyze_apks as aa
import extract_framework_defs as efd

EXTRA_SAMSUNG_CLASSES = {
    "Landroid/os/VibrationEffect$SemMagnitudeType;",
    "Landroid/widget/HoverPopupWindow;",
    "Landroid/widget/HoverPopupWindow$HoverPopupListener;",
    "Landroid/os/DVFSHelper;",
    "Landroid/app/ActivityManager$SemProcessListener;",
    "Landroid/app/Activity$SemTranslucentConversionListener;",
    "Landroid/app/ActivityManager$SemActivityControllerListener;",
    "Landroid/widget/SeekBar$SemOnSeekBarHoverListener;",
}

dep_path = os.path.join(BASE, "work", "dependency_analysis.json")
fdef_path = os.path.join(BASE, "work", "framework_defs.json")
inv_path = os.path.join(BASE, "raw_apks", "inventory.json")

dep = json.load(open(dep_path, encoding="utf-8"))
fdefs = json.load(open(fdef_path, encoding="utf-8"))
inv = json.load(open(inv_path, encoding="utf-8"))

# Extract extra class defs from framework jars
for jar in sorted(glob.glob(os.path.join(efd.JARS_DIR, "*.jar"))):
    with zipfile.ZipFile(jar, "r") as zf:
        for name in zf.namelist():
            if name.endswith(".dex"):
                fdefs.update(efd.parse_dex_class_defs(zf.read(name), EXTRA_SAMSUNG_CLASSES))

for c in sorted(EXTRA_SAMSUNG_CLASSES):
    d = fdefs.get(c)
    if d:
        print(f"EXTRACTED {c}: flags={hex(d['flags'])} super={d['superclass']} sf={[f['name'] for f in d['static_fields']]}")
    else:
        print(f"NOT IN JARS: {c}")

# Update dependency_analysis.json for each app to include references to EXTRA_SAMSUNG_CLASSES
inv_by_name = {it["name"]: it for it in inv}
for a in dep["apps"]:
    apk = inv_by_name[a["name"]]["local_apks"][0]
    defined = set()
    ref_types = set()
    all_fields = []
    all_methods = []
    with zipfile.ZipFile(apk, "r") as zf:
        for zn in zf.namelist():
            if zn.startswith("classes") and zn.endswith(".dex"):
                d_cls, r_t, flds, mths = aa.parse_dex(zf.read(zn))
                defined.update(d_cls)
                ref_types.update(r_t)
                all_fields.extend(flds)
                all_methods.extend(mths)
    ext_cls = set(a["ext_samsung_classes"])
    ext_m = defaultdict(set, {k: set(v) for k, v in a["ext_samsung_methods"].items()})
    ext_f = defaultdict(set, {k: set(v) for k, v in a["ext_samsung_fields"].items()})
    for t in ref_types:
        tc = t.lstrip("[")
        if tc in EXTRA_SAMSUNG_CLASSES and tc not in defined:
            ext_cls.add(tc)
    for cls, mn, mp in all_methods:
        if cls in EXTRA_SAMSUNG_CLASSES and cls not in defined:
            ext_cls.add(cls)
            ext_m[cls].add(f"{mn}{mp}")
    for cls, fn, ft in all_fields:
        if cls in EXTRA_SAMSUNG_CLASSES and cls not in defined:
            ext_cls.add(cls)
            ext_f[cls].add(f"{fn}:{ft}")
    a["ext_samsung_classes"] = sorted(ext_cls)
    a["ext_samsung_class_count"] = len(ext_cls)
    a["ext_samsung_methods"] = {k: sorted(v) for k, v in sorted(ext_m.items())}
    a["ext_samsung_fields"] = {k: sorted(v) for k, v in sorted(ext_f.items())}

with open(dep_path, "w", encoding="utf-8") as f:
    json.dump(dep, f, indent=2)
with open(fdef_path, "w", encoding="utf-8") as f:
    json.dump(fdefs, f, indent=2)
print("Updated dependency_analysis.json and framework_defs.json successfully.")
