import sys
import time
import ui_tool


def snapshot_settings():
    cmd = (
        "echo timeout=$(settings get system screen_off_timeout); "
        "echo bright=$(settings get system screen_brightness); "
        "echo autobright=$(settings get system screen_brightness_mode); "
        "echo autorot=$(settings get system accelerometer_rotation); "
        "echo userrot=$(settings get system user_rotation); "
        "echo font=$(settings get system font_scale); "
        "echo uinight=$(settings get secure ui_night_mode); "
        "echo vosnight=$(settings get system vos_nightmode_state); "
        "echo density=$(wm density | tr '\\n' ' '); "
        "echo wifi=$(settings get global wifi_on); "
        "echo bt=$(settings get global bluetooth_on); "
        "echo airplane=$(settings get global airplane_mode_on); "
        "echo mobdata=$(settings get global mobile_data); "
        "echo zen=$(settings get global zen_mode); "
        "echo daltonizer=$(settings get secure accessibility_display_daltonizer_enabled); "
        "echo sync=$(dumpsys content | grep -m1 'Auto sync:' | tr -d '\\r'); "
        "echo torch=$(dumpsys media.camera | grep -m1 'Torch' | tr -d '\\r')"
    )
    out = ui_tool.shell(cmd)
    res = {}
    for line in out.splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            res[k.strip()] = v.strip()
    return res


def clear_all_routines():
    # Close any lingering editor/dialog first
    for _ in range(3):
        cur = ui_tool.dump_ui("pre_cl")
        if ui_tool.find_node(cur, rid="button1") and ui_tool.find_node(cur, text="Delete all"):
            ui_tool.tap_match("cl_d0", rid="button1", wait=1.2)
            break
        if ui_tool.find_node(cur, text="Discard"):
            ui_tool.tap_match("cl_disc", text="Discard", wait=1.0)
            continue
        if ui_tool.find_node(cur, rid="menu_add_routine"):
            break
        ui_tool.shell("input keyevent KEYCODE_BACK")
        time.sleep(0.6)
    ui_tool.shell("am start -n com.samsung.android.app.routines/com.samsung.android.app.routines.ui.main.RoutineLaunchActivityDummy")
    time.sleep(1.5)
    ui_tool.tap_match("tab", text="Routines", wait=1.0)
    nodes = ui_tool.dump_ui("cl1")
    cards = [n for n in nodes if n["id"] == "routine_main_item_card_view" and 450 <= n["cy"] <= 2150]
    if not cards:
        return
    c = cards[0]
    ui_tool.shell(f"input swipe {c['cx']} {c['cy']} {c['cx']} {c['cy']} 900")
    time.sleep(0.9)
    sel = ui_tool.dump_ui("cl_sel")
    chk = ui_tool.find_node(sel, rid="toolbar_custom_checkbox")
    if chk and not chk["checked"]:
        ui_tool.tap_xy(chk["cx"], chk["cy"], wait=0.7)
    ui_tool.tap_match("cl_del1", rid="routine_delete_icon", wait=0.9)
    ui_tool.tap_match("cl_del2", rid="button1", wait=1.2)


def add_manual_routine_open_then():
    ui_tool.tap_match("add", rid="menu_add_routine", wait=1.2)
    ui_tool.tap_match("if_btn", text="Add what will trigger this routine", wait=1.0)
    ui_tool.tap_match("man_btn", text="Start manually", wait=1.0)
    ui_tool.tap_match("then_btn", text="Add what this routine will do", wait=1.0)


def pick_action_in_category(category, action_name):
    if not ui_tool.tap_match("cat", text=category, wait=1.0, scroll_tries=2):
        print(f"MISS category {category!r}")
        return False
    if ui_tool.tap_match("act", text=action_name, wait=1.0, scroll_tries=3):
        return True
    ui_tool.print_ui(ui_tool.dump_ui("cat_items"))
    return False


def finish_action_config_default(action_name, select_option=None):
    time.sleep(0.8)
    nodes = ui_tool.dump_ui("cfg")
    if select_option:
        opt = ui_tool.find_node(nodes, text=select_option, contains=True)
        if opt:
            ui_tool.tap_xy(opt["cx"], opt["cy"], wait=0.6)
            nodes = ui_tool.dump_ui("cfg2")
    done = (
        ui_tool.find_node(nodes, text="Done")
        or ui_tool.find_node(nodes, rid="button1")
        or ui_tool.find_node(nodes, text="OK")
        or ui_tool.find_node(nodes, text="Confirm")
    )
    if done:
        print(f"  [{action_name}] tapping confirm: {done['t']!r} ({done['cx']},{done['cy']})")
        ui_tool.tap_xy(done["cx"], done["cy"], wait=0.9)
        return True
    print(f"  [{action_name}] no confirm button; UI:")
    ui_tool.print_ui(nodes)
    return False


def run_single_action_test(category, query, config_fn=None):
    clear_all_routines()
    ui_tool.shell("settings put system screen_off_timeout 300000")
    before = snapshot_settings()
    add_manual_routine_open_then()
    ok = pick_action_in_category(category, query)
    if not ok:
        print(f"RESULT [{query}]: PICK_FAILED")
        return None
    if config_fn:
        config_fn()
    else:
        finish_action_config_default(query)
    ui_tool.tap_match("save_r", text="Save", wait=1.5)
    nodes = ui_tool.dump_ui("post_save")
    d = ui_tool.find_node(nodes, text="Done") or ui_tool.find_node(nodes, rid="button1")
    if d and d["t"] in ("Done", "Save"):
        ui_tool.tap_xy(d["cx"], d["cy"], wait=1.2)
    ui_tool.tap_match("tab", text="Routines", wait=0.8)
    ui_tool.shell("logcat -c")
    run_btn = ui_tool.find_node(ui_tool.dump_ui("main_run"), rid="routine_manual_run_button")
    if not run_btn:
        print(f"RESULT [{query}]: NO_RUN_BTN")
        ui_tool.print_ui(ui_tool.dump_ui("no_run_dbg"))
        return None
    ui_tool.tap_xy(run_btn["cx"], run_btn["cy"], wait=2.0)
    after_start = snapshot_settings()
    logs = ui_tool.shell("logcat -d | grep -iE 'ActionHandler|RoutineEngine|SecurityException|SemBridge|RoutinesCompat|ScreenZoom|FontSize|NightMode|Brightness|Tethering|Wifi|Bluetooth|Airplane|MobileData|Hotspot|CloseApp|Vibrate|Notif|AndroidRuntime|Preload|Action' | tail -n 35")
    run_btn2 = ui_tool.find_node(ui_tool.dump_ui("main_stop"), rid="routine_manual_run_button")
    if run_btn2:
        ui_tool.tap_xy(run_btn2["cx"], run_btn2["cy"], wait=1.8)
    after_stop = snapshot_settings()
    diffs_start = {k: (before.get(k), after_start.get(k)) for k in before if before.get(k) != after_start.get(k)}
    diffs_stop = {k: (after_start.get(k), after_stop.get(k)) for k in after_start if after_start.get(k) != after_stop.get(k)}
    print(f"\n=== RESULT [{query}] ===")
    print("  BEFORE->START:", diffs_start)
    print("  START->STOP:  ", diffs_stop)
    if logs.strip():
        print("  LOGS:\n" + "\n".join("    " + l for l in logs.splitlines()))
    return (before, after_start, after_stop)


def cfg_brightness():
    time.sleep(0.8)
    nodes = ui_tool.dump_ui("cfg_b")
    sb = ui_tool.find_node(nodes, rid="brightness_seekbar")
    if sb:
        ui_tool.tap_xy(sb["cx"] + 250, sb["cy"], wait=0.6)
    finish_action_config_default("Brightness")


def cfg_toggle_radio(pref):
    def _fn():
        finish_action_config_default(pref, select_option=pref)
    return _fn


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "snap"
    if mode == "snap":
        print(snapshot_settings())
    elif mode == "clear":
        clear_all_routines()
        print("Cleared. Baseline:", snapshot_settings())
    elif mode == "display":
        run_single_action_test("Display", "Brightness", cfg_brightness)
        run_single_action_test("Display", "Adaptive brightness", cfg_toggle_radio("On"))
        run_single_action_test("Display", "Dark mode", cfg_toggle_radio("Off"))
        run_single_action_test("Display", "Screen orientation", cfg_toggle_radio("Portrait"))
        run_single_action_test("Display", "Font size")
        run_single_action_test("Display", "Screen zoom")
    elif mode == "batch2":
        def cfg_noti():
            time.sleep(0.8)
            nodes = ui_tool.dump_ui("cfg_noti")
            for n in nodes:
                if n["cls"] == "EditText":
                    ui_tool.tap_xy(n["cx"], n["cy"], wait=0.4)
                    ui_tool.shell("input text TestNotif")
                    time.sleep(0.3)
                    break
            finish_action_config_default("Show custom notification")

        def cfg_popup():
            time.sleep(0.8)
            nodes = ui_tool.dump_ui("cfg_pop")
            for n in nodes:
                if n["cls"] == "EditText":
                    ui_tool.tap_xy(n["cx"], n["cy"], wait=0.4)
                    ui_tool.shell("input text TestPopup")
                    time.sleep(0.3)
                    break
            finish_action_config_default("Show custom popup")

        def cfg_app():
            time.sleep(1.5)
            ui_tool.tap_match("app_pick", text="Calculator", wait=0.8, scroll_tries=4)
            finish_action_config_default("App picker")

        def cfg_none():
            # Beep once has no config UI (adds directly!)
            time.sleep(0.8)

        run_single_action_test("Effects", "Vibrate once")
        run_single_action_test("Effects", "Beep once", cfg_none)
        run_single_action_test("Functions", "Flashlight", cfg_toggle_radio("On"))
        run_single_action_test("Notifications", "Show custom notification", cfg_noti)
        run_single_action_test("Functions", "Show custom popup", cfg_popup)
        run_single_action_test("Apps", "Open an app or do an app action", cfg_app)
        run_single_action_test("Apps", "Close an app", cfg_app)
    elif mode == "batch3":
        run_single_action_test("Connections", "Bluetooth", cfg_toggle_radio("On"))
        run_single_action_test("Connections", "Wi-Fi", cfg_toggle_radio("Off"))
        run_single_action_test("Connections", "Mobile data", cfg_toggle_radio("On"))
        run_single_action_test("Connections", "Mobile Hotspot", cfg_toggle_radio("On"))
        run_single_action_test("Accounts and backup", "Auto sync data", cfg_toggle_radio("Off"))
        run_single_action_test("Connections", "Airplane mode", cfg_toggle_radio("On"))
