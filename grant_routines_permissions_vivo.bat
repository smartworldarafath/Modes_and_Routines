@echo off
title Samsung Modes ^& Routines - Vivo Full Permission Unlocker (ADB)
echo ========================================================================
echo   Samsung Modes ^& Routines - Vivo Optional Extra Permissions Unlocker
echo ========================================================================
echo.
echo Connect your Vivo phone via USB with USB Debugging enabled,
echo and make sure Samsung_Modes_and_Routines_Ported.apk is already installed.
echo.
pause
echo Checking connected ADB devices...
adb devices
echo.
echo Granting extra system permissions to Samsung Modes ^& Routines...
adb shell pm grant com.samsung.android.app.routines android.permission.WRITE_SECURE_SETTINGS
adb shell pm grant com.samsung.android.app.routines android.permission.PACKAGE_USAGE_STATS
adb shell pm grant com.samsung.android.app.routines android.permission.DUMP
adb shell pm grant com.samsung.android.app.routines android.permission.POST_NOTIFICATIONS
adb shell pm grant com.samsung.android.app.routines android.permission.ACCESS_FINE_LOCATION
adb shell pm grant com.samsung.android.app.routines android.permission.ACCESS_BACKGROUND_LOCATION
adb shell pm grant com.samsung.android.app.routines android.permission.READ_PHONE_STATE
adb shell pm grant com.samsung.android.app.routines android.permission.READ_CONTACTS
adb shell pm grant com.samsung.android.app.routines android.permission.READ_CALL_LOG
adb shell cmd notification allow_dnd com.samsung.android.app.routines
adb shell cmd notification allow_listener com.samsung.android.app.routines/com.samsung.android.app.routines.preloadproviders.common.notification.PreloadNotificationListenerService
adb shell appops set com.samsung.android.app.routines SYSTEM_ALERT_WINDOW allow
adb shell appops set com.samsung.android.app.routines WRITE_SETTINGS allow
adb shell appops set com.samsung.android.app.routines GET_USAGE_STATS allow
adb shell appops set com.samsung.android.app.routines SCHEDULE_EXACT_ALARM allow
adb shell dumpsys deviceidle whitelist +com.samsung.android.app.routines
echo.
echo Granting extra permissions to Samsung Routines+ (if installed)...
adb shell pm grant com.samsung.android.app.routineplus android.permission.WRITE_SECURE_SETTINGS 2>nul
adb shell pm grant com.samsung.android.app.routineplus android.permission.RECORD_AUDIO 2>nul
adb shell pm grant com.samsung.android.app.routineplus android.permission.READ_PHONE_STATE 2>nul
adb shell appops set com.samsung.android.app.routineplus SYSTEM_ALERT_WINDOW allow 2>nul
adb shell dumpsys deviceidle whitelist +com.samsung.android.app.routineplus 2>nul
echo.
echo Granting extra permissions to Samsung One Hand Operation+ (if installed)...
adb shell pm grant com.samsung.android.sidegesturepad android.permission.WRITE_SECURE_SETTINGS 2>nul
adb shell appops set com.samsung.android.sidegesturepad SYSTEM_ALERT_WINDOW allow 2>nul
adb shell dumpsys deviceidle whitelist +com.samsung.android.sidegesturepad 2>nul
echo.
echo ========================================================================
echo DONE! Modes ^& Routines is now whitelisted from Vivo battery killer
echo and has WRITE_SECURE_SETTINGS + Usage Stats + Overlay enabled!
echo ========================================================================
pause
