import json
import os
import re
import struct
import subprocess
import zipfile
from collections import Counter, defaultdict

BASE_DIR = r"C:\Users\HP Omnibook X Flip\.gemini\antigravity\scratch\samsung-apps-port"
RAW_DIR = os.path.join(BASE_DIR, "raw_apks")
WORK_DIR = os.path.join(BASE_DIR, "work")
os.makedirs(WORK_DIR, exist_ok=True)

AAPT2 = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\build-tools\36.0.0\aapt2.exe")
ANDROID_JAR = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platforms\android-35\android.jar")
ANDROID_JAR_36 = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platforms\android-36\android.jar")


def load_aosp_classes(jar_paths):
    classes = set()
    for jp in jar_paths:
        if not os.path.exists(jp):
            continue
        with zipfile.ZipFile(jp, "r") as zf:
            for name in zf.namelist():
                if name.endswith(".class"):
                    classes.add("L" + name[:-6] + ";")
    return classes


def read_uleb128(data, offset):
    result = 0
    shift = 0
    while True:
        b = data[offset]
        offset += 1
        result |= (b & 0x7F) << shift
        if (b & 0x80) == 0:
            break
        shift += 7
    return result, offset


def parse_dex(data):
    """Fast pure-Python DEX parser for types, class_defs, field_ids, method_ids."""
    if len(data) < 112 or data[:4] != b"dex\n":
        return set(), set(), [], []

    (
        string_ids_size, string_ids_off,
        type_ids_size, type_ids_off,
        proto_ids_size, proto_ids_off,
        field_ids_size, field_ids_off,
        method_ids_size, method_ids_off,
        class_defs_size, class_defs_off,
    ) = struct.unpack_from("<IIIIIIIIIIII", data, 56)

    # Strings
    strings = []
    for i in range(string_ids_size):
        str_data_off = struct.unpack_from("<I", data, string_ids_off + i * 4)[0]
        _, off = read_uleb128(data, str_data_off)
        end = data.find(b"\x00", off)
        strings.append(data[off:end].decode("utf-8", errors="replace"))

    # Types
    types = []
    for i in range(type_ids_size):
        desc_idx = struct.unpack_from("<I", data, type_ids_off + i * 4)[0]
        types.append(strings[desc_idx])

    # Protos (shorty, return_type, params)
    protos = []
    for i in range(proto_ids_size):
        shorty_idx, ret_idx, params_off = struct.unpack_from("<III", data, proto_ids_off + i * 12)
        params = ""
        if params_off != 0:
            plist_size = struct.unpack_from("<I", data, params_off)[0]
            p_types = []
            for j in range(plist_size):
                t_idx = struct.unpack_from("<H", data, params_off + 4 + j * 2)[0]
                p_types.append(types[t_idx])
            params = "".join(p_types)
        protos.append(f"({params}){types[ret_idx]}")

    # Defined classes
    defined_classes = set()
    for i in range(class_defs_size):
        cls_idx = struct.unpack_from("<I", data, class_defs_off + i * 32)[0]
        defined_classes.add(types[cls_idx])

    # Referenced types
    ref_types = set(types)

    # Field refs
    fields = []
    for i in range(field_ids_size):
        cls_idx, type_idx, name_idx = struct.unpack_from("<HHI", data, field_ids_off + i * 8)
        fields.append((types[cls_idx], strings[name_idx], types[type_idx]))

    # Method refs
    methods = []
    for i in range(method_ids_size):
        cls_idx, proto_idx, name_idx = struct.unpack_from("<HHI", data, method_ids_off + i * 8)
        methods.append((types[cls_idx], strings[name_idx], protos[proto_idx]))

    return defined_classes, ref_types, fields, methods


def parse_manifest_aapt2(apk_path):
    res = subprocess.run([AAPT2, "dump", "xmltree", apk_path, "--file", "AndroidManifest.xml"],
                         capture_output=True, text=True, encoding="utf-8", errors="replace")
    txt = res.stdout
    info = {
        "package": "",
        "versionCode": "",
        "versionName": "",
        "minSdkVersion": "",
        "targetSdkVersion": "",
        "sharedUserId": "",
        "uses_libraries": [],
        "uses_features": [],
        "uses_permissions": [],
        "samsung_permissions": [],
        "defined_permissions": [],
        "providers": [],
        "services_count": 0,
        "activities_count": 0,
    }
    cur_elem = None
    cur_attrs = {}

    def flush_elem(elem, attrs):
        if not elem:
            return
        if elem == "manifest":
            info["package"] = attrs.get("package", "")
            info["versionCode"] = attrs.get("versionCode", "")
            info["versionName"] = attrs.get("versionName", "")
            info["sharedUserId"] = attrs.get("sharedUserId", "")
        elif elem == "uses-sdk":
            info["minSdkVersion"] = attrs.get("minSdkVersion", "")
            info["targetSdkVersion"] = attrs.get("targetSdkVersion", "")
        elif elem == "uses-library":
            info["uses_libraries"].append({
                "name": attrs.get("name", ""),
                "required": attrs.get("required", "true"),
            })
        elif elem == "uses-feature":
            info["uses_features"].append({
                "name": attrs.get("name", ""),
                "required": attrs.get("required", "true"),
            })
        elif elem == "uses-permission":
            n = attrs.get("name", "")
            info["uses_permissions"].append(n)
            if "samsung" in n.lower() or "sec." in n.lower() or "knox" in n.lower():
                info["samsung_permissions"].append(n)
        elif elem == "permission":
            info["defined_permissions"].append({
                "name": attrs.get("name", ""),
                "protectionLevel": attrs.get("protectionLevel", ""),
            })
        elif elem == "provider":
            info["providers"].append(attrs.get("authorities", ""))
        elif elem == "service":
            info["services_count"] += 1
        elif elem == "activity":
            info["activities_count"] += 1

    for line in txt.splitlines():
        s = line.strip()
        m_e = re.match(r"E:\s+(\S+)\s+\(line=", s)
        if m_e:
            flush_elem(cur_elem, cur_attrs)
            cur_elem = m_e.group(1)
            cur_attrs = {}
            continue
        m_a = re.match(r"A:\s+(?:android:)?([A-Za-z0-9_]+)(?:\(0x[0-9a-f]+\))?=(.+)", s)
        if m_a and cur_elem:
            k = m_a.group(1)
            v = m_a.group(2)
            # Extract quoted string or hex/bool
            m_q = re.match(r'"([^"]*)"', v)
            if m_q:
                val = m_q.group(1)
            elif "0xffffffff" in v or "=true" in v:
                val = "true"
            elif "=0x0" in v or "=false" in v:
                val = "false"
            else:
                m_int = re.search(r"\(type 0x10\)0x([0-9a-f]+)", v)
                val = str(int(m_int.group(1), 16)) if m_int else v
            cur_attrs[k] = val
    flush_elem(cur_elem, cur_attrs)
    return info


SEM_NAME_RE = re.compile(r"(^sem[A-Z_]|^Sem[A-Z_]|^SEM_|^sec[A-Z_]|^Sec[A-Z_]|^SEC_|samsung|Samsung|knox|Knox|sep[A-Z_]|SEP_)")


def is_samsung_class(cls):
    return (
        cls.startswith("Lcom/samsung/")
        or cls.startswith("Lcom/sec/")
        or cls.startswith("Lsamsung/")
        or cls.startswith("Lcom/osp/")
        or cls.startswith("Landroid/os/Sem")
        or cls.startswith("Landroid/view/Sem")
        or cls.startswith("Landroid/app/Sem")
        or cls.startswith("Landroid/content/Sem")
        or cls.startswith("Landroid/media/Sem")
        or cls.startswith("Landroid/net/Sem")
        or cls.startswith("Landroid/widget/Sem")
        or cls.startswith("Landroid/provider/Sem")
        or cls.startswith("Landroid/hardware/Sem")
        or cls.startswith("Landroid/telecom/Sem")
        or cls.startswith("Landroid/telephony/Sem")
        or cls.startswith("Landroid/graphics/Sem")
        or cls.startswith("Landroid/sec/")
        or "/Sem" in cls
    )


def main():
    aosp_classes = load_aosp_classes([ANDROID_JAR, ANDROID_JAR_36])
    print(f"Loaded {len(aosp_classes)} AOSP classes from android-35/36.")

    inv_path = os.path.join(RAW_DIR, "inventory.json")
    with open(inv_path, "r", encoding="utf-8") as f:
        inventory = json.load(f)

    all_missing_classes = Counter()
    all_aosp_sem_methods = Counter()
    all_aosp_sem_fields = Counter()
    results = []

    for item in inventory:
        name = item["name"]
        apk_path = item["local_apks"][0]
        manifest = parse_manifest_aapt2(apk_path)

        defined = set()
        ref_types = set()
        all_fields = []
        all_methods = []
        bundled_sos = []

        with zipfile.ZipFile(apk_path, "r") as zf:
            for zname in zf.namelist():
                if zname.startswith("classes") and zname.endswith(".dex"):
                    d_cls, r_t, flds, mths = parse_dex(zf.read(zname))
                    defined.update(d_cls)
                    ref_types.update(r_t)
                    all_fields.extend(flds)
                    all_methods.extend(mths)
                elif zname.startswith("lib/") and zname.endswith(".so"):
                    bundled_sos.append(zname)

        # Find external Samsung classes (referenced but NOT defined in APK and NOT in AOSP)
        ext_samsung_classes = set()
        ext_samsung_methods = defaultdict(set)
        ext_samsung_fields = defaultdict(set)
        aosp_sem_methods = set()
        aosp_sem_fields = set()

        for t in ref_types:
            if t.startswith("["):
                t_clean = t.lstrip("[")
            else:
                t_clean = t
            if not t_clean.startswith("L"):
                continue
            if t_clean in defined or t_clean in aosp_classes:
                continue
            if is_samsung_class(t_clean):
                ext_samsung_classes.add(t_clean)

        for cls, mname, proto in all_methods:
            if cls in defined:
                continue
            if cls in aosp_classes:
                if SEM_NAME_RE.search(mname):
                    sig = f"{cls}->{mname}{proto}"
                    aosp_sem_methods.add(sig)
                    all_aosp_sem_methods[sig] += 1
            elif is_samsung_class(cls):
                ext_samsung_classes.add(cls)
                ext_samsung_methods[cls].add(f"{mname}{proto}")

        for cls, fname, ftype in all_fields:
            if cls in defined:
                continue
            if cls in aosp_classes:
                if SEM_NAME_RE.search(fname):
                    sig = f"{cls}->{fname}:{ftype}"
                    aosp_sem_fields.add(sig)
                    all_aosp_sem_fields[sig] += 1
            elif is_samsung_class(cls):
                ext_samsung_classes.add(cls)
                ext_samsung_fields[cls].add(f"{fname}:{ftype}")

        for c in ext_samsung_classes:
            all_missing_classes[c] += 1

        sam_libs = [l["name"] for l in manifest["uses_libraries"]
                    if not l["name"].startswith("org.apache") and not l["name"].startswith("androidx.")]

        entry = {
            "name": name,
            "package": item["package"],
            "size_mb": item["size_mb"],
            "minSdk": manifest["minSdkVersion"],
            "targetSdk": manifest["targetSdkVersion"],
            "sharedUserId": manifest["sharedUserId"],
            "uses_libraries": manifest["uses_libraries"],
            "sam_libs": sam_libs,
            "bundled_so_count": len(bundled_sos),
            "ext_lib_count": len(item["ext_libs"]),
            "ext_samsung_class_count": len(ext_samsung_classes),
            "aosp_sem_method_count": len(aosp_sem_methods),
            "aosp_sem_field_count": len(aosp_sem_fields),
            "ext_samsung_classes": sorted(ext_samsung_classes),
            "ext_samsung_methods": {k: sorted(v) for k, v in sorted(ext_samsung_methods.items())},
            "ext_samsung_fields": {k: sorted(v) for k, v in sorted(ext_samsung_fields.items())},
            "aosp_sem_methods": sorted(aosp_sem_methods),
            "aosp_sem_fields": sorted(aosp_sem_fields),
            "samsung_permissions": manifest["samsung_permissions"],
            "defined_permissions": manifest["defined_permissions"],
        }
        results.append(entry)
        print(
            f"{name:34s} | minSdk={manifest['minSdkVersion']:2s} | uid={manifest['sharedUserId'] or '-':22s} "
            f"| libs={len(sam_libs):2d} | extSamCls={len(ext_samsung_classes):3d} "
            f"| aospSemM={len(aosp_sem_methods):3d} | aospSemF={len(aosp_sem_fields):2d} | extSO={len(item['ext_libs']):2d}"
        )

    out_path = os.path.join(WORK_DIR, "dependency_analysis.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump({
            "apps": results,
            "top_missing_classes": all_missing_classes.most_common(120),
            "top_aosp_sem_methods": all_aosp_sem_methods.most_common(150),
            "top_aosp_sem_fields": all_aosp_sem_fields.most_common(100),
        }, f, indent=2)

    print(f"\nTotal unique external Samsung classes across all apps: {len(all_missing_classes)}")
    print(f"Total unique AOSP sem* methods across all apps: {len(all_aosp_sem_methods)}")
    print(f"Total unique AOSP sem* fields across all apps: {len(all_aosp_sem_fields)}")
    print(f"Saved full report to {out_path}")


if __name__ == "__main__":
    main()
