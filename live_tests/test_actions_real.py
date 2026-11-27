import subprocess, time, pathlib, xml.etree.ElementTree as ET

S = '10BD4Q0C9400087'
OUT = pathlib.Path(r'C:\Users\HP Omnibook X Flip\.gemini\antigravity\scratch\samsung-apps-port\work\live_test')

def adb(*args, timeout=10):
    return subprocess.run(['adb', '-s', S, *args], capture_output=True, timeout=timeout)

def nodes():
    adb('shell', 'uiautomator', 'dump', '/sdcard/ui.xml', timeout=7)
    adb('pull', '/sdcard/ui.xml', str(OUT / 'ui.xml'), timeout=5)
    return ET.parse(OUT / 'ui.xml').getroot()

def tap_el(el):
    b = el.attrib['bounds'].replace('][', ',').strip('[]').split(',')
    x = (int(b[0]) + int(b[2])) // 2
    y = (int(b[1]) + int(b[3])) // 2
    adb('shell', 'input', 'tap', str(x), str(y))

def tap_text(text, exact=True, idx=-1, desc=False):
    r = nodes()
    hits = []
    for el in r.iter('node'):
        val = el.attrib.get('content-desc' if desc else 'text', '')
        if (val == text) if exact else (text in val):
            hits.append(el)
    if not hits:
        print(f'  [MISS] {text!r}', flush=True)
        return False
    tap_el(hits[idx])
    return True

def add_cat_action(category, action_name, extra_tap=None):
    ok = tap_text('Add what this routine will do') or tap_text('Add action')
    time.sleep(0.8)
    # Scroll categories if needed
    for _ in range(4):
        if tap_text(category):
            break
        adb('shell', 'input', 'swipe', '540', '1800', '540', '800', '300')
        time.sleep(0.4)
    time.sleep(0.9)
    # Dump visible actions in category once and tap target
    found = False
    for _ in range(5):
        r = nodes()
        items = [el.attrib.get('text','') for el in r.iter('node') if el.attrib.get('text')]
        print(f'  [{category}] visible: {items[:12]}', flush=True)
        hits = [el for el in r.iter('node') if el.attrib.get('text','') == action_name]
        if hits:
            tap_el(hits[-1])
            found = True
            break
        adb('shell', 'input', 'swipe', '540', '1850', '540', '700', '300')
        time.sleep(0.4)
    if not found:
        print(f'  [FAIL FIND] {action_name} in {category}', flush=True)
        adb('shell', 'input', 'keyevent', '4'); time.sleep(0.5)
        adb('shell', 'input', 'keyevent', '4'); time.sleep(0.5)
        return False
    time.sleep(0.9)
    if extra_tap:
        tap_text(extra_tap, exact=False)
        time.sleep(0.4)
    tap_text('Done')
    time.sleep(0.8)
    return True

def sys_state():
    cmd = (
        'settings get global wifi_on; settings get global bluetooth_on; '
        'settings get global zen_mode; settings get secure location_mode; '
        'settings get secure ui_night_mode; '
        'settings get secure accessibility_display_daltonizer_enabled; '
        'settings get global vivo_screen_refresh_rate_mode; '
        'settings get system screen_off_timeout'
    )
    vals = adb('shell', cmd).stdout.decode().split()
    keys = ['wifi', 'bt', 'zen', 'loc', 'night', 'dalton_en', 'vivo_rr', 'timeout']
    return dict(zip(keys, vals))

adb('logcat', '-c')
print('BEFORE:', sys_state(), flush=True)

# Ensure fresh CreateRoutine
for _ in range(4):
    if tap_text('Add what will trigger this routine'):
        break
    adb('shell', 'input', 'keyevent', '4')
    time.sleep(0.5)
time.sleep(0.8)
tap_text('Start manually')
time.sleep(0.8)

# Add batch of diverse actions
add_cat_action('Connections', 'Bluetooth')          # default Off/On -> select On? Wait let's see default
add_cat_action('Connections', 'Mobile Hotspot')
add_cat_action('Notifications', 'Do not disturb')
add_cat_action('Display', 'Dark mode', extra_tap='Off')
add_cat_action('Display', 'Grayscale')
add_cat_action('Display', 'Motion smoothness', extra_tap='Standard')
add_cat_action('Display', 'Screen timeout', extra_tap='15 seconds')
add_cat_action('Functions', 'Flashlight')

# Check CreateRoutine before Save
r = nodes()
print('CREATE_ROUTINE_ITEMS:', [el.attrib.get('text','') for el in r.iter('node') if el.attrib.get('text')], flush=True)
tap_text('Save')
time.sleep(1.0)
r = nodes()
print('SAVE_DIALOG:', [el.attrib.get('text','') for el in r.iter('node') if el.attrib.get('text')], flush=True)
tap_text('Done')
time.sleep(1.5)

# Run the manual routine from Routines tab
r = nodes()
print('AFTER_SAVE_SCREEN:', [(el.attrib.get('text',''), el.attrib.get('content-desc',''), el.attrib.get('bounds','')) for el in r.iter('node') if el.attrib.get('text') or el.attrib.get('content-desc')], flush=True)
# Look for start/play button
if not tap_text('Start', exact=False, desc=True):
    tap_text('Play', exact=False, desc=True)
time.sleep(3.5)
print('AFTER_RUN:', sys_state(), flush=True)

logs = adb('logcat', '-d', '-b', 'main', '-b', 'crash').stdout.decode('utf-8', 'replace')
(OUT / 'actions_run_log.txt').write_text(logs, encoding='utf-8')
for l in logs.splitlines():
    if any(k in l for k in ['RoutineAction', 'WifiAp', 'Hotspot', 'ColorDisplay', 'MotionSmoothness', 'Dnd', 'Flashlight', 'Bluetooth', 'Timeout', 'SecurityException', 'Exception', 'FATAL']):
        if not any(x in l for x in ['FailCustomCode', 'com.vivo.', 'Finsky', 'ScsAiSearch', 'AiSearch@']):
            print('LOG:', l, flush=True)
