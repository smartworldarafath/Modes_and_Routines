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
        rid = el.attrib.get('resource-id', '').split('/')[-1]
        cl = el.attrib.get('clickable', '')
        if t or d or cl == 'true':
            print(f'  {rid} [{cl}] t={t!r} d={d!r} {el.attrib.get("bounds","")}', flush=True)

def search_and_open_action(query, match_label=None):
    if not tap_text('Search', desc=True):
        return False
    time.sleep(0.5)
    # type query
    adb('shell', 'input', 'text', query.replace(' ', '%s'))
    time.sleep(0.9)
    lbl = match_label or query
    ok = tap_text(lbl, exact=True, idx=0)
    if not ok:
        ok = tap_text(lbl, exact=False, idx=-1)
    time.sleep(0.8)
    return ok

adb('logcat', '-c')
# 1. Add Bluetooth On (via Connections or Search)
print('Adding Bluetooth...', flush=True)
if search_and_open_action('Bluetooth', 'Bluetooth'):
    dump_screen('act_bluetooth')
    tap_text('Done')
    time.sleep(0.8)

# Back on Create routine? Check and tap Add action
if tap_text('Add action') or tap_text('Add what this routine will do'):
    time.sleep(0.8)

# 2. Add Flashlight
print('Adding Flashlight...', flush=True)
if search_and_open_action('Flashlight', 'Flashlight'):
    dump_screen('act_flashlight')
    tap_text('Done')
    time.sleep(0.8)

if tap_text('Add action') or tap_text('Add what this routine will do'):
    time.sleep(0.8)

# 3. Add Grayscale
print('Adding Grayscale...', flush=True)
if search_and_open_action('Grayscale', 'Grayscale'):
    dump_screen('act_grayscale')
    tap_text('Done')
    time.sleep(0.8)

if tap_text('Add action') or tap_text('Add what this routine will do'):
    time.sleep(0.8)

# 4. Add Motion smoothness
print('Adding Motion smoothness...', flush=True)
if search_and_open_action('Motion', 'Motion smoothness'):
    dump_screen('act_motion')
    tap_text('Standard', exact=False)
    time.sleep(0.4)
    tap_text('Done')
    time.sleep(0.8)

if tap_text('Add action') or tap_text('Add what this routine will do'):
    time.sleep(0.8)

# 5. Add Do not disturb
print('Adding Do not disturb...', flush=True)
if search_and_open_action('disturb', 'Do not disturb'):
    dump_screen('act_dnd')
    tap_text('Done')
    time.sleep(0.8)

# Save routine
dump_screen('before_save')
if tap_text('Save'):
    time.sleep(1.2)
    dump_screen('save_dialog')
    # If Save dialog asks for name -> Done
    if tap_text('Done'):
        time.sleep(1.5)
dump_screen('routines_after_save')
