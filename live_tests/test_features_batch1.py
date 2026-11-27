import subprocess, time, pathlib, xml.etree.ElementTree as ET

S = '10BD4Q0C9400087'
OUT = pathlib.Path(r'C:\Users\HP Omnibook X Flip\.gemini\antigravity\scratch\samsung-apps-port\work\live_test')

def adb(*args):
    return subprocess.run(['adb', '-s', S, *args], capture_output=True)

def nodes():
    adb('shell', 'uiautomator', 'dump', '/sdcard/ui.xml')
    adb('pull', '/sdcard/ui.xml', str(OUT / 'ui.xml'))
    return ET.parse(OUT / 'ui.xml').getroot()

def tap_el(el):
    b = el.attrib['bounds'].replace('][', ',').strip('[]').split(',')
    x = (int(b[0]) + int(b[2])) // 2
    y = (int(b[1]) + int(b[3])) // 2
    adb('shell', 'input', 'tap', str(x), str(y))

def find_all(r, text=None, desc=None):
    hits = []
    for el in r.iter('node'):
        if text is not None and el.attrib.get('text', '') == text:
            hits.append(el)
        elif desc is not None and el.attrib.get('content-desc', '') == desc:
            hits.append(el)
    return hits

def tap_text(text, idx=-1, desc=False):
    r = nodes()
    hits = find_all(r, desc=text) if desc else find_all(r, text=text)
    if not hits:
        return False
    tap_el(hits[idx])
    return True

def scroll_find_and_tap(text, max_swipes=10, idx=-1):
    for _ in range(max_swipes):
        if tap_text(text, idx=idx):
            return True
        adb('shell', 'input', 'swipe', '540', '1850', '540', '550', '350')
        time.sleep(0.4)
    return False

def dump_screen(tag):
    adb('shell', 'screencap', '-p', f'/sdcard/{tag}.png')
    adb('pull', f'/sdcard/{tag}.png', str(OUT / f'{tag}.png'))
    r = nodes()
    items = []
    for el in r.iter('node'):
        t = el.attrib.get('text', '')
        d = el.attrib.get('content-desc', '')
        if t or d:
            items.append((t, d, el.attrib.get('enabled', ''), el.attrib.get('bounds', '')))
    print(f'=== {tag} ({len(items)} text/desc nodes) ===')
    for t, d, en, b in items[:25]:
        print(f'  [{en}] t={t!r} d={d!r} b={b}')

def ensure_create_routine():
    adb('shell', 'am', 'start', '-W', '-n', 'com.samsung.android.app.routines/com.samsung.android.app.routines.ui.main.RoutineLaunchActivityDummy')
    time.sleep(1.5)
    # Try tapping Routines tab if on Main
    tap_text('Routines', desc=True) or tap_text('Routines')
    time.sleep(0.8)
    if not tap_text('Create routine', desc=True):
        # maybe already inside Add/Create screen, back out cleanly
        for _ in range(4):
            adb('shell', 'input', 'keyevent', '4')
            time.sleep(0.6)
        adb('shell', 'am', 'start', '-W', '-n', 'com.samsung.android.app.routines/com.samsung.android.app.routines.ui.main.RoutineLaunchActivityDummy')
        time.sleep(1.2)
        tap_text('Routines', desc=True) or tap_text('Routines')
        time.sleep(0.8)
        tap_text('Create routine', desc=True)
    time.sleep(1.2)

adb('logcat', '-c')

# 1. Check Location category inside Then
ensure_create_routine()
tap_text('Add what this routine will do')
time.sleep(1.0)
scroll_find_and_tap('Location', max_swipes=3)
time.sleep(1.0)
dump_screen('chk_then_location')
adb('shell', 'input', 'keyevent', '4')
time.sleep(0.6)
adb('shell', 'input', 'keyevent', '4')
time.sleep(0.8)

# 2. Check trigger config screens
for trig, idx, tag in [
    ('Place', -1, 'trig_place'),
    ('App opened', -1, 'trig_app_opened'),
    ('Wi-Fi network', -1, 'trig_wifi_net'),
    ('Bluetooth device', -1, 'trig_bt_dev'),
    ('Battery level', -1, 'trig_battery'),
    ('Unlock with fingerprint', -1, 'trig_rplus_fp'),
]:
    ensure_create_routine()
    tap_text('Add what will trigger this routine')
    time.sleep(1.0)
    ok = scroll_find_and_tap(trig, max_swipes=10, idx=idx)
    print(f'TAP TRIGGER {trig}: {ok}')
    time.sleep(1.5)
    dump_screen(tag)
    adb('shell', 'input', 'keyevent', '4')
    time.sleep(0.6)

logs = adb('logcat', '-d', '-b', 'main', '-b', 'crash').stdout.decode('utf-8', 'replace')
(OUT / 'batch1_trig_ui_log.txt').write_text(logs, encoding='utf-8')
print('=== ERRORS ===')
for i, l in enumerate(logs.splitlines()):
    if any(k in l for k in ['FATAL', 'AndroidRuntime', ' E Routine@', 'NullPointerException', 'SecurityException', 'NoSuchMethod']):
        if not any(x in l for x in ['FailCustomCode', 'Finsky', 'com.vivo.']):
            print(f'{i}: {l}')
