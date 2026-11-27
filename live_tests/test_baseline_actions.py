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
        print(f'  [WARN] dump err: {e}', flush=True)
        return None

def tap_el(el):
    b = el.attrib['bounds'].replace('][', ',').strip('[]').split(',')
    x = (int(b[0]) + int(b[2])) // 2
    y = (int(b[1]) + int(b[3])) // 2
    adb('shell', 'input', 'tap', str(x), str(y))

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

def dump_screen(tag):
    adb('shell', 'screencap', '-p', f'/sdcard/{tag}.png', timeout=6)
    adb('pull', f'/sdcard/{tag}.png', str(OUT / f'{tag}.png'), timeout=5)
    r = nodes()
    if r is None:
        return
    print(f'=== {tag} ===', flush=True)
    for el in r.iter('node'):
        t = el.attrib.get('text', '')
        d = el.attrib.get('content-desc', '')
        rid = el.attrib.get('resource-id', '')
        if t or d:
            print(f'  {rid.split("/")[-1]} | t={t!r} | d={d!r} | {el.attrib.get("bounds","")}', flush=True)

def read_sys_state():
    out = adb('shell', 'settings get global wifi_on; settings get global bluetooth_on; settings get global zen_mode; settings get secure location_mode; settings get secure ui_night_mode; settings get secure accessibility_display_daltonizer_enabled; settings get global vivo_screen_refresh_rate_mode; settings get system peak_refresh_rate').stdout.decode().split()
    return out

adb('logcat', '-c')
print('SysState start:', read_sys_state(), flush=True)

# Currently on Sleep "Turn on automatically" dialog (Cancel / Done)
tap_text('Done')
time.sleep(1.0)
# Check Stay focused / Other actions on Sleep mode screen or next dialog
dump_screen('sleep_step1')
if tap_text('Done') or tap_text('Turn on') or tap_text('Save'):
    time.sleep(1.0)
    dump_screen('sleep_step2')
if tap_text('Turn on') or tap_text('Done'):
    time.sleep(1.5)
    dump_screen('sleep_step3')

print('SysState after Sleep:', read_sys_state(), flush=True)
# Turn off Sleep if turned on
tap_text('Turn off', exact=False)
time.sleep(0.8)

# Go to Routines -> Create routine -> Start manually
for _ in range(4):
    if tap_text('Routines', desc=True) or tap_text('Routines'):
        break
    adb('shell', 'input', 'keyevent', '4')
    time.sleep(0.5)
time.sleep(0.8)
tap_text('Create routine', desc=True) or tap_text('Create routine')
time.sleep(1.0)
tap_text('Add what will trigger this routine')
time.sleep(1.0)
tap_text('Start manually')
time.sleep(1.0)
dump_screen('after_manual_trig')
adb('shell', 'input', 'tap', '540', '1600') # or search/tap Add what this routine will do
tap_text('Add what this routine will do')
time.sleep(1.0)
dump_screen('action_categories')
