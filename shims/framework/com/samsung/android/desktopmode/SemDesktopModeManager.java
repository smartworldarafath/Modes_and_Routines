package com.samsung.android.desktopmode;

public class SemDesktopModeManager {
    public static java.lang.String LAUNCHER_PACKAGE = "com.sec.android.app.desktoplauncher";
    public static java.lang.String TAG = "SemDesktopModeManager";
    public static java.lang.String UI_SERVICE_PACKAGE = "com.sec.android.desktopmode.uiservice";
    public java.util.Map mBlockers = null;
    public java.util.Map mDesktopModeListeners = null;
    public java.lang.Object mService = null;
    public static java.lang.Object sLock = null;
    public SemDesktopModeManager() {  }
    public static boolean isDesktopDockConnected() { return false; }
    public static boolean isDesktopMode() { return false; }
    public void forceSetHdmiSettings(boolean a0) {  }
    public com.samsung.android.desktopmode.SemDesktopModeState getDesktopModeState() { return new SemDesktopModeState(); }
    public boolean isAllowed() { return false; }
    public boolean isDeviceConnected() { return false; }
    public void onSecuredAppLaunched(android.os.IBinder a0, java.lang.String a1) {  }
    public void registerListener(com.samsung.android.desktopmode.SemDesktopModeManager.DesktopModeListener a0) {  }
    public android.os.Bundle sendMessage(android.os.Bundle a0) { return null; }
    public void unregisterListener(com.samsung.android.desktopmode.SemDesktopModeManager.DesktopModeListener a0) {  }
    public static interface DesktopModeListener {
        void onDesktopModeStateChanged(com.samsung.android.desktopmode.SemDesktopModeState a0);
    }
}
