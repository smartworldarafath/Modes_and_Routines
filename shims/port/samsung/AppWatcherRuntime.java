package port.samsung;

import android.app.usage.UsageEvents;
import android.app.usage.UsageStatsManager;
import android.content.Context;
import android.os.Handler;
import android.os.HandlerThread;
import android.util.Log;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.Map;

public final class AppWatcherRuntime {
    private static final String TAG = "AppWatcherRuntime";
    private static final long POLL_MS = 450L;

    private static final class Entry {
        final Object callback;
        final Method resumeMethod;
        final Object pauseTarget;
        final Method pauseMethod;
        final Object notifyTarget;
        final Method notifyMethod;

        Entry(Object cb) throws Exception {
            this.callback = cb;
            this.resumeMethod = cb.getClass().getMethod("a", int.class, String.class, String.class);
            Field bf = cb.getClass().getField("b");
            this.pauseTarget = bf.get(cb);
            this.pauseMethod = this.pauseTarget.getClass().getMethod("b", int.class, String.class, String.class);
            Field af = cb.getClass().getField("a");
            this.notifyTarget = af.get(cb);
            this.notifyMethod = this.notifyTarget.getClass().getMethod("P", String.class);
        }

        void onResume(String pkg, String cls) {
            try { resumeMethod.invoke(callback, 0, pkg, cls); } catch (Throwable t) { Log.w(TAG, "resume invoke err", t); }
        }

        void onPause(String pkg, String cls) {
            try {
                pauseMethod.invoke(pauseTarget, 0, pkg, cls);
                notifyMethod.invoke(notifyTarget, pkg);
            } catch (Throwable t) { Log.w(TAG, "pause invoke err", t); }
        }
    }

    private static final Map<Object, Entry> sEntries = new HashMap<>();
    private static Context sCtx;
    private static HandlerThread sThread;
    private static Handler sHandler;
    private static long sLastEventTs = 0L;
    private static final java.util.Set<String> sSeenAtMaxTs = new java.util.HashSet<>();
    private static boolean sRunning = false;

    private static final Runnable sPollTask = new Runnable() {
        @Override
        public void run() {
            pollOnce();
            synchronized (sEntries) {
                if (!sEntries.isEmpty() && sHandler != null) {
                    sHandler.postDelayed(this, POLL_MS);
                } else {
                    sRunning = false;
                }
            }
        }
    };

    public static void register(Object key, Object callback) {
        register(null, key, callback);
    }

    public static void register(Context ctx, Object key, Object callback) {
        if (key == null || callback == null) return;
        Context app = RoutinesCompat.resolveContext(ctx);
        if (app == null) return;
        try {
            Entry e = new Entry(callback);
            synchronized (sEntries) {
                sCtx = app;
                sEntries.put(key, e);
                if (sThread == null) {
                    sThread = new HandlerThread("AppWatcherRuntime");
                    sThread.start();
                    sHandler = new Handler(sThread.getLooper());
                }
                if (!sRunning) {
                    sLastEventTs = System.currentTimeMillis() - 3000L;
                    sRunning = true;
                    sHandler.post(sPollTask);
                }
            }
            Log.i(TAG, "Registered AppWatcher entry key=" + key);
        } catch (Throwable t) {
            Log.w(TAG, "register failed", t);
        }
    }

    public static void unregister(Object key) {
        if (key == null) return;
        synchronized (sEntries) {
            sEntries.remove(key);
            if (sEntries.isEmpty()) {
                sRunning = false;
                if (sHandler != null) sHandler.removeCallbacks(sPollTask);
            }
        }
        Log.i(TAG, "Unregistered AppWatcher entry key=" + key);
    }

    private static void pollOnce() {
        Context ctx;
        ArrayList<Entry> list;
        long start;
        synchronized (sEntries) {
            if (sEntries.isEmpty() || sCtx == null) return;
            ctx = sCtx;
            list = new ArrayList<>(sEntries.values());
            start = sLastEventTs > 0 ? sLastEventTs : (System.currentTimeMillis() - 3000L);
        }
        try {
            UsageStatsManager usm = (UsageStatsManager) ctx.getSystemService(Context.USAGE_STATS_SERVICE);
            if (usm == null) return;
            long now = System.currentTimeMillis();
            if (now <= start) return;
            UsageEvents evs = usm.queryEvents(start, now);
            if (evs == null) return;
            UsageEvents.Event ev = new UsageEvents.Event();
            long maxTs = start;
            java.util.HashSet<String> maxKeys = new java.util.HashSet<>();
            while (evs.hasNextEvent()) {
                evs.getNextEvent(ev);
                int t = ev.getEventType();
                if (t != UsageEvents.Event.ACTIVITY_RESUMED && t != UsageEvents.Event.ACTIVITY_PAUSED) continue;
                String pkg = ev.getPackageName();
                if (pkg == null || pkg.isEmpty()) continue;
                long ts = ev.getTimeStamp();
                String cls = ev.getClassName() != null ? ev.getClassName() : "";
                String k = ts + ":" + t + ":" + pkg + ":" + cls;
                synchronized (sEntries) {
                    if (ts < sLastEventTs) continue;
                    if (ts == sLastEventTs && sSeenAtMaxTs.contains(k)) continue;
                }
                if (ts > maxTs) {
                    maxTs = ts;
                    maxKeys.clear();
                    maxKeys.add(k);
                } else if (ts == maxTs) {
                    maxKeys.add(k);
                }
                if (t == UsageEvents.Event.ACTIVITY_RESUMED) {
                    Log.i(TAG, "Event RESUME pkg=" + pkg + " cls=" + cls);
                    for (Entry e : list) e.onResume(pkg, cls);
                } else {
                    Log.i(TAG, "Event PAUSE pkg=" + pkg + " cls=" + cls);
                    for (Entry e : list) e.onPause(pkg, cls);
                }
            }
            synchronized (sEntries) {
                if (maxTs > sLastEventTs) {
                    sLastEventTs = maxTs;
                    sSeenAtMaxTs.clear();
                    sSeenAtMaxTs.addAll(maxKeys);
                } else if (maxTs == sLastEventTs && !maxKeys.isEmpty()) {
                    sSeenAtMaxTs.addAll(maxKeys);
                }
            }
        } catch (Throwable t) {
            Log.w(TAG, "pollOnce err", t);
        }
    }
}
