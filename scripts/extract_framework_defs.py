import glob
import json
import os
import struct
import zipfile

BASE = r"C:\Users\HP Omnibook X Flip\.gemini\antigravity\scratch\samsung-apps-port"
JARS_DIR = os.path.join(BASE, "framework", "jars")
WORK_DIR = os.path.join(BASE, "work")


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


def parse_dex_class_defs(data, target_classes):
    """Extract exact superclass, interfaces, access_flags, fields, methods for target_classes."""
    found = {}
    if len(data) < 112 or data[:4] != b"dex\n":
        return found

    (
        string_ids_size, string_ids_off,
        type_ids_size, type_ids_off,
        proto_ids_size, proto_ids_off,
        field_ids_size, field_ids_off,
        method_ids_size, method_ids_off,
        class_defs_size, class_defs_off,
    ) = struct.unpack_from("<IIIIIIIIIIII", data, 56)

    strings = []
    for i in range(string_ids_size):
        str_data_off = struct.unpack_from("<I", data, string_ids_off + i * 4)[0]
        _, off = read_uleb128(data, str_data_off)
        end = data.find(b"\x00", off)
        strings.append(data[off:end].decode("utf-8", errors="replace"))

    types = [strings[struct.unpack_from("<I", data, type_ids_off + i * 4)[0]] for i in range(type_ids_size)]

    protos = []
    for i in range(proto_ids_size):
        shorty_idx, ret_idx, params_off = struct.unpack_from("<III", data, proto_ids_off + i * 12)
        params = ""
        if params_off != 0:
            plist_size = struct.unpack_from("<I", data, params_off)[0]
            p_types = [types[struct.unpack_from("<H", data, params_off + 4 + j * 2)[0]] for j in range(plist_size)]
            params = "".join(p_types)
        protos.append(f"({params}){types[ret_idx]}")

    fields = []
    for i in range(field_ids_size):
        cls_idx, type_idx, name_idx = struct.unpack_from("<HHI", data, field_ids_off + i * 8)
        fields.append((types[cls_idx], strings[name_idx], types[type_idx]))

    methods = []
    for i in range(method_ids_size):
        cls_idx, proto_idx, name_idx = struct.unpack_from("<HHI", data, method_ids_off + i * 8)
        methods.append((types[cls_idx], strings[name_idx], protos[proto_idx]))

    for i in range(class_defs_size):
        off = class_defs_off + i * 32
        (
            cls_idx, access_flags, superclass_idx, interfaces_off,
            source_file_idx, annotations_off, class_data_off, static_values_off
        ) = struct.unpack_from("<IIIIIIII", data, off)
        cls_name = types[cls_idx]
        if cls_name not in target_classes:
            continue

        superclass = types[superclass_idx] if superclass_idx != 0xFFFFFFFF else None
        interfaces = []
        if interfaces_off != 0:
            isize = struct.unpack_from("<I", data, interfaces_off)[0]
            for j in range(isize):
                t_idx = struct.unpack_from("<H", data, interfaces_off + 4 + j * 2)[0]
                interfaces.append(types[t_idx])

        static_fields = []
        instance_fields = []
        direct_methods = []
        virtual_methods = []

        if class_data_off != 0:
            p = class_data_off
            sf_sz, p = read_uleb128(data, p)
            if_sz, p = read_uleb128(data, p)
            dm_sz, p = read_uleb128(data, p)
            vm_sz, p = read_uleb128(data, p)

            idx = 0
            for _ in range(sf_sz):
                diff, p = read_uleb128(data, p)
                af, p = read_uleb128(data, p)
                idx += diff
                _, fn, ft = fields[idx]
                static_fields.append({"name": fn, "type": ft, "flags": af})

            idx = 0
            for _ in range(if_sz):
                diff, p = read_uleb128(data, p)
                af, p = read_uleb128(data, p)
                idx += diff
                _, fn, ft = fields[idx]
                instance_fields.append({"name": fn, "type": ft, "flags": af})

            idx = 0
            for _ in range(dm_sz):
                diff, p = read_uleb128(data, p)
                af, p = read_uleb128(data, p)
                code_off, p = read_uleb128(data, p)
                idx += diff
                _, mn, mp = methods[idx]
                direct_methods.append({"name": mn, "proto": mp, "flags": af})

            idx = 0
            for _ in range(vm_sz):
                diff, p = read_uleb128(data, p)
                af, p = read_uleb128(data, p)
                code_off, p = read_uleb128(data, p)
                idx += diff
                _, mn, mp = methods[idx]
                virtual_methods.append({"name": mn, "proto": mp, "flags": af})

        found[cls_name] = {
            "class": cls_name,
            "flags": access_flags,
            "superclass": superclass,
            "interfaces": interfaces,
            "static_fields": static_fields,
            "instance_fields": instance_fields,
            "direct_methods": direct_methods,
            "virtual_methods": virtual_methods,
        }
    return found


def main():
    dep = json.load(open(os.path.join(WORK_DIR, "dependency_analysis.json"), encoding="utf-8"))
    target_classes = set()
    for a in dep["apps"]:
        target_classes.update(a["ext_samsung_classes"])

    # Also collect all AOSP classes that have sem* methods/fields so we can inspect flags (static vs instance!)
    aosp_target_classes = set()
    for a in dep["apps"]:
        for m in a["aosp_sem_methods"]:
            aosp_target_classes.add(m.split("->")[0])
        for f in a["aosp_sem_fields"]:
            aosp_target_classes.add(f.split("->")[0])

    all_targets = target_classes | aosp_target_classes
    print(f"Searching {len(target_classes)} Samsung classes + {len(aosp_target_classes)} AOSP classes in framework JARs...")

    found = {}
    for jar in sorted(glob.glob(os.path.join(JARS_DIR, "*.jar"))):
        with zipfile.ZipFile(jar, "r") as zf:
            for name in zf.namelist():
                if name.endswith(".dex"):
                    res = parse_dex_class_defs(zf.read(name), all_targets)
                    found.update(res)

    # Recursively find any Samsung superclasses/interfaces of found Samsung classes
    extra_needed = set()
    for c in target_classes:
        if c in found:
            sc = found[c]["superclass"]
            if sc and (sc.startswith("Lcom/samsung/") or sc.startswith("Lcom/sec/") or "/Sem" in sc) and sc not in found:
                extra_needed.add(sc)
            for iface in found[c]["interfaces"]:
                if (iface.startswith("Lcom/samsung/") or iface.startswith("Lcom/sec/") or "/Sem" in iface) and iface not in found:
                    extra_needed.add(iface)

    if extra_needed:
        print(f"Resolving {len(extra_needed)} parent Samsung classes/interfaces...")
        for jar in sorted(glob.glob(os.path.join(JARS_DIR, "*.jar"))):
            with zipfile.ZipFile(jar, "r") as zf:
                for name in zf.namelist():
                    if name.endswith(".dex"):
                        res = parse_dex_class_defs(zf.read(name), extra_needed)
                        found.update(res)

    found_sam = [c for c in target_classes if c in found]
    missing_sam = sorted(c for c in target_classes if c not in found)
    found_aosp = [c for c in aosp_target_classes if c in found]

    print(f"Found {len(found_sam)}/{len(target_classes)} Samsung classes in framework JARs!")
    print(f"Found {len(found_aosp)}/{len(aosp_target_classes)} AOSP classes with sem* definitions in framework.jar!")
    print(f"Missing Samsung classes (likely from other priv-app/system jars): {len(missing_sam)}")
    for c in missing_sam[:40]:
        print("  MISSING:", c)

    out_path = os.path.join(WORK_DIR, "framework_defs.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(found, f, indent=2)
    print(f"Saved {len(found)} class definitions to {out_path}")


if __name__ == "__main__":
    main()
