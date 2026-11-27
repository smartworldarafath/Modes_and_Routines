package com.samsung.android.sepunion;

public class SemEventDelegationManager {
    public static java.lang.String BUNDLE_KEY_COMPONENT = "component";
    public static java.lang.String BUNDLE_KEY_COMPONENT_LIST = "component_list";
    public static java.lang.String BUNDLE_KEY_PACKAGE_LIST = "package_list";
    public static java.lang.String BUNDLE_KEY_PACKAGE_NAME = "package_name";
    public static java.lang.String BUNDLE_KEY_PACKAGE_STATE = "package_state";
    public static java.lang.String BUNDLE_KEY_RESUMED = "is_resumed";
    public static java.lang.String CUSTOM_EVENT_ACTIVITY_STATE = "monitor_activity_state";
    public static java.lang.String CUSTOM_EVENT_CALL_STATE = "monitor_call_state";
    public static java.lang.String CUSTOM_EVENT_PACKAGE_STATE = "monitor_package_state";
    public static java.lang.String EXTRA_KEY_ACTION_ORIGIN = "action_origin";
    public static java.lang.String EXTRA_KEY_CALL_STATE = "call_state";
    public static java.lang.String EXTRA_KEY_COMPONENT_NAME = "component";
    public static java.lang.String EXTRA_KEY_IS_RESUMED = "is_resumed";
    public static java.lang.String EXTRA_KEY_NOTIFY_FOR_DESCENDANTS = "notify_for_descendants";
    public static java.lang.String EXTRA_KEY_PACKAGE_NAME = "package_name";
    public static java.lang.String EXTRA_KEY_PACKAGE_STATE = "package_state";
    public static java.lang.String EXTRA_KEY_PHONE_NUMBER = "phone_number";
    public static java.lang.String EXTRA_KEY_URI = "uri";
    public static int FLAG_CHECK_CONDITION_NONE = 0x0;
    public static int FLAG_CHECK_CONDITION_PACKAGE_NAME = 0x1;
    public static int FLAG_CHECK_CONDITION_PERMISSION = 0x2;
    public static int MASK_FLAG_CHECK_CONDITION = 0x3;
    public static java.lang.String PACKAGE_STATE_ADDED = "package_added";
    public static java.lang.String PACKAGE_STATE_MODIFIED = "package_modified";
    public static java.lang.String PACKAGE_STATE_REMOVED = "package_removed";
    public static java.lang.String TAG = "SEPUNION.SemEventDelegationManager";
    public android.content.Context mContext = null;
    public static java.lang.Object sService = null;
    public static java.lang.Object sStaticLock = null;
    public SemEventDelegationManager() {  }
    public SemEventDelegationManager(android.content.Context a0) { this.mContext = a0; }
    public void clearPendingIntentAsUser(java.lang.String a0, int a1) {  }
    public int getNumPendingIntentAsUser(int a0, java.lang.String a1, int a2) { return port.samsung.EventDelegationRuntime.getCount(); }
    public void registerContentUriAsUser(android.net.Uri a0, android.app.PendingIntent a1, java.lang.String a2, int a3) { port.samsung.EventDelegationRuntime.registerContentUri(this.mContext, a0, a1); }
    public void registerCustomEventAsUser(java.lang.String a0, android.app.PendingIntent a1, android.os.Bundle a2, java.lang.String a3, int a4) { port.samsung.EventDelegationRuntime.registerCustomEvent(this.mContext, a0, a1, a2); }
    public void registerPendingIntent(android.content.IntentFilter a0, android.app.PendingIntent a1, int a2, java.util.List a3, java.lang.String a4, int a5) { port.samsung.EventDelegationRuntime.registerPendingIntent(this.mContext, a0, a1, a2, a3); }
    public void unregisterContentUriAsUser(android.net.Uri a0, android.app.PendingIntent a1, java.lang.String a2, int a3) { port.samsung.EventDelegationRuntime.unregisterContentUri(this.mContext, a0, a1); }
    public void unregisterCustomEventAsUser(java.lang.String a0, android.app.PendingIntent a1, android.os.Bundle a2, java.lang.String a3, int a4) { port.samsung.EventDelegationRuntime.unregisterCustomEvent(this.mContext, a0, a1, a2); }
    public void unregisterPendingIntent(android.content.IntentFilter a0, android.app.PendingIntent a1, java.lang.String a2, int a3) { port.samsung.EventDelegationRuntime.unregisterPendingIntent(this.mContext, a0, a1); }
    public int getNumPendingIntent(int a0) { return port.samsung.EventDelegationRuntime.getCount(); }
    public void registerContentUri(android.net.Uri a0, android.app.PendingIntent a1) { port.samsung.EventDelegationRuntime.registerContentUri(this.mContext, a0, a1); }
    public void registerCustomEvent(java.lang.String a0, android.app.PendingIntent a1, android.os.Bundle a2) { port.samsung.EventDelegationRuntime.registerCustomEvent(this.mContext, a0, a1, a2); }
    public void registerPendingIntent(android.content.IntentFilter a0, android.app.PendingIntent a1, int a2, java.util.List a3) { port.samsung.EventDelegationRuntime.registerPendingIntent(this.mContext, a0, a1, a2, a3); }
    public void unregisterAll() { port.samsung.EventDelegationRuntime.unregisterAll(this.mContext); }
    public void unregisterContentUri(android.net.Uri a0, android.app.PendingIntent a1) { port.samsung.EventDelegationRuntime.unregisterContentUri(this.mContext, a0, a1); }
    public void unregisterCustomEvent(java.lang.String a0, android.app.PendingIntent a1, android.os.Bundle a2) { port.samsung.EventDelegationRuntime.unregisterCustomEvent(this.mContext, a0, a1, a2); }
    public void unregisterPendingIntent(android.content.IntentFilter a0, android.app.PendingIntent a1) { port.samsung.EventDelegationRuntime.unregisterPendingIntent(this.mContext, a0, a1); }
}
