import os
import re
import subprocess
import time
import xml.etree.ElementTree as ET

def _resolve_serial():
    import time as _t
    try:
        subprocess.run(["adb", "start-server"], capture_output=True, text=True, timeout=8)
        for attempt in range(5):
            out = subprocess.check_output(["adb", "devices"], text=True, timeout=5)
            devs = []
            for line in out.splitlines()[1:]:
                parts = line.split()
                if len(parts) >= 2 and parts[1] == "device":
                    devs.append(parts[0])
            if "10BD4Q0C9400087" in devs:
                return "10BD4Q0C9400087"
            if devs:
                return devs[0]
            mdns = subprocess.check_output(["adb", "mdns", "services"], text=True, timeout=5)
            for line in mdns.splitlines():
                if "_adb-tls-connect._tcp" in line:
                    ep = line.split()[-1]
                    subprocess.run(["adb", "connect", ep], capture_output=True, text=True, timeout=5)
                    return ep
            _t.sleep(0.8)
        # Fallback to last known endpoints
        for ep in ("192.168.1.47:45845", "192.168.1.47:43823"):
            cr = subprocess.run(["adb", "connect", ep], capture_output=True, text=True, timeout=5)
            if "connected to" in (cr.stdout or ""):
                return ep
    except Exception:
        pass
    return "10BD4Q0C9400087"


SERIAL = _resolve_serial()
OUT_DIR = os.path.dirname(os.path.abspath(__file__))


def adb(*args, timeout=20):
    global SERIAL
    cmd = ["adb", "-s", SERIAL] + list(args)
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    if "not found" in (r.stderr or ""):
        SERIAL = _resolve_serial()
        cmd = ["adb", "-s", SERIAL] + list(args)
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    return r.stdout + r.stderr


def shell(cmd_str, timeout=20):
    return adb("shell", cmd_str, timeout=timeout)


def dump_ui(tag="cur"):
    shell("uiautomator dump /sdcard/ui_dump.xml")
    xml_path = os.path.join(OUT_DIR, f"{tag}.xml")
    subprocess.run(["adb", "-s", SERIAL, "pull", "/sdcard/ui_dump.xml", xml_path], capture_output=True, timeout=15)
    tree = ET.parse(xml_path)
    nodes = []
    for n in tree.iter("node"):
        b = n.attrib.get("bounds", "")
        m = re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", b)
        cx = cy = 0
        if m:
            x1, y1, x2, y2 = map(int, m.groups())
            cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
        nodes.append({
            "t": n.attrib.get("text", ""),
            "d": n.attrib.get("content-desc", ""),
            "id": n.attrib.get("resource-id", "").split("/")[-1],
            "cls": n.attrib.get("class", "").split(".")[-1],
            "click": n.attrib.get("clickable", "") == "true",
            "enabled": n.attrib.get("enabled", "") == "true",
            "checked": n.attrib.get("checked", "") == "true",
            "b": b,
            "cx": cx,
            "cy": cy,
        })
    return nodes


def print_ui(nodes):
    for i, n in enumerate(nodes):
        if n["t"] or n["d"] or n["click"]:
            print(f"[{i}] id={n['id']} click={n['click']} en={n['enabled']} chk={n['checked']} t={n['t']!r} d={n['d']!r} ({n['cx']},{n['cy']})")


def tap_xy(x, y, wait=1.0):
    shell(f"input tap {x} {y}")
    time.sleep(wait)


def find_node(nodes, text=None, desc=None, rid=None, cls=None, contains=False, exact=True, clickable=None):
    for n in nodes:
        if clickable is not None and n["click"] != clickable:
            continue
        if rid and n["id"] != rid:
            continue
        if cls and n["cls"] != cls:
            continue
        if text is not None:
            if contains:
                if text.lower() not in n["t"].lower():
                    continue
            elif exact:
                if n["t"] != text:
                    continue
        if desc is not None:
            if contains:
                if desc.lower() not in n["d"].lower():
                    continue
            elif exact:
                if n["d"] != desc:
                    continue
        return n
    return None


def tap_match(tag="cur", text=None, desc=None, rid=None, contains=False, wait=1.2, scroll_tries=0):
    for attempt in range(scroll_tries + 1):
        nodes = dump_ui(tag)
        n = find_node(nodes, text=text, desc=desc, rid=rid, contains=contains)
        if n and n["cx"] > 0:
            print(f"TAP [{text or desc or rid}] -> ({n['cx']},{n['cy']}) t={n['t']!r} id={n['id']}")
            tap_xy(n["cx"], n["cy"], wait=wait)
            return True
        if attempt < scroll_tries:
            shell("input swipe 540 1850 540 650 350")
            time.sleep(0.7)
    print(f"MISS [{text or desc or rid}]")
    return False


def screenshot(name):
    p = os.path.join(OUT_DIR, f"{name}.png")
    shell("screencap -p /sdcard/sc.png")
    subprocess.run(["adb", "-s", SERIAL, "pull", "/sdcard/sc.png", p], capture_output=True, timeout=15)
    return p
