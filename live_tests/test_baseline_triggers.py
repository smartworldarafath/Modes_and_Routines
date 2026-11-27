import subprocess, time, pathlib, xml.etree.ElementTree as ET

S = '10BD4Q0C9400087'
OUT = pathlib.Path(r'C:\Users\HP Omnibook X Flip\.gemini\antigravity\scratch\samsung-apps-port\work\live_test')

def adb(*args, timeout=10):
    return subprocess.run(['adb', '-s', S, *args], capture_output=True, timeout=timeout)

def nodes():
    try:
        adb('shell', 'uiautomator', 'dump', '/sdcard/ui.xml', timeout=6)
        adb('pull', '/sdcard/ui.xml', str(OUT / 'ui.xml'), timeout=5)
        return ET.parse(OUT / 'ui.xml').getroot()
    except Exception as e:
        print(f'  [WARN] uiautomator timeout/err: {e}', flush=True)
        return None

def tap_el(el):
    b = el.attrib['bounds'].replace('][', ',').strip('[]').split(',')
    x = (int(b[0]) + int(b[2])) // 2
    y = (int(b[1]) + int(b[3])) // 2
    adb('shell', 'input', 'tap', str(x), str(y))

def find_all(r, text=None, desc=None):
    if r is None:
        return []
    hits = []
    for el in r.iter('node'):
        if text is not None and text in el.attrib.get('text', ''):
            hits.append(el)
        elif desc is not None and desc in el.attrib.get('content-desc', ''):
            hits.append(el)
    return hits

def tap_text(text, exact=True, idx=-1, desc=False):
    r = nodes()
    if r is None:
        return False
    hits = []
    for el in r.iter('node'):
        val = el.attrib.get('content-desc' if desc else 'text', '')
        if (val == text) if exact else (text in val):
            hits.append(el)
    if not hits:
        return False
    tap_el(hits[idx])
    return True

def scroll_find_and_tap(text, max_swipes=10, exact=True, idx=-1):
    for _ in range(max_swipes):
        if tap_text(text, exact=exact, idx=idx):
            return True
        adb('shell', 'input', 'swipe', '540', '1850', '540', '600', '300')
        time.sleep(0.35)
    return False

def dump_screen(tag):
    adb('shell', 'screencap', '-p', f'/sdcard/{tag}.png', timeout=6)
    adb('pull', f'/sdcard/{tag}.png', str(OUT / f'{tag}.png'), timeout=5)
    r = nodes()
    if r is None:
        print(f'=== {tag}: (no xml) ===', flush=True)
        return
    items = []
    for el in r.iter('node'):
        t = el.attrib.get('text', '')
        d = el.attrib.get('content-desc', '')
        if t or d:
            items.append((t, d, el.attrib.get('enabled', ''), el.attrib.get('bounds', '')))
    print(f'=== {tag} ({len(items)} nodes) ===', flush=True)
    for t, d, en, b in items[:25]:
        print(f'  [{en}] t={t!r} d={d!r} b={b}', flush=True)

def launch_main():
    adb('shell', 'am', 'start', '-W', '-n', 'com.samsung.android.app.routines/com.samsung.android.app.routines.ui.main.RoutineLaunchActivityDummy')
    time.sleep(1.0)

def back_to_main(tab='Routines'):
    for _ in range(4):
        if tap_text(tab, desc=True) or tap_text(tab):
            time.sleep(0.6)
            return True
        adb('shell', 'input', 'keyevent', '4')
        time.sleep(0.4)
    launch_main()
    return tap_text(tab, desc=True) or tap_text(tab)

print('=== Enabling Location temporarily & clearing logcat ===', flush=True)
adb('shell', 'settings', 'put', 'secure', 'location_mode', '3')
adb('logcat', '-c')

# A. Remaining triggers UI check: Bluetooth device, Battery level, Unlock with fingerprint
for trig, tag in [
    ('Bluetooth device', 'trig_bt_dev'),
    ('Battery level', 'trig_battery'),
    ('Unlock with fingerprint', 'trig_rplus_fp'),
]:
    back_to_main('Routines')
    tap_text('Create routine', desc=True) or tap_text('Create routine')
    time.sleep(0.8)
    tap_text('Add what will trigger this routine')
    time.sleep(0.8)
    ok = scroll_find_and_tap(trig, max_swipes=10)
    print(f'TAP TRIGGER {trig}: {ok}', flush=True)
    time.sleep(1.2)
    dump_screen(tag)
    adb('shell', 'input', 'keyevent', '4')
    time.sleep(0.5)

# B. Modes tab -> Sleep -> Turn on (and see what changes + logcat)
back_to_main('Modes')
time.sleep(0.8)
if tap_text('Sleep'):
    time.sleep(1.0)
    dump_screen('mode_sleep_before')
    if tap_text('Turn on', exact=False):
        time.sleep(1.5)
        dump_screen('mode_sleep_after')
    elif tap_text('Start', exact=False):
        time.sleep(1.5)
        dump_screen('mode_sleep_after')

# C. Check logcat errors & SupportStateUpdater
logs = adb('logcat', '-d', '-b', 'main', '-b', 'crash').stdout.decode('utf-8', 'replace')
(OUT / 'baseline_run_log.txt').write_text(logs, encoding='utf-8')
print('=== LOGCAT INTERESTING LINES ===', flush=True)
for i, l in enumerate(logs.splitlines()):
    if any(k in l for k in ['FATAL', 'AndroidRuntime', 'SupportStateUpdater', 'SecurityException', 'NullPointerException', 'NoSuchMethod', 'ActivityNotFoundException', ' E Routine@', ' W Routine@']):
        if not any(x in l for x in ['FailCustomCode', 'Finsky', 'com.vivo.']):
            print(f'{i}: {l}', flush=True)
