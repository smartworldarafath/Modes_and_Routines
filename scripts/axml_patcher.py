import os
import struct
import zipfile

RES_XML_TYPE = 0x0003
RES_STRING_POOL_TYPE = 0x0001
RES_XML_RESOURCE_MAP_TYPE = 0x0180
RES_XML_START_NAMESPACE_TYPE = 0x0100
RES_XML_END_NAMESPACE_TYPE = 0x0101
RES_XML_START_ELEMENT_TYPE = 0x0102
RES_XML_END_ELEMENT_TYPE = 0x0103
RES_XML_CDATA_TYPE = 0x0104

ATTR_NAME = 0x01010003
ATTR_PERMISSION = 0x01010006
ATTR_SHARED_USER_ID = 0x0101000B
ATTR_ENABLED = 0x0101000E
ATTR_EXPORTED = 0x01010010
ATTR_MIN_SDK = 0x0101020C
ATTR_TARGET_SDK = 0x01010270
ATTR_REQUIRED = 0x0101028E
ATTR_EXTRACT_NATIVE_LIBS = 0x010104EA
ATTR_FGS_TYPE = 0x01010599
ATTR_SHARED_USER_MAX_SDK = 0x0101060B

TYPE_REFERENCE = 0x01
TYPE_STRING = 0x03
TYPE_INT_DEC = 0x10
TYPE_INT_HEX = 0x11
TYPE_INT_BOOLEAN = 0x12

SAMSUNG_LIB_PREFIXES = (
    "com.samsung.",
    "com.sec.",
    "sem",
    "Sem",
    "sec",
    "Sec",
    "saiv",
    "smatlib",
    "touchwiz",
    "handwriting",
    "imsmanager",
    "ve_kit",
    "textmining",
    "SmpsManager",
    "samsungkeystoreutils",
    "worker_wrapper_compat",
    "libSDKRecognitionText",
    "com.android.extensions.appfunctions",
)


def is_samsung_lib(lib_name):
    if not lib_name:
        return False
    if lib_name in ("org.apache.http.legacy", "androidx.window.extensions", "androidx.window.sidecar", "android.test.runner", "android.ext.adservices"):
        return False
    return lib_name.startswith(SAMSUNG_LIB_PREFIXES) or "samsung" in lib_name.lower() or "sec." in lib_name.lower()


def read_utf8_len(buf, off):
    b = buf[off]
    if b & 0x80:
        return ((b & 0x7F) << 8) | buf[off + 1], off + 2
    return b, off + 1


def read_utf16_len(buf, off):
    u = struct.unpack_from("<H", buf, off)[0]
    if u & 0x8000:
        u2 = struct.unpack_from("<H", buf, off + 2)[0]
        return ((u & 0x7FFF) << 16) | u2, off + 4
    return u, off + 2


def encode_utf8_len(n):
    if n < 0x80:
        return bytes([n])
    return bytes([((n >> 8) & 0x7F) | 0x80, n & 0xFF])


def encode_utf16_len(n):
    if n < 0x8000:
        return struct.pack("<H", n)
    return struct.pack("<HH", ((n >> 16) & 0x7FFF) | 0x8000, n & 0xFFFF)


class StringPool:
    def __init__(self, chunk_bytes):
        self.raw = chunk_bytes
        (
            self.ctype, self.header_size, self.chunk_size,
            self.string_count, self.style_count, self.flags,
            self.strings_start, self.styles_start
        ) = struct.unpack_from("<HHIIIIII", chunk_bytes, 0)
        self.is_utf8 = bool(self.flags & 0x100)
        self.offsets = list(struct.unpack_from(f"<{self.string_count}I", chunk_bytes, self.header_size))
        self.style_offsets = list(struct.unpack_from(
            f"<{self.style_count}I", chunk_bytes, self.header_size + self.string_count * 4
        )) if self.style_count else []
        self.strings = []
        for off in self.offsets:
            pos = self.strings_start + off
            if self.is_utf8:
                _, pos = read_utf8_len(chunk_bytes, pos)
                byte_len, pos = read_utf8_len(chunk_bytes, pos)
                s = chunk_bytes[pos:pos + byte_len].decode("utf-8", errors="replace")
            else:
                char_len, pos = read_utf16_len(chunk_bytes, pos)
                s = chunk_bytes[pos:pos + char_len * 2].decode("utf-16le", errors="replace")
            self.strings.append(s)
        self.styles_blob = chunk_bytes[self.styles_start:] if (self.style_count and self.styles_start) else b""
        self.modified = False

    def add_string(self, s):
        if s in self.strings:
            return self.strings.index(s)
        idx = len(self.strings)
        self.strings.append(s)
        self.modified = True
        return idx

    def to_bytes(self):
        if not self.modified:
            return self.raw
        header_size = 28
        new_offsets = []
        str_buf = bytearray()
        for s in self.strings:
            new_offsets.append(len(str_buf))
            if self.is_utf8:
                enc = s.encode("utf-8")
                utf16_len = len(s.encode("utf-16le")) // 2
                str_buf.extend(encode_utf8_len(utf16_len))
                str_buf.extend(encode_utf8_len(len(enc)))
                str_buf.extend(enc)
                str_buf.append(0)
            else:
                enc = s.encode("utf-16le")
                str_buf.extend(encode_utf16_len(len(enc) // 2))
                str_buf.extend(enc)
                str_buf.extend(b"\x00\x00")
        while len(str_buf) % 4 != 0:
            str_buf.append(0)

        strings_start = header_size + len(self.strings) * 4 + self.style_count * 4
        styles_start = (strings_start + len(str_buf)) if self.style_count else 0
        body = (
            struct.pack(f"<{len(new_offsets)}I", *new_offsets)
            + (struct.pack(f"<{self.style_count}I", *self.style_offsets) if self.style_count else b"")
            + bytes(str_buf)
            + self.styles_blob
        )
        while (header_size + len(body)) % 4 != 0:
            body += b"\x00"
        total_size = header_size + len(body)
        hdr = struct.pack(
            "<HHIIIIII",
            RES_STRING_POOL_TYPE, header_size, total_size,
            len(self.strings), self.style_count, self.flags,
            strings_start, styles_start
        )
        return hdr + body


def patch_axml(data, app_name="", target_min_sdk=31, force_extract_native_libs=False,
               enable_launcher_components=None, strip_widget_perms=False,
               extra_activities=None, extra_perms=None):
    """Patch binary AndroidManifest.xml cleanly and return (patched_bytes, log_list)."""
    enable_launcher_components = set(enable_launcher_components or [])
    extra_activities = list(extra_activities or [])
    need_extra_perms = set(extra_perms or [])
    logs = []
    if len(data) < 8:
        raise ValueError("Invalid AXML: too short")
    root_type, root_hdr, root_size = struct.unpack_from("<HHI", data, 0)
    if root_type != RES_XML_TYPE:
        raise ValueError(f"Invalid AXML root type: {hex(root_type)}")

    # Parse top-level chunks
    chunks = []
    pos = root_hdr
    while pos < len(data):
        ctype, chdr, csize = struct.unpack_from("<HHI", data, pos)
        chunks.append([ctype, chdr, bytearray(data[pos:pos + csize])])
        pos += csize

    sp = None
    sp_chunk_idx = None
    res_map = []
    android_ns_idx = -1

    for idx, (ctype, chdr, cbytes) in enumerate(chunks):
        if ctype == RES_STRING_POOL_TYPE and sp is None:
            sp = StringPool(bytes(cbytes))
            sp_chunk_idx = idx
        elif ctype == RES_XML_RESOURCE_MAP_TYPE:
            cnt = (len(cbytes) - chdr) // 4
            res_map = list(struct.unpack_from(f"<{cnt}I", cbytes, chdr))
        elif ctype == RES_XML_START_NAMESPACE_TYPE:
            # node(16) + prefix(4) + uri(4)
            prefix_idx, uri_idx = struct.unpack_from("<ii", cbytes, 16)
            if sp and 0 <= uri_idx < len(sp.strings) and sp.strings[uri_idx] == "http://schemas.android.com/apk/res/android":
                android_ns_idx = uri_idx

    def get_str(i):
        if 0 <= i < len(sp.strings):
            return sp.strings[i]
        return ""

    def attr_res_id(name_idx):
        if 0 <= name_idx < len(res_map):
            return res_map[name_idx]
        return 0

    def find_attr_idx_by_resid(resid):
        try:
            return res_map.index(resid)
        except ValueError:
            return -1

    # Track needed extra permissions (e.g. if we patch systemExempted -> specialUse)
    existing_perms = set()
    existing_activities = set()

    # First pass: collect existing uses-permission and activity names
    for ctype, chdr, cbytes in chunks:
        if ctype == RES_XML_START_ELEMENT_TYPE:
            _, name_idx, attr_start, attr_size, attr_count, _, _, _ = struct.unpack_from("<iiHHHHHH", cbytes, 16)
            tname = get_str(name_idx)
            if tname in ("uses-permission", "activity"):
                base = 16 + attr_start
                for i in range(attr_count):
                    a_off = base + i * attr_size
                    a_ns, a_name, a_raw, _, _, a_vtype, a_vdata = struct.unpack_from("<iiiHBBI", cbytes, a_off)
                    if attr_res_id(a_name) == ATTR_NAME and a_vtype == TYPE_STRING:
                        if tname == "uses-permission":
                            existing_perms.add(get_str(a_vdata))
                        else:
                            existing_activities.add(get_str(a_vdata))

    # Second pass: modify chunks & mark chunks to drop
    new_chunks = []
    skip_next_end_tag = []
    insert_perms_before_idx = None

    for idx, (ctype, chdr, cbytes) in enumerate(chunks):
        if ctype == RES_XML_END_ELEMENT_TYPE and skip_next_end_tag:
            _, ename_idx = struct.unpack_from("<ii", cbytes, 16)
            if get_str(ename_idx) == skip_next_end_tag[-1]:
                skip_next_end_tag.pop()
                continue

        if ctype != RES_XML_START_ELEMENT_TYPE:
            new_chunks.append([ctype, chdr, cbytes])
            continue

        ns_idx, name_idx, attr_start, attr_size, attr_count, id_idx, cls_idx, sty_idx = struct.unpack_from("<iiHHHHHH", cbytes, 16)
        tag = get_str(name_idx)
        base = 16 + attr_start

        if tag == "application" and insert_perms_before_idx is None:
            insert_perms_before_idx = len(new_chunks)

        # Parse attributes of this element
        attrs = []
        for i in range(attr_count):
            a_off = base + i * attr_size
            a_ns, a_name, a_raw, a_vsz, a_res0, a_vtype, a_vdata = struct.unpack_from("<iiiHBBI", cbytes, a_off)
            attrs.append([a_ns, a_name, a_raw, a_vsz, a_res0, a_vtype, a_vdata])

        def get_attr_str(resid):
            for a in attrs:
                if attr_res_id(a[1]) == resid:
                    if a[5] == TYPE_STRING:
                        return get_str(a[6])
                    if a[2] >= 0:
                        return get_str(a[2])
            return ""

        # 1. Remove Samsung <uses-library> completely!
        if tag == "uses-library":
            lib_name = get_attr_str(ATTR_NAME)
            if is_samsung_lib(lib_name):
                logs.append(f"removed <uses-library> {lib_name}")
                skip_next_end_tag.append("uses-library")
                continue

        # 2. Make Samsung <uses-feature> optional (required=false)
        if tag == "uses-feature":
            feat_name = get_attr_str(ATTR_NAME)
            if feat_name.startswith(("com.samsung.", "com.sec.")):
                for a in attrs:
                    if attr_res_id(a[1]) == ATTR_REQUIRED and a[5] == TYPE_INT_BOOLEAN and a[6] != 0:
                        a[6] = 0
                        logs.append(f"set required=false on <uses-feature> {feat_name}")

        # 3. Strip android:sharedUserId & sharedUserMaxSdkVersion from <manifest>
        if tag == "manifest":
            removed_indices = []
            for i, a in enumerate(attrs):
                rid = attr_res_id(a[1])
                if rid in (ATTR_SHARED_USER_ID, ATTR_SHARED_USER_MAX_SDK):
                    logs.append(f"removed {get_str(a[1])}={get_str(a[6]) if a[5]==TYPE_STRING else a[6]}")
                    removed_indices.append(i)
            for i in reversed(removed_indices):
                attrs.pop(i)
                idx1 = i + 1
                if id_idx == idx1: id_idx = 0
                elif id_idx > idx1: id_idx -= 1
                if cls_idx == idx1: cls_idx = 0
                elif cls_idx > idx1: cls_idx -= 1
                if sty_idx == idx1: sty_idx = 0
                elif sty_idx > idx1: sty_idx -= 1

        # 4. Lower minSdkVersion if > target_min_sdk
        if tag == "uses-sdk":
            for a in attrs:
                if attr_res_id(a[1]) == ATTR_MIN_SDK and a[5] in (TYPE_INT_DEC, TYPE_INT_HEX):
                    if a[6] > target_min_sdk:
                        logs.append(f"lowered minSdkVersion {a[6]} -> {target_min_sdk}")
                        a[6] = target_min_sdk

        # 5. Ensure extractNativeLibs=true when we bundle external .so libs
        if tag == "application" and force_extract_native_libs:
            found_ext = False
            for a in attrs:
                if attr_res_id(a[1]) == ATTR_EXTRACT_NATIVE_LIBS:
                    a[5] = TYPE_INT_BOOLEAN
                    a[6] = 0xFFFFFFFF
                    found_ext = True
                    logs.append("set extractNativeLibs=true")
            if not found_ext:
                ext_idx = find_attr_idx_by_resid(ATTR_EXTRACT_NATIVE_LIBS)
                if ext_idx >= 0 and android_ns_idx >= 0:
                    attrs.append([android_ns_idx, ext_idx, -1, 8, 0, TYPE_INT_BOOLEAN, 0xFFFFFFFF])
                    logs.append("added extractNativeLibs=true")

        # 6. Fix foregroundServiceType="systemExempted" (0x400) -> "specialUse" (0x40000000) for Android 14+ non-system apps!
        if tag == "service":
            for a in attrs:
                if attr_res_id(a[1]) == ATTR_FGS_TYPE and a[5] in (TYPE_INT_DEC, TYPE_INT_HEX):
                    if a[6] & 0x400:
                        old_v = a[6]
                        a[6] = (a[6] & ~0x400) | 0x40000000
                        logs.append(f"patched foregroundServiceType {hex(old_v)} -> {hex(a[6])} on {get_attr_str(ATTR_NAME)}")
                        need_extra_perms.add("android.permission.FOREGROUND_SERVICE_SPECIAL_USE")
                    if a[6] & 0x1:
                        need_extra_perms.add("android.permission.FOREGROUND_SERVICE_DATA_SYNC")

        # 7. Enable disabled launcher activity-alias (e.g. RoutineLaunchActivityDummy!)
        if tag in ("activity", "activity-alias"):
            comp_name = get_attr_str(ATTR_NAME)
            if comp_name in enable_launcher_components or any(comp_name.endswith(x) for x in enable_launcher_components):
                for a in attrs:
                    if attr_res_id(a[1]) == ATTR_ENABLED and a[5] == TYPE_INT_BOOLEAN and a[6] == 0:
                        a[6] = 0xFFFFFFFF
                        logs.append(f"enabled launcher component {comp_name}")

        # 8. Strip signature-only ROUTINE_HOST permission from AppWidget receivers so Vivo Launcher can add widgets!
        if tag == "receiver" and strip_widget_perms:
            rname = get_attr_str(ATTR_NAME)
            rperm = get_attr_str(ATTR_PERMISSION)
            if "widget" in rname.lower() and "ROUTINE_HOST" in rperm:
                for i, a in enumerate(attrs):
                    if attr_res_id(a[1]) == ATTR_PERMISSION:
                        attrs.pop(i)
                        idx1 = i + 1
                        if id_idx == idx1: id_idx = 0
                        elif id_idx > idx1: id_idx -= 1
                        if cls_idx == idx1: cls_idx = 0
                        elif cls_idx > idx1: cls_idx -= 1
                        if sty_idx == idx1: sty_idx = 0
                        elif sty_idx > idx1: sty_idx -= 1
                        logs.append(f"unlocked widget receiver {rname} for non-Samsung launchers")
                        break

        # Re-serialize START_ELEMENT chunk
        new_csize = 16 + attr_start + len(attrs) * attr_size
        out_c = bytearray()
        out_c.extend(struct.pack("<HHI", ctype, chdr, new_csize))
        out_c.extend(cbytes[8:16])  # lineNumber, comment
        out_c.extend(struct.pack("<iiHHHHHH", ns_idx, name_idx, attr_start, attr_size, len(attrs), id_idx, cls_idx, sty_idx))
        for a in attrs:
            out_c.extend(struct.pack("<iiiHBBI", *a))
        new_chunks.append([ctype, chdr, out_c])

    # Insert any missing Android 14+ FGS permissions right before <application>
    missing_perms = sorted(p for p in need_extra_perms if p not in existing_perms)
    if missing_perms and insert_perms_before_idx is not None and android_ns_idx >= 0:
        name_attr_idx = find_attr_idx_by_resid(ATTR_NAME)
        up_tag_idx = sp.add_string("uses-permission")
        if name_attr_idx >= 0:
            inserted = []
            for p in missing_perms:
                p_str_idx = sp.add_string(p)
                # START_ELEMENT (16 + 20 + 20 = 56 bytes)
                se = bytearray()
                se.extend(struct.pack("<HHIii", RES_XML_START_ELEMENT_TYPE, 16, 56, 0, -1))
                se.extend(struct.pack("<iiHHHHHH", -1, up_tag_idx, 20, 20, 1, 0, 0, 0))
                se.extend(struct.pack("<iiiHBBI", android_ns_idx, name_attr_idx, p_str_idx, 8, 0, TYPE_STRING, p_str_idx))
                # END_ELEMENT (24 bytes)
                ee = bytearray(struct.pack("<HHIiiii", RES_XML_END_ELEMENT_TYPE, 16, 24, 0, -1, -1, up_tag_idx))
                inserted.append([RES_XML_START_ELEMENT_TYPE, 16, se])
                inserted.append([RES_XML_END_ELEMENT_TYPE, 16, ee])
                logs.append(f"added <uses-permission> {p}")
            new_chunks[insert_perms_before_idx:insert_perms_before_idx] = inserted

    # Insert any extra shim <activity> elements right before </application>
    if extra_activities and android_ns_idx >= 0:
        app_end_idx = None
        for idx in range(len(new_chunks) - 1, -1, -1):
            ctype, _, cb = new_chunks[idx]
            if ctype == RES_XML_END_ELEMENT_TYPE:
                _, ename_idx = struct.unpack_from("<ii", cb, 16)
                if get_str(ename_idx) == "application":
                    app_end_idx = idx
                    break
        name_attr_idx = find_attr_idx_by_resid(ATTR_NAME)
        exported_attr_idx = find_attr_idx_by_resid(ATTR_EXPORTED)
        if app_end_idx is not None and name_attr_idx >= 0:
            act_tag_idx = sp.add_string("activity")
            if_tag_idx = sp.add_string("intent-filter")
            action_tag_idx = sp.add_string("action")
            cat_tag_idx = sp.add_string("category")
            def_cat_str_idx = sp.add_string("android.intent.category.DEFAULT")
            inserted_acts = []
            for act in extra_activities:
                cname = act["name"]
                if cname in existing_activities:
                    continue
                cname_idx = sp.add_string(cname)
                act_attrs = [
                    (android_ns_idx, name_attr_idx, cname_idx, 8, 0, TYPE_STRING, cname_idx),
                ]
                if exported_attr_idx >= 0:
                    exp_val = 0xFFFFFFFF if act.get("exported", False) else 0
                    act_attrs.append((android_ns_idx, exported_attr_idx, -1, 8, 0, TYPE_INT_BOOLEAN, exp_val))
                se = bytearray()
                se.extend(struct.pack("<HHIii", RES_XML_START_ELEMENT_TYPE, 16, 36 + 20 * len(act_attrs), 0, -1))
                se.extend(struct.pack("<iiHHHHHH", -1, act_tag_idx, 20, 20, len(act_attrs), 0, 0, 0))
                for aa in act_attrs:
                    se.extend(struct.pack("<iiiHBBI", *aa))
                inserted_acts.append([RES_XML_START_ELEMENT_TYPE, 16, se])

                actions = list(act.get("actions") or ([] if not act.get("action") else [act["action"]]))
                if actions:
                    ife = bytearray()
                    ife.extend(struct.pack("<HHIii", RES_XML_START_ELEMENT_TYPE, 16, 36, 0, -1))
                    ife.extend(struct.pack("<iiHHHHHH", -1, if_tag_idx, 20, 20, 0, 0, 0, 0))
                    inserted_acts.append([RES_XML_START_ELEMENT_TYPE, 16, ife])
                    for a_str in actions:
                        a_str_idx = sp.add_string(a_str)
                        ase = bytearray()
                        ase.extend(struct.pack("<HHIii", RES_XML_START_ELEMENT_TYPE, 16, 56, 0, -1))
                        ase.extend(struct.pack("<iiHHHHHH", -1, action_tag_idx, 20, 20, 1, 0, 0, 0))
                        ase.extend(struct.pack("<iiiHBBI", android_ns_idx, name_attr_idx, a_str_idx, 8, 0, TYPE_STRING, a_str_idx))
                        aee = bytearray(struct.pack("<HHIiiii", RES_XML_END_ELEMENT_TYPE, 16, 24, 0, -1, -1, action_tag_idx))
                        inserted_acts.append([RES_XML_START_ELEMENT_TYPE, 16, ase])
                        inserted_acts.append([RES_XML_END_ELEMENT_TYPE, 16, aee])
                    cse = bytearray()
                    cse.extend(struct.pack("<HHIii", RES_XML_START_ELEMENT_TYPE, 16, 56, 0, -1))
                    cse.extend(struct.pack("<iiHHHHHH", -1, cat_tag_idx, 20, 20, 1, 0, 0, 0))
                    cse.extend(struct.pack("<iiiHBBI", android_ns_idx, name_attr_idx, def_cat_str_idx, 8, 0, TYPE_STRING, def_cat_str_idx))
                    cee = bytearray(struct.pack("<HHIiiii", RES_XML_END_ELEMENT_TYPE, 16, 24, 0, -1, -1, cat_tag_idx))
                    inserted_acts.append([RES_XML_START_ELEMENT_TYPE, 16, cse])
                    inserted_acts.append([RES_XML_END_ELEMENT_TYPE, 16, cee])
                    if_end = bytearray(struct.pack("<HHIiiii", RES_XML_END_ELEMENT_TYPE, 16, 24, 0, -1, -1, if_tag_idx))
                    inserted_acts.append([RES_XML_END_ELEMENT_TYPE, 16, if_end])

                ee = bytearray(struct.pack("<HHIiiii", RES_XML_END_ELEMENT_TYPE, 16, 24, 0, -1, -1, act_tag_idx))
                inserted_acts.append([RES_XML_END_ELEMENT_TYPE, 16, ee])
                existing_activities.add(cname)
                logs.append(f"added <activity> {cname}")
            if inserted_acts:
                new_chunks[app_end_idx:app_end_idx] = inserted_acts

    # Replace StringPool chunk if modified
    if sp and sp.modified:
        sp_bytes = bytearray(sp.to_bytes())
        new_chunks[sp_chunk_idx][2] = sp_bytes

    # Assemble full AXML
    body = bytearray()
    for _, _, cb in new_chunks:
        body.extend(cb)
    total = 8 + len(body)
    return struct.pack("<HHI", RES_XML_TYPE, 8, total) + bytes(body), logs


def patch_builtin_actions_xml(data, entries):
    """Append <action ...><configuration targetUi="..." /></action> elements to binary res/wwh.xml."""
    root_type, root_hdr, _ = struct.unpack_from("<HHI", data, 0)
    if root_type != RES_XML_TYPE:
        raise ValueError(f"Invalid AXML root type: {hex(root_type)}")

    chunks = []
    pos = root_hdr
    while pos < len(data):
        ctype, chdr, csize = struct.unpack_from("<HHI", data, pos)
        chunks.append([ctype, chdr, bytearray(data[pos:pos + csize])])
        pos += csize

    sp = None
    sp_idx = None
    existing_tags = set()
    for idx, (ctype, _, cb) in enumerate(chunks):
        if ctype == RES_STRING_POOL_TYPE and sp is None:
            sp = StringPool(bytes(cb))
            sp_idx = idx
            break
    if sp is None:
        raise ValueError("Missing StringPool in builtin_actions XML")

    for ctype, _, cb in chunks:
        if ctype == RES_XML_START_ELEMENT_TYPE:
            _, name_i, attr_start, attr_size, acnt, _, _, _ = struct.unpack_from("<iiHHHHHH", cb, 16)
            if 0 <= name_i < len(sp.strings) and sp.strings[name_i] == "action":
                for a in range(acnt):
                    _, aname, _, _, _, atype, adata = struct.unpack_from("<iiiHBBI", cb, 16 + attr_start + a * attr_size)
                    if 0 <= aname < len(sp.strings) and sp.strings[aname] == "tag" and atype == TYPE_STRING and 0 <= adata < len(sp.strings):
                        existing_tags.add(sp.strings[adata])

    # Find last </actions> END_ELEMENT
    end_idx = None
    for idx in range(len(chunks) - 1, -1, -1):
        ctype, _, cb = chunks[idx]
        if ctype == RES_XML_END_ELEMENT_TYPE:
            _, ename_i = struct.unpack_from("<ii", cb, 16)
            if 0 <= ename_i < len(sp.strings) and sp.strings[ename_i] == "actions":
                end_idx = idx
                break
    if end_idx is None:
        raise ValueError("Missing </actions> in builtin_actions XML")

    action_tag_idx = sp.add_string("action")
    config_tag_idx = sp.add_string("configuration")
    attr_cat = sp.add_string("category")
    attr_icon = sp.add_string("icon")
    attr_label = sp.add_string("label")
    attr_rev = sp.add_string("reversible")
    attr_tag = sp.add_string("tag")
    attr_ver = sp.add_string("version")
    attr_tui = sp.add_string("targetUi")

    inserted = []
    added = []
    for e in entries:
        tag = e["tag"]
        if tag in existing_tags:
            continue
        cat_idx = sp.add_string(e["category"])
        tag_idx = sp.add_string(tag)
        tui_idx = sp.add_string(e["targetUi"])

        # Alphabetical attribute order matching compiled wwh.xml: category, icon, label, reversible, tag, version
        act_attrs = [
            (-1, attr_cat, cat_idx, 8, 0, TYPE_STRING, cat_idx),
            (-1, attr_icon, -1, 8, 0, TYPE_REFERENCE, int(e["icon_id"])),
            (-1, attr_label, -1, 8, 0, TYPE_REFERENCE, int(e["label_id"])),
            (-1, attr_rev, -1, 8, 0, TYPE_INT_BOOLEAN, 0xFFFFFFFF if e.get("reversible", True) else 0),
            (-1, attr_tag, tag_idx, 8, 0, TYPE_STRING, tag_idx),
            (-1, attr_ver, -1, 8, 0, TYPE_INT_DEC, int(e.get("version", 1))),
        ]
        se_act = bytearray()
        se_act.extend(struct.pack("<HHIii", RES_XML_START_ELEMENT_TYPE, 16, 36 + 20 * len(act_attrs), 0, -1))
        se_act.extend(struct.pack("<iiHHHHHH", -1, action_tag_idx, 20, 20, len(act_attrs), 0, 0, 0))
        for aa in act_attrs:
            se_act.extend(struct.pack("<iiiHBBI", *aa))
        inserted.append([RES_XML_START_ELEMENT_TYPE, 16, se_act])

        se_cfg = bytearray()
        se_cfg.extend(struct.pack("<HHIii", RES_XML_START_ELEMENT_TYPE, 16, 56, 0, -1))
        se_cfg.extend(struct.pack("<iiHHHHHH", -1, config_tag_idx, 20, 20, 1, 0, 0, 0))
        se_cfg.extend(struct.pack("<iiiHBBI", -1, attr_tui, tui_idx, 8, 0, TYPE_STRING, tui_idx))
        ee_cfg = bytearray(struct.pack("<HHIiiii", RES_XML_END_ELEMENT_TYPE, 16, 24, 0, -1, -1, config_tag_idx))
        inserted.append([RES_XML_START_ELEMENT_TYPE, 16, se_cfg])
        inserted.append([RES_XML_END_ELEMENT_TYPE, 16, ee_cfg])

        ee_act = bytearray(struct.pack("<HHIiiii", RES_XML_END_ELEMENT_TYPE, 16, 24, 0, -1, -1, action_tag_idx))
        inserted.append([RES_XML_END_ELEMENT_TYPE, 16, ee_act])
        added.append(tag)

    if inserted:
        chunks[end_idx:end_idx] = inserted
    if sp.modified:
        chunks[sp_idx][2] = bytearray(sp.to_bytes())

    body = bytearray()
    for _, _, cb in chunks:
        body.extend(cb)
    return struct.pack("<HHI", RES_XML_TYPE, 8, 8 + len(body)) + bytes(body), added


if __name__ == "__main__":
    import subprocess
    AAPT2 = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\build-tools\36.0.0\aapt2.exe")
    test_apk = r"C:\Users\HP Omnibook X Flip\.gemini\antigravity\scratch\samsung-apps-port\raw_apks\Samsung_Modes_and_Routines\base.apk"
    with zipfile.ZipFile(test_apk, "r") as zf:
        raw_manifest = zf.read("AndroidManifest.xml")
    patched, logs = patch_axml(
        raw_manifest,
        app_name="Samsung_Modes_and_Routines",
        target_min_sdk=31,
        enable_launcher_components={"com.samsung.android.app.routines.ui.main.RoutineLaunchActivityDummy"},
        strip_widget_perms=True,
        extra_activities=[{"name": "port.samsung.PickWifiNetworkActivity", "action": "com.samsung.android.net.wifi.PICK_WIFI_NETWORK_RESULT", "exported": False}],
    )
    print("LOGS:", logs)
    tmp_apk = r"C:\Users\HP Omnibook X Flip\.gemini\antigravity\scratch\samsung-apps-port\work\test_axml_check.apk"
    with zipfile.ZipFile(tmp_apk, "w") as zf:
        zf.writestr("AndroidManifest.xml", patched)
    r = subprocess.run([AAPT2, "dump", "xmltree", tmp_apk, "--file", "AndroidManifest.xml"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    print("aapt2 rc:", r.returncode, "lines:", len(r.stdout.splitlines()))
    if r.returncode != 0:
        print("ERR:", r.stderr)
    else:
        for line in r.stdout.splitlines():
            if any(k in line for k in ("sharedUserId", "minSdkVersion", "RoutineLaunchActivityDummy", "foregroundServiceType", "FOREGROUND_SERVICE_SPECIAL_USE", "PickWifiNetworkActivity", "PICK_WIFI_NETWORK_RESULT")):
                print(" ", line.strip())
