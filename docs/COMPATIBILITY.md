# Non-Root Android 16 (Vivo / OriginOS 6) Compatibility Matrix

Tested live on **Vivo X90 Pro (`V2219`, Android 16 / OriginOS 6, `1080x2400`)** with `Samsung Modes & Routines v5.0.03.22` and `Samsung Routines+ v1.1.23` (no root required).

## Verified Working Triggers (`If`)
- **Time / Time period**: Specific time & schedule triggers fire reliably.
- **Battery level / Charging status**: Backed by `ACTION_BATTERY_CHANGED` -> `SEC_BATTERY_EVENT` compatibility translation in `RoutinesCompat`.
- **App opened**: Backed by `AppWatcherRuntime` polling `UsageStatsManager.queryEvents()` (`PACKAGE_USAGE_STATS`).
- **Game is being played**: Detects games via Vivo/Android category metadata (`SemGameManager` -> `RoutinesCompat.isGamePackage`).
- **Notification received**: Uses standard Android `NotificationListenerService`.
- **Incoming call**: Uses standard `TelephonyCallback` / `PhoneStateListener`.
- **Place / Location**: Backed by `GeofenceRuntime` (`SemLocationManager` -> Android `LocationManager`).

## Verified Working Actions (`Then`)
- **Open an app / App pair**: Standard launcher intent & split-screen flow.
- **Sound mode and volume**: Custom `SoundModeVolumeActivity` + `SoundVolumeActionHandler` (Sound / Vibrate / Mute with per-stream volume sliders & `NotificationManager` DND restore).
- **Media volume**: Custom `MediaVolumeActivity` + `SoundVolumeActionHandler`.
- **Do Not Disturb**: Supported via `NotificationManager` policy access.
- **Font size**: Executes via `Settings.System.FONT_SCALE` (`en/d.m` + `entryvalues_7_step_font_size` resource fix).
- **Screen zoom / Display density**: Executes via `WindowManagerGlobal.getWindowManagerService()` (`z2/e.a` -> `applyForcedDisplayDensityCompat`).
- **Screen orientation**: Forward + reverse via `Settings.System.ACCELEROMETER_ROTATION` / `USER_ROTATION` (`ln/b.l`).
- **Change Lock screen shortcuts**, **Wallpaper**, **Modes**, **Quick Settings Tile (`LifestyleModeTile`)**, **All 8 Home Screen Widgets**, **Routines+ Touch Macro**.

## OS-Enforced Non-Root Android 16 Limits
The following actions require `signature|privileged` system permissions (`root` or Samsung platform signing) and are enforced by Android 14-16 itself on any non-system app:
- **Close an app (`FORCE_STOP_PACKAGES` / killing third-party background processes)**: Standard third-party apps cannot force-stop other running apps without root/ADB.
- **System Dark Mode force (`MODIFY_DAY_NIGHT_MODE`)**, **Hotspot / Tethering (`TETHER_PRIVILEGED`)**, **Mobile Data**, **Wi-Fi toggle on Android 10+ (`NETWORK_SETTINGS`)**, and **Bluetooth toggle on Android 13+ (`BLUETOOTH_PRIVILEGED`)**.
