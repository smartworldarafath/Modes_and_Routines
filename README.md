# Samsung Modes & Routines + Routines+ Port for Non-Samsung Android (Vivo / OriginOS 6)

Standalone engineering port of **Samsung Modes & Routines (`v5.0.03.22`)** and **Routines+ (`v1.1.23`)** extracted from Samsung One UI 8.5 (Android 16) and adapted to run cleanly on non-Samsung Android devices (tested live on **Vivo X90 Pro / OriginOS 6 / Android 16**).

## Key Engineering Highlights

- **Universal One UI 8.5 Shim Layer (`scripts/generate_shims.py`)**:
  - Compiles **410+ Samsung framework stub & runtime classes** (`SemFloatingFeature` preloaded with 314 real Galaxy S23 One UI 8.5 flags, `SemSystemProperties`, `SemExecutableManager$ShortcutQuery`, `SemLocationManager`, `SemEventDelegationManager`, `SemStatusBarManager`, `SemGameManager`, etc.).
  - Generates **`port.samsung.SemBridge`** to redirect **428 AOSP `sem*` methods** and **17 `sem*` fields** cleanly to standard Android equivalents or runtime shims with zero unresolved references.
  - Implements One UI **`26dp` Rounded Corners** (`sesl_rounded_corner_radius`) on grouped cards (`semSetRoundedCorners` / `semGetRoundedCorners`) via dynamic `ViewOutlineProvider` outline clipping.
  - Adds **`RoutinesCompat`** short-TTL / LRU caching for UI-thread `PackageManager` icon/intent queries and `Settings.Secure` lookups, paired with `ps/a` `DiffUtil` and ViewHolder accessibility patches in `scripts/routines_patcher.py`.
- **Binary Manifest & Resource Patcher (`scripts/axml_patcher.py`, `scripts/routines_patcher.py`)**:
  - Strips `sharedUserId` and Samsung-only `<uses-library>` entries, adjusts `minSdkVersion`, fixes Android 14+ foreground service types, and wires custom action configuration UIs (`SoundModeVolumeActivity`, `MediaVolumeActivity`, `PickWifiNetworkActivity`).
- **Selective DEX Build Pipeline (`scripts/port_turbo.py`, `scripts/DirtyClassFinder.java`)**:
  - Rewrites only DEX classes referencing Samsung APIs and repacks APK DEXes cleanly.
- **Unified Local Release Archives**:
  - `ported_zips/Samsung_Modes_and_Routines.zip` and `ported_zips/Samsung_Routines_Plus.zip` are pre-aligned and signed with the same certificate so Modes & Routines communicates seamlessly with Routines+.

## Quick Install (Vivo / Non-Root Android 12-16)

1. Extract and install both APKs from [`ported_zips/`](ported_zips):
   - `ported_zips/Samsung_Modes_and_Routines.zip` -> `Samsung_Modes_and_Routines_Ported.apk`
   - `ported_zips/Samsung_Routines_Plus.zip` -> `Samsung_Routines_Plus_Ported.apk`
2. Enable background reliability on OriginOS / FuntouchOS:
   - **Settings -> Apps -> Modes and Routines -> Battery**: set to Unrestricted / High background power usage
   - Enable **Autostart** and lock the app in Recents
3. Connect the phone over ADB with USB Debugging enabled and run:
   ```bat
   grant_routines_permissions_vivo.bat
   ```
   This grants runtime/appops permissions (`WRITE_SECURE_SETTINGS`, `PACKAGE_USAGE_STATS`, `SYSTEM_ALERT_WINDOW`, Doze whitelist, etc.) without root.

## Non-Root Android 16 Platform Boundaries

Features backed by standard Android APIs (Battery/Charging triggers, Time/Period, App Opened, Game Playing via UsageStats, Notification Received via Listener, Incoming Call, Volume/Ringer/Mute, DND, Font Scale, Display Density, Auto-Rotate, Wallpaper, Open App, Sound mode & volume, Routines+, Widgets, QS Tile) work on non-rooted Android 16.

Actions strictly gated by `signature|privileged` system permissions on non-Samsung/non-root Android 14-16 OS (killing third-party background processes via `FORCE_STOP_PACKAGES`, toggling system Wi-Fi on Android 10+, Bluetooth on Android 13+, Mobile Data / Hotspot, or `MODIFY_DAY_NIGHT_MODE`) remain enforced by Android's OS security sandbox.

## Rebuilding From Source

Place raw Samsung base APKs in `raw_apks/` and your signing keystore credentials in environment variables:

```powershell
$env:PORT_KEYSTORE_PATH = "scripts\your_release.jks"
$env:PORT_KEYSTORE_PASS = "<your-keystore-password>"
$env:PORT_KEYSTORE_ALIAS = "samsungport"

python -u scripts\generate_shims.py
python -u scripts\port_turbo.py --force Samsung_Modes_and_Routines Samsung_Routines_Plus
```

See [00_MASTER_INSTALL_GUIDE.txt](00_MASTER_INSTALL_GUIDE.txt) and [live_tests/](live_tests/) for end-to-end ADB UI verification suites.
