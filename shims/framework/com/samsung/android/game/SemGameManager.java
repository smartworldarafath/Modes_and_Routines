package com.samsung.android.game;

public class SemGameManager {
    public static int FPS_PARAM_MAX = 0x78;
    public static int FPS_PARAM_MIN = 0x1;
    public static java.lang.String TAG = "SemGameManager";
    public static int TRANSACT_CODE_GET_DFS = 0x464;
    public static int TUNE_PERFORMANCE_MODE_HIGH_PERFORMANCE = 0x1;
    public static int TUNE_PERFORMANCE_MODE_NORMAL_PERFORMANCE = 0x0;
    public static int TUNE_PERFORMANCE_MODE_SAVE_POWER = 0xffffffff;
    public java.lang.Object mService = null;
    public SemGameManager() {  }
    public SemGameManager(android.content.Context a0) {  }
    public static android.os.IBinder getGMSBinder() { return null; }
    public static boolean isAvailable() { return true; }
    public static boolean isGamePackage(java.lang.String a0) { return port.samsung.RoutinesCompat.isGamePackage(null, a0); }
    public java.lang.String getForegroundApp() { return port.samsung.RoutinesCompat.getForegroundApp(null); }
    public java.util.List getGameList() { return new java.util.ArrayList(); }
    public int getTargetFrameRate() { return 0; }
    public java.lang.String getTopActivityName() { return ""; }
    public java.lang.String getVersion() { return ""; }
    public boolean isDynamicSurfaceScalingSupported() { return false; }
    public boolean isForegroundGame() { return port.samsung.RoutinesCompat.isForegroundGame(null); }
    public void registerGameEventListener(android.app.PendingIntent a0, java.util.List a1, boolean a2, java.util.List a3) {  }
    public java.lang.String requestWithJson(java.lang.String a0, java.lang.String a1) { return ""; }
    public boolean setPackageConfigurations(java.util.List a0) { return false; }
    public boolean setPerformanceMode(int a0, java.lang.String a1) { return false; }
    public boolean setTargetFrameRate(int a0) { return false; }
    public void syncGameList(java.util.Map a0) {  }
    public void unregisterGameEventListener(android.app.PendingIntent a0) {  }
}
