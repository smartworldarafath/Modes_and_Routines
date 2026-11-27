<div align="center">

<img src="assets/app_icon.png" width="112" height="112" alt="Samsung Modes and Routines App Icon" />

# Samsung Modes & Routines

<img src="assets/badges/hero-title.svg" width="680" alt="Samsung Modes and Routines - One UI 9 Port Optimized for Non-Samsung Android" />

<br/>

<img src="assets/badges/badge-oneui9.svg" alt="One UI 9 Port" />&nbsp;
<img src="assets/badges/badge-android.svg" alt="Android 12 to 16+" />&nbsp;
<img src="assets/badges/badge-noroot.svg" alt="No Root Required" />&nbsp;
<img src="assets/badges/badge-universal.svg" alt="All Non-Samsung Devices" />&nbsp;
<img src="assets/badges/badge-routinesplus.svg" alt="Routines+ Included" />

</div>

---

<div align="center">
  <img src="assets/badges/sec-overview.svg" width="840" alt="One UI 9 Port Architecture and Cross-Device Optimization" />
</div>

This project ports **Samsung Modes & Routines** (along with its companion **Routines+** plugin) directly from **Samsung One UI 9** and deeply optimizes the entire application package so it installs and runs reliably on **all non-Samsung Android devices** running Android 12 through Android 16+ without requiring root access.

### How the Port & Cross-Device Optimization Works

1. **System Framework Compatibility Layer**:
   On Samsung Galaxy devices, Modes & Routines calls hundreds of One UI system hooks that do not exist on AOSP, Pixel, Vivo (OriginOS / FuntouchOS), Xiaomi (HyperOS), OPPO / OnePlus / Realme (ColorOS / OxygenOS), Nothing OS, or Motorola phones. Every proprietary OS call is intercepted at bytecode level and redirected either to standard Android platform APIs or lightweight compatibility runtimes so the app never crashes due to missing vendor frameworks.
2. **One UI Rounded Card UI Engine**:
   Samsung's grouped settings cards use proprietary view corner APIs that render as sharp 90-degree rectangles on standard Android. A native hardware-accelerated view-outline engine dynamically resolves the exact One UI `26dp` corner radius and applies smooth top, bottom, and full squircle-style card rounding across `If`, `Then`, and Search views.
3. **Search & UI-Thread Speed Optimization**:
   Original builds perform repeated package icon queries, intent resolutions, accessibility announcements on hidden badges, and heavy list move-diff calculations directly on the main UI thread during typing. These paths have been patched with bounded in-memory icon and intent caching, linear list diffing, and guarded accessibility dispatch so `If` and `Then` search stays smooth across large app libraries.
4. **Android 12–16 Portability & Shared Signing**:
   System-only user IDs (`sharedUserId`) and Samsung vendor `<uses-library>` requirements are removed, Android 14+ foreground service types are updated for modern Android compliance, all launcher icons and Home Screen widgets are unlocked for third-party launchers, and both **Modes & Routines** and **Routines+** share the same signing certificate so companion plugin communication works seamlessly.

---

<div align="center">
  <img src="assets/badges/sec-triggers.svg" width="840" alt="If - Triggers and How Every Condition Works" />
</div>

Every **If** condition monitors real device events using standard Android services and compatibility listeners so routines activate automatically on any non-Samsung phone:

| Trigger Feature | Status | How It Works Under the Hood |
| :--- | :---: | :--- |
| **Time & Schedule (`Specific time`, `Time period`)** | <img src="assets/badges/status-working.svg" alt="Working" /> | Uses standard Android exact/inexact alarms and time-window schedulers to trigger and reverse routines on selected days and hours. |
| **App Opened** | <img src="assets/badges/status-working.svg" alt="Working" /> | A lightweight background watcher polls Android's standard Usage Access event stream (`PACKAGE_USAGE_STATS`) at short intervals to detect when selected apps enter or leave the foreground. |
| **Game Is Being Played** | <img src="assets/badges/status-working.svg" alt="Working" /> | Evaluates foreground app switches against standard Android application category flags (`CATEGORY_GAME` / game manifest metadata) and active game package properties to recognize games automatically. |
| **Battery Level & Charging Status** | <img src="assets/badges/status-working.svg" alt="Working" /> | Registers standard Android battery state receivers and dynamically translates AOSP plug types (AC, USB, Wireless) and charge percentages into the exact event structure expected by Modes & Routines. |
| **Place / Location** | <img src="assets/badges/status-working.svg" alt="Working" /> | Bridges One UI geofence descriptors to standard Android Location Services, dispatching pending-intent enter/exit transitions when you arrive at or leave saved coordinates. |
| **Notification Received** | <img src="assets/badges/status-working.svg" alt="Working" /> | Operates natively through Android's standard `NotificationListenerService`, allowing rules to filter incoming notifications by source application and keyword text. |
| **Incoming Call / Call State** | <img src="assets/badges/status-working.svg" alt="Working" /> | Listens to standard Android telephony call-state events to trigger actions while ringing or during active calls. |
| **Wi-Fi Connected & Network Match** | <img src="assets/badges/status-working.svg" alt="Working" /> | Monitors standard Android connectivity callbacks and SSID matching via Wi-Fi state and Location permissions. |
| **Bluetooth Device Connected** | <img src="assets/badges/status-working.svg" alt="Working" /> | Listens to standard Android Bluetooth ACL connect/disconnect broadcasts and reads device names/aliases via standard `BluetoothDevice` APIs. |
| **Start Manually & Mode Active** | <img src="assets/badges/status-working.svg" alt="Working" /> | Internal routine state engine triggers one-tap manual routines, widgets, or chained routines whenever a Mode turns on or off. |

---

<div align="center">
  <img src="assets/badges/sec-actions.svg" width="840" alt="Then - Actions and How Every Task Executes" />
</div>

Every supported **Then** action translates One UI execution requests into native Android system settings, audio manager calls, or built-in replacement pickers:

| Action Feature | Status | How It Works Under the Hood |
| :--- | :---: | :--- |
| **Sound Mode & Volume (`Sound`, `Vibrate`, `Mute`)** | <img src="assets/badges/status-working.svg" alt="Working" /> | Replaced Samsung's external Settings activity with a dedicated local configuration screen and execution handler. Applies `AudioManager` ringer mode changes alongside independent Ringtone, Notification, Media, and System volume percentages (with Do Not Disturb policy restore support on exit). |
| **Media Volume** | <img src="assets/badges/status-working.svg" alt="Working" /> | Dedicated local volume slider UI and execution handler maps your chosen percentage cleanly to Android's hardware `STREAM_MUSIC` index range. |
| **Do Not Disturb (DND)** | <img src="assets/badges/status-working.svg" alt="Working" /> | Creates and toggles automatic interruption rules through Android's standard `NotificationManager` Zen policy APIs once DND access is granted. |
| **Font Size** | <img src="assets/badges/status-working.svg" alt="Working" /> | Resolves the 7-step scaling array cleanly and writes your chosen scale directly to Android's standard `Settings.System.FONT_SCALE`, restoring the previous scale when the routine ends. |
| **Screen Zoom / Display Density** | <img src="assets/badges/status-working.svg" alt="Working" /> | Invokes Android's standard `WindowManager` display density interface for the active user to scale UI DPI up or down dynamically, and clears the override to restore default DPI on reversal. |
| **Screen Orientation / Auto-Rotate** | <img src="assets/badges/status-working.svg" alt="Working" /> | Modifies Android's `ACCELEROMETER_ROTATION` and `USER_ROTATION` settings when active and cleanly restores the prior rotation lock state when the routine finishes. |
| **Open an App / Open an App Pair** | <img src="assets/badges/status-working.svg" alt="Working" /> | Uses cached standard `PackageManager` launcher intents and multi-window launch flags to start apps or split-screen pairs smoothly. |
| **Change Lock Screen Shortcuts** | <img src="assets/badges/status-working.svg" alt="Working" /> | Opens the built-in shortcut app picker backed by standard installed-app query results. |
| **Change Wallpaper** | <img src="assets/badges/status-working.svg" alt="Working" /> | Applies Home and Lock screen images directly via Android's standard `WallpaperManager`. |
| **Wi-Fi Network Selection Picker** | <img src="assets/badges/status-working.svg" alt="Working" /> | Provides a clean standalone Wi-Fi selector UI displaying live `WifiManager` scan results alongside manual SSID entry. |
| **Color Correction / Grayscale** | <img src="assets/badges/status-working.svg" alt="Working" /> | Bridges color saturation requests to Android's standard Accessibility display daltonizer (`Settings.Secure`) once secure settings permission is granted via ADB. |
| **Screen Brightness & Screen Timeout** | <img src="assets/badges/status-working.svg" alt="Working" /> | Modifies standard `Settings.System` screen brightness and screen-off timeout duration via `WRITE_SETTINGS` permission. |
| **Notification / Quick Settings Shade Control** | <img src="assets/badges/status-working.svg" alt="Working" /> | Invokes standard Android status bar expansion/collapse actions where allowed by the host ROM. |

---

<div align="center">
  <img src="assets/badges/sec-extensions.svg" width="840" alt="Routines+, Widgets and Quick Settings Tile" />
</div>

- **Samsung Routines+ Companion Plugin** (<img src="assets/badges/status-working.svg" alt="Working" />): Ported and signed with the identical release key as **Modes & Routines** so both packages pass signature-level IPC verification. Enables extended triggers/actions such as **Touch Macro** playback and advanced routine integrations on non-Samsung phones.
- **Home Screen Widgets (All 8 Unlocked)** (<img src="assets/badges/status-working.svg" alt="Working" />): Samsung normally hides routine widgets from non-Samsung launchers. All 8 widget providers are enabled so you can place one-tap Mode/Routine shortcuts directly on any third-party launcher home screen.
- **Quick Settings Tile** (<img src="assets/badges/status-working.svg" alt="Working" />): Exposes a native Android Quick Settings tile so you can toggle Modes directly from your notification panel without opening the app.

---

<div align="center">
  <img src="assets/badges/sec-limitations.svg" width="840" alt="Unsupported Features and Exact Technical Reasons" />
</div>

Because this port runs **without root** on **non-Samsung Android firmware**, Android's OS security model and missing vendor hardware frameworks physically prevent certain actions from executing. Every non-working feature and the exact reason why is documented below:

| Feature | Category | Why It Cannot Work on Non-Root / Non-Samsung Android |
| :--- | :---: | :--- |
| **Close an App (Force-Stop Background Apps)** | <img src="assets/badges/status-os-blocked.svg" alt="OS Blocked" /> | Starting in **Android 14–16**, Android's process sandbox blocks any non-root third-party app from killing or force-stopping other apps' background processes. The required `FORCE_STOP_PACKAGES` and `KILL_ALL_BACKGROUND_PROCESSES` permissions are strictly `signature\|privileged` and can only be exercised by the ROM's built-in system apps, `adb shell`, or root. |
| **Turn Wi-Fi On / Off Automatically (Android 10+)** | <img src="assets/badges/status-os-blocked.svg" alt="OS Blocked" /> | Since **Android 10 (API 29)**, Google permanently restricted `WifiManager.setWifiEnabled()` for all apps targeting modern SDK levels. Programmatic Wi-Fi toggling requires `NETWORK_SETTINGS` (`signature\|privileged`), which non-system user apps cannot hold without root or device-owner status. |
| **Turn Bluetooth On / Off Automatically (Android 13+)** | <img src="assets/badges/status-os-blocked.svg" alt="OS Blocked" /> | Since **Android 13 (API 33)**, direct silent `BluetoothAdapter.enable()` / `disable()` toggles were locked behind `BLUETOOTH_PRIVILEGED` on modern Android builds. |
| **Mobile Data & Mobile Hotspot / Tethering Toggle** | <img src="assets/badges/status-os-blocked.svg" alt="OS Blocked" /> | Enabling or disabling cellular data (`MODIFY_PHONE_STATE`) and Wi-Fi Hotspot (`TETHER_PRIVILEGED`) requires carrier/platform system signatures that Android does not grant to sideloaded apps or via ADB. |
| **Force Dark Mode** | <img src="assets/badges/status-os-blocked.svg" alt="OS Blocked" /> | Changing system-wide `UiModeManager` night mode across Android requires `MODIFY_DAY_NIGHT_MODE`, a protected system-only permission on Android 14–16 (unless the host OEM explicitly exposes an unprivileged setting key). |
| **Always On Display (AOD), Edge Lighting & Lock Screen Clock Styles** | <img src="assets/badges/status-samsung-only.svg" alt="Samsung Only" /> | Directly binds to One UI `SystemUI` and Samsung display controller services. Third-party ROMs (OriginOS, HyperOS, ColorOS, Pixel UI) use their own lockscreen/AOD implementations that cannot be controlled by Samsung's package. |
| **Samsung DeX, Knox Secure Folder & S Pen Air Actions** | <img src="assets/badges/status-samsung-only.svg" alt="Samsung Only" /> | Rely on proprietary Samsung kernel drivers, Knox Trusted Execution Environment (TEE) hardware keys, and Wacom/S Pen digitizer HALs absent on non-Samsung devices. |
| **Samsung Account Cloud Sync, Bixby & Smart Suggestions AI Search** | <img src="assets/badges/status-samsung-only.svg" alt="Samsung Only" /> | Require Galaxy system services (`Samsung Experience Service`, `Bixby`, `Smart Suggestions`) and privileged cross-app content providers not present outside One UI ROMs. |

---

<div align="center">
  <img src="assets/badges/sec-install.svg" width="840" alt="Installation, OEM Background Setup and Build Pipeline" />
</div>

### 1. Install the Ported APKs
Download both release archives from [`ported_zips/`](ported_zips):
1. Extract and install [`ported_zips/Samsung_Modes_and_Routines.zip`](ported_zips/Samsung_Modes_and_Routines.zip) (`Samsung_Modes_and_Routines_Ported.apk`)
2. Extract and install [`ported_zips/Samsung_Routines_Plus.zip`](ported_zips/Samsung_Routines_Plus.zip) (`Samsung_Routines_Plus_Ported.apk`)

### 2. Grant Runtime & Background Permissions
Open **Modes & Routines** once and allow Location (`Allow all the time` for Place triggers), Usage Access (for `App opened` & `Game is being played`), Do Not Disturb access, Notification Access (if using notification triggers), Modify System Settings, and Display Over Other Apps.

To maximize reliability across Chinese and stock OEM ROMs (**Vivo OriginOS / FuntouchOS, Xiaomi HyperOS, OPPO / OnePlus ColorOS / OxygenOS, Pixel / AOSP**):
- Set **Battery** to **Unrestricted** / **High background power usage** (disable OEM battery optimization).
- Enable **Autostart / Auto-launch** in App Info (required on OriginOS, ColorOS, and HyperOS).
- Lock **Modes & Routines** in Recents so aggressive RAM cleaners do not kill active listeners.

### 3. Optional 1-Click ADB Permission Helper (No Root)
Connect your phone with USB Debugging enabled and run [`grant_routines_permissions_vivo.bat`](grant_routines_permissions_vivo.bat) (works on any Android phone over ADB, not just Vivo). This grants `WRITE_SECURE_SETTINGS` (for Rotation, Color Correction, Display Density), `PACKAGE_USAGE_STATS`, `DUMP`, and whitelists the app from Android Doze standby.

### 4. Repository Structure & Rebuilding From Source
- [`scripts/`](scripts) — Static dependency analyzer, binary manifest/AXML patcher, One UI shim & bridge generator, Modes & Routines smali/UI patcher, selective DEX builder (`port_turbo.py`), and ZIP verifier (`audit_zips.py`).
- [`shims/`](shims) — Exported reference Java shims and Android runtime compatibility implementations.
- [`live_tests/`](live_tests) — Automated ADB UI Automator probe and end-to-end trigger/action test suites.
- [`docs/`](docs) — Detailed architecture notes and non-root platform documentation.
- [`00_MASTER_INSTALL_GUIDE.txt`](00_MASTER_INSTALL_GUIDE.txt) — Quick offline installation reference.

To rebuild from raw base APKs placed in `raw_apks/`, supply your signing keystore via environment variables:

```powershell
$env:PORT_KEYSTORE_PATH = "scripts\your_release.jks"
$env:PORT_KEYSTORE_PASS = "<your-keystore-password>"
$env:PORT_KEYSTORE_ALIAS = "samsungport"

python -u scripts\generate_shims.py
python -u scripts\port_turbo.py --force Samsung_Modes_and_Routines Samsung_Routines_Plus
```
