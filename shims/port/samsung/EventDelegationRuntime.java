package port.samsung;

import android.app.PendingIntent;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.database.ContentObserver;
import android.net.Uri;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.telephony.TelephonyManager;
import android.util.Log;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;

public final class EventDelegationRuntime {
    private static final String TAG = "EventDelegationRuntime";
    private static final Map<PendingIntent, BroadcastReceiver> sReceivers = new HashMap<>();
    private static final Map<PendingIntent, ContentObserver> sObservers = new HashMap<>();
    private static final Map<PendingIntent, Uri> sObserverUris = new HashMap<>();
    private static final Map<PendingIntent, Long> sLastUriDispatchMs = new HashMap<>();
    private static final Map<PendingIntent, BroadcastReceiver> sCustomReceivers = new HashMap<>();
    private static Context sLastCtx;

    private static void sendPendingIntent(Context ctx, PendingIntent pi, Intent fillIn, final String label) {
        try {
            pi.send(ctx, 0, fillIn, new PendingIntent.OnFinished() {
                @Override
                public void onSendFinished(PendingIntent pendingIntent, Intent intent, int resultCode, String resultData, Bundle resultExtras) {
                    Log.i(TAG, "PI delivered [" + label + "] code=" + resultCode);
                }
            }, null);
        } catch (Throwable t) {
            Log.w(TAG, "PI send failed [" + label + "]", t);
        }
    }

    public static int getCount() {
        synchronized (sReceivers) {
            return sReceivers.size() + sObservers.size() + sCustomReceivers.size();
        }
    }

    public static void registerPendingIntent(Context ctx, IntentFilter filter, final PendingIntent pi, int flags, List allowPkgs) {
        Context c = RoutinesCompat.resolveContext(ctx);
        if (c == null || filter == null || pi == null) return;
        sLastCtx = c;
        unregisterPendingIntent(c, filter, pi);
        final boolean hasSecBat = filter.hasAction("com.samsung.server.BatteryService.action.SEC_BATTERY_EVENT");
        IntentFilter realFilter = new IntentFilter(filter);
        if (hasSecBat && !realFilter.hasAction(Intent.ACTION_BATTERY_CHANGED)) {
            realFilter.addAction(Intent.ACTION_BATTERY_CHANGED);
        }
        BroadcastReceiver rcv = new BroadcastReceiver() {
            String lastBatSig = "";
            @Override
            public void onReceive(Context context, Intent intent) {
                try {
                    Intent sendIntent = intent != null ? intent : new Intent();
                    if (hasSecBat && Intent.ACTION_BATTERY_CHANGED.equals(sendIntent.getAction())) {
                        int plugged = sendIntent.getIntExtra(android.os.BatteryManager.EXTRA_PLUGGED, 0);
                        int status = sendIntent.getIntExtra(android.os.BatteryManager.EXTRA_STATUS, -1);
                        String sig = plugged + ":" + status;
                        if (sig.equals(lastBatSig)) return;
                        lastBatSig = sig;
                        sendIntent = RoutinesCompat.buildSecBatteryIntent(sendIntent);
                    }
                    sendPendingIntent(context, pi, sendIntent, "bc:" + sendIntent.getAction());
                } catch (Throwable t) {
                    Log.w(TAG, "PendingIntent broadcast forward err", t);
                }
            }
        };
        try {
            c.registerReceiver(rcv, realFilter, 2);
            synchronized (sReceivers) {
                sReceivers.put(pi, rcv);
            }
            Log.i(TAG, "Registered PendingIntent receiver actions=" + filter.countActions() + " secBat=" + hasSecBat);
        } catch (Throwable t) {
            Log.w(TAG, "registerPendingIntent failed", t);
        }
    }

    public static void unregisterPendingIntent(Context ctx, IntentFilter filter, PendingIntent pi) {
        Context c = RoutinesCompat.resolveContext(ctx);
        if (c == null || pi == null) return;
        BroadcastReceiver rcv;
        synchronized (sReceivers) {
            rcv = sReceivers.remove(pi);
        }
        if (rcv != null) {
            try { c.unregisterReceiver(rcv); } catch (Throwable ignored) {}
        }
    }

    private static void deliverContentUri(Context c, PendingIntent pi, Uri targetUri, String src) {
        long now = android.os.SystemClock.uptimeMillis();
        synchronized (sObservers) {
            Long prev = sLastUriDispatchMs.get(pi);
            if (prev != null && (now - prev) < 60L) return;
            sLastUriDispatchMs.put(pi, now);
        }
        Log.i(TAG, "ContentUri trigger (" + src + ") uri=" + targetUri);
        Intent i = new Intent();
        i.setData(targetUri);
        i.putExtra("uri", targetUri.toString());
        sendPendingIntent(c, pi, i, "uri:" + src);
    }

    public static void dispatchContentUri(final Uri changedUri) {
        if (changedUri == null) return;
        final Context c = RoutinesCompat.resolveContext(sLastCtx);
        if (c == null) return;
        final java.util.ArrayList<Map.Entry<PendingIntent, Uri>> matches = new java.util.ArrayList<>();
        String changedStr = changedUri.toString();
        synchronized (sObservers) {
            for (Map.Entry<PendingIntent, Uri> e : sObserverUris.entrySet()) {
                Uri reg = e.getValue();
                if (reg != null && (changedStr.equals(reg.toString()) || changedStr.startsWith(reg.toString()))) {
                    matches.add(new java.util.AbstractMap.SimpleEntry<>(e.getKey(), changedUri));
                }
            }
        }
        if (matches.isEmpty()) return;
        new Handler(Looper.getMainLooper()).post(new Runnable() {
            @Override
            public void run() {
                for (Map.Entry<PendingIntent, Uri> m : matches) {
                    deliverContentUri(c, m.getKey(), m.getValue(), "notifyChange");
                }
            }
        });
    }

    public static void registerContentUri(Context ctx, final Uri uri, final PendingIntent pi) {
        final Context c = RoutinesCompat.resolveContext(ctx);
        if (c == null || uri == null || pi == null) return;
        sLastCtx = c;
        unregisterContentUri(c, uri, pi);
        ContentObserver obs = new ContentObserver(new Handler(Looper.getMainLooper())) {
            @Override
            public void onChange(boolean selfChange) {
                onChange(selfChange, uri);
            }
            @Override
            public void onChange(boolean selfChange, Uri changedUri) {
                deliverContentUri(c, pi, changedUri != null ? changedUri : uri, "ContentObserver");
            }
        };
        try {
            c.getContentResolver().registerContentObserver(uri, true, obs);
            synchronized (sObservers) {
                sObservers.put(pi, obs);
                sObserverUris.put(pi, uri);
            }
            Log.i(TAG, "Registered ContentUri=" + uri);
        } catch (Throwable t) {
            Log.w(TAG, "registerContentUri failed uri=" + uri, t);
        }
    }

    public static void unregisterContentUri(Context ctx, Uri uri, PendingIntent pi) {
        Context c = RoutinesCompat.resolveContext(ctx);
        if (c == null || pi == null) return;
        ContentObserver obs;
        synchronized (sObservers) {
            obs = sObservers.remove(pi);
            sObserverUris.remove(pi);
            sLastUriDispatchMs.remove(pi);
        }
        if (obs != null) {
            try { c.getContentResolver().unregisterContentObserver(obs); } catch (Throwable ignored) {}
        }
    }

    public static void registerCustomEvent(Context ctx, String event, final PendingIntent pi, Bundle bundle) {
        final Context c = RoutinesCompat.resolveContext(ctx);
        if (c == null || event == null || pi == null) return;
        unregisterCustomEvent(c, event, pi, bundle);
        if ("monitor_call_state".equals(event)) {
            BroadcastReceiver rcv = new BroadcastReceiver() {
                @Override
                public void onReceive(Context context, Intent intent) {
                    if (intent == null) return;
                    String stateStr = intent.getStringExtra(TelephonyManager.EXTRA_STATE);
                    if (stateStr == null) return;
                    int cs = 0;
                    if (TelephonyManager.EXTRA_STATE_RINGING.equals(stateStr)) cs = 1;
                    else if (TelephonyManager.EXTRA_STATE_OFFHOOK.equals(stateStr)) cs = 2;
                    @SuppressWarnings("deprecation")
                    String num = intent.getStringExtra(TelephonyManager.EXTRA_INCOMING_NUMBER);
                    Intent out = new Intent();
                    out.putExtra("call_state", cs);
                    out.putExtra("phone_number", num != null ? num : "");
                    try {
                        pi.send(context, 0, out);
                    } catch (Throwable t) {
                        Log.w(TAG, "call_state send err", t);
                    }
                }
            };
            try {
                c.registerReceiver(rcv, new IntentFilter(TelephonyManager.ACTION_PHONE_STATE_CHANGED), 2);
                synchronized (sCustomReceivers) { sCustomReceivers.put(pi, rcv); }
                Log.i(TAG, "Registered monitor_call_state");
            } catch (Throwable t) {
                Log.w(TAG, "register monitor_call_state failed", t);
            }
        } else if ("monitor_package_state".equals(event)) {
            BroadcastReceiver rcv = new BroadcastReceiver() {
                @Override
                public void onReceive(Context context, Intent intent) {
                    if (intent == null) return;
                    String act = intent.getAction();
                    String pkg = intent.getData() != null ? intent.getData().getSchemeSpecificPart() : "";
                    String st = Intent.ACTION_PACKAGE_ADDED.equals(act) ? "package_added"
                            : (Intent.ACTION_PACKAGE_REMOVED.equals(act) ? "package_removed" : "package_modified");
                    Intent out = new Intent();
                    out.putExtra("package_name", pkg != null ? pkg : "");
                    out.putExtra("package_state", st);
                    try { pi.send(context, 0, out); } catch (Throwable ignored) {}
                }
            };
            try {
                IntentFilter pf = new IntentFilter();
                pf.addAction(Intent.ACTION_PACKAGE_ADDED);
                pf.addAction(Intent.ACTION_PACKAGE_CHANGED);
                pf.addAction(Intent.ACTION_PACKAGE_REMOVED);
                pf.addDataScheme("package");
                c.registerReceiver(rcv, pf, 2);
                synchronized (sCustomReceivers) { sCustomReceivers.put(pi, rcv); }
                Log.i(TAG, "Registered monitor_package_state");
            } catch (Throwable t) {
                Log.w(TAG, "register monitor_package_state failed", t);
            }
        }
    }

    public static void unregisterCustomEvent(Context ctx, String event, PendingIntent pi, Bundle bundle) {
        Context c = RoutinesCompat.resolveContext(ctx);
        if (c == null || pi == null) return;
        BroadcastReceiver rcv;
        synchronized (sCustomReceivers) {
            rcv = sCustomReceivers.remove(pi);
        }
        if (rcv != null) {
            try { c.unregisterReceiver(rcv); } catch (Throwable ignored) {}
        }
    }

    public static void unregisterAll(Context ctx) {
        Context c = RoutinesCompat.resolveContext(ctx);
        synchronized (sReceivers) {
            if (c != null) {
                for (BroadcastReceiver r : sReceivers.values()) {
                    try { c.unregisterReceiver(r); } catch (Throwable ignored) {}
                }
            }
            sReceivers.clear();
        }
        synchronized (sObservers) {
            if (c != null) {
                for (ContentObserver o : sObservers.values()) {
                    try { c.getContentResolver().unregisterContentObserver(o); } catch (Throwable ignored) {}
                }
            }
            sObservers.clear();
        }
        synchronized (sCustomReceivers) {
            if (c != null) {
                for (BroadcastReceiver r : sCustomReceivers.values()) {
                    try { c.unregisterReceiver(r); } catch (Throwable ignored) {}
                }
            }
            sCustomReceivers.clear();
        }
    }
}
