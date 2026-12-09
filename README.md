<div align="center">

<img src="assets/app_icon.png" width="112" alt="Samsung Modes & Routines" />

<h1>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/badges/title-dark.svg" />
    <img src="assets/badges/title-light.svg" alt="Samsung Modes & Routines" />
  </picture>
</h1>

<a href="#overview"><img src="assets/badges/badge-oneui9.svg" alt="One UI 9 Port" /></a>
<a href="#compatibility-matrix"><img src="assets/badges/badge-android.svg" alt="Android 12 to 16+" /></a>
<a href="#setup-and-permissions"><img src="assets/badges/badge-noroot.svg" alt="Root Not Required" /></a>
<a href="#how-every-feature-works"><img src="assets/badges/badge-universal.svg" alt="All Non-Samsung Android Devices" /></a>
<a href="#routines-extensions-and-widgets"><img src="assets/badges/badge-routinesplus.svg" alt="Routines+ Included" /></a>

<p align="center">
  <a href="https://github.com/smartworldarafath/Modes_and_Routines/releases"><img src="https://img.shields.io/github/downloads/smartworldarafath/Modes_and_Routines/total?style=for-the-badge&logo=github&color=0ea5e9&label=Downloads" alt="Total Downloads" /></a>
  <a href="https://github.com/smartworldarafath/Modes_and_Routines/graphs/traffic"><img src="https://raw.githubusercontent.com/smartworldarafath/smartworldarafath/main/assets/visits/Modes_and_Routines.svg" alt="Total Visits" /></a>
  <a href="https://github.com/smartworldarafath/Modes_and_Routines/watchers"><img src="https://img.shields.io/github/watchers/smartworldarafath/Modes_and_Routines?style=for-the-badge&logo=github&color=10b981&label=Watching" alt="Watching" /></a>
</p>

</div>

<br />

<img src="assets/banner-showcase.png" alt="Samsung Modes & Routines One UI 9 interface showcase" width="100%" />

<br />

<div align="center">

### 🛠️ Languages & Tech Stack

<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/smartworldarafath/smartworldarafath/main/assets/readme/dark/pill-python.svg" />
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/smartworldarafath/smartworldarafath/main/assets/readme/light/pill-python.svg" />
    <img src="https://raw.githubusercontent.com/smartworldarafath/smartworldarafath/main/assets/readme/dark/pill-python.svg" alt="Python" />
  </picture>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/smartworldarafath/smartworldarafath/main/assets/readme/dark/pill-java.svg" />
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/smartworldarafath/smartworldarafath/main/assets/readme/light/pill-java.svg" />
    <img src="https://raw.githubusercontent.com/smartworldarafath/smartworldarafath/main/assets/readme/dark/pill-java.svg" alt="Java" />
  </picture>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/smartworldarafath/smartworldarafath/main/assets/readme/dark/pill-powershell.svg" />
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/smartworldarafath/smartworldarafath/main/assets/readme/light/pill-powershell.svg" />
    <img src="https://raw.githubusercontent.com/smartworldarafath/smartworldarafath/main/assets/readme/dark/pill-powershell.svg" alt="PowerShell" />
  </picture>
</p>

</div>

## Overview

**Samsung Modes & Routines** is ported from **Samsung One UI 9** and optimized to run on **all non-Samsung Android devices** running **Android 12 through Android 16+** without requiring root access.

Samsung's stock automation app relies heavily on Galaxy-only framework services, system-signed permissions, and Samsung account hooks that crash immediately on Pixel, Vivo, OriginOS, Xiaomi HyperOS, Oppo ColorOS, Nothing OS, OnePlus OxygenOS, and custom AOSP ROMs. This port replaces those missing platform hooks with pure standard Android equivalents inside a self-contained compatibility layer, preserves the **One UI 9** interface geometry (`26dp` rounded card corners across `If` and `Then` pickers, smooth instant search filtering, and live status bars), and unlocks **Routines+**, **Quick Settings Tiles**, and **Home Screen Widgets** for universal devices.

<br />

<img src="assets/banner-overview.png" alt="Modes & Routines overview with If triggers and Then actions" width="100%" />

---

## Highlights

<table>
<tr>
<td width="33%" valign="top">

### Condition Engine
- Time, alarm, calendar, and sleep schedule triggers
- Foreground app launch and exit detection via Usage Access
- Battery level, charging state, and power-saving state monitors
- Wi-Fi SSID, connection state, Bluetooth, NFC, and GPS geofencing
- Multi-condition `If` stacking with zero Samsung framework crashes

</td>
<td width="33%" valign="top">

### Action Automation
- Independent Media, Ring, Notification, and Alarm volume control
- Adaptive display brightness, screen timeout, and auto-rotate switching
- Full Do Not Disturb policy management and custom allow-lists
- App launching, media playback commands, and split-screen flows
- Spoken notifications, Edge-style pop-ups, and system Accessibility actions

</td>
<td width="33%" valign="top">

### One UI 9 & Extensions
- Native **One UI 9** `26dp` rounded box styling in `If` and `Then` sheets
- Smooth non-freezing live search with in-memory package icon caching
- **Routines+** touch macros, hardware button combos, and quick controls
- Interactive **Home Screen Widgets** and Quick Settings tile toggles
- Clean local storage and exportable routine definitions without cloud lock-in

</td>
</tr>
</table>

---

## Status Legend

| Badge | Meaning |
| :--- | :--- |
| <img src="assets/badges/status-working.svg" alt="Working" /> | Works reliably on standard non-root Android 12–16+ devices once required runtime permissions are granted. |
| <img src="assets/badges/status-os-blocked.svg" alt="OS Limited" /> | Restricted by modern AOSP / Android 10–16 security rules for third-party non-privileged apps (root or ADB/system privilege needed). |
| <img src="assets/badges/status-samsung-only.svg" alt="Samsung HW" /> | Depends on closed Samsung Galaxy firmware, proprietary vendor services, or Samsung hardware accessories unavailable elsewhere. |

---

## How Every Feature Works

### `If` Condition Engine (Triggers)

Each `If` trigger listens for standard Android system broadcasts or polls lightweight OS managers locally without needing Samsung system privileges:

| Category | Trigger | Status | How It Works on Non-Samsung Android |
| :--- | :--- | :---: | :--- |
| **Time & Schedule** | Specific time, Time period, Sleeping, Wake up | <img src="assets/badges/status-working.svg" alt="Working" /> | Uses standard `AlarmManager` exact alarms and time-window schedulers to start and reverse routines automatically. |
| **App Activity** | App opened, App closed | <img src="assets/badges/status-working.svg" alt="Working" /> | Monitors foreground package changes through Android **Usage Access** and local Accessibility window-state events with cached app icon lookups so scrolling and searching stay fluid. |
| **Battery & Power** | Battery level threshold, Charging status, Fast charging | <img src="assets/badges/status-working.svg" alt="Working" /> | Reads live battery percentage, plug type (AC, USB, wireless), and thermal/power broadcasts directly from the Android battery sticky intent. |
| **Connections** | Wi-Fi network connected, Wi-Fi strength, Bluetooth device, NFC tag, Airplane mode | <img src="assets/badges/status-working.svg" alt="Working" /> | Subscribes to standard `ConnectivityManager` callbacks, bonded Bluetooth profile state broadcasts, and foreground/background NFC intent dispatchers. |
| **Location & Movement** | Arriving at or leaving a Place | <img src="assets/badges/status-working.svg" alt="Working" /> | Maps One UI geofence requests directly onto Google Play Services / Android Location Fused APIs (`LocationManager` + Geofencing fallback) with background location permission. |
| **Notifications & Calls** | Notification received (app / keyword filter), Incoming call | <img src="assets/badges/status-working.svg" alt="Working" /> | Uses standard Android **Notification Listener** access and `TelephonyCallback` / call state observers to match sender apps or keywords and trigger actions immediately. |
| **Manual & Mode State** | Start manually, Mode active | <img src="assets/badges/status-working.svg" alt="Working" /> | Triggers directly on user tap, Home Screen Widget press, Quick Settings tile toggle, or activation of another local Mode card. |

---

### `Then` Action Engine (Execution)

When a routine's `If` conditions match, the execution engine dispatches standard Android APIs cleanly and restores previous states automatically when the routine ends:

| Category | Action | Status | How It Works on Non-Samsung Android |
| :--- | :--- | :---: | :--- |
| **Sounds & Vibration** | Sound mode (Sound / Vibrate / Mute), Ring, Media, Notification, Alarm & System volumes | <img src="assets/badges/status-working.svg" alt="Working" /> | Drives Android `AudioManager` stream levels and ringer mode APIs directly while storing the prior baseline to revert cleanly on exit. |
| **Display & Layout** | Brightness level, Screen timeout, Auto-rotate / Portrait / Landscape, Navigation bar hints | <img src="assets/badges/status-working.svg" alt="Working" /> | Updates standard `Settings.System` display keys after **Modify system settings** permission is granted by the user. |
| **Notifications & Focus** | Do Not Disturb, Custom Focus exceptions, Beep once, Vibration alert, Spoken Text-to-Speech | <img src="assets/badges/status-working.svg" alt="Working" /> | Controls `NotificationManager` interruption filters via **Do Not Disturb Access** and feeds voice alerts through Android's installed TTS engine. |
| **Apps & Playback** | Open app, Launch app pair, Play/Pause/Skip media | <img src="assets/badges/status-working.svg" alt="Working" /> | Resolves launch intents through an in-memory cached package resolver and sends media transport key events via `AudioManager` / `MediaSession`. |
| **System Navigation** | Home, Back, Recents, Take screenshot, Open Quick Panel | <img src="assets/badges/status-working.svg" alt="Working" /> | Dispatched natively via Android's **Accessibility Service** global actions on Android 12–16+ without needing root. |
| **Wait & Sequencing** | Wait before next action, Confirm before next action | <img src="assets/badges/status-working.svg" alt="Working" /> | Runs asynchronously in the local routine foreground service using non-blocking timers and interactive notification prompts. |

---

### Routines+, Extensions and Widgets

**Routines+** (Samsung's Good Lock automation module) and companion surfaces are integrated directly into this release so users do not need the Samsung Galaxy Store or Good Lock container:

- **Touch Macros**: Records and replays coordinate tap/swipe sequences on screen through the standard Android Accessibility gesture API (`dispatchGesture`), allowing multi-step UI automation inside third-party apps.
- **Button Actions**: Intercepts hardware volume key patterns (press & hold, double press) inside Accessibility key filters to trigger any routine cleanly.
- **Quick Controls & Widgets**: Full One UI-styled 1x1, 2x2, and multi-routine Home Screen widgets render properly on stock OEM launchers (Pixel Launcher, OriginOS, HyperOS, Nova, Lawnchair) with synced toggle state.
- **Quick Settings Tiles**: System Quick Settings tile exposes one-tap access to Modes or quick routine triggers directly from the notification shade.
- **Instant Live Search & Smooth Scrolling**: The `If` and `Then` pickers pre-cache resolved app labels and icons so typing queries inside picker search bars never stalls the UI thread.

---

## Why Some Features Do Not Work on Non-Samsung Android

This port aims for full honesty: **no app running without root or Samsung system firmware can bypass hard Android OS sandbox boundaries or emulate closed Galaxy hardware.** Features that fail or only partially open fall into two exact categories:

### 1. Restricted by Modern Android OS Security Rules (Android 10–16+ Non-Root)

| Feature | Status | Why Android Blocks It Without Root / System Signature |
| :--- | :---: | :--- |
| **Close an app** | <img src="assets/badges/status-os-blocked.svg" alt="OS Limited" /> | The app picker opens and displays installed apps, and the engine requests standard background process termination. However, starting with **Android 14–16+**, the OS restricts third-party apps from force-stopping other apps' cached or background processes (`FORCE_STOP_PACKAGES` / `KILL_ALL_BACKGROUND_PROCESSES` are `signature|privileged` system permissions only). |
| **Wi-Fi On / Off Toggle** | <img src="assets/badges/status-os-blocked.svg" alt="OS Limited" /> | Since **Android 10 (API 29)**, `WifiManager.setWifiEnabled()` silently returns `false` and is blocked by the OS for all standard user-installed apps. Reading Wi-Fi connection state (`If Wi-Fi connected`) works, but silently toggling the radio off/on requires privileged system access. |
| **Bluetooth On / Off Toggle** | <img src="assets/badges/status-os-blocked.svg" alt="OS Limited" /> | Starting on **Android 13 (API 33)**, `BluetoothAdapter.enable()` / `disable()` was removed for third-party non-privileged apps. Detecting bonded Bluetooth devices (`If Bluetooth device`) works normally. |
| **Mobile Data & Portable Hotspot** | <img src="assets/badges/status-os-blocked.svg" alt="OS Limited" /> | Toggling cellular radios (`MODIFY_PHONE_STATE`) and soft-AP tethering (`TETHER_PRIVILEGED`) are locked exclusively to carrier/system-signed telephony apps across all AOSP builds. |
| **Force Dark Mode & Secure System Toggles** | <img src="assets/badges/status-os-blocked.svg" alt="OS Limited" /> | Writing global `Settings.Secure` flags (System Dark Theme override, Location GPS master switch, Airplane Mode, Power Saving mode) requires `WRITE_SECURE_SETTINGS` (unavailable at runtime unless manually granted via ADB) or system-level signature privileges. |

---

### 2. Exclusive to Samsung Hardware & Proprietary One UI Services

| Feature | Status | Why It Cannot Function Outside Galaxy Firmware |
| :--- | :---: | :--- |
| **Galaxy Buds, Watch & S Pen Actions** | <img src="assets/badges/status-samsung-only.svg" alt="Samsung HW" /> | Ambient Sound / ANC switching, Watch Theater mode, and S Pen Air Actions communicate through closed Samsung accessory services, proprietary BLE GATT extensions, and Samsung Wacom digitizer kernel drivers not present on non-Samsung phones. |
| **Edge Lighting & Galaxy AOD Styles** | <img src="assets/badges/status-samsung-only.svg" alt="Samsung HW" /> | Samsung Edge Lighting effects and Always-On Display clock/widget styles are rendered inside Samsung's customized `SystemUI` and `AOD_Service` packages; third-party OEM launchers and lock screens (Pixel, OriginOS, HyperOS) do not expose compatible overlay hooks. |
| **Bixby Commands & Good Lock MultiStar** | <img src="assets/badges/status-samsung-only.svg" alt="Samsung HW" /> | Voice macros and system multi-window hooks dispatch intents to Samsung's Bixby Voice service and proprietary One UI WindowManager extensions that do not exist on standard Android devices. |
| **SmartThings Local Hub & Samsung Cloud** | <img src="assets/badges/status-samsung-only.svg" alt="Samsung HW" /> | Automated backup, cross-device routine continuation, and native device-to-device control rely on Samsung Account system authenticators and One UI Continuity daemons stripped from non-Samsung ROMs. |
| **Game Booster & Proprietary Camera Modes** | <img src="assets/badges/status-samsung-only.svg" alt="Samsung HW" /> | Per-game thermal/FPS tuning and Galaxy camera hardware switches hook Samsung vendor HAL properties absent on Snapdragon/Dimensity/Tensor reference ROMs from other OEMs. |

---

## Setup and Permissions

1. **Install the APK**: Sideload the built `Modes & Routines` universal APK on any Android 12–16+ device. No root, Magisk module, or LSPosed installation is needed.
2. **Grant Core Permissions on First Launch**:
   - **Usage Access** *(Settings -> Apps -> Special access -> Usage access)*: Required for `App opened` / `App closed` triggers.
   - **Modify System Settings**: Required for Brightness, Screen Timeout, and Auto-Rotate actions.
   - **Do Not Disturb Access**: Required for Sound Mode, Mute, and Focus Mode actions.
   - **Accessibility Service** *(Optional but recommended)*: Enables Global Navigation actions (`Back`, `Home`, `Take screenshot`), **Routines+ Touch Macros**, and hardware button triggers.
   - **Notifications & Notification Listener**: Required for notification-keyword triggers and spoken alerts.
3. **Disable Battery Optimization on Strict OEM ROMs**:
   - **OriginOS / Funtouch OS (Vivo)**: *App Info -> Battery -> High background power consumption -> Allow*, and enable **Autostart**.
   - **HyperOS / MIUI (Xiaomi / Poco)**: *App Info -> Battery saver -> No restrictions*, and enable **Autostart**.
   - **ColorOS / OxygenOS / Realme UI**: *Battery usage -> Allow background activity*, and lock the card in Recents if your ROM aggressively kills background services.
4. *(Optional ADB Unlock for Advanced Toggles)*: Users who want system-level `Dark mode` or `Location` toggles without root can grant `WRITE_SECURE_SETTINGS` once over USB debugging:
   ```bash
   adb shell pm grant com.samsung.android.app.routines android.permission.WRITE_SECURE_SETTINGS
   ```

---

## Project Layout

```text
samsung-apps-port/
├── assets/
│   ├── app_icon.png              # Extracted One UI 9 squircle launcher icon
│   ├── banner-showcase.png       # 3-screen One UI 9 visual showcase banner
│   ├── banner-overview.png       # Feature overview banner
│   └── badges/                   # One UI / Glass UI animated SVGs with embedded Samsung fonts
├── scripts/
│   ├── port_turbo.py             # Universal APK decompile, patch, rebuild & signing pipeline
│   ├── routines_patcher.py       # One UI 9 bytecode fixes, DiffUtil / search stability & shims
│   ├── generate_shims.py         # Android compatibility layer & One UI rounded-corner styling
│   ├── analyze_routines.py       # Trigger/action diagnostic & class reference analyzer
│   └── ...                       # Auxiliary signing & device testing utilities
└── work/                         # Local decompiled workspace (ignored by Git)
```
