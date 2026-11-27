import json, os, re, subprocess

BASE = r"C:\Users\HP Omnibook X Flip\.gemini\antigravity\scratch\samsung-apps-port"
AAPT2 = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\build-tools\36.0.0\aapt2.exe")
inv = json.load(open(os.path.join(BASE, "raw_apks", "inventory.json"), encoding="utf-8"))

for it in inv:
    apk = it["local_apks"][0]
    out = subprocess.run(
        [AAPT2, "dump", "xmltree", apk, "--file", "AndroidManifest.xml"],
        capture_output=True, text=True, encoding="utf-8", errors="replace"
    ).stdout
    m_min = re.search(r"minSdkVersion\(0x0101020c\)=(?:\(type 0x10\)0x([0-9a-f]+)|(\d+))", out)
    m_tgt = re.search(r"targetSdkVersion\(0x01010270\)=(?:\(type 0x10\)0x([0-9a-f]+)|(\d+))", out)
    m_uid = re.search(r'sharedUserId\(0x0101000b\)="([^"]+)"', out)
    if m_min:
        minsdk = int(m_min.group(1), 16) if m_min.group(1) else int(m_min.group(2))
    else:
        minsdk = "?"
    if m_tgt:
        tgtsdk = int(m_tgt.group(1), 16) if m_tgt.group(1) else int(m_tgt.group(2))
    else:
        tgtsdk = "?"
    uid = m_uid.group(1) if m_uid else "-"
    has_launcher = "android.intent.category.LAUNCHER" in out
    print(f"{it['name']:34s} | min={str(minsdk):3s} | tgt={str(tgtsdk):3s} | launcher={str(has_launcher):5s} | sharedUserId={uid}")
