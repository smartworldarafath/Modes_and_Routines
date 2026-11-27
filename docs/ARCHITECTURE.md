# Architecture Overview

## 1. Selective DEX Rewriting Pipeline (`scripts/port_turbo.py`)
Rather than rebuilding every unchanged AndroidX/Compose class in multi-DEX APKs:
1. `scripts/DirtyClassFinder.java` scans all `classes*.dex` in the APK using `dexlib2` against `work/dirty_targets.txt` (`M:`, `C:`, `F:`) plus `routines_patcher.ROUTINES_EXTRA_TARGETS`.
2. Only DEX files with dirty classes are baksmalied selectively (just the dirty class descriptors).
3. All Samsung API calls/fields on AOSP classes (e.g. `View.semSetRoundedCorners`, `UserHandle.semGetMyUserId`, `ActivityManager.semForceStopPackage`, `PackageManager.semGetActivityIconForIconTray`) are rewritten to static calls on `port.samsung.SemBridge`.
4. `scripts/routines_patcher.py` applies Routines-specific smali and binary XML patches (`res/wwh.xml`, `assets/provide_contract_items.xml`).
5. Prebuilt universal shim `classes.dex` (`work/shim_dex_out/classes.dex`) and Routines extra DEX (`work/routines_extra_dex/classes.dex`) are appended cleanly, followed by 4KB `zipalign` and v1+v2+v3 `apksigner`.

## 2. Universal One UI 8.5 Shim Layer (`scripts/generate_shims.py`)
- **`SemFloatingFeature`**: Preloaded with 314 real Galaxy S23 One UI 8.5 feature flags.
- **`RoutinesCompat` (`shims/port/samsung/RoutinesCompat.java`)**:
  - `getSystemService` bridge returning `SemLocationManager`, `SemEventDelegationManager`, `SemStatusBarManager`, `SemExecutableManager`, `SemDesktopModeManager`, `SemWifiManager`, etc.
  - One UI `26.0dp` rounded corners (`setRoundedCornersCompat`, `getRoundedCornersCompat`) using `ViewOutlineProvider` + `clipToOutline` (supports masks `0, 1, 2, 3, 4, 5, 8, 10, 12, 15` and `Pair` insets).
  - Cached UI-thread `PackageManager` icon/intent helpers (`getApplicationIconCached`, `getActivityIconCached`, `queryIntentActivitiesCached`) and `Settings.Secure` caching (`high_text_contrast_enabled`).
- **`SemExecutableManager$ShortcutQuery`**: Compiles the reflection-resolved inner class and `setQueryFlags` / `getShortcuts` contract to eliminate repeated `ClassNotFoundException` throws during ViewHolder binding.

## 3. Search Performance & UI Fixes (`scripts/routines_patcher.py`)
- `ps/a.smali`: Sets `DiffUtil.calculateDiff(..., detectMoves=false)` to keep Search list diffs linear during rapid typing.
- `ss/n.smali` & `ss/t.smali`: Guards `announceForAccessibility` calls inside `onBindViewHolder` so invisible (`GONE`) NEW badges never spam Accessibility IPC across bound search items.
- Stripped `assets/dexopt/baseline.prof*` on rebuild to force fresh ART compilation aligned with patched DEXes.
