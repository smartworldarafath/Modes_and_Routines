package port.samsung;

import android.app.Activity;
import android.content.ContentResolver;
import android.content.Context;
import android.net.Uri;
import android.os.Bundle;
import android.util.Log;

public final class RoutinesCompat {
    private static final String TAG = "RoutinesCompat";
    private static com.samsung.android.location.SemLocationManager sLocationMgr;
    private static com.samsung.android.sepunion.SemEventDelegationManager sEventMgr;
    private static com.samsung.android.wifi.SemWifiManager sWifiMgr;
    private static android.app.SemStatusBarManager sStatusBarMgr;
    private static com.samsung.android.desktopmode.SemDesktopModeManager sDesktopMgr;
    private static com.samsung.android.app.SemExecutableManager sExecMgr;

    private static Context appCtx(Context ctx) {
        if (ctx == null) return null;
        Context app = ctx.getApplicationContext();
        return app != null ? app : ctx;
    }

    public static synchronized Object getSystemService(Context ctx, String name) {
        if (ctx != null && name != null) {
            try {
                Object real = ctx.getSystemService(name);
                if (real != null) return real;
            } catch (Throwable ignored) {}
        }
        if (name == null) return null;
        Context c = appCtx(ctx);
        switch (name) {
            case "sec_location": {
                if (sLocationMgr == null) {
                    sLocationMgr = new com.samsung.android.location.SemLocationManager();
                }
                if (sLocationMgr.mContext == null && c != null) sLocationMgr.mContext = c;
                return sLocationMgr;
            }
            case "semeventdelegator": {
                if (sEventMgr == null) {
                    sEventMgr = new com.samsung.android.sepunion.SemEventDelegationManager(c);
                }
                if (sEventMgr.mContext == null && c != null) sEventMgr.mContext = c;
                return sEventMgr;
            }
            case "semcustomdump":
                return new com.samsung.android.sepunion.SemCustomDumpManager(c);
            case "sem_statusbar": {
                if (sStatusBarMgr == null) {
                    sStatusBarMgr = new android.app.SemStatusBarManager(c);
                }
                if (sStatusBarMgr.mContext == null && c != null) sStatusBarMgr.mContext = c;
                return sStatusBarMgr;
            }
            case "execute": {
                if (sExecMgr == null) {
                    sExecMgr = new com.samsung.android.app.SemExecutableManager(c);
                }
                if (sExecMgr.mContext == null && c != null) sExecMgr.mContext = c;
                return sExecMgr;
            }
            case "desktopmode": {
                if (sDesktopMgr == null) {
                    sDesktopMgr = new com.samsung.android.desktopmode.SemDesktopModeManager();
                }
                return sDesktopMgr;
            }
            case "sem_wifi": {
                if (sWifiMgr == null) {
                    sWifiMgr = new com.samsung.android.wifi.SemWifiManager();
                }
                if (sWifiMgr.mContext == null && c != null) sWifiMgr.mContext = c;
                return sWifiMgr;
            }
            default:
                return null;
        }
    }

    public static Object getSystemService(Activity act, String name) {
        return getSystemService((Context) act, name);
    }

    public static Object getSystemService(Context ctx, Class<?> cls) {
        if (ctx != null && cls != null) {
            try {
                Object real = ctx.getSystemService(cls);
                if (real != null) return real;
            } catch (Throwable ignored) {}
            String cn = cls.getName();
            if ("com.samsung.android.desktopmode.SemDesktopModeManager".equals(cn)) {
                return getSystemService(ctx, "desktopmode");
            } else if ("com.samsung.android.location.SemLocationManager".equals(cn)) {
                return getSystemService(ctx, "sec_location");
            } else if ("com.samsung.android.sepunion.SemEventDelegationManager".equals(cn)) {
                return getSystemService(ctx, "semeventdelegator");
            } else if ("com.samsung.android.sepunion.SemCustomDumpManager".equals(cn)) {
                return getSystemService(ctx, "semcustomdump");
            } else if ("android.app.SemStatusBarManager".equals(cn)) {
                return getSystemService(ctx, "sem_statusbar");
            } else if ("com.samsung.android.app.SemExecutableManager".equals(cn)) {
                return getSystemService(ctx, "execute");
            } else if ("com.samsung.android.wifi.SemWifiManager".equals(cn)) {
                return getSystemService(ctx, "sem_wifi");
            }
        }
        return null;
    }

    public static Bundle safeContentResolverCall(ContentResolver cr, Uri uri, String method, String arg, Bundle extras) {
        if (cr == null || uri == null) return null;
        try {
            return cr.call(uri, method, arg, extras);
        } catch (IllegalArgumentException | SecurityException e) {
            String auth = uri.getAuthority();
            if (auth != null
                    && (auth.startsWith("com.sec.") || auth.startsWith("com.samsung."))
                    && !auth.startsWith("com.samsung.android.app.routines")
                    && !auth.startsWith("com.samsung.android.app.routineplus")) {
                Log.w(TAG, "Ignoring missing/restricted Samsung provider " + auth + " method=" + method + ": " + e.getMessage());
                return null;
            }
            throw e;
        }
    }

    public static void collapsePanels(Context ctx) {
        if (ctx == null) return;
        try {
            Object sb = ctx.getSystemService("statusbar");
            if (sb != null) sb.getClass().getMethod("collapsePanels").invoke(sb);
        } catch (Throwable t) {
            Log.w(TAG, "collapsePanels failed: " + t.getMessage());
        }
    }

    public static void expandNotificationsPanel(Context ctx) {
        if (ctx == null) return;
        try {
            Object sb = ctx.getSystemService("statusbar");
            if (sb != null) sb.getClass().getMethod("expandNotificationsPanel").invoke(sb);
        } catch (Throwable t) {
            Log.w(TAG, "expandNotificationsPanel failed: " + t.getMessage());
        }
    }

    public static void expandQuickSettingsPanel(Context ctx) {
        if (ctx == null) return;
        try {
            Object sb = ctx.getSystemService("statusbar");
            if (sb != null) sb.getClass().getMethod("expandSettingsPanel").invoke(sb);
        } catch (Throwable t) {
            expandNotificationsPanel(ctx);
        }
    }

    public static Context resolveContext(Context c) {
        if (c != null) {
            try {
                Context app = c.getApplicationContext();
                return app != null ? app : c;
            } catch (Throwable ignored) {
                return c;
            }
        }
        try {
            Class<?> at = Class.forName("android.app.ActivityThread");
            Object app = at.getMethod("currentApplication").invoke(null);
            if (app instanceof Context) return (Context) app;
        } catch (Throwable ignored) {}
        return null;
    }

    public static boolean setSaturationLevel(int level) {
        Context ctx = resolveContext(null);
        if (ctx == null) return false;
        try {
            android.content.ContentResolver cr = ctx.getContentResolver();
            if (level <= 0) {
                android.provider.Settings.Secure.putInt(cr, "accessibility_display_daltonizer", 0);
                android.provider.Settings.Secure.putInt(cr, "accessibility_display_daltonizer_enabled", 1);
            } else {
                android.provider.Settings.Secure.putInt(cr, "accessibility_display_daltonizer_enabled", 0);
            }
            return true;
        } catch (Throwable t) {
            android.util.Log.w("RoutinesCompat", "setSaturationLevel failed", t);
            return false;
        }
    }

    @SuppressWarnings("unchecked")
    private static <T extends Throwable> void sneakyThrow(Throwable t) throws T {
        throw (T) t;
    }

    public static int secureGetInt(android.content.ContentResolver cr, String name) {
        if (cr != null && "refresh_rate_mode".equals(name)) {
            try {
                int v = android.provider.Settings.Global.getInt(cr, "vivo_screen_refresh_rate_mode", -1);
                if (v == 60) return 0;
                if (v == 120) return 2;
                if (v == 1) return 1;
            } catch (Throwable ignored) {}
        }
        try {
            return android.provider.Settings.Secure.getInt(cr, name);
        } catch (Throwable t) {
            sneakyThrow(t);
            return 0;
        }
    }

    private static volatile int sHighContrastVal = 0;
    private static volatile long sHighContrastTs = 0L;

    public static int secureGetInt(android.content.ContentResolver cr, String name, int def) {
        if (cr != null && "refresh_rate_mode".equals(name)) {
            try {
                int v = android.provider.Settings.Global.getInt(cr, "vivo_screen_refresh_rate_mode", -1);
                int mapped = (v == 60) ? 0 : (v == 120 ? 2 : (v == 1 ? 1 : -1));
                android.util.Log.i("RoutinesCompat", "secureGetInt refresh_rate_mode vivo=" + v + " -> " + mapped);
                if (mapped >= 0) return mapped;
            } catch (Throwable ignored) {}
        }
        if (cr != null && "high_text_contrast_enabled".equals(name)) {
            long now = android.os.SystemClock.uptimeMillis();
            if (now - sHighContrastTs < 3000L && sHighContrastTs != 0L) {
                return sHighContrastVal;
            }
            int v = android.provider.Settings.Secure.getInt(cr, name, def);
            sHighContrastVal = v;
            sHighContrastTs = now;
            return v;
        }
        return android.provider.Settings.Secure.getInt(cr, name, def);
    }

    public static boolean securePutInt(android.content.ContentResolver cr, String name, int value) {
        if (cr != null && "refresh_rate_mode".equals(name)) {
            int vivoVal = (value == 0) ? 60 : (value == 2 ? 120 : 1);
            boolean ok = false;
            try {
                ok = android.provider.Settings.Global.putInt(cr, "vivo_screen_refresh_rate_mode", vivoVal);
            } catch (Throwable t) {
                android.util.Log.w("RoutinesCompat", "putInt vivo_screen_refresh_rate_mode failed", t);
            }
            try {
                android.provider.Settings.Secure.putInt(cr, name, value);
            } catch (Throwable ignored) {}
            android.util.Log.i("RoutinesCompat", "securePutInt refresh_rate_mode=" + value + " -> vivo=" + vivoVal + " ok=" + ok);
            return ok;
        }
        return android.provider.Settings.Secure.putInt(cr, name, value);
    }

    public static java.util.Map<String, android.app.AutomaticZenRule> getAutomaticZenRules(android.app.NotificationManager nm) {
        if (nm == null) return new java.util.HashMap<>();
        try {
            java.util.Map<String, android.app.AutomaticZenRule> m = nm.getAutomaticZenRules();
            return m != null ? m : new java.util.HashMap<>();
        } catch (Throwable t) {
            android.util.Log.w("RoutinesCompat", "getAutomaticZenRules failed", t);
            return new java.util.HashMap<>();
        }
    }

    public static String addAutomaticZenRule(android.app.NotificationManager nm, android.app.AutomaticZenRule rule) {
        if (nm == null || rule == null) return null;
        try {
            return nm.addAutomaticZenRule(rule);
        } catch (Throwable t) {
            android.util.Log.w("RoutinesCompat", "addAutomaticZenRule failed", t);
            return null;
        }
    }

    public static android.app.AutomaticZenRule getAutomaticZenRule(android.app.NotificationManager nm, String id) {
        if (nm == null || id == null) return null;
        try {
            return nm.getAutomaticZenRule(id);
        } catch (Throwable t) {
            android.util.Log.w("RoutinesCompat", "getAutomaticZenRule failed", t);
            return null;
        }
    }

    public static boolean updateAutomaticZenRule(android.app.NotificationManager nm, String id, android.app.AutomaticZenRule rule) {
        if (nm == null || id == null || rule == null) return false;
        try {
            return nm.updateAutomaticZenRule(id, rule);
        } catch (Throwable t) {
            android.util.Log.w("RoutinesCompat", "updateAutomaticZenRule failed", t);
            return false;
        }
    }

    public static boolean removeAutomaticZenRule(android.app.NotificationManager nm, String id) {
        if (nm == null || id == null) return false;
        try {
            return nm.removeAutomaticZenRule(id);
        } catch (Throwable t) {
            android.util.Log.w("RoutinesCompat", "removeAutomaticZenRule failed", t);
            return false;
        }
    }

    public static void setAutomaticZenRuleState(android.app.NotificationManager nm, String id, android.service.notification.Condition cond) {
        if (nm == null || id == null) return;
        try {
            nm.setAutomaticZenRuleState(id, cond);
        } catch (Throwable t) {
            android.util.Log.w("RoutinesCompat", "setAutomaticZenRuleState failed", t);
        }
    }

    private static final java.util.WeakHashMap<android.content.BroadcastReceiver, android.content.BroadcastReceiver> sBatReceiverMap = new java.util.WeakHashMap<>();

    public static android.content.Intent buildSecBatteryIntent(android.content.Intent bat) {
        if (bat == null) return null;
        android.content.Intent out = new android.content.Intent(bat);
        out.setAction("com.samsung.server.BatteryService.action.SEC_BATTERY_EVENT");
        int plugged = bat.getIntExtra(android.os.BatteryManager.EXTRA_PLUGGED, 0);
        int secPlug = (plugged == 8) ? 1 : plugged;
        out.putExtra("sec_plug_type", secPlug);
        return out;
    }

    public static android.content.Intent registerReceiverCompat(Context ctx, android.content.BroadcastReceiver rcv, android.content.IntentFilter filter) {
        return registerReceiverCompat(ctx, rcv, filter, null, null, 2, false);
    }

    public static android.content.Intent registerReceiverCompat(Context ctx, android.content.BroadcastReceiver rcv, android.content.IntentFilter filter, int flags) {
        return registerReceiverCompat(ctx, rcv, filter, null, null, flags, true);
    }

    public static android.content.Intent registerReceiverCompat(Context ctx, android.content.BroadcastReceiver rcv, android.content.IntentFilter filter, String perm, android.os.Handler hdr) {
        return registerReceiverCompat(ctx, rcv, filter, perm, hdr, 2, false);
    }

    public static android.content.Intent registerReceiverCompat(Context ctx, android.content.BroadcastReceiver rcv, android.content.IntentFilter filter, String perm, android.os.Handler hdr, int flags) {
        return registerReceiverCompat(ctx, rcv, filter, perm, hdr, flags, true);
    }

    private static android.content.Intent registerReceiverCompat(Context ctx, final android.content.BroadcastReceiver rcv, android.content.IntentFilter filter, String perm, android.os.Handler hdr, int flags, boolean hasFlags) {
        if (ctx == null) return null;
        boolean wantsSecBat = filter != null && filter.hasAction("com.samsung.server.BatteryService.action.SEC_BATTERY_EVENT");
        if (!wantsSecBat) {
            if (hasFlags) return ctx.registerReceiver(rcv, filter, perm, hdr, flags);
            if (perm != null || hdr != null) return ctx.registerReceiver(rcv, filter, perm, hdr);
            return ctx.registerReceiver(rcv, filter);
        }
        if (rcv == null) {
            android.content.Intent bat = ctx.registerReceiver(null, new android.content.IntentFilter(android.content.Intent.ACTION_BATTERY_CHANGED));
            return buildSecBatteryIntent(bat);
        }
        android.content.IntentFilter nf = new android.content.IntentFilter(filter);
        if (!nf.hasAction(android.content.Intent.ACTION_BATTERY_CHANGED)) {
            nf.addAction(android.content.Intent.ACTION_BATTERY_CHANGED);
        }
        android.content.BroadcastReceiver wrapper = new android.content.BroadcastReceiver() {
            @Override
            public void onReceive(Context c, android.content.Intent i) {
                android.content.Intent mapped = (i != null && android.content.Intent.ACTION_BATTERY_CHANGED.equals(i.getAction())) ? buildSecBatteryIntent(i) : i;
                try { rcv.onReceive(c, mapped); } catch (Throwable t) { android.util.Log.w("RoutinesCompat", "secBattery rcv err", t); }
            }
        };
        synchronized (sBatReceiverMap) {
            sBatReceiverMap.put(rcv, wrapper);
        }
        if (!hasFlags && android.os.Build.VERSION.SDK_INT >= 33) {
            hasFlags = true;
            flags = 2;
        }
        android.content.Intent ret = hasFlags
                ? ctx.registerReceiver(wrapper, nf, perm, hdr, flags)
                : ((perm != null || hdr != null) ? ctx.registerReceiver(wrapper, nf, perm, hdr) : ctx.registerReceiver(wrapper, nf));
        if (ret != null && android.content.Intent.ACTION_BATTERY_CHANGED.equals(ret.getAction())) {
            return buildSecBatteryIntent(ret);
        }
        return ret;
    }

    public static void unregisterReceiverCompat(Context ctx, android.content.BroadcastReceiver rcv) {
        if (ctx == null) return;
        android.content.BroadcastReceiver mapped = null;
        if (rcv != null) {
            synchronized (sBatReceiverMap) {
                mapped = sBatReceiverMap.remove(rcv);
            }
        }
        try {
            ctx.unregisterReceiver(mapped != null ? mapped : rcv);
        } catch (IllegalArgumentException ignored) {
        } catch (Throwable t) {
            android.util.Log.w("RoutinesCompat", "unregisterReceiverCompat failed", t);
        }
    }

    public static boolean hasSystemFeatureCompat(android.content.pm.PackageManager pm, String name) {
        if ("com.samsung.feature.samsung_experience_mobile".equals(name)) return true;
        return pm != null && name != null && pm.hasSystemFeature(name);
    }

    public static boolean isGamePackage(Context ctx, String pkg) {
        if (pkg == null || pkg.isEmpty()) return false;
        Context c = resolveContext(ctx);
        if (c == null) return false;
        try {
            String curGame = android.provider.Settings.System.getString(c.getContentResolver(), "current_game_package");
            if (pkg.equals(curGame)) return true;
        } catch (Throwable ignored) {}
        try {
            android.content.pm.ApplicationInfo ai = c.getPackageManager().getApplicationInfo(pkg, android.content.pm.PackageManager.GET_META_DATA);
            if (ai != null) {
                if (android.os.Build.VERSION.SDK_INT >= 26 && ai.category == android.content.pm.ApplicationInfo.CATEGORY_GAME) {
                    return true;
                }
                if ((ai.flags & android.content.pm.ApplicationInfo.FLAG_IS_GAME) != 0) {
                    return true;
                }
                if (ai.metaData != null && (
                        ai.metaData.containsKey("com.google.android.gms.games.APP_ID")
                        || ai.metaData.containsKey("com.vivo.game.appid")
                        || ai.metaData.containsKey("com.unity.services.core.appid"))) {
                    return true;
                }
            }
        } catch (Throwable ignored) {}
        return false;
    }

    public static android.graphics.drawable.Drawable getUserBadgedIconCompat(
            android.content.pm.PackageManager pm,
            android.graphics.drawable.Drawable icon,
            android.os.UserHandle user) {
        if (pm == null || icon == null || user == null) return icon;
        try {
            return pm.getUserBadgedIcon(icon, user);
        } catch (Throwable ignored) {
            return icon;
        }
    }

    public static void setFontScaleCompat(Context ctx, float scale) {
        Context c = resolveContext(ctx);
        if (c == null) return;
        try {
            if (scale > 0.1f && scale < 5.0f) {
                android.provider.Settings.System.putFloat(c.getContentResolver(), android.provider.Settings.System.FONT_SCALE, scale);
            }
        } catch (Throwable ignored) {}
    }

    public static boolean applyForcedDisplayDensityCompat(int displayId, int density) {
        try {
            Class<?> wmg = Class.forName("android.view.WindowManagerGlobal");
            Object wm = wmg.getMethod("getWindowManagerService").invoke(null);
            if (wm == null) return false;
            int uid = android.os.Process.myUid() / 100000;
            if (density <= 0) {
                try {
                    wm.getClass().getMethod("clearForcedDisplayDensityForUser", int.class, int.class).invoke(wm, displayId, uid);
                    return true;
                } catch (NoSuchMethodException e) {
                    wm.getClass().getMethod("clearForcedDisplayDensityForUser", int.class).invoke(wm, displayId);
                    return true;
                }
            } else {
                try {
                    wm.getClass().getMethod("setForcedDisplayDensityForUser", int.class, int.class, int.class).invoke(wm, displayId, density, uid);
                    return true;
                } catch (NoSuchMethodException e) {
                    wm.getClass().getMethod("setForcedDisplayDensityForUser", int.class, int.class).invoke(wm, displayId, density);
                    return true;
                }
            }
        } catch (Throwable t) {
            android.util.Log.w("RoutinesCompat", "applyForcedDisplayDensityCompat failed: " + t);
            return false;
        }
    }

    public static void killPackageCompat(Context ctx, String pkg) {
        if (pkg == null || pkg.isEmpty() || "com.samsung.android.app.routines".equals(pkg)) return;
        Context c = resolveContext(ctx);
        if (c == null) return;
        try {
            android.app.ActivityManager am = (android.app.ActivityManager) c.getSystemService(Context.ACTIVITY_SERVICE);
            if (am == null) return;
            boolean isTop = pkg.equals(getForegroundApp(c));
            if (!isTop) {
                try {
                    java.util.List<android.app.ActivityManager.RunningAppProcessInfo> procs = am.getRunningAppProcesses();
                    if (procs != null) {
                        for (android.app.ActivityManager.RunningAppProcessInfo p : procs) {
                            if (p != null && p.importance <= android.app.ActivityManager.RunningAppProcessInfo.IMPORTANCE_VISIBLE && p.pkgList != null) {
                                for (String pn : p.pkgList) {
                                    if (pkg.equals(pn)) { isTop = true; break; }
                                }
                            }
                            if (isTop) break;
                        }
                    }
                } catch (Throwable ignored) {}
            }
            if (isTop) {
                try {
                    android.content.Intent home = new android.content.Intent(android.content.Intent.ACTION_MAIN);
                    home.addCategory(android.content.Intent.CATEGORY_HOME);
                    home.addFlags(android.content.Intent.FLAG_ACTIVITY_NEW_TASK);
                    c.startActivity(home);
                    Thread.sleep(250L);
                } catch (Throwable ignored) {}
            }
            am.killBackgroundProcesses(pkg);
            try { am.restartPackage(pkg); } catch (Throwable ignored) {}
        } catch (Throwable ignored) {}
    }

    public static boolean semRemoveTaskCompat(android.app.ActivityManager am, int taskId, int flags) {
        if (am == null || taskId < 0) return false;
        try {
            java.util.List<android.app.ActivityManager.AppTask> tasks = am.getAppTasks();
            if (tasks != null) {
                for (android.app.ActivityManager.AppTask t : tasks) {
                    if (t != null && t.getTaskInfo() != null && t.getTaskInfo().taskId == taskId) {
                        t.finishAndRemoveTask();
                        return true;
                    }
                }
            }
        } catch (Throwable ignored) {}
        try {
            Object res = am.getClass().getMethod("removeTask", int.class).invoke(am, taskId);
            return res instanceof Boolean && (Boolean) res;
        } catch (Throwable ignored) {}
        return false;
    }

    public static void semForceStopPackageCompat(android.app.ActivityManager am, String pkg) {
        killPackageCompat(null, pkg);
    }

    public static void setRotationCompat(Context ctx, int accel, int userRot, boolean isReverse) {
        Context c = resolveContext(ctx);
        if (c == null) return;
        try {
            android.content.ContentResolver cr = c.getContentResolver();
            if (accel == 1) {
                android.provider.Settings.System.putInt(cr, android.provider.Settings.System.ACCELEROMETER_ROTATION, 1);
                if (userRot >= 0 && userRot <= 3) {
                    android.provider.Settings.System.putInt(cr, android.provider.Settings.System.USER_ROTATION, userRot);
                }
            } else {
                android.provider.Settings.System.putInt(cr, android.provider.Settings.System.ACCELEROMETER_ROTATION, 0);
                if (userRot >= 0 && userRot <= 3) {
                    android.provider.Settings.System.putInt(cr, android.provider.Settings.System.USER_ROTATION, userRot);
                }
            }
            try { android.provider.Settings.Global.putInt(cr, "sehome_portrait_mode_only", accel == 1 ? 0 : 1); } catch (Throwable ignored) {}
        } catch (Throwable t) {
            android.util.Log.w("RoutinesCompat", "setRotationCompat failed: " + t);
        }
    }

    public static String getForegroundApp(Context ctx) {
        Context c = resolveContext(ctx);
        if (c == null) return "";
        try {
            android.app.usage.UsageStatsManager usm = (android.app.usage.UsageStatsManager) c.getSystemService(Context.USAGE_STATS_SERVICE);
            if (usm == null) return "";
            long now = System.currentTimeMillis();
            android.app.usage.UsageEvents evs = usm.queryEvents(now - 60000L, now);
            if (evs == null) return "";
            android.app.usage.UsageEvents.Event ev = new android.app.usage.UsageEvents.Event();
            String lastPkg = "";
            long lastTs = -1L;
            while (evs.hasNextEvent()) {
                evs.getNextEvent(ev);
                if (ev.getEventType() == android.app.usage.UsageEvents.Event.ACTIVITY_RESUMED && ev.getTimeStamp() >= lastTs) {
                    lastTs = ev.getTimeStamp();
                    lastPkg = ev.getPackageName() != null ? ev.getPackageName() : "";
                }
            }
            return lastPkg;
        } catch (Throwable ignored) {
            return "";
        }
    }

    public static void notifyChangeCompat(android.content.ContentResolver cr, android.net.Uri uri, android.database.ContentObserver obs) {
        if (cr != null && uri != null) {
            try { cr.notifyChange(uri, obs); } catch (Throwable ignored) {}
        }
        EventDelegationRuntime.dispatchContentUri(uri);
    }

    public static void notifyChangeCompat(android.content.ContentResolver cr, android.net.Uri uri, android.database.ContentObserver obs, int flags) {
        if (cr != null && uri != null) {
            try { cr.notifyChange(uri, obs, flags); } catch (Throwable ignored) {}
        }
        EventDelegationRuntime.dispatchContentUri(uri);
    }

    public static void notifyChangeCompat(android.content.ContentResolver cr, android.net.Uri uri, android.database.ContentObserver obs, boolean syncToNetwork) {
        if (cr != null && uri != null) {
            try { cr.notifyChange(uri, obs, syncToNetwork); } catch (Throwable ignored) {}
        }
        EventDelegationRuntime.dispatchContentUri(uri);
    }

    public static boolean isForegroundGame(Context ctx) {
        return isGamePackage(ctx, getForegroundApp(ctx));
    }

    // ---- Fast cached PackageManager icon & single-package query helpers (eliminates Search UI-thread Binder IPC stalls) ----
    private static final android.util.LruCache<String, android.graphics.drawable.Drawable.ConstantState> sAppIconCache =
            new android.util.LruCache<>(256);
    private static final android.util.LruCache<String, android.graphics.drawable.Drawable.ConstantState> sActIconCache =
            new android.util.LruCache<>(256);

    private static final class CachedIntentList {
        final long ts;
        final java.util.List<android.content.pm.ResolveInfo> list;
        CachedIntentList(long ts, java.util.List<android.content.pm.ResolveInfo> list) {
            this.ts = ts;
            this.list = list;
        }
    }
    private static final android.util.LruCache<String, CachedIntentList> sQueryIntentCache =
            new android.util.LruCache<>(256);

    public static android.graphics.drawable.Drawable getApplicationIconCached(
            android.content.pm.PackageManager pm, String pkg) {
        if (pm == null || pkg == null) return null;
        android.graphics.drawable.Drawable.ConstantState cs = sAppIconCache.get(pkg);
        if (cs != null) {
            android.graphics.drawable.Drawable d = cs.newDrawable();
            if (d != null) return d;
        }
        try {
            android.graphics.drawable.Drawable d = pm.getApplicationIcon(pkg);
            if (d != null) {
                android.graphics.drawable.Drawable.ConstantState dcs = d.getConstantState();
                if (dcs != null) sAppIconCache.put(pkg, dcs);
            }
            return d;
        } catch (android.content.pm.PackageManager.NameNotFoundException nnfe) {
            sneakyThrow(nnfe);
            return null;
        }
    }

    public static android.graphics.drawable.Drawable getApplicationIconTrayCached(
            android.content.pm.PackageManager pm, String pkg) {
        if (pm == null || pkg == null) return null;
        try {
            return getApplicationIconCached(pm, pkg);
        } catch (Throwable t) {
            return null;
        }
    }

    public static android.graphics.drawable.Drawable getActivityIconCached(
            android.content.pm.PackageManager pm, android.content.ComponentName cn) {
        if (pm == null || cn == null) return null;
        String key = cn.flattenToShortString();
        android.graphics.drawable.Drawable.ConstantState cs = sActIconCache.get(key);
        if (cs != null) {
            android.graphics.drawable.Drawable d = cs.newDrawable();
            if (d != null) return d;
        }
        try {
            android.graphics.drawable.Drawable d = pm.getActivityIcon(cn);
            if (d != null) {
                android.graphics.drawable.Drawable.ConstantState dcs = d.getConstantState();
                if (dcs != null) sActIconCache.put(key, dcs);
            }
            return d;
        } catch (android.content.pm.PackageManager.NameNotFoundException nnfe) {
            sneakyThrow(nnfe);
            return null;
        }
    }

    public static android.graphics.drawable.Drawable getActivityIconTrayCached(
            android.content.pm.PackageManager pm, android.content.ComponentName cn) {
        if (pm == null || cn == null) return null;
        try {
            return getActivityIconCached(pm, cn);
        } catch (Throwable t) {
            return null;
        }
    }

    public static java.util.List<android.content.pm.ResolveInfo> queryIntentActivitiesCached(
            android.content.pm.PackageManager pm, android.content.Intent intent, int flags) {
        if (pm == null || intent == null) return new java.util.ArrayList<>();
        String pkg = intent.getPackage();
        if (flags == 0 && pkg != null && intent.getData() == null && intent.getComponent() == null) {
            StringBuilder kb = new StringBuilder(pkg).append('|')
                    .append(intent.getAction() != null ? intent.getAction() : "");
            java.util.Set<String> cats = intent.getCategories();
            if (cats != null && !cats.isEmpty()) {
                for (String c : cats) kb.append('|').append(c);
            }
            String key = kb.toString();
            long now = android.os.SystemClock.uptimeMillis();
            CachedIntentList cached = sQueryIntentCache.get(key);
            if (cached != null && (now - cached.ts) < 15000L) {
                return new java.util.ArrayList<>(cached.list);
            }
            java.util.List<android.content.pm.ResolveInfo> fresh = pm.queryIntentActivities(intent, flags);
            if (fresh != null) {
                java.util.ArrayList<android.content.pm.ResolveInfo> copy = new java.util.ArrayList<>(fresh);
                sQueryIntentCache.put(key, new CachedIntentList(now, copy));
                return new java.util.ArrayList<>(copy);
            }
            return new java.util.ArrayList<>();
        }
        java.util.List<android.content.pm.ResolveInfo> res = pm.queryIntentActivities(intent, flags);
        return res != null ? res : new java.util.ArrayList<>();
    }

    // ---- One UI Rounded Corners compatibility (semSetRoundedCorners / semGetRoundedCorners) ----
    private static final java.util.WeakHashMap<android.view.View, int[]> sRoundedCornerState =
            new java.util.WeakHashMap<>();
    private static volatile float sSeslCornerRadiusPx = -1f;

    private static float resolveCornerRadiusPx(android.view.View v) {
        if (sSeslCornerRadiusPx > 0f) return sSeslCornerRadiusPx;
        try {
            Context ctx = v.getContext();
            if (ctx != null) {
                android.content.res.Resources res = ctx.getResources();
                int id = res.getIdentifier("sesl_rounded_corner_radius", "dimen", ctx.getPackageName());
                if (id != 0) {
                    float px = res.getDimension(id);
                    if (px > 0f) {
                        sSeslCornerRadiusPx = px;
                        return px;
                    }
                }
                float px = android.util.TypedValue.applyDimension(
                        android.util.TypedValue.COMPLEX_UNIT_DIP, 26.0f, res.getDisplayMetrics());
                sSeslCornerRadiusPx = px;
                return px;
            }
        } catch (Throwable ignored) {}
        return 78.0f;
    }

    public static int getRoundedCornersCompat(android.view.View v) {
        if (v == null) return 0;
        synchronized (sRoundedCornerState) {
            int[] st = sRoundedCornerState.get(v);
            return st != null ? st[0] : 0;
        }
    }

    public static void setRoundedCornersCompat(android.view.View v, int corners) {
        setRoundedCornersCompat(v, corners, null);
    }

    public static void setRoundedCornersCompat(android.view.View v, int corners, Object insetPairObj) {
        if (v == null) return;
        int masked = corners & 15;
        int insetL = 0;
        int insetR = 0;
        if (insetPairObj instanceof android.util.Pair<?, ?>) {
            android.util.Pair<?, ?> p = (android.util.Pair<?, ?>) insetPairObj;
            if (p.first instanceof Number) insetL = Math.max(0, ((Number) p.first).intValue());
            if (p.second instanceof Number) insetR = Math.max(0, ((Number) p.second).intValue());
        }
        synchronized (sRoundedCornerState) {
            int[] prev = sRoundedCornerState.get(v);
            if (prev != null && prev[0] == masked && prev[1] == insetL && prev[2] == insetR) {
                return;
            }
            sRoundedCornerState.put(v, new int[]{masked, insetL, insetR});
        }
        if (masked == 0) {
            v.setClipToOutline(false);
            v.setOutlineProvider(android.view.ViewOutlineProvider.BACKGROUND);
            v.invalidateOutline();
            return;
        }
        final float radius = resolveCornerRadiusPx(v);
        final int rInt = Math.max(1, Math.round(radius));
        final int fMasked = masked;
        final int fL = insetL;
        final int fR = insetR;
        v.setOutlineProvider(new android.view.ViewOutlineProvider() {
            @Override
            public void getOutline(android.view.View view, android.graphics.Outline outline) {
                int w = view.getWidth();
                int h = view.getHeight();
                int left = fL;
                int right = w - fR;
                if (w <= 0 || h <= 0 || right <= left) return;
                if (fMasked == 15) {
                    outline.setRoundRect(left, 0, right, h, radius);
                } else if (fMasked == 3) {
                    outline.setRoundRect(left, 0, right, h + rInt, radius);
                } else if (fMasked == 12) {
                    outline.setRoundRect(left, -rInt, right, h, radius);
                } else if (fMasked == 5) {
                    outline.setRoundRect(left, 0, right + rInt, h, radius);
                } else if (fMasked == 10) {
                    outline.setRoundRect(left - rInt, 0, right, h, radius);
                } else if (android.os.Build.VERSION.SDK_INT >= 33) {
                    float tl = (fMasked & 1) != 0 ? radius : 0f;
                    float tr = (fMasked & 2) != 0 ? radius : 0f;
                    float bl = (fMasked & 4) != 0 ? radius : 0f;
                    float br = (fMasked & 8) != 0 ? radius : 0f;
                    android.graphics.Path path = new android.graphics.Path();
                    path.addRoundRect(
                            new android.graphics.RectF(left, 0f, right, h),
                            new float[]{tl, tl, tr, tr, br, br, bl, bl},
                            android.graphics.Path.Direction.CW);
                    outline.setPath(path);
                } else {
                    outline.setRoundRect(left, 0, right, h, radius);
                }
            }
        });
        v.setClipToOutline(true);
        v.invalidateOutline();
    }
}
