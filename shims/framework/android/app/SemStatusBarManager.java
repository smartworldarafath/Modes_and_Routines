package android.app;

public class SemStatusBarManager {
    public static int DISABLE2_NONE = 0x0;
    public static int DISABLE2_ROTATE_SUGGESTIONS = 0x10;
    public static int DISABLE_BACK = 0x400000;
    public static int DISABLE_CLOCK = 0x800000;
    public static int DISABLE_EXPAND = 0x10000;
    public static int DISABLE_EXPAND_AND_TOUCH = 0x20000000;
    public static int DISABLE_EXPAND_ON_KEYGUARD = 0x10000000;
    public static int DISABLE_HOME = 0x200000;
    public static int DISABLE_NONE = 0x0;
    public static int DISABLE_NOTIFICATION_ALERTS = 0x40000;
    public static int DISABLE_NOTIFICATION_ICONS = 0x20000;
    public static int DISABLE_RECENT = 0x1000000;
    public static int DISABLE_SEARCH = 0x2000000;
    public static int DISABLE_SYSTEM_INFO = 0x100000;
    public static int NAVIGATION_BAR_POSITION_LEFT = 0x0;
    public static int NAVIGATION_BAR_POSITION_RIGHT = 0x1;
    public static int NAVIGATION_BAR_SHORTCUT_NORMAL_PRIORITY = 0x5;
    public static java.lang.String TAG = "SemStatusBarManager";
    public android.content.Context mContext = null;
    public java.lang.Object mService = null;
    public android.os.IBinder mToken = null;
    public SemStatusBarManager() {  }
    public SemStatusBarManager(android.content.Context a0) { this.mContext = a0; }
    public void enforceStatusBarService() {  }
    public int getBarTypeFromContext() { return 0; }
    public java.lang.String getTag() { return ""; }
    public void collapsePanels() { port.samsung.RoutinesCompat.collapsePanels(this.mContext); }
    public void disable(int a0) {  }
    public void disable2(int a0) {  }
    public void expandNotificationsPanel() { port.samsung.RoutinesCompat.expandNotificationsPanel(this.mContext); }
    public void expandQuickSettingsPanel() { port.samsung.RoutinesCompat.expandQuickSettingsPanel(this.mContext); }
    public int getDisableFlags() { return 0; }
    public boolean isPanelExpanded() { return false; }
    public void setIndicatorBgColor(int a0) {  }
    public void setNavigationBarShortcut(java.lang.String a0, android.widget.RemoteViews a1, int a2) {  }
    public void setNavigationBarShortcut(java.lang.String a0, android.widget.RemoteViews a1, int a2, int a3) {  }
    public void setPanelExpandState(boolean a0) {  }
}
