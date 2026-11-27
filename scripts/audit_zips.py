import json
import os
import re
import subprocess
import sys
import zipfile

BASE = r"C:\Users\HP Omnibook X Flip\.gemini\antigravity\scratch\samsung-apps-port"
ZIPS_DIR = os.path.join(BASE, "ported_zips")
RAW_DIR = os.path.join(BASE, "raw_apks")
WORK_DIR = os.path.join(BASE, "work")
AAPT2 = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\build-tools\36.0.0\aapt2.exe")
APKSIGNER_JAR = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\build-tools\36.0.0\lib\apksigner.jar")

sys.path.insert(0, os.path.join(BASE, "scripts"))
import analyze_apks as aa


def main():
    inv = json.load(open(os.path.join(RAW_DIR, "inventory.json"), encoding="utf-8"))
    aosp_classes = aa.load_aosp_classes([aa.ANDROID_JAR, aa.ANDROID_JAR_36])
    tmp_dir = os.path.join(WORK_DIR, "audit_tmp")
    os.makedirs(tmp_dir, exist_ok=True)

    summary = []
    ok_count = 0
    for it in inv:
        name = it["name"]
        zp = os.path.join(ZIPS_DIR, f"{name}.zip")
        if not os.path.exists(zp):
            print(f"[MISS] {name}")
            summary.append({"name": name, "status": "MISSING"})
            continue

        apk_tmp = os.path.join(tmp_dir, f"{name}_Ported.apk")
        with zipfile.ZipFile(zp, "r") as zf:
            names = zf.namelist()
            apk_entry = next((n for n in names if n.endswith(".apk")), None)
            has_readme = any("GUIDE" in n or "README" in n for n in names)
            if not apk_entry:
                print(f"[BAD ] {name}: no APK in zip")
                continue
            with open(apk_tmp, "wb") as out:
                out.write(zf.read(apk_entry))

        r_sig = subprocess.run(["java", "-jar", APKSIGNER_JAR, "verify", apk_tmp], capture_output=True, text=True)
        r_xml = subprocess.run([AAPT2, "dump", "xmltree", apk_tmp, "--file", "AndroidManifest.xml"], capture_output=True, text=True, encoding="utf-8", errors="replace")
        sig_ok = (r_sig.returncode == 0)
        aapt_ok = (r_xml.returncode == 0)
        has_uid = "sharedUserId(" in r_xml.stdout
        m_min = re.search(r"minSdkVersion\(0x0101020c\)=(?:\(type 0x10\)0x([0-9a-f]+)|(\d+))", r_xml.stdout)
        min_sdk = int(m_min.group(1), 16) if (m_min and m_min.group(1)) else (int(m_min.group(2)) if m_min else "?")

        defined, ref_types, all_fields, all_methods = set(), set(), [], []
        with zipfile.ZipFile(apk_tmp, "r") as az:
            for zn in az.namelist():
                if zn.startswith("classes") and zn.endswith(".dex"):
                    d, r, flds, mths = aa.parse_dex(az.read(zn))
                    defined.update(d); ref_types.update(r); all_fields.extend(flds); all_methods.extend(mths)

        rem_cls = sum(1 for t in ref_types if t.lstrip("[").startswith("L") and t.lstrip("[") not in defined and t.lstrip("[") not in aosp_classes and aa.is_samsung_class(t.lstrip("[")))
        rem_m = sum(1 for c, m, p in all_methods if c in aosp_classes and c not in defined and aa.SEM_NAME_RE.search(m))
        rem_f = sum(1 for c, f, t in all_fields if c in aosp_classes and c not in defined and aa.SEM_NAME_RE.search(f))

        os.remove(apk_tmp)
        all_pass = sig_ok and aapt_ok and (not has_uid) and (rem_cls == 0) and (rem_m == 0) and (rem_f == 0)
        if all_pass:
            ok_count += 1
        zip_mb = round(os.path.getsize(zp) / (1024 * 1024), 2)
        tag = "PASS" if all_pass else "WARN"
        print(f"[{tag}] {name:34s} | {zip_mb:6.2f}MB | sig={sig_ok} aapt={aapt_ok} min={min_sdk} uid={has_uid} | rem(c={rem_cls},m={rem_m},f={rem_f}) | guide={has_readme}")
        summary.append({
            "name": name, "package": it["package"], "zip_mb": zip_mb, "pass": all_pass,
            "sig": sig_ok, "aapt": aapt_ok, "min_sdk": min_sdk, "has_uid": has_uid,
            "rem_cls": rem_cls, "rem_m": rem_m, "rem_f": rem_f
        })

    print(f"\nFINAL AUDIT: {ok_count}/{len(inv)} zips passed ALL verification gates.")
    with open(os.path.join(WORK_DIR, "final_audit.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)


if __name__ == "__main__":
    main()
