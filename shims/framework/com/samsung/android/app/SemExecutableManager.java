package com.samsung.android.app;

public class SemExecutableManager {
    public static java.lang.String EXTRA_EXECUTABLE_ICON = "com.samsung.android.execute.extra.ICON";
    public static java.lang.String EXTRA_EXECUTABLE_INTENT = "com.samsung.android.execute.extra.INTENT";
    public static java.lang.String EXTRA_EXECUTABLE_NAME = "com.samsung.android.execute.extra.NAME";
    public static java.lang.String EXTRA_EXECUTABLE_SMALL_ICON = "com.samsung.android.execute.extra.SMALLICON";
    public static java.lang.String EXTRA_SHORTCUT_PACKAGE_NAME = "com.samsung.android.shortcut.PACKAGE_NAME";
    public static java.lang.String EXTRA_SHORTCUT_USER_ID = "com.samsung.android.shortcut.USER_ID";
    public static java.lang.String TAG = "SemExecutableManager";
    public android.content.Context mContext = null;
    public static java.lang.Object mService = null;
    public android.os.UserManager mUserManager = null;
    public SemExecutableManager() {  }
    public SemExecutableManager(android.content.Context a0) { this.mContext = a0; }
    public java.lang.String getDefaultLauncherPackage() { return ""; }
    public android.os.ParcelFileDescriptor getShortcutIconFd(java.lang.String a0, java.lang.String a1, int a2) { return null; }
    public android.graphics.drawable.Drawable loadDrawableResourceFromPackage(java.lang.String a0, int a1, android.os.UserHandle a2, int a3) { return null; }
    public void logErrorForInvalidProfileAccess(android.os.UserHandle a0) {  }
    public void startShortcut(java.lang.String a0, java.lang.String a1, android.graphics.Rect a2, android.os.Bundle a3, int a4) {  }
    public android.content.pm.ApplicationInfo getApplicationInfo(java.lang.String a0, int a1, android.os.UserHandle a2) { return null; }
    public java.util.List getExecutableInfos() { return new java.util.ArrayList(); }
    public android.graphics.drawable.Drawable getShortcutBadgedIconDrawable(android.content.pm.ShortcutInfo a0, int a1) { return null; }
    public android.graphics.drawable.Drawable getShortcutIconDrawable(android.content.pm.ShortcutInfo a0, int a1) { return null; }
    public android.os.ParcelFileDescriptor getShortcutIconFd(android.content.pm.ShortcutInfo a0) { return null; }
    public java.util.List getShortcuts(com.samsung.android.app.SemExecutableManager.ShortcutQuery a0, android.os.UserHandle a1) { return new java.util.ArrayList(); }
    public java.util.List getShortcuts(java.lang.String a0, com.samsung.android.app.SemExecutableManager.ShortcutQuery a1, android.os.UserHandle a2) { return new java.util.ArrayList(); }
    public boolean hasShortcutHostPermission() { return false; }
    public void registerShortcutChangedCallback(android.app.PendingIntent a0, android.os.UserHandle a1) {  }
    public void startShortcut(android.content.pm.ShortcutInfo a0, android.graphics.Rect a1, android.os.Bundle a2) {  }
    public void startShortcut(java.lang.String a0, java.lang.String a1, android.graphics.Rect a2, android.os.Bundle a3, android.os.UserHandle a4) {  }
    public void unRegisterShortcutChangedCallback(android.app.PendingIntent a0, android.os.UserHandle a1) {  }
    public static class ShortcutQuery {
        public static int FLAG_GET_KEY_FIELDS_ONLY = 0x4;
        public static int FLAG_MATCH_CACHED = 0;
        public static int FLAG_MATCH_DYNAMIC = 0x1;
        public static int FLAG_MATCH_MANIFEST = 0x8;
        public static int FLAG_MATCH_PINNED = 0x2;
        public java.lang.String mPackage = "";
        public int mQueryFlags = 0;
        public ShortcutQuery() {  }
        public void setPackage(java.lang.String a0) { this.mPackage = a0; }
        public void setQueryFlags(int a0) { this.mQueryFlags = a0; }
    }
}
