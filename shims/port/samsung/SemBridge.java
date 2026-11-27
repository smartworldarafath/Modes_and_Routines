package port.samsung;

import android.app.*;
import android.bluetooth.*;
import android.content.*;
import android.content.pm.*;
import android.content.res.*;
import android.graphics.drawable.Drawable;
import android.media.*;
import android.os.*;
import android.provider.Settings;
import android.view.*;
import android.view.accessibility.*;
import android.view.inputmethod.*;
import java.util.*;

public final class SemBridge {
    public static String getManufacturer() { return "samsung"; }
    public static String getBrand() { return "samsung"; }

    // Landroid/app/Activity;->getSystemService(Ljava/lang/String;)Ljava/lang/Object;
    public static java.lang.Object m_dc8635c22a(android.app.Activity self, java.lang.String a0) { return port.samsung.RoutinesCompat.getSystemService(self, a0); }
    // Landroid/app/Activity;->semAdjustPopOverOptions([I[I[Landroid/graphics/Point;[I)V
    public static void m_2549b55918(android.app.Activity self, int[] a0, int[] a1, android.graphics.Point[] a2, int[] a3) {  }
    // Landroid/app/Activity;->semConvertFromTranslucent(Z)V
    public static void m_0593ebb38c(android.app.Activity self, boolean a0) {  }
    // Landroid/app/Activity;->semConvertToTranslucent(Landroid/app/Activity$SemTranslucentConversionListener;)Z
    public static boolean m_a8066659ff(android.app.Activity self, java.lang.Object a0) { return false; }
    // Landroid/app/Activity;->semExitMultiWindowMode()Z
    public static boolean m_22592a6f07(android.app.Activity self) { return false; }
    // Landroid/app/Activity;->semIsResumed()Z
    public static boolean m_58e1a68da0(android.app.Activity self) { return self != null && !self.isFinishing() && !self.isDestroyed(); }
    // Landroid/app/Activity;->semOverridePendingTransition(II)V
    public static void m_2c243d7125(android.app.Activity self, int a0, int a1) { if (self != null) self.overridePendingTransition(a0, a1); }
    // Landroid/app/ActivityManager$RunningAppProcessInfo;->semGetProcessState()I
    public static int m_bd6a073b77(android.app.ActivityManager.RunningAppProcessInfo self) { return 0; }
    // Landroid/app/ActivityManager$RunningTaskInfo;->semIsFreeform()Z
    public static boolean m_b8944376e6(android.app.ActivityManager.RunningTaskInfo self) { return false; }
    // Landroid/app/ActivityManager;->semForceStopPackage(Ljava/lang/String;)V
    public static void m_e90239dbb8(android.app.ActivityManager self, java.lang.String a0) { port.samsung.RoutinesCompat.semForceStopPackageCompat(self, a0); }
    // Landroid/app/ActivityManager;->semGetCurrentUser()I
    public static int m_6c01c2f4dd() { return android.os.Process.myUid() / 100000; }
    // Landroid/app/ActivityManager;->semRegisterActivityControllerListener(Landroid/app/ActivityManager$SemActivityControllerListener;)V
    public static void m_88407723c6(android.app.ActivityManager self, java.lang.Object a0) {  }
    // Landroid/app/ActivityManager;->semRegisterProcessListener(Landroid/app/ActivityManager$SemProcessListener;)V
    public static void m_64c80056dd(android.app.ActivityManager self, java.lang.Object a0) {  }
    // Landroid/app/ActivityManager;->semRemoveTask(II)Z
    public static boolean m_7fc49ff153(android.app.ActivityManager self, int a0, int a1) { return port.samsung.RoutinesCompat.semRemoveTaskCompat(self, a0, a1); }
    // Landroid/app/ActivityManager;->semSetProcessImportant(Landroid/os/IBinder;IZ)V
    public static void m_5f7658aea6(android.app.ActivityManager self, android.os.IBinder a0, int a1, boolean a2) {  }
    // Landroid/app/ActivityManager;->semSwitchUser(I)Z
    public static boolean m_c9b32fc690(android.app.ActivityManager self, int a0) { return false; }
    // Landroid/app/ActivityManager;->semUnregisterActivityControllerListener(Landroid/app/ActivityManager$SemActivityControllerListener;)V
    public static void m_0a182830c0(android.app.ActivityManager self, java.lang.Object a0) {  }
    // Landroid/app/ActivityManager;->semUnregisterProcessListener(Landroid/app/ActivityManager$SemProcessListener;)V
    public static void m_b12c33d7a9(android.app.ActivityManager self, java.lang.Object a0) {  }
    // Landroid/app/ActivityOptions;->semSetChooserPopOverPosition(I)Landroid/app/ActivityOptions;
    public static android.app.ActivityOptions m_7f592e4c79(android.app.ActivityOptions self, int a0) { return self; }
    // Landroid/app/ActivityOptions;->semSetPopOverOptions([I[I[Landroid/graphics/Point;[I)Landroid/app/ActivityOptions;
    public static android.app.ActivityOptions m_9cc02ecb42(android.app.ActivityOptions self, int[] a0, int[] a1, android.graphics.Point[] a2, int[] a3) { return self; }
    // Landroid/app/AlarmManager;->semSetAutoPowerUp(Ljava/lang/String;)V
    public static void m_6be74e6484(android.app.AlarmManager self, java.lang.String a0) {  }
    // Landroid/app/AlertDialog;->semSetAnchor(II)V
    public static void m_09f833b324(android.app.AlertDialog self, int a0, int a1) {  }
    // Landroid/app/AlertDialog;->semSetAnchor(Landroid/view/View;)V
    public static void m_1ae399206c(android.app.AlertDialog self, android.view.View a0) {  }
    // Landroid/app/AlertDialog;->semSetAnchor(Landroid/view/View;I)V
    public static void m_aaf75f69d3(android.app.AlertDialog self, android.view.View a0, int a1) {  }
    // Landroid/app/AlertDialog;->semSetBackgroundBlurEnabled(Z)V
    public static void m_87b28aece8(android.app.AlertDialog self, boolean a0) {  }
    // Landroid/app/AppOpsManager;->semCheckOpWriteSms(ILjava/lang/String;)I
    public static int m_bcdd7fe83c(android.app.AppOpsManager self, int a0, java.lang.String a1) { return 0; }
    // Landroid/app/AppOpsManager;->semSetModeWriteSms(ILjava/lang/String;I)V
    public static void m_1748ec6de3(android.app.AppOpsManager self, int a0, java.lang.String a1, int a2) {  }
    // Landroid/app/Dialog;->semSetAnchor(II)V
    public static void m_d05026b6a2(android.app.Dialog self, int a0, int a1) {  }
    // Landroid/app/Dialog;->semSetAnchor(Landroid/view/View;)V
    public static void m_ed145631a1(android.app.Dialog self, android.view.View a0) {  }
    // Landroid/app/Dialog;->semSetAnchor(Landroid/view/View;I)V
    public static void m_086f465bb3(android.app.Dialog self, android.view.View a0, int a1) {  }
    // Landroid/app/KeyguardManager;->semDismissKeyguard()V
    public static void m_f85bda624f(android.app.KeyguardManager self) {  }
    // Landroid/app/KeyguardManager;->semIsKeyguardShowingAndNotOccluded()Z
    public static boolean m_aa95c59d32(android.app.KeyguardManager self) { return self != null && self.isKeyguardLocked(); }
    // Landroid/app/KeyguardManager;->semSetPendingIntentAfterUnlock(Landroid/app/PendingIntent;Landroid/content/Intent;)V
    public static void m_d4acfded42(android.app.KeyguardManager self, android.app.PendingIntent a0, android.content.Intent a1) { try { if (a0 != null) a0.send(); } catch (Throwable ignored) {} }
    // Landroid/app/Notification$Builder;->semSetCapsule(Landroid/os/Bundle;)Landroid/app/Notification$Builder;
    public static android.app.Notification.Builder m_7b01a77064(android.app.Notification.Builder self, android.os.Bundle a0) { return self; }
    // Landroid/app/NotificationManager;->addAutomaticZenRule(Landroid/app/AutomaticZenRule;)Ljava/lang/String;
    public static java.lang.String m_ac5ca517ef(android.app.NotificationManager self, android.app.AutomaticZenRule a0) { return port.samsung.RoutinesCompat.addAutomaticZenRule(self, a0); }
    // Landroid/app/NotificationManager;->getAutomaticZenRule(Ljava/lang/String;)Landroid/app/AutomaticZenRule;
    public static android.app.AutomaticZenRule m_0f2f928420(android.app.NotificationManager self, java.lang.String a0) { return port.samsung.RoutinesCompat.getAutomaticZenRule(self, a0); }
    // Landroid/app/NotificationManager;->getAutomaticZenRules()Ljava/util/Map;
    public static java.util.Map m_68c71cc12f(android.app.NotificationManager self) { return port.samsung.RoutinesCompat.getAutomaticZenRules(self); }
    // Landroid/app/NotificationManager;->removeAutomaticZenRule(Ljava/lang/String;)Z
    public static boolean m_2938ab6446(android.app.NotificationManager self, java.lang.String a0) { return port.samsung.RoutinesCompat.removeAutomaticZenRule(self, a0); }
    // Landroid/app/NotificationManager;->semBindNotificationListener(Landroid/content/ComponentName;I)V
    public static void m_60c26a476d(android.app.NotificationManager self, android.content.ComponentName a0, int a1) {  }
    // Landroid/app/NotificationManager;->semUnBindNotificationListener(Landroid/content/ComponentName;I)V
    public static void m_cb999ba5f2(android.app.NotificationManager self, android.content.ComponentName a0, int a1) {  }
    // Landroid/app/NotificationManager;->semUpdateNotificationChannels(Ljava/util/List;)V
    public static void m_df70d1b92b(android.app.NotificationManager self, java.util.List a0) {  }
    // Landroid/app/NotificationManager;->setAutomaticZenRuleState(Ljava/lang/String;Landroid/service/notification/Condition;)V
    public static void m_7c7a7343ca(android.app.NotificationManager self, java.lang.String a0, android.service.notification.Condition a1) { port.samsung.RoutinesCompat.setAutomaticZenRuleState(self, a0, a1); }
    // Landroid/app/NotificationManager;->updateAutomaticZenRule(Ljava/lang/String;Landroid/app/AutomaticZenRule;)Z
    public static boolean m_455a52f0b3(android.app.NotificationManager self, java.lang.String a0, android.app.AutomaticZenRule a1) { return port.samsung.RoutinesCompat.updateAutomaticZenRule(self, a0, a1); }
    // Landroid/app/Service;->semRegisterReceiverAsUser(Landroid/content/BroadcastReceiver;Landroid/os/UserHandle;Landroid/content/IntentFilter;Ljava/lang/String;Landroid/os/Handler;)Landroid/content/Intent;
    public static android.content.Intent m_d71210e41d(android.app.Service self, android.content.BroadcastReceiver a0, android.os.UserHandle a1, android.content.IntentFilter a2, java.lang.String a3, android.os.Handler a4) { return null; }
    // Landroid/app/WallpaperManager;->semGetDrawable(I)Landroid/graphics/drawable/Drawable;
    public static android.graphics.drawable.Drawable m_6829784a7a(android.app.WallpaperManager self, int a0) { return null; }
    // Landroid/app/admin/DevicePolicyManager;->semGetAllowBluetoothMode(Landroid/content/ComponentName;)I
    public static int m_e7e7513751(android.app.admin.DevicePolicyManager self, android.content.ComponentName a0) { return 0; }
    // Landroid/app/admin/DevicePolicyManager;->semGetAllowStorageCard(Landroid/content/ComponentName;)Z
    public static boolean m_f555f1f1ad(android.app.admin.DevicePolicyManager self, android.content.ComponentName a0) { return false; }
    // Landroid/app/admin/DevicePolicyManager;->semGetAllowTextMessaging(Landroid/content/ComponentName;)Z
    public static boolean m_1b35e3f15d(android.app.admin.DevicePolicyManager self, android.content.ComponentName a0) { return false; }
    // Landroid/app/admin/DevicePolicyManager;->semGetDeviceOwner()Ljava/lang/String;
    public static java.lang.String m_2e54d84756(android.app.admin.DevicePolicyManager self) { return ""; }
    // Landroid/app/backup/BackupManager;->semRestorePackage(Landroid/os/ParcelFileDescriptor;Ljava/lang/String;)V
    public static void m_3dcdb5fa36(android.app.backup.BackupManager self, android.os.ParcelFileDescriptor a0, java.lang.String a1) {  }
    // Landroid/app/usage/UsageStatsManager;->semRegisterAppUsageObserver(I[Ljava/lang/String;JLjava/util/concurrent/TimeUnit;Landroid/app/PendingIntent;)V
    public static void m_8b08e4f874(android.app.usage.UsageStatsManager self, int a0, java.lang.String[] a1, long a2, java.util.concurrent.TimeUnit a3, android.app.PendingIntent a4) {  }
    // Landroid/app/usage/UsageStatsManager;->semUnregisterAppUsageObserver(I)V
    public static void m_2e747be504(android.app.usage.UsageStatsManager self, int a0) {  }
    // Landroid/appwidget/AppWidgetHost;->semStartAppWidgetConfigureActivityForResult(Landroid/app/Activity;IIILandroid/os/Bundle;)V
    public static void m_b9e3b2ea07(android.appwidget.AppWidgetHost self, android.app.Activity a0, int a1, int a2, int a3, android.os.Bundle a4) {  }
    // Landroid/appwidget/AppWidgetHostView;->semForceOrientation(ZZ)V
    public static void m_bc30981bee(android.appwidget.AppWidgetHostView self, boolean a0, boolean a1) {  }
    // Landroid/appwidget/AppWidgetManager;->semChangeHostIds([II)V
    public static void m_fdc604131a(android.appwidget.AppWidgetManager self, int[] a0, int a1) {  }
    // Landroid/bluetooth/BluetoothA2dp;->semGetActiveStreamDevice()Landroid/bluetooth/BluetoothDevice;
    public static android.bluetooth.BluetoothDevice m_e28d4da30b(android.bluetooth.BluetoothA2dp self) { return null; }
    // Landroid/bluetooth/BluetoothA2dp;->semGetPriority(Landroid/bluetooth/BluetoothDevice;)I
    public static int m_de143c09b6(android.bluetooth.BluetoothA2dp self, android.bluetooth.BluetoothDevice a0) { return 0; }
    // Landroid/bluetooth/BluetoothA2dp;->semIsDualPlayMode()Z
    public static boolean m_76b6e46fad(android.bluetooth.BluetoothA2dp self) { return false; }
    // Landroid/bluetooth/BluetoothA2dp;->semSetDualPlayMode(Z)Z
    public static boolean m_3ca85c3f7c(android.bluetooth.BluetoothA2dp self, boolean a0) { return false; }
    // Landroid/bluetooth/BluetoothAdapter;->semGetAllIconResourceUri(Ljava/lang/String;)Ljava/util/List;
    public static java.util.List m_ecae8bafb5(android.bluetooth.BluetoothAdapter self, java.lang.String a0) { return new java.util.ArrayList(); }
    // Landroid/bluetooth/BluetoothAdapter;->semIsBleEnabled()Z
    public static boolean m_18015d8dda(android.bluetooth.BluetoothAdapter self) { return false; }
    // Landroid/bluetooth/BluetoothAdapter;->semSetStandAloneBleMode(Z)Z
    public static boolean m_3a435ef3b8(android.bluetooth.BluetoothAdapter self, boolean a0) { return false; }
    // Landroid/bluetooth/BluetoothDevice;->semGetAlias()Ljava/lang/String;
    public static java.lang.String m_98d714b1b9(android.bluetooth.BluetoothDevice self) { return ""; }
    // Landroid/bluetooth/BluetoothDevice;->semGetAliasName()Ljava/lang/String;
    public static java.lang.String m_357ba4d72c(android.bluetooth.BluetoothDevice self) { try { if (self == null) return ""; String a = self.getAlias(); return a != null ? a : (self.getName() != null ? self.getName() : ""); } catch (Throwable t) { return ""; } }
    // Landroid/bluetooth/BluetoothDevice;->semGetManufacturerData()[B
    public static byte[] m_b06ce9a14a(android.bluetooth.BluetoothDevice self) { return new byte[0]; }
    // Landroid/bluetooth/BluetoothDevice;->semGetManufacturerDeviceIconIndex()[B
    public static byte[] m_b06971ee39(android.bluetooth.BluetoothDevice self) { return new byte[0]; }
    // Landroid/bluetooth/BluetoothDevice;->semGetMetadata([B)[B
    public static byte[] m_559ee5b8cc(android.bluetooth.BluetoothDevice self, byte[] a0) { return new byte[0]; }
    // Landroid/bluetooth/BluetoothDevice;->semIsGearConnected()Z
    public static boolean m_3db9b6323d(android.bluetooth.BluetoothDevice self) { return false; }
    // Landroid/bluetooth/BluetoothDevice;->semReadRssi()Z
    public static boolean m_88ed1b356e(android.bluetooth.BluetoothDevice self) { return false; }
    // Landroid/bluetooth/BluetoothDevice;->semSetAlias(Ljava/lang/String;)Z
    public static boolean m_db9e30384e(android.bluetooth.BluetoothDevice self, java.lang.String a0) { return false; }
    // Landroid/bluetooth/BluetoothDevice;->semSetMetadata([B)Z
    public static boolean m_12dc47c092(android.bluetooth.BluetoothDevice self, byte[] a0) { return false; }
    // Landroid/bluetooth/BluetoothHeadset;->semGetHighPriorityDevice()Landroid/bluetooth/BluetoothDevice;
    public static android.bluetooth.BluetoothDevice m_7cb0872892(android.bluetooth.BluetoothHeadset self) { return null; }
    // Landroid/bluetooth/BluetoothHeadset;->semSetHeadsetSetting(Landroid/bluetooth/BluetoothDevice;II)Z
    public static boolean m_018dd1ac96(android.bluetooth.BluetoothHeadset self, android.bluetooth.BluetoothDevice a0, int a1, int a2) { return false; }
    // Landroid/bluetooth/BluetoothLeAudio;->semIsBinauralRecordingReady(Landroid/bluetooth/BluetoothDevice;)Z
    public static boolean m_ca324860f5(android.bluetooth.BluetoothLeAudio self, android.bluetooth.BluetoothDevice a0) { return false; }
    // Landroid/bluetooth/BluetoothLeAudio;->semIsCisConnected(Landroid/bluetooth/BluetoothDevice;)Z
    public static boolean m_ec82247832(android.bluetooth.BluetoothLeAudio self, android.bluetooth.BluetoothDevice a0) { return false; }
    // Landroid/bluetooth/le/AdvertiseSettings$Builder;->semSetCustomAdvertiseInterval(I)Landroid/bluetooth/le/AdvertiseSettings$Builder;
    public static android.bluetooth.le.AdvertiseSettings.Builder m_862727fe65(android.bluetooth.le.AdvertiseSettings.Builder self, int a0) { return self; }
    // Landroid/bluetooth/le/ScanSettings$Builder;->semSetCustomScanParams(II)Landroid/bluetooth/le/ScanSettings$Builder;
    public static android.bluetooth.le.ScanSettings.Builder m_20f76717cb(android.bluetooth.le.ScanSettings.Builder self, int a0, int a1) { return self; }
    // Landroid/content/ClipData;->semGetItems()Ljava/util/ArrayList;
    public static java.util.ArrayList m_d325c09031(android.content.ClipData self) { java.util.ArrayList list = new java.util.ArrayList(); if (self != null) { for (int i = 0; i < self.getItemCount(); i++) list.add(self.getItemAt(i)); } return list; }
    // Landroid/content/ContentResolver;->call(Landroid/net/Uri;Ljava/lang/String;Ljava/lang/String;Landroid/os/Bundle;)Landroid/os/Bundle;
    public static android.os.Bundle m_de76d09223(android.content.ContentResolver self, android.net.Uri a0, java.lang.String a1, java.lang.String a2, android.os.Bundle a3) { return port.samsung.RoutinesCompat.safeContentResolverCall(self, a0, a1, a2, a3); }
    // Landroid/content/ContentResolver;->notifyChange(Landroid/net/Uri;Landroid/database/ContentObserver;)V
    public static void m_d73f8890d6(android.content.ContentResolver self, android.net.Uri a0, android.database.ContentObserver a1) { port.samsung.RoutinesCompat.notifyChangeCompat(self, a0, a1); }
    // Landroid/content/ContentResolver;->notifyChange(Landroid/net/Uri;Landroid/database/ContentObserver;I)V
    public static void m_5d5573359d(android.content.ContentResolver self, android.net.Uri a0, android.database.ContentObserver a1, int a2) { port.samsung.RoutinesCompat.notifyChangeCompat(self, a0, a1, a2); }
    // Landroid/content/ContentResolver;->notifyChange(Landroid/net/Uri;Landroid/database/ContentObserver;Z)V
    public static void m_1c044168c6(android.content.ContentResolver self, android.net.Uri a0, android.database.ContentObserver a1, boolean a2) { port.samsung.RoutinesCompat.notifyChangeCompat(self, a0, a1, a2); }
    // Landroid/content/ContentResolver;->semGetSyncStatusInfo(Landroid/accounts/Account;Ljava/lang/String;)Landroid/content/SemSyncStatusInfo;
    public static android.content.SemSyncStatusInfo m_b610d19a3a(android.accounts.Account a0, java.lang.String a1) { return null; }
    // Landroid/content/Context;->getSystemService(Ljava/lang/Class;)Ljava/lang/Object;
    public static java.lang.Object m_c458ca5dd4(android.content.Context self, java.lang.Class a0) { return port.samsung.RoutinesCompat.getSystemService(self, a0); }
    // Landroid/content/Context;->getSystemService(Ljava/lang/String;)Ljava/lang/Object;
    public static java.lang.Object m_0587400a5a(android.content.Context self, java.lang.String a0) { return port.samsung.RoutinesCompat.getSystemService(self, a0); }
    // Landroid/content/Context;->registerReceiver(Landroid/content/BroadcastReceiver;Landroid/content/IntentFilter;)Landroid/content/Intent;
    public static android.content.Intent m_cf2fca9a2c(android.content.Context self, android.content.BroadcastReceiver a0, android.content.IntentFilter a1) { return port.samsung.RoutinesCompat.registerReceiverCompat(self, a0, a1); }
    // Landroid/content/Context;->registerReceiver(Landroid/content/BroadcastReceiver;Landroid/content/IntentFilter;I)Landroid/content/Intent;
    public static android.content.Intent m_9401a49853(android.content.Context self, android.content.BroadcastReceiver a0, android.content.IntentFilter a1, int a2) { return port.samsung.RoutinesCompat.registerReceiverCompat(self, a0, a1, a2); }
    // Landroid/content/Context;->registerReceiver(Landroid/content/BroadcastReceiver;Landroid/content/IntentFilter;Ljava/lang/String;Landroid/os/Handler;)Landroid/content/Intent;
    public static android.content.Intent m_52c07010fc(android.content.Context self, android.content.BroadcastReceiver a0, android.content.IntentFilter a1, java.lang.String a2, android.os.Handler a3) { return port.samsung.RoutinesCompat.registerReceiverCompat(self, a0, a1, a2, a3); }
    // Landroid/content/Context;->registerReceiver(Landroid/content/BroadcastReceiver;Landroid/content/IntentFilter;Ljava/lang/String;Landroid/os/Handler;I)Landroid/content/Intent;
    public static android.content.Intent m_d983d2e7c2(android.content.Context self, android.content.BroadcastReceiver a0, android.content.IntentFilter a1, java.lang.String a2, android.os.Handler a3, int a4) { return port.samsung.RoutinesCompat.registerReceiverCompat(self, a0, a1, a2, a3, a4); }
    // Landroid/content/Context;->semCreatePackageContextAsUser(Ljava/lang/String;ILandroid/os/UserHandle;)Landroid/content/Context;
    public static android.content.Context m_5f94f0534d(android.content.Context self, java.lang.String a0, int a1, android.os.UserHandle a2) { return self; }
    // Landroid/content/Context;->semRegisterReceiverAsUser(Landroid/content/BroadcastReceiver;Landroid/os/UserHandle;Landroid/content/IntentFilter;Ljava/lang/String;Landroid/os/Handler;)Landroid/content/Intent;
    public static android.content.Intent m_a92bf5797d(android.content.Context self, android.content.BroadcastReceiver a0, android.os.UserHandle a1, android.content.IntentFilter a2, java.lang.String a3, android.os.Handler a4) { return null; }
    // Landroid/content/Context;->semRegisterReceiverAsUser(Landroid/content/BroadcastReceiver;Landroid/os/UserHandle;Landroid/content/IntentFilter;Ljava/lang/String;Landroid/os/Handler;I)Landroid/content/Intent;
    public static android.content.Intent m_f6ce59d16d(android.content.Context self, android.content.BroadcastReceiver a0, android.os.UserHandle a1, android.content.IntentFilter a2, java.lang.String a3, android.os.Handler a4, int a5) { return null; }
    // Landroid/content/Context;->semStartServiceAsUser(Landroid/content/Intent;Landroid/os/UserHandle;)Landroid/content/ComponentName;
    public static android.content.ComponentName m_e983e20f4f(android.content.Context self, android.content.Intent a0, android.os.UserHandle a1) { return null; }
    // Landroid/content/Context;->unregisterReceiver(Landroid/content/BroadcastReceiver;)V
    public static void m_1e80643fa3(android.content.Context self, android.content.BroadcastReceiver a0) { port.samsung.RoutinesCompat.unregisterReceiverCompat(self, a0); }
    // Landroid/content/Intent;->semSetLaunchOverTargetTask(IZ)V
    public static void m_8f21b4b4eb(android.content.Intent self, int a0, boolean a1) {  }
    // Landroid/content/pm/LauncherActivityInfo;->semGetBadgedIconForIconTray(I)Landroid/graphics/drawable/Drawable;
    public static android.graphics.drawable.Drawable m_5c783fd3e4(android.content.pm.LauncherActivityInfo self, int a0) { return null; }
    // Landroid/content/pm/PackageManager;->getActivityIcon(Landroid/content/ComponentName;)Landroid/graphics/drawable/Drawable;
    public static android.graphics.drawable.Drawable m_ba02e80991(android.content.pm.PackageManager self, android.content.ComponentName a0) { return port.samsung.RoutinesCompat.getActivityIconCached(self, a0); }
    // Landroid/content/pm/PackageManager;->getApplicationIcon(Ljava/lang/String;)Landroid/graphics/drawable/Drawable;
    public static android.graphics.drawable.Drawable m_06c203128b(android.content.pm.PackageManager self, java.lang.String a0) { return port.samsung.RoutinesCompat.getApplicationIconCached(self, a0); }
    // Landroid/content/pm/PackageManager;->getUserBadgedIcon(Landroid/graphics/drawable/Drawable;Landroid/os/UserHandle;)Landroid/graphics/drawable/Drawable;
    public static android.graphics.drawable.Drawable m_8f22b1d139(android.content.pm.PackageManager self, android.graphics.drawable.Drawable a0, android.os.UserHandle a1) { return port.samsung.RoutinesCompat.getUserBadgedIconCompat(self, a0, a1); }
    // Landroid/content/pm/PackageManager;->hasSystemFeature(Ljava/lang/String;)Z
    public static boolean m_2a90f9ec59(android.content.pm.PackageManager self, java.lang.String a0) { return port.samsung.RoutinesCompat.hasSystemFeatureCompat(self, a0); }
    // Landroid/content/pm/PackageManager;->queryIntentActivities(Landroid/content/Intent;I)Ljava/util/List;
    public static java.util.List m_4008ab6e4d(android.content.pm.PackageManager self, android.content.Intent a0, int a1) { return port.samsung.RoutinesCompat.queryIntentActivitiesCached(self, a0, a1); }
    // Landroid/content/pm/PackageManager;->semGetActivityIconForIconTray(Landroid/content/ComponentName;I)Landroid/graphics/drawable/Drawable;
    public static android.graphics.drawable.Drawable m_6cebc2ce9f(android.content.pm.PackageManager self, android.content.ComponentName a0, int a1) { return port.samsung.RoutinesCompat.getActivityIconTrayCached(self, a0); }
    // Landroid/content/pm/PackageManager;->semGetApplicationIconForIconTray(Landroid/content/pm/ApplicationInfo;I)Landroid/graphics/drawable/Drawable;
    public static android.graphics.drawable.Drawable m_6cff1fc053(android.content.pm.PackageManager self, android.content.pm.ApplicationInfo a0, int a1) { return null; }
    // Landroid/content/pm/PackageManager;->semGetApplicationIconForIconTray(Ljava/lang/String;I)Landroid/graphics/drawable/Drawable;
    public static android.graphics.drawable.Drawable m_f1b87b0524(android.content.pm.PackageManager self, java.lang.String a0, int a1) { return port.samsung.RoutinesCompat.getApplicationIconTrayCached(self, a0); }
    // Landroid/content/pm/PackageManager;->semGetDrawableForIconTray(Landroid/graphics/drawable/Drawable;I)Landroid/graphics/drawable/Drawable;
    public static android.graphics.drawable.Drawable m_772298122c(android.content.pm.PackageManager self, android.graphics.drawable.Drawable a0, int a1) { return a0; }
    // Landroid/content/pm/PackageManager;->semGetInstalledPackagesAsUser(Landroid/content/pm/PackageManager$PackageInfoFlags;I)Ljava/util/List;
    public static java.util.List m_9b25d0e55a(android.content.pm.PackageManager self, android.content.pm.PackageManager.PackageInfoFlags a0, int a1) { return new java.util.ArrayList(); }
    // Landroid/content/pm/PackageManager;->semGetPackageInfoAsUser(Ljava/lang/String;II)Landroid/content/pm/PackageInfo;
    public static android.content.pm.PackageInfo m_786dc0be78(android.content.pm.PackageManager self, java.lang.String a0, int a1, int a2) { try { return self != null ? self.getPackageInfo(a0, a1) : null; } catch (Throwable t) { return null; } }
    // Landroid/content/pm/PackageManager;->semGetPermissionFlags(Ljava/lang/String;Ljava/lang/String;Landroid/os/UserHandle;)I
    public static int m_923dfb65c7(android.content.pm.PackageManager self, java.lang.String a0, java.lang.String a1, android.os.UserHandle a2) { return 0; }
    // Landroid/content/pm/PackageManager;->semGetSystemFeatureLevel(Ljava/lang/String;)I
    public static int m_80e9dbdab8(android.content.pm.PackageManager self, java.lang.String a0) { return 0; }
    // Landroid/content/pm/PackageManager;->semGetUnsuspendablePackages([Ljava/lang/String;)[Ljava/lang/String;
    public static java.lang.String[] m_8a656e1115(android.content.pm.PackageManager self, java.lang.String[] a0) { return new java.lang.String[0]; }
    // Landroid/content/pm/PackageManager;->semIsInstalledPackageHiddenAsUser(Ljava/lang/String;I)Z
    public static boolean m_2c1ef3f19d(android.content.pm.PackageManager self, java.lang.String a0, int a1) { return false; }
    // Landroid/content/pm/PackageManager;->semIsPermissionRevokedByUserFixed(Ljava/lang/String;Ljava/lang/String;)Z
    public static boolean m_d6d35db2b1(android.content.pm.PackageManager self, java.lang.String a0, java.lang.String a1) { return false; }
    // Landroid/content/pm/PackageManager;->semQueryIntentActivitiesAsUser(Landroid/content/Intent;II)Ljava/util/List;
    public static java.util.List m_e38c9609c0(android.content.pm.PackageManager self, android.content.Intent a0, int a1, int a2) { try { return self != null ? self.queryIntentActivities(a0, a1) : new java.util.ArrayList(); } catch (Throwable t) { return new java.util.ArrayList(); } }
    // Landroid/content/pm/PackageManager;->semSetPackagesSuspended([Ljava/lang/String;ZLandroid/os/PersistableBundle;Landroid/os/PersistableBundle;Landroid/content/pm/SemSuspendDialogInfo;)[Ljava/lang/String;
    public static java.lang.String[] m_f05d25b4bc(android.content.pm.PackageManager self, java.lang.String[] a0, boolean a1, android.os.PersistableBundle a2, android.os.PersistableBundle a3, android.content.pm.SemSuspendDialogInfo a4) { return new java.lang.String[0]; }
    // Landroid/content/pm/PackageManager;->semShouldPackIntoIconTray(Ljava/lang/String;)Z
    public static boolean m_64848e5e4b(android.content.pm.PackageManager self, java.lang.String a0) { return false; }
    // Landroid/content/res/Configuration;->semIsPopOver()Z
    public static boolean m_e82394a9d7(android.content.res.Configuration self) { return false; }
    // Landroid/database/sqlite/SQLiteDatabase;->semBackupDatabaseFile(Ljava/lang/String;Ljava/lang/String;)I
    public static int m_c87f8207d1(java.lang.String a0, java.lang.String a1) { return 0; }
    // Landroid/database/sqlite/SQLiteDatabase;->semRestoreDatabaseFile(Ljava/lang/String;Ljava/lang/String;)I
    public static int m_95fd29650e(java.lang.String a0, java.lang.String a1) { return 0; }
    // Landroid/database/sqlite/SQLiteOpenHelper;->semSetUserDataRecoveryEnabled(Z)V
    public static void m_774c5de90d(android.database.sqlite.SQLiteOpenHelper self, boolean a0) {  }
    // Landroid/graphics/Typeface;->semGetFontPathOfCurrentFontStyle(Landroid/content/Context;I)Ljava/lang/String;
    public static java.lang.String m_38b0beeeb4(android.content.Context a0, int a1) { return ""; }
    // Landroid/graphics/Typeface;->semIsDefaultFontStyle()Z
    public static boolean m_7e3cee4e31() { return false; }
    // Landroid/hardware/biometrics/BiometricPrompt$Builder;->semSetBiometricType(I)Landroid/hardware/biometrics/BiometricPrompt$Builder;
    public static android.hardware.biometrics.BiometricPrompt.Builder m_0d2e87856f(android.hardware.biometrics.BiometricPrompt.Builder self, int a0) { return self; }
    // Landroid/hardware/camera2/params/OutputConfiguration;->semCreateOutputConfiguration(ILandroid/view/Surface;II)Landroid/hardware/camera2/params/OutputConfiguration;
    public static android.hardware.camera2.params.OutputConfiguration m_ade0b71193(int a0, android.view.Surface a1, int a2, int a3) { return null; }
    // Landroid/hardware/camera2/params/OutputConfiguration;->semCreateOutputConfiguration(Landroid/util/Size;Ljava/lang/Class;I)Landroid/hardware/camera2/params/OutputConfiguration;
    public static android.hardware.camera2.params.OutputConfiguration m_b15635401a(android.util.Size a0, java.lang.Class a1, int a2) { return null; }
    // Landroid/hardware/display/DisplayManager;->semCheckScreenSharingSupported()I
    public static int m_6f4b09c12a(android.hardware.display.DisplayManager self) { return 0; }
    // Landroid/hardware/display/DisplayManager;->semConnectWifiDisplay(Landroid/hardware/display/SemWifiDisplayConfig;Landroid/hardware/display/DisplayManager$SemWifiDisplayConnectionCallback;Landroid/os/Handler;)V
    public static void m_96662ad233(android.hardware.display.DisplayManager self, android.hardware.display.SemWifiDisplayConfig a0, java.lang.Object a1, android.os.Handler a2) {  }
    // Landroid/hardware/display/DisplayManager;->semDisconnectDevice()V
    public static void m_72109421e0(android.hardware.display.DisplayManager self) {  }
    // Landroid/hardware/display/DisplayManager;->semGetActiveDlnaDevice()Landroid/hardware/display/SemDlnaDevice;
    public static android.hardware.display.SemDlnaDevice m_23619ea132(android.hardware.display.DisplayManager self) { return null; }
    // Landroid/hardware/display/DisplayManager;->semGetActiveDlnaState()I
    public static int m_c2d92a7fe1(android.hardware.display.DisplayManager self) { return 0; }
    // Landroid/hardware/display/DisplayManager;->semGetPresentationOwner(I)Ljava/lang/String;
    public static java.lang.String m_d5ab8771a3(android.hardware.display.DisplayManager self, int a0) { return ""; }
    // Landroid/hardware/display/DisplayManager;->semGetScreenSharingStatus()I
    public static int m_e1dd53cf48(android.hardware.display.DisplayManager self) { return 0; }
    // Landroid/hardware/display/DisplayManager;->semGetWifiDisplayStatus()Landroid/hardware/display/SemWifiDisplayStatus;
    public static android.hardware.display.SemWifiDisplayStatus m_41b8b79751(android.hardware.display.DisplayManager self) { return null; }
    // Landroid/hardware/display/DisplayManager;->semIsFitToActiveDisplay()Z
    public static boolean m_60ab96babb(android.hardware.display.DisplayManager self) { return false; }
    // Landroid/hardware/display/DisplayManager;->semPauseWifiDisplay()V
    public static void m_f3124b9471(android.hardware.display.DisplayManager self) {  }
    // Landroid/hardware/display/DisplayManager;->semRegisterDeviceStatusListener(Landroid/hardware/display/SemDeviceStatusListener;Landroid/os/Handler;)V
    public static void m_31f11f2506(android.hardware.display.DisplayManager self, android.hardware.display.SemDeviceStatusListener a0, android.os.Handler a1) {  }
    // Landroid/hardware/display/DisplayManager;->semRegisterDisplayVolumeKeyListener(Landroid/hardware/display/SemDisplayVolumeKeyListener;Landroid/os/Handler;)V
    public static void m_67390a41a0(android.hardware.display.DisplayManager self, android.hardware.display.SemDisplayVolumeKeyListener a0, android.os.Handler a1) {  }
    // Landroid/hardware/display/DisplayManager;->semRegisterWifiDisplayParameterListener(Landroid/hardware/display/SemWifiDisplayParameterListener;Landroid/os/Handler;)V
    public static void m_88f33a2d0f(android.hardware.display.DisplayManager self, android.hardware.display.SemWifiDisplayParameterListener a0, android.os.Handler a1) {  }
    // Landroid/hardware/display/DisplayManager;->semResumeWifiDisplay()V
    public static void m_7ea82074bd(android.hardware.display.DisplayManager self) {  }
    // Landroid/hardware/display/DisplayManager;->semSetActiveDlnaState(Landroid/hardware/display/SemDlnaDevice;I)V
    public static void m_b30202bd24(android.hardware.display.DisplayManager self, android.hardware.display.SemDlnaDevice a0, int a1) {  }
    // Landroid/hardware/display/DisplayManager;->semSetTemporaryBrightness(F)V
    public static void m_50f77a636b(android.hardware.display.DisplayManager self, float a0) {  }
    // Landroid/hardware/display/DisplayManager;->semSetWifiDisplayVolume(I)V
    public static void m_d1548263a5(android.hardware.display.DisplayManager self, int a0) {  }
    // Landroid/hardware/display/DisplayManager;->semSetWifiDisplayVolumeMuted(Z)V
    public static void m_05d7707ea4(android.hardware.display.DisplayManager self, boolean a0) {  }
    // Landroid/hardware/display/DisplayManager;->semStartScanWifiDisplays()V
    public static void m_2e7434c0ea(android.hardware.display.DisplayManager self) {  }
    // Landroid/hardware/display/DisplayManager;->semStartScanWifiDisplays(II)V
    public static void m_aa5340341a(android.hardware.display.DisplayManager self, int a0, int a1) {  }
    // Landroid/hardware/display/DisplayManager;->semStopScanWifiDisplays()V
    public static void m_b919dfdfd4(android.hardware.display.DisplayManager self) {  }
    // Landroid/hardware/display/DisplayManager;->semUnregisterDeviceStatusListener(Landroid/hardware/display/SemDeviceStatusListener;)V
    public static void m_b9886bf2d1(android.hardware.display.DisplayManager self, android.hardware.display.SemDeviceStatusListener a0) {  }
    // Landroid/hardware/display/DisplayManager;->semUnregisterDisplayVolumeKeyListener(Landroid/hardware/display/SemDisplayVolumeKeyListener;)V
    public static void m_f15a7f990d(android.hardware.display.DisplayManager self, android.hardware.display.SemDisplayVolumeKeyListener a0) {  }
    // Landroid/hardware/display/DisplayManager;->semUnregisterWifiDisplayParameterListener(Landroid/hardware/display/SemWifiDisplayParameterListener;)V
    public static void m_a217c182b6(android.hardware.display.DisplayManager self, android.hardware.display.SemWifiDisplayParameterListener a0) {  }
    // Landroid/hardware/input/InputManager;->semGetLidState()I
    public static int m_69d660e62e(android.hardware.input.InputManager self) { return 0; }
    // Landroid/hardware/input/InputManager;->semInjectInputEvent(Landroid/view/InputEvent;I)Z
    public static boolean m_f7c8e1b4af(android.hardware.input.InputManager self, android.view.InputEvent a0, int a1) { return false; }
    // Landroid/hardware/input/InputManager;->semRegisterOnMultiFingerGestureListener(Landroid/hardware/input/InputManager$SemOnMultiFingerGestureListener;Landroid/os/Handler;)V
    public static void m_e05402e6e8(android.hardware.input.InputManager self, java.lang.Object a0, android.os.Handler a1) {  }
    // Landroid/hardware/input/InputManager;->semUnregisterOnMultiFingerGestureListener(Landroid/hardware/input/InputManager$SemOnMultiFingerGestureListener;)V
    public static void m_986cb78a4a(android.hardware.input.InputManager self, java.lang.Object a0) {  }
    // Landroid/inputmethodservice/ExtractEditText;->semSetActionModeMenuItemEnabled(IZ)V
    public static void m_7643a94bea(android.inputmethodservice.ExtractEditText self, int a0, boolean a1) {  }
    // Landroid/media/AudioAttributes$Builder;->semAddAudioTag(Ljava/lang/String;)Landroid/media/AudioAttributes$Builder;
    public static android.media.AudioAttributes.Builder m_b9a12cbf37(android.media.AudioAttributes.Builder self, java.lang.String a0) { return self; }
    // Landroid/media/AudioDeviceInfo;->semGetAddress()Ljava/lang/String;
    public static java.lang.String m_d0198b8d24(android.media.AudioDeviceInfo self) { return ""; }
    // Landroid/media/AudioManager;->semDismissVolumePanel()V
    public static void m_335f85bcab(android.media.AudioManager self) {  }
    // Landroid/media/AudioManager;->semGetActiveStreamType()I
    public static int m_322b4adac7() { return 0; }
    // Landroid/media/AudioManager;->semGetAudioFocusedPackageName()Ljava/lang/String;
    public static java.lang.String m_3b0a126b9d(android.media.AudioManager self) { return ""; }
    // Landroid/media/AudioManager;->semGetCurrentDeviceType()I
    public static int m_e758fa9186(android.media.AudioManager self) { return 0; }
    // Landroid/media/AudioManager;->semGetDeviceOut(I)I
    public static int m_f1e9b00a08(int a0) { return 0; }
    // Landroid/media/AudioManager;->semGetEarProtectLimit()I
    public static int m_abd261cd90() { return 0; }
    // Landroid/media/AudioManager;->semGetFineVolume(I)I
    public static int m_9fea304414(android.media.AudioManager self, int a0) { return 0; }
    // Landroid/media/AudioManager;->semGetFineVolume(Landroid/bluetooth/BluetoothDevice;I)I
    public static int m_64cb341167(android.media.AudioManager self, android.bluetooth.BluetoothDevice a0, int a1) { return 0; }
    // Landroid/media/AudioManager;->semGetPinDevice()I
    public static int m_7838135000(android.media.AudioManager self) { return 0; }
    // Landroid/media/AudioManager;->semGetRingerModeInternal()I
    public static int m_d92c96f75e(android.media.AudioManager self) { return self != null ? self.getRingerMode() : 2; }
    // Landroid/media/AudioManager;->semGetSituationVolume(II)F
    public static float m_f986446d2c(android.media.AudioManager self, int a0, int a1) { return 0; }
    // Landroid/media/AudioManager;->semGetStreamType(I)I
    public static int m_2e504dbc64(int a0) { return 0; }
    // Landroid/media/AudioManager;->semIsFmRadioActive()Z
    public static boolean m_7019a43237(android.media.AudioManager self) { return false; }
    // Landroid/media/AudioManager;->semIsRecordActive(I)Z
    public static boolean m_538634881a(android.media.AudioManager self, int a0) { return false; }
    // Landroid/media/AudioManager;->semIsSafeMediaVolumeDeviceOn()Z
    public static boolean m_5319e0da57(android.media.AudioManager self) { return false; }
    // Landroid/media/AudioManager;->semIsScreenCallAvailable()Z
    public static boolean m_5932dc4580(android.media.AudioManager self) { return false; }
    // Landroid/media/AudioManager;->semIsSplitSoundOn()Z
    public static boolean m_2d5ec233f2(android.media.AudioManager self) { return false; }
    // Landroid/media/AudioManager;->semIsUhqSupported()Z
    public static boolean m_96e1124297() { return false; }
    // Landroid/media/AudioManager;->semIsVoiceCallActive()Z
    public static boolean m_83911b1943(android.media.AudioManager self) { return false; }
    // Landroid/media/AudioManager;->semSetFineVolume(III)V
    public static void m_af896ba5bc(android.media.AudioManager self, int a0, int a1, int a2) {  }
    // Landroid/media/AudioManager;->semSetFineVolume(Landroid/bluetooth/BluetoothDevice;III)V
    public static void m_e365973d95(android.media.AudioManager self, android.bluetooth.BluetoothDevice a0, int a1, int a2, int a3) {  }
    // Landroid/media/AudioPlaybackConfiguration;->semGetClientUid()I
    public static int m_366a564566(android.media.AudioPlaybackConfiguration self) { return 0; }
    // Landroid/media/AudioPlaybackConfiguration;->semGetPlayerState()I
    public static int m_28cc0bc175(android.media.AudioPlaybackConfiguration self) { return 0; }
    // Landroid/media/AudioRecord$Builder;->semAddAudioTag(Ljava/lang/String;)Landroid/media/AudioRecord$Builder;
    public static android.media.AudioRecord.Builder m_fd2652a045(android.media.AudioRecord.Builder self, java.lang.String a0) { return self; }
    // Landroid/media/AudioRecord$Builder;->semAllowConcurrentCapture(Z)Landroid/media/AudioRecord$Builder;
    public static android.media.AudioRecord.Builder m_f19db2326b(android.media.AudioRecord.Builder self, boolean a0) { return self; }
    // Landroid/media/MediaExtractor;->semSetRunningMode(I)V
    public static void m_910e4f8baf(android.media.MediaExtractor self, int a0) {  }
    // Landroid/media/MediaMetadataRetriever;->semSetVideoSize(IIZZ)V
    public static void m_f0fa5a14d0(android.media.MediaMetadataRetriever self, int a0, int a1, boolean a2, boolean a3) {  }
    // Landroid/media/MediaPlayer;->semSeekTo(II)V
    public static void m_3107bb987b(android.media.MediaPlayer self, int a0, int a1) {  }
    // Landroid/media/MediaPlayer;->semSetParameter(II)Z
    public static boolean m_501edc6156(android.media.MediaPlayer self, int a0, int a1) { return false; }
    // Landroid/media/MediaRecorder;->semCreatePersistentSurfaceTrack(Ljava/lang/String;Landroid/media/MediaFormat;Landroid/view/Surface;)V
    public static void m_2a8c5b3754(android.media.MediaRecorder self, java.lang.String a0, android.media.MediaFormat a1, android.view.Surface a2) {  }
    // Landroid/media/MediaRecorder;->semCreateSemPersistentSurface()Landroid/view/Surface;
    public static android.view.Surface m_a304af2b8c() { return null; }
    // Landroid/media/MediaRecorder;->semGetInputSource(I)I
    public static int m_514a484ab1(int a0) { return android.media.MediaRecorder.AudioSource.MIC; }
    // Landroid/media/MediaRecorder;->semIsRecording()Z
    public static boolean m_9a76354cf7() { return false; }
    // Landroid/media/MediaRecorder;->semSetAuthor(I)V
    public static void m_471e4e7224(android.media.MediaRecorder self, int a0) {  }
    // Landroid/media/MediaRecorder;->semSetCameraInfo(Ljava/lang/String;)V
    public static void m_1ae1c7a349(android.media.MediaRecorder self, java.lang.String a0) {  }
    // Landroid/media/MediaRecorder;->semSetCameraLensInfo(III)V
    public static void m_a0b5f142d2(android.media.MediaRecorder self, int a0, int a1, int a2) {  }
    // Landroid/media/MediaRecorder;->semSetDurationInterval(I)V
    public static void m_8fb303be2c(android.media.MediaRecorder self, int a0) {  }
    // Landroid/media/MediaRecorder;->semSetFileSizeInterval(JI)V
    public static void m_0099770ce4(android.media.MediaRecorder self, long a0, int a1) {  }
    // Landroid/media/MediaRecorder;->semSetIframeInterval(I)V
    public static void m_e043468d5d(android.media.MediaRecorder self, int a0) {  }
    // Landroid/media/MediaRecorder;->semSetRecordingMode(I)V
    public static void m_e9ae057e48(android.media.MediaRecorder self, int a0) {  }
    // Landroid/media/MediaRecorder;->semSetShutterSoundEnabled(Z)V
    public static void m_3d7904522d(android.media.MediaRecorder self, boolean a0) {  }
    // Landroid/media/MediaRecorder;->semSetStereoCameraInfo(FFF)V
    public static void m_389ef15349(android.media.MediaRecorder self, float a0, float a1, float a2) {  }
    // Landroid/media/MediaRecorder;->semSetVideoFlip(I)V
    public static void m_d5755066ea(android.media.MediaRecorder self, int a0) {  }
    // Landroid/media/MediaRecorder;->semSetVideoQuality(I)V
    public static void m_cce9017512(android.media.MediaRecorder self, int a0) {  }
    // Landroid/media/MediaRouter$RouteInfo;->semGetDeviceAddress()Ljava/lang/String;
    public static java.lang.String m_489f1e739d(android.media.MediaRouter.RouteInfo self) { return ""; }
    // Landroid/media/MediaRouter$RouteInfo;->semGetStatusCode()I
    public static int m_f547353edd(android.media.MediaRouter.RouteInfo self) { return 0; }
    // Landroid/media/Ringtone;->semIsUriValid()Z
    public static boolean m_eb77f0d19a(android.media.Ringtone self) { return false; }
    // Landroid/media/SoundPool;->semSetSituationType(ILjava/lang/String;)V
    public static void m_2b5e25ef93(android.media.SoundPool self, int a0, java.lang.String a1) {  }
    // Landroid/media/SoundPool;->semSetStreamType(I)V
    public static void m_3065c22b2d(android.media.SoundPool self, int a0) {  }
    // Landroid/media/Spatializer;->semSetEnabled(Z)V
    public static void m_c56dea011e(android.media.Spatializer self, boolean a0) {  }
    // Landroid/media/TimedText;->semGetObject(I)Ljava/lang/Object;
    public static java.lang.Object m_48ab6ed790(android.media.TimedText self, int a0) { return null; }
    // Landroid/media/ToneGenerator;->semSetSituationType(Ljava/lang/String;)V
    public static void m_d20f81a12a(android.media.ToneGenerator self, java.lang.String a0) {  }
    // Landroid/media/ToneGenerator;->semSetVolume(F)V
    public static void m_be3b50c665(android.media.ToneGenerator self, float a0) {  }
    // Landroid/os/BatteryManager;->semGetDeviceBatteryInfos()[Lcom/samsung/android/os/SemCompanionDeviceBatteryInfo;
    public static com.samsung.android.os.SemCompanionDeviceBatteryInfo[] m_28dcda361b(android.os.BatteryManager self) { return new com.samsung.android.os.SemCompanionDeviceBatteryInfo[0]; }
    // Landroid/os/Debug;->semIsProductDev()Z
    public static boolean m_d7c8d6a845() { return false; }
    // Landroid/os/PowerManager;->semGetMaximumScreenBrightnessSetting()I
    public static int m_7e24eb027e(android.os.PowerManager self) { return 0; }
    // Landroid/os/PowerManager;->semGetMinimumScreenBrightnessSetting()I
    public static int m_a4549ed7cc(android.os.PowerManager self) { return 0; }
    // Landroid/os/PowerManager;->semGoToSleep(J)V
    public static void m_066a36d6b2(android.os.PowerManager self, long a0) {  }
    // Landroid/os/PowerManager;->semGoToSleep(JII)V
    public static void m_3b2c93a651(android.os.PowerManager self, long a0, int a1, int a2) {  }
    // Landroid/os/PowerManager;->semIsSubAutoBrightnessSupported()Z
    public static boolean m_8205617462(android.os.PowerManager self) { return false; }
    // Landroid/os/PowerManager;->semSetAutoBrightnessLimit(FF)V
    public static void m_2d3517e8bb(android.os.PowerManager self, float a0, float a1) {  }
    // Landroid/os/PowerManager;->semSetLcdFlashModeEnabled(ZLandroid/os/IBinder;)V
    public static void m_87167e9eca(android.os.PowerManager self, boolean a0, android.os.IBinder a1) {  }
    // Landroid/os/PowerManager;->semWakeUp(JILjava/lang/String;)V
    public static void m_b0b45bca15(android.os.PowerManager self, long a0, int a1, java.lang.String a2) {  }
    // Landroid/os/UserHandle;->semGetCallingUserId()I
    public static int m_3e43e80384() { return android.os.Process.myUid() / 100000; }
    // Landroid/os/UserHandle;->semGetIdentifier()I
    public static int m_332f7d45d0(android.os.UserHandle self) { return android.os.Process.myUid() / 100000; }
    // Landroid/os/UserHandle;->semGetMyUserId()I
    public static int m_7ab10445f5() { return android.os.Process.myUid() / 100000; }
    // Landroid/os/UserHandle;->semGetUserId(I)I
    public static int m_a1b63fa93f(int a0) { return 0; }
    // Landroid/os/UserHandle;->semOf(I)Landroid/os/UserHandle;
    public static android.os.UserHandle m_708f5e72ec(int a0) { return android.os.UserHandle.getUserHandleForUid(a0 * 100000); }
    // Landroid/os/UserManager;->semGetSemUserInfo(I)Landroid/content/pm/SemUserInfo;
    public static android.content.pm.SemUserInfo m_670adbee51(android.os.UserManager self, int a0) { return null; }
    // Landroid/os/UserManager;->semGetUsers()Ljava/util/List;
    public static java.util.List m_a4e4d36b3b(android.os.UserManager self) { return new java.util.ArrayList(); }
    // Landroid/os/UserManager;->semIsGuestUser()Z
    public static boolean m_7b2ccc4f30(android.os.UserManager self) { return false; }
    // Landroid/os/UserManager;->semIsManagedProfile()Z
    public static boolean m_fbb1a941cd(android.os.UserManager self) { return false; }
    // Landroid/os/VibrationAttributes$Builder;->semAddTag(Ljava/lang/String;)Landroid/os/VibrationAttributes$Builder;
    public static android.os.VibrationAttributes.Builder m_35f8d67dd7(android.os.VibrationAttributes.Builder self, java.lang.String a0) { return self; }
    // Landroid/os/VibrationEffect;->semApplyEffectStrength(I)Landroid/os/VibrationEffect;
    public static android.os.VibrationEffect m_32fbbd5ad6(android.os.VibrationEffect self, int a0) { return self; }
    // Landroid/os/VibrationEffect;->semCreateWaveform(II)Landroid/os/VibrationEffect;
    public static android.os.VibrationEffect m_eabf6ff6f7(int a0, int a1) { return android.os.VibrationEffect.createOneShot(25L, android.os.VibrationEffect.DEFAULT_AMPLITUDE); }
    // Landroid/os/VibrationEffect;->semCreateWaveform(IILandroid/os/VibrationEffect$SemMagnitudeType;)Landroid/os/VibrationEffect;
    public static android.os.VibrationEffect m_244297938d(int a0, int a1, java.lang.Object a2) { return android.os.VibrationEffect.createOneShot(25L, android.os.VibrationEffect.DEFAULT_AMPLITUDE); }
    // Landroid/os/VibrationEffect;->semSetMagnitudeType(Landroid/os/VibrationEffect$SemMagnitudeType;)V
    public static void m_9fe8e7183d(android.os.VibrationEffect self, java.lang.Object a0) {  }
    // Landroid/os/Vibrator;->semGetNumberOfSupportedPatterns()I
    public static int m_594cb6a82f(android.os.Vibrator self) { return 0; }
    // Landroid/os/Vibrator;->semGetSupportedVibrationType()I
    public static int m_325449097a(android.os.Vibrator self) { return 0; }
    // Landroid/os/Vibrator;->semIsVibrating()Z
    public static boolean m_147be19830(android.os.Vibrator self) { return false; }
    // Landroid/os/storage/StorageManager;->semManageExternalStorage(Ljava/lang/String;I)V
    public static void m_9207b6b027(android.os.storage.StorageManager self, java.lang.String a0, int a1) {  }
    // Landroid/os/storage/StorageManager;->semMoveFileAtData(Ljava/lang/String;Ljava/lang/String;)Z
    public static boolean m_cbaf6b0e96(android.os.storage.StorageManager self, java.lang.String a0, java.lang.String a1) { return false; }
    // Landroid/os/storage/StorageVolume;->semGetPath()Ljava/lang/String;
    public static java.lang.String m_94d1e3f7b8(android.os.storage.StorageVolume self) { return ""; }
    // Landroid/os/storage/StorageVolume;->semGetSubSystem()Ljava/lang/String;
    public static java.lang.String m_9b33ae8e1c(android.os.storage.StorageVolume self) { return ""; }
    // Landroid/provider/Settings$Global;->semGetIntForUser(Landroid/content/ContentResolver;Ljava/lang/String;II)I
    public static int m_44086bbe40(android.content.ContentResolver a0, java.lang.String a1, int a2, int a3) { return android.provider.Settings.Global.getInt(a0, a1, a2); }
    // Landroid/provider/Settings$Global;->semGetStringForUser(Landroid/content/ContentResolver;Ljava/lang/String;I)Ljava/lang/String;
    public static java.lang.String m_4ae9229f12(android.content.ContentResolver a0, java.lang.String a1, int a2) { return android.provider.Settings.Global.getString(a0, a1); }
    // Landroid/provider/Settings$Secure;->getInt(Landroid/content/ContentResolver;Ljava/lang/String;)I
    public static int m_554d88a40d(android.content.ContentResolver a0, java.lang.String a1) { return port.samsung.RoutinesCompat.secureGetInt(a0, a1); }
    // Landroid/provider/Settings$Secure;->getInt(Landroid/content/ContentResolver;Ljava/lang/String;I)I
    public static int m_56cd4015fc(android.content.ContentResolver a0, java.lang.String a1, int a2) { return port.samsung.RoutinesCompat.secureGetInt(a0, a1, a2); }
    // Landroid/provider/Settings$Secure;->putInt(Landroid/content/ContentResolver;Ljava/lang/String;I)Z
    public static boolean m_ba1e8321d7(android.content.ContentResolver a0, java.lang.String a1, int a2) { return port.samsung.RoutinesCompat.securePutInt(a0, a1, a2); }
    // Landroid/provider/Settings$Secure;->semGetIntForUser(Landroid/content/ContentResolver;Ljava/lang/String;II)I
    public static int m_b0c6812c4a(android.content.ContentResolver a0, java.lang.String a1, int a2, int a3) { return android.provider.Settings.Secure.getInt(a0, a1, a2); }
    // Landroid/provider/Settings$Secure;->semGetStringForUser(Landroid/content/ContentResolver;Ljava/lang/String;I)Ljava/lang/String;
    public static java.lang.String m_f85d7d3538(android.content.ContentResolver a0, java.lang.String a1, int a2) { return android.provider.Settings.Secure.getString(a0, a1); }
    // Landroid/provider/Settings$Secure;->semPutIntForUser(Landroid/content/ContentResolver;Ljava/lang/String;II)Z
    public static boolean m_9a74f9b2ac(android.content.ContentResolver a0, java.lang.String a1, int a2, int a3) { try { return android.provider.Settings.Secure.putInt(a0, a1, a2); } catch (Throwable t) { return false; } }
    // Landroid/provider/Settings$System;->semGetIntForUser(Landroid/content/ContentResolver;Ljava/lang/String;II)I
    public static int m_da7e4f9f58(android.content.ContentResolver a0, java.lang.String a1, int a2, int a3) { return android.provider.Settings.System.getInt(a0, a1, a2); }
    // Landroid/provider/Settings$System;->semGetStringForUser(Landroid/content/ContentResolver;Ljava/lang/String;I)Ljava/lang/String;
    public static java.lang.String m_de8dc99c4d(android.content.ContentResolver a0, java.lang.String a1, int a2) { return android.provider.Settings.System.getString(a0, a1); }
    // Landroid/provider/Settings$System;->semPutIntForUser(Landroid/content/ContentResolver;Ljava/lang/String;II)Z
    public static boolean m_27d9d7166d(android.content.ContentResolver a0, java.lang.String a1, int a2, int a3) { try { return android.provider.Settings.System.putInt(a0, a1, a2); } catch (Throwable t) { return false; } }
    // Landroid/provider/Telephony$Threads;->semGetOrCreateThreadId(Landroid/content/Context;Ljava/util/Set;ZII)J
    public static long m_0103ad4ec6(android.content.Context a0, java.util.Set a1, boolean a2, int a3, int a4) { return 0; }
    // Landroid/service/quicksettings/TileService;->semFireToggleStateChanged(ZZ)V
    public static void m_19ae56d466(android.service.quicksettings.TileService self, boolean a0, boolean a1) {  }
    // Landroid/service/quicksettings/TileService;->semUpdateDetailView()V
    public static void m_28a45786ef(android.service.quicksettings.TileService self) {  }
    // Landroid/telephony/PhoneNumberUtils;->semCompareStrictly(Ljava/lang/String;Ljava/lang/String;Z)Z
    public static boolean m_d45e37b970(java.lang.String a0, java.lang.String a1, boolean a2) { return false; }
    // Landroid/telephony/PhoneNumberUtils;->semIsEmergencyNumber(ILjava/lang/String;)Z
    public static boolean m_ca05bff433(int a0, java.lang.String a1) { return false; }
    // Landroid/telephony/ServiceState;->semGetVoiceRoamingType()I
    public static int m_d9d82ad5f7(android.telephony.ServiceState self) { return 0; }
    // Landroid/telephony/ServiceState;->semIsOnlyPsRegistered()Z
    public static boolean m_9f382a85e6(android.telephony.ServiceState self) { return false; }
    // Landroid/telephony/SmsManager;->semDisableCellBroadcastRange(II)Z
    public static boolean m_c2cbb32f08(android.telephony.SmsManager self, int a0, int a1) { return false; }
    // Landroid/telephony/SmsManager;->semDivideMessage(Ljava/lang/String;I)Ljava/util/ArrayList;
    public static java.util.ArrayList m_72c4275a74(android.telephony.SmsManager self, java.lang.String a0, int a1) { return new java.util.ArrayList(); }
    // Landroid/telephony/SmsManager;->semEnableCellBroadcastRange(II)Z
    public static boolean m_1cca68c2ab(android.telephony.SmsManager self, int a0, int a1) { return false; }
    // Landroid/telephony/SmsManager;->semGetCbSettings()Lcom/samsung/android/telephony/gsm/SemCbConfig;
    public static com.samsung.android.telephony.gsm.SemCbConfig m_94ec0a1b64(android.telephony.SmsManager self) { return null; }
    // Landroid/telephony/SmsManager;->semGetSMSPAvailable()Z
    public static boolean m_192071f3a6(android.telephony.SmsManager self) { return false; }
    // Landroid/telephony/SmsManager;->semSendMultipartTextMessage(Ljava/lang/String;Ljava/lang/String;Ljava/util/ArrayList;Ljava/util/ArrayList;Ljava/util/ArrayList;ZIII)V
    public static void m_090bc16fbe(android.telephony.SmsManager self, java.lang.String a0, java.lang.String a1, java.util.ArrayList a2, java.util.ArrayList a3, java.util.ArrayList a4, boolean a5, int a6, int a7, int a8) {  }
    // Landroid/telephony/SmsManager;->semSendMultipartTextMessage(Ljava/lang/String;Ljava/lang/String;Ljava/util/ArrayList;Ljava/util/ArrayList;Ljava/util/ArrayList;ZIIII)V
    public static void m_9ffe9dd18f(android.telephony.SmsManager self, java.lang.String a0, java.lang.String a1, java.util.ArrayList a2, java.util.ArrayList a3, java.util.ArrayList a4, boolean a5, int a6, int a7, int a8, int a9) {  }
    // Landroid/telephony/TelephonyManager;->getSupportedRadioAccessFamily()J
    public static long m_be25549359(android.telephony.TelephonyManager self) { try { return self != null ? self.getSupportedRadioAccessFamily() : 0x8FFFFL; } catch (Throwable t) { return 0x8FFFFL; } }
    // Landroid/telephony/TelephonyManager;->semCharToGsm(CZ)I
    public static int m_dd7d027fb9(char a0, boolean a1) { return 0; }
    // Landroid/telephony/TelephonyManager;->semConvertEachCharacter(C)C
    public static char m_b499654b15(char a0) { return 0; }
    // Landroid/telephony/TelephonyManager;->semFindGsmSeptetLimitIndex(Ljava/lang/String;IIII)I
    public static int m_9b710a8477(java.lang.String a0, int a1, int a2, int a3, int a4) { return 0; }
    // Landroid/telephony/TelephonyManager;->semGetCallState(I)I
    public static int m_a1c11d1a13(android.telephony.TelephonyManager self, int a0) { return 0; }
    // Landroid/telephony/TelephonyManager;->semGetDataServiceState()I
    public static int m_c9e336788d(android.telephony.TelephonyManager self) { return 0; }
    // Landroid/telephony/TelephonyManager;->semGetDataServiceState(I)I
    public static int m_7b7ee62b15(android.telephony.TelephonyManager self, int a0) { return 0; }
    // Landroid/telephony/TelephonyManager;->semGetDataState(I)I
    public static int m_5e77e1f974(android.telephony.TelephonyManager self, int a0) { return 0; }
    // Landroid/telephony/TelephonyManager;->semGetNetworkType(I)I
    public static int m_81568ff241(android.telephony.TelephonyManager self, int a0) { return 0; }
    // Landroid/telephony/TelephonyManager;->semGetSdnAvailable()Z
    public static boolean m_7780a94390(android.telephony.TelephonyManager self) { return false; }
    // Landroid/telephony/TelephonyManager;->semGetTelephonyProperty(ILjava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    public static java.lang.String m_7e17d6aab7(int a0, java.lang.String a1, java.lang.String a2) { return ""; }
    // Landroid/telephony/TelephonyManager;->semHasIccCard(I)Z
    public static boolean m_29f06befd9(android.telephony.TelephonyManager self, int a0) { return false; }
    // Landroid/telephony/TelephonyManager;->semIsInEmergencyCallbackMode()Z
    public static boolean m_b786503499(android.telephony.TelephonyManager self) { return false; }
    // Landroid/telephony/TelephonyManager;->semIsSimFdnEnabled()Z
    public static boolean m_310f3231f5(android.telephony.TelephonyManager self) { return false; }
    // Landroid/telephony/TelephonyManager;->semIsVideoCall()Z
    public static boolean m_742b8ef287(android.telephony.TelephonyManager self) { return false; }
    // Landroid/telephony/TelephonyManager;->semIsVoNrEnabled()Z
    public static boolean m_868449644c(android.telephony.TelephonyManager self) { return false; }
    // Landroid/telephony/TelephonyManager;->semStringToGsm8BitPacked(Ljava/lang/String;)[B
    public static byte[] m_658b9e015b(java.lang.String a0) { return new byte[0]; }
    // Landroid/text/TextUtils;->semGetPrefixCharForSpan(Landroid/text/TextPaint;Ljava/lang/CharSequence;[C)[C
    public static char[] m_65f6f5bd74(android.text.TextPaint a0, java.lang.CharSequence a1, char[] a2) { return new char[0]; }
    // Landroid/util/Log;->secD(Ljava/lang/String;Ljava/lang/String;)I
    public static int m_5787783ea4(java.lang.String a0, java.lang.String a1) { return 0; }
    // Landroid/util/Log;->secD(Ljava/lang/String;Ljava/lang/String;Ljava/lang/Throwable;)I
    public static int m_40f5eb11f0(java.lang.String a0, java.lang.String a1, java.lang.Throwable a2) { return 0; }
    // Landroid/util/Log;->secE(Ljava/lang/String;Ljava/lang/String;)I
    public static int m_5e020cf2cb(java.lang.String a0, java.lang.String a1) { return 0; }
    // Landroid/util/Log;->secE(Ljava/lang/String;Ljava/lang/String;Ljava/lang/Throwable;)I
    public static int m_bdf3cb635e(java.lang.String a0, java.lang.String a1, java.lang.Throwable a2) { return 0; }
    // Landroid/util/Log;->secI(Ljava/lang/String;Ljava/lang/String;)I
    public static int m_ff0e153bd1(java.lang.String a0, java.lang.String a1) { return 0; }
    // Landroid/util/Log;->secI(Ljava/lang/String;Ljava/lang/String;Ljava/lang/Throwable;)I
    public static int m_cbd55a5f7b(java.lang.String a0, java.lang.String a1, java.lang.Throwable a2) { return 0; }
    // Landroid/util/Log;->secV(Ljava/lang/String;Ljava/lang/String;)I
    public static int m_1ae84b70b8(java.lang.String a0, java.lang.String a1) { return 0; }
    // Landroid/util/Log;->secV(Ljava/lang/String;Ljava/lang/String;Ljava/lang/Throwable;)I
    public static int m_5195aa2e10(java.lang.String a0, java.lang.String a1, java.lang.Throwable a2) { return 0; }
    // Landroid/util/Log;->secW(Ljava/lang/String;Ljava/lang/String;)I
    public static int m_ead08600a4(java.lang.String a0, java.lang.String a1) { return 0; }
    // Landroid/util/Log;->secW(Ljava/lang/String;Ljava/lang/String;Ljava/lang/Throwable;)I
    public static int m_f6b40f42b9(java.lang.String a0, java.lang.String a1, java.lang.Throwable a2) { return 0; }
    // Landroid/view/Display;->semGetType()I
    public static int m_35ce0ba902(android.view.Display self) { return 0; }
    // Landroid/view/HapticFeedbackConstants;->semGetVibrationIndex(I)I
    public static int m_577f3157ce(int a0) { return android.view.HapticFeedbackConstants.CLOCK_TICK; }
    // Landroid/view/KeyEvent;->semSetDisplayId(I)V
    public static void m_306740d9b5(android.view.KeyEvent self, int a0) {  }
    // Landroid/view/MotionEvent;->semGetDisplayId()I
    public static int m_a4e11a6d74(android.view.MotionEvent self) { return 0; }
    // Landroid/view/MotionEvent;->semObtain(JJII[Landroid/view/MotionEvent$PointerProperties;[Landroid/view/MotionEvent$PointerCoords;IIIFFIIII)Landroid/view/MotionEvent;
    public static android.view.MotionEvent m_673733e91f(long a0, long a1, int a2, int a3, android.view.MotionEvent.PointerProperties[] a4, android.view.MotionEvent.PointerCoords[] a5, int a6, int a7, int a8, float a9, float a10, int a11, int a12, int a13, int a14) { return null; }
    // Landroid/view/PointerIcon;->semSetDefaultPointerIcon(ILandroid/view/PointerIcon;)V
    public static void m_7a50aa404b(int a0, android.view.PointerIcon a1) {  }
    // Landroid/view/SurfaceView;->semResetRenderNodePosition()V
    public static void m_7bbee32aac(android.view.SurfaceView self) {  }
    // Landroid/view/View$DragShadowBuilder;->semSetLastTouchPoint(FF)V
    public static void m_5b992cf221(android.view.View.DragShadowBuilder self, float a0, float a1) {  }
    // Landroid/view/View;->semClearAccessibilityFocus()V
    public static void m_b86994a909(android.view.View self) {  }
    // Landroid/view/View;->semGetHoverPopup(Z)Lcom/samsung/android/widget/SemHoverPopupWindow;
    public static com.samsung.android.widget.SemHoverPopupWindow m_8f71cc15eb(android.view.View self, boolean a0) { return null; }
    // Landroid/view/View;->semGetRoundedCorners()I
    public static int m_fca5ef9b90(android.view.View self) { return port.samsung.RoutinesCompat.getRoundedCornersCompat(self); }
    // Landroid/view/View;->semRequestAccessibilityFocus()Z
    public static boolean m_5046881cf1(android.view.View self) { if (self != null) self.sendAccessibilityEvent(android.view.accessibility.AccessibilityEvent.TYPE_VIEW_FOCUSED); return false; }
    // Landroid/view/View;->semSetBlurInfo(Landroid/view/SemBlurInfo;)V
    public static void m_fa5c934d52(android.view.View self, android.view.SemBlurInfo a0) {  }
    // Landroid/view/View;->semSetBlurRadius(I)V
    public static void m_5603efdbf4(android.view.View self, int a0) {  }
    // Landroid/view/View;->semSetDisplayCutoutBackgroundColor(I)V
    public static void m_4416dbaeb2(android.view.View self, int a0) {  }
    // Landroid/view/View;->semSetHoverPopupType(I)V
    public static void m_4677d355a0(android.view.View self, int a0) {  }
    // Landroid/view/View;->semSetPointerIcon(ILandroid/view/PointerIcon;)V
    public static void m_3850384da7(android.view.View self, int a0, android.view.PointerIcon a1) {  }
    // Landroid/view/View;->semSetRoundedCornerColor(II)V
    public static void m_2bd4405d3e(android.view.View self, int a0, int a1) {  }
    // Landroid/view/View;->semSetRoundedCorners(I)V
    public static void m_ffa2ee5ae0(android.view.View self, int a0) { port.samsung.RoutinesCompat.setRoundedCornersCompat(self, a0); }
    // Landroid/view/View;->semSetRoundedCorners(ILandroid/util/Pair;)V
    public static void m_d18cfa2c3e(android.view.View self, int a0, android.util.Pair a1) { port.samsung.RoutinesCompat.setRoundedCornersCompat(self, a0, a1); }
    // Landroid/view/View;->semSetVerticalScrollBarPadding(Z)V
    public static void m_5f0f7429e3(android.view.View self, boolean a0) {  }
    // Landroid/view/View;->semSetVerticalScrollBarPaddingPosition(I)V
    public static void m_660ae19e29(android.view.View self, int a0) {  }
    // Landroid/view/View;->semUpdateClipData(Landroid/content/ClipData;)Z
    public static boolean m_80be647182(android.view.View self, android.content.ClipData a0) { return false; }
    // Landroid/view/ViewGroup$MarginLayoutParams;->semSetMarginsRelative(IIII)V
    public static void m_583e1528d5(android.view.ViewGroup.MarginLayoutParams self, int a0, int a1, int a2, int a3) { if (self != null) { self.setMarginStart(a0); self.topMargin = a1; self.setMarginEnd(a2); self.bottomMargin = a3; } }
    // Landroid/view/ViewGroup;->semClearAccessibilityFocus()V
    public static void m_17485cca00(android.view.ViewGroup self) {  }
    // Landroid/view/ViewGroup;->semRequestAccessibilityFocus()Z
    public static boolean m_02b0d2a784(android.view.ViewGroup self) { return false; }
    // Landroid/view/ViewGroup;->semSetBlurInfo(Landroid/view/SemBlurInfo;)V
    public static void m_c8c1b8d369(android.view.ViewGroup self, android.view.SemBlurInfo a0) {  }
    // Landroid/view/ViewGroup;->semSetBlurRadius(I)V
    public static void m_6143c6d438(android.view.ViewGroup self, int a0) {  }
    // Landroid/view/ViewGroup;->semSetGfxImageFilter(Lcom/samsung/android/graphics/SemGfxImageFilter;)V
    public static void m_e3ac9f1768(android.view.ViewGroup self, com.samsung.android.graphics.SemGfxImageFilter a0) {  }
    // Landroid/view/ViewGroup;->semSetRoundedCornerColor(II)V
    public static void m_ae5b9c4d8d(android.view.ViewGroup self, int a0, int a1) {  }
    // Landroid/view/ViewGroup;->semSetRoundedCorners(I)V
    public static void m_fbcb4ca915(android.view.ViewGroup self, int a0) { port.samsung.RoutinesCompat.setRoundedCornersCompat(self, a0); }
    // Landroid/view/ViewGroup;->semSetRoundedCorners(ILandroid/util/Pair;)V
    public static void m_f13500ca51(android.view.ViewGroup self, int a0, android.util.Pair a1) { port.samsung.RoutinesCompat.setRoundedCornersCompat(self, a0, a1); }
    // Landroid/view/ViewGroup;->semSetVerticalScrollBarPadding(Z)V
    public static void m_c2d07a62aa(android.view.ViewGroup self, boolean a0) {  }
    // Landroid/view/ViewGroup;->semSetVerticalScrollBarPaddingPosition(I)V
    public static void m_ce51f4cc95(android.view.ViewGroup self, int a0) {  }
    // Landroid/view/WindowManager$LayoutParams;->semAddExtensionFlags(I)V
    public static void m_71672aad06(android.view.WindowManager.LayoutParams self, int a0) {  }
    // Landroid/view/WindowManager$LayoutParams;->semAddPrivateFlags(I)V
    public static void m_313c581a9f(android.view.WindowManager.LayoutParams self, int a0) {  }
    // Landroid/view/WindowManager$LayoutParams;->semClearExtensionFlags(I)V
    public static void m_6eb721b252(android.view.WindowManager.LayoutParams self, int a0) {  }
    // Landroid/view/WindowManager$LayoutParams;->semSetEnterDimDuration(J)V
    public static void m_d705455193(android.view.WindowManager.LayoutParams self, long a0) {  }
    // Landroid/view/WindowManager$LayoutParams;->semSetNavigationBarIconColor(I)V
    public static void m_74fb5cacbd(android.view.WindowManager.LayoutParams self, int a0) {  }
    // Landroid/view/WindowManager$LayoutParams;->semSetReceiveInsetsIgnoringZOrder(Z)V
    public static void m_1cb17798a2(android.view.WindowManager.LayoutParams self, boolean a0) {  }
    // Landroid/view/WindowManager$LayoutParams;->semSetScreenDimDuration(J)V
    public static void m_65f46096f0(android.view.WindowManager.LayoutParams self, long a0) {  }
    // Landroid/view/WindowManager$LayoutParams;->semSetScreenTimeout(J)V
    public static void m_17dcc23e06(android.view.WindowManager.LayoutParams self, long a0) {  }
    // Landroid/view/accessibility/AccessibilityManager;->semGetScreenReaderName()Ljava/lang/String;
    public static java.lang.String m_08d62fb0b4(android.view.accessibility.AccessibilityManager self) { return ""; }
    // Landroid/view/accessibility/AccessibilityManager;->semIsScreenReaderEnabled()Z
    public static boolean m_a849fb01ef(android.view.accessibility.AccessibilityManager self) { return self != null && self.isTouchExplorationEnabled(); }
    // Landroid/view/accessibility/AccessibilityManager;->semSetMdnieAccessibilityMode(IZ)Z
    public static boolean m_f35de304c9(android.view.accessibility.AccessibilityManager self, int a0, boolean a1) { return false; }
    // Landroid/view/accessibility/AccessibilityManager;->semSetMdnieColorBlind(ZF)Z
    public static boolean m_f631c1f630(android.view.accessibility.AccessibilityManager self, boolean a0, float a1) { return false; }
    // Landroid/view/accessibility/AccessibilityManager;->semStartFlashNotificationSequence(Landroid/content/Context;I)Z
    public static boolean m_685f55621e(android.view.accessibility.AccessibilityManager self, android.content.Context a0, int a1) { return false; }
    // Landroid/view/accessibility/AccessibilityManager;->semStopFlashNotificationSequence(Landroid/content/Context;)Z
    public static boolean m_981315ba87(android.view.accessibility.AccessibilityManager self, android.content.Context a0) { return false; }
    // Landroid/view/accessibility/AccessibilityManager;->semUpdateAssitantMenu(Landroid/os/Bundle;)V
    public static void m_30953fc0de(android.view.accessibility.AccessibilityManager self, android.os.Bundle a0) {  }
    // Landroid/view/inputmethod/InputMethodManager;->semForceHideSoftInput()Z
    public static boolean m_5a03d00d4c(android.view.inputmethod.InputMethodManager self) { return false; }
    // Landroid/view/inputmethod/InputMethodManager;->semIsAccessoryKeyboard()Z
    public static boolean m_f3b65e7662(android.view.inputmethod.InputMethodManager self) { return false; }
    // Landroid/view/inputmethod/InputMethodManager;->semIsInputMethodShown()Z
    public static boolean m_6f9beea625(android.view.inputmethod.InputMethodManager self) { return false; }
    // Landroid/view/inputmethod/InputMethodManager;->semMinimizeSoftInput(Landroid/os/IBinder;I)Z
    public static boolean m_32972e0b80(android.view.inputmethod.InputMethodManager self, android.os.IBinder a0, int a1) { return self != null && self.hideSoftInputFromWindow(a0, 0); }
    // Landroid/view/inputmethod/InputMethodManager;->semShowSoftInput(ILandroid/os/ResultReceiver;)V
    public static void m_df5dd50c28(android.view.inputmethod.InputMethodManager self, int a0, android.os.ResultReceiver a1) {  }
    // Landroid/widget/AbsListView;->semSetHoverScrollEnabled(Z)V
    public static void m_198ee7e940(android.widget.AbsListView self, boolean a0) {  }
    // Landroid/widget/AbsSeekBar;->semSetMode(I)V
    public static void m_4c44562048(android.widget.AbsSeekBar self, int a0) {  }
    // Landroid/widget/AutoCompleteTextView;->semRequestAccessibilityFocus()Z
    public static boolean m_66382fe8e3(android.widget.AutoCompleteTextView self) { return false; }
    // Landroid/widget/AutoCompleteTextView;->semSetActionModeMenuItemEnabled(IZ)V
    public static void m_6cfeda2255(android.widget.AutoCompleteTextView self, int a0, boolean a1) {  }
    // Landroid/widget/Button;->semClearAccessibilityFocus()V
    public static void m_ce7ce81d84(android.widget.Button self) {  }
    // Landroid/widget/Button;->semRequestAccessibilityFocus()Z
    public static boolean m_96c4167a51(android.widget.Button self) { return false; }
    // Landroid/widget/Button;->semSetBlurInfo(Landroid/view/SemBlurInfo;)V
    public static void m_f278846f06(android.widget.Button self, android.view.SemBlurInfo a0) {  }
    // Landroid/widget/Button;->semSetButtonShapeEnabled(Z)V
    public static void m_68e001b97c(android.widget.Button self, boolean a0) {  }
    // Landroid/widget/Button;->semSetButtonShapeEnabled(ZI)V
    public static void m_a50f6c311c(android.widget.Button self, boolean a0, int a1) {  }
    // Landroid/widget/Button;->semSetHoverPopupType(I)V
    public static void m_2e0766ce72(android.widget.Button self, int a0) {  }
    // Landroid/widget/CheckBox;->semSetHoverPopupType(I)V
    public static void m_d220c4a679(android.widget.CheckBox self, int a0) {  }
    // Landroid/widget/CompoundButton;->semSetHoverPopupType(I)V
    public static void m_d4b55d79c1(android.widget.CompoundButton self, int a0) {  }
    // Landroid/widget/EditText;->semHideCursorControllers()V
    public static void m_fe951c7e4b(android.widget.EditText self) {  }
    // Landroid/widget/EditText;->semRequestAccessibilityFocus()Z
    public static boolean m_216e2e8727(android.widget.EditText self) { return false; }
    // Landroid/widget/EditText;->semSetActionModeMenuItemEnabled(IZ)V
    public static void m_26e142cc79(android.widget.EditText self, int a0, boolean a1) {  }
    // Landroid/widget/EditText;->semSetHoverPopupType(I)V
    public static void m_344c18d316(android.widget.EditText self, int a0) {  }
    // Landroid/widget/FrameLayout;->semClearAccessibilityFocus()V
    public static void m_980147cc4f(android.widget.FrameLayout self) {  }
    // Landroid/widget/FrameLayout;->semGetHoverPopup(Z)Lcom/samsung/android/widget/SemHoverPopupWindow;
    public static com.samsung.android.widget.SemHoverPopupWindow m_f0da6a6c74(android.widget.FrameLayout self, boolean a0) { return null; }
    // Landroid/widget/FrameLayout;->semRequestAccessibilityFocus()Z
    public static boolean m_d991595f00(android.widget.FrameLayout self) { return false; }
    // Landroid/widget/FrameLayout;->semSetBlurInfo(Landroid/view/SemBlurInfo;)V
    public static void m_1d4dfe0eda(android.widget.FrameLayout self, android.view.SemBlurInfo a0) {  }
    // Landroid/widget/FrameLayout;->semSetHoverPopupType(I)V
    public static void m_acba275593(android.widget.FrameLayout self, int a0) {  }
    // Landroid/widget/FrameLayout;->semSetRoundedCornerColor(II)V
    public static void m_44558ae742(android.widget.FrameLayout self, int a0, int a1) {  }
    // Landroid/widget/FrameLayout;->semSetRoundedCorners(I)V
    public static void m_168c775262(android.widget.FrameLayout self, int a0) { port.samsung.RoutinesCompat.setRoundedCornersCompat(self, a0); }
    // Landroid/widget/FrameLayout;->semSetRoundedCorners(ILandroid/util/Pair;)V
    public static void m_4f8438bfa5(android.widget.FrameLayout self, int a0, android.util.Pair a1) { port.samsung.RoutinesCompat.setRoundedCornersCompat(self, a0, a1); }
    // Landroid/widget/GridView;->semSetFastScrollCustomEffectEnabled(Z)V
    public static void m_249d2b437e(android.widget.GridView self, boolean a0) {  }
    // Landroid/widget/GridView;->semSetGoToTopEnabled(Z)V
    public static void m_f6a16fd4af(android.widget.GridView self, boolean a0) {  }
    // Landroid/widget/GridView;->semSetGoToTopEnabled(ZI)V
    public static void m_cbd9ffd7a1(android.widget.GridView self, boolean a0, int a1) {  }
    // Landroid/widget/HorizontalScrollView;->semRequestAccessibilityFocus()Z
    public static boolean m_00e87b2213(android.widget.HorizontalScrollView self) { return false; }
    // Landroid/widget/ImageButton;->semSetBlurInfo(Landroid/view/SemBlurInfo;)V
    public static void m_4dfd748070(android.widget.ImageButton self, android.view.SemBlurInfo a0) {  }
    // Landroid/widget/ImageButton;->semSetHoverPopupType(I)V
    public static void m_c74ed7a24c(android.widget.ImageButton self, int a0) {  }
    // Landroid/widget/ImageView;->semRequestAccessibilityFocus()Z
    public static boolean m_e7b8d2babf(android.widget.ImageView self) { return false; }
    // Landroid/widget/ImageView;->semSetBlurInfo(Landroid/view/SemBlurInfo;)V
    public static void m_660cfe0cbc(android.widget.ImageView self, android.view.SemBlurInfo a0) {  }
    // Landroid/widget/ImageView;->semSetGfxImageFilter(Lcom/samsung/android/graphics/SemGfxImageFilter;)V
    public static void m_daa1825aa7(android.widget.ImageView self, com.samsung.android.graphics.SemGfxImageFilter a0) {  }
    // Landroid/widget/ImageView;->semSetHoverPopupType(I)V
    public static void m_acec7d1115(android.widget.ImageView self, int a0) {  }
    // Landroid/widget/ImageView;->semSetRoundedCornerColor(II)V
    public static void m_73d24e5a9d(android.widget.ImageView self, int a0, int a1) {  }
    // Landroid/widget/ImageView;->semSetRoundedCorners(I)V
    public static void m_cd9254b32d(android.widget.ImageView self, int a0) { port.samsung.RoutinesCompat.setRoundedCornersCompat(self, a0); }
    // Landroid/widget/LinearLayout$LayoutParams;->semSetMarginsRelative(IIII)V
    public static void m_73983eaa07(android.widget.LinearLayout.LayoutParams self, int a0, int a1, int a2, int a3) {  }
    // Landroid/widget/LinearLayout;->semRequestAccessibilityFocus()Z
    public static boolean m_679a770c9b(android.widget.LinearLayout self) { return false; }
    // Landroid/widget/LinearLayout;->semSetBlurInfo(Landroid/view/SemBlurInfo;)V
    public static void m_1bf86a2f59(android.widget.LinearLayout self, android.view.SemBlurInfo a0) {  }
    // Landroid/widget/LinearLayout;->semSetHoverPopupType(I)V
    public static void m_ac0e936a11(android.widget.LinearLayout self, int a0) {  }
    // Landroid/widget/LinearLayout;->semSetRoundedCornerColor(II)V
    public static void m_fb6487dd91(android.widget.LinearLayout self, int a0, int a1) {  }
    // Landroid/widget/LinearLayout;->semSetRoundedCorners(I)V
    public static void m_b22590932e(android.widget.LinearLayout self, int a0) { port.samsung.RoutinesCompat.setRoundedCornersCompat(self, a0); }
    // Landroid/widget/LinearLayout;->semSetRoundedCorners(ILandroid/util/Pair;)V
    public static void m_15f88808f1(android.widget.LinearLayout self, int a0, android.util.Pair a1) { port.samsung.RoutinesCompat.setRoundedCornersCompat(self, a0, a1); }
    // Landroid/widget/ListView;->semSetBottomColor(I)V
    public static void m_36b4e175a6(android.widget.ListView self, int a0) {  }
    // Landroid/widget/ListView;->semSetGoToTopEnabled(ZI)V
    public static void m_2debd58791(android.widget.ListView self, boolean a0, int a1) {  }
    // Landroid/widget/ListView;->semSetRoundedCornerColor(II)V
    public static void m_6f54093e67(android.widget.ListView self, int a0, int a1) {  }
    // Landroid/widget/ListView;->semSetRoundedCorners(I)V
    public static void m_af9e67c46f(android.widget.ListView self, int a0) { port.samsung.RoutinesCompat.setRoundedCornersCompat(self, a0); }
    // Landroid/widget/RadioButton;->semSetHoverPopupType(I)V
    public static void m_b0bf1953d8(android.widget.RadioButton self, int a0) {  }
    // Landroid/widget/RelativeLayout$LayoutParams;->semSetMarginsRelative(IIII)V
    public static void m_8d7f476e1c(android.widget.RelativeLayout.LayoutParams self, int a0, int a1, int a2, int a3) {  }
    // Landroid/widget/RelativeLayout;->semRequestAccessibilityFocus()Z
    public static boolean m_b4fd364f3d(android.widget.RelativeLayout self) { return false; }
    // Landroid/widget/RelativeLayout;->semSetBlurInfo(Landroid/view/SemBlurInfo;)V
    public static void m_f06e7462fd(android.widget.RelativeLayout self, android.view.SemBlurInfo a0) {  }
    // Landroid/widget/RelativeLayout;->semSetHoverPopupType(I)V
    public static void m_6738a51201(android.widget.RelativeLayout self, int a0) {  }
    // Landroid/widget/RelativeLayout;->semSetRoundedCornerColor(II)V
    public static void m_cd7df63cf7(android.widget.RelativeLayout self, int a0, int a1) {  }
    // Landroid/widget/RelativeLayout;->semSetRoundedCorners(I)V
    public static void m_93031cea09(android.widget.RelativeLayout self, int a0) { port.samsung.RoutinesCompat.setRoundedCornersCompat(self, a0); }
    // Landroid/widget/RemoteViews;->semSetAnimation(Landroid/widget/SemRemoteViewsAnimation;)V
    public static void m_6f3c525bd5(android.widget.RemoteViews self, android.widget.SemRemoteViewsAnimation a0) {  }
    // Landroid/widget/RemoteViews;->semSetBlurInfo(ILandroid/view/SemBlurInfo;)V
    public static void m_0552232f6a(android.widget.RemoteViews self, int a0, android.view.SemBlurInfo a1) {  }
    // Landroid/widget/RemoteViews;->semSetOnLongClickPendingIntent(ILandroid/app/PendingIntent;)V
    public static void m_8fa77de0ab(android.widget.RemoteViews self, int a0, android.app.PendingIntent a1) {  }
    // Landroid/widget/RemoteViews;->semSetOnLongClickPendingIntentTemplate(ILandroid/app/PendingIntent;)V
    public static void m_b654be53d4(android.widget.RemoteViews self, int a0, android.app.PendingIntent a1) {  }
    // Landroid/widget/ScrollView;->semSetRoundedCornerColor(II)V
    public static void m_e5bf7dc360(android.widget.ScrollView self, int a0, int a1) {  }
    // Landroid/widget/ScrollView;->semSetRoundedCorners(I)V
    public static void m_7e07375a9b(android.widget.ScrollView self, int a0) { port.samsung.RoutinesCompat.setRoundedCornersCompat(self, a0); }
    // Landroid/widget/SearchView;->semSetOnUpButtonClickListener(Landroid/view/View$OnClickListener;)V
    public static void m_465319b064(android.widget.SearchView self, android.view.View.OnClickListener a0) {  }
    // Landroid/widget/SearchView;->semSetUpButtonVisibility(I)V
    public static void m_9e76c64ef2(android.widget.SearchView self, int a0) {  }
    // Landroid/widget/SeekBar;->semGetHoverPopup(Z)Lcom/samsung/android/widget/SemHoverPopupWindow;
    public static com.samsung.android.widget.SemHoverPopupWindow m_d3f731f07a(android.widget.SeekBar self, boolean a0) { return null; }
    // Landroid/widget/SeekBar;->semGetThumbBounds()Landroid/graphics/Rect;
    public static android.graphics.Rect m_ff306c3b23(android.widget.SeekBar self) { return null; }
    // Landroid/widget/SeekBar;->semRequestAccessibilityFocus()Z
    public static boolean m_cbf4002502(android.widget.SeekBar self) { return false; }
    // Landroid/widget/SeekBar;->semSetHoverPopupType(I)V
    public static void m_2274f59ba7(android.widget.SeekBar self, int a0) {  }
    // Landroid/widget/SeekBar;->semSetMin(I)V
    public static void m_d07219f8af(android.widget.SeekBar self, int a0) {  }
    // Landroid/widget/SeekBar;->semSetMode(I)V
    public static void m_537c9f0cc2(android.widget.SeekBar self, int a0) {  }
    // Landroid/widget/SeekBar;->semSetOnSeekBarHoverListener(Landroid/widget/SeekBar$SemOnSeekBarHoverListener;)V
    public static void m_b992a771a8(android.widget.SeekBar self, java.lang.Object a0) {  }
    // Landroid/widget/SeekBar;->semSetOverlapPointForDualColor(I)V
    public static void m_65901aecf3(android.widget.SeekBar self, int a0) {  }
    // Landroid/widget/Spinner;->semDismissPopup()V
    public static void m_4bae5304f4(android.widget.Spinner self) {  }
    // Landroid/widget/Switch;->semSetHoverPopupType(I)V
    public static void m_349ca698a3(android.widget.Switch self, int a0) {  }
    // Landroid/widget/TextView;->semClearAccessibilityFocus()V
    public static void m_6835ff27c8(android.widget.TextView self) {  }
    // Landroid/widget/TextView;->semGetHoverPopup(Z)Lcom/samsung/android/widget/SemHoverPopupWindow;
    public static com.samsung.android.widget.SemHoverPopupWindow m_9aa03d1a33(android.widget.TextView self, boolean a0) { return null; }
    // Landroid/widget/TextView;->semRequestAccessibilityFocus()Z
    public static boolean m_1afcd92ff8(android.widget.TextView self) { return false; }
    // Landroid/widget/TextView;->semSetActionModeMenuItemEnabled(IZ)V
    public static void m_4ea2e6be8f(android.widget.TextView self, int a0, boolean a1) {  }
    // Landroid/widget/TextView;->semSetBlurInfo(Landroid/view/SemBlurInfo;)V
    public static void m_865a06dd9e(android.widget.TextView self, android.view.SemBlurInfo a0) {  }
    // Landroid/widget/TextView;->semSetButtonShapeEnabled(Z)V
    public static void m_3d03e2e4fe(android.widget.TextView self, boolean a0) {  }
    // Landroid/widget/TextView;->semSetButtonShapeEnabled(ZI)V
    public static void m_cfe0171182(android.widget.TextView self, boolean a0, int a1) {  }
    // Landroid/widget/TextView;->semSetHoverPopupType(I)V
    public static void m_f8ab60b62a(android.widget.TextView self, int a0) {  }
    // Landroid/widget/TextView;->semSetMultiSelectionEnabled(Z)V
    public static void m_ab722bed44(android.widget.TextView self, boolean a0) {  }
    // Landroid/widget/Toast;->semSetPreferredDisplayType(I)V
    public static void m_93e4d52bb5(android.widget.Toast self, int a0) {  }
    public static int fg_d831a16fd2(android.app.Notification self) { return 0; }
    public static void fp_d831a16fd2(android.app.Notification self, int val) {}
    public static int fg_3d5260ea23(android.app.Notification self) { return 0; }
    public static void fp_3d5260ea23(android.app.Notification self, int val) {}
    public static int fg_af4b93ae62(android.app.Notification self) { return 0; }
    public static void fp_af4b93ae62(android.app.Notification self, int val) {}
    public static java.lang.String fg_90f0a1f76d() { return "android.app.action.ENTER_KNOX_DESKTOP_MODE"; }
    public static void fp_90f0a1f76d(java.lang.String val) {}
    public static java.lang.String fg_dd080e94df() { return "android.app.action.EXIT_KNOX_DESKTOP_MODE"; }
    public static void fp_dd080e94df(java.lang.String val) {}
    public static android.content.ComponentName fg_c2ad5fa3cc(android.appwidget.AppWidgetProviderInfo self) { return null; }
    public static void fp_c2ad5fa3cc(android.appwidget.AppWidgetProviderInfo self, android.content.ComponentName val) {}
    public static int fg_9d98f513c9(android.content.res.Configuration self) { return 0; }
    public static void fp_9d98f513c9(android.content.res.Configuration self, int val) {}
    public static int fg_b7051412a0(android.content.res.Configuration self) { return 0; }
    public static void fp_b7051412a0(android.content.res.Configuration self, int val) {}
    public static int fg_46aaa1c372(android.content.res.Configuration self) { return 0; }
    public static void fp_46aaa1c372(android.content.res.Configuration self, int val) {}
    public static int fg_d11f8c8702(android.content.res.Configuration self) { return 0; }
    public static void fp_d11f8c8702(android.content.res.Configuration self, int val) {}
    public static int fg_d92f0b5039() { return 33; }
    public static void fp_d92f0b5039(int val) {}
    public static int fg_400a6b1adb() { return 3602; }
    public static void fp_400a6b1adb(int val) {}
    public static int fg_0b326e0510() { return 170500; }
    public static void fp_0b326e0510(int val) {}
    public static android.os.UserHandle fg_68a2530ef6() { return android.os.UserHandle.getUserHandleForUid(android.os.Process.myUid()); }
    public static void fp_68a2530ef6(android.os.UserHandle val) {}
    public static android.os.UserHandle fg_c6520fa985() { return android.os.UserHandle.getUserHandleForUid(android.os.Process.myUid()); }
    public static void fp_c6520fa985(android.os.UserHandle val) {}
    public static android.os.UserHandle fg_96415e92f8() { return android.os.UserHandle.getUserHandleForUid(android.os.Process.myUid()); }
    public static void fp_96415e92f8(android.os.UserHandle val) {}
    public static int fg_0b7ebc5b59(android.view.WindowManager.LayoutParams self) { return 0; }
    public static void fp_0b7ebc5b59(android.view.WindowManager.LayoutParams self, int val) {}
}
