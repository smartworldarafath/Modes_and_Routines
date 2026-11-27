package port.samsung;

import android.app.PendingIntent;
import android.content.Context;
import android.content.Intent;
import android.location.Location;
import android.location.LocationListener;
import android.location.LocationManager;
import android.net.wifi.ScanResult;
import android.net.wifi.WifiInfo;
import android.net.wifi.WifiManager;
import android.os.Bundle;
import android.os.Handler;
import android.os.HandlerThread;
import android.os.Looper;
import android.util.Log;
import com.samsung.android.location.SemAddRemoveGeofenceResult;
import com.samsung.android.location.SemGeopointGeofence;
import com.samsung.android.location.SemGeopointGeofenceResult;
import com.samsung.android.location.SemLocationListener;
import com.samsung.android.location.SemLocationManager;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Locale;
import java.util.Map;

public final class GeofenceRuntime {
    private static final String TAG = "GeofenceRuntime";
    private static final long POLL_MS = 10000L;

    private static final class FenceEntry {
        final SemGeopointGeofence geo;
        final PendingIntent pi;
        int lastState = 0; // 0=unknown, 1=enter, 2=exit

        FenceEntry(SemGeopointGeofence g, PendingIntent p) {
            this.geo = g;
            this.pi = p;
        }
    }

    private static final Map<String, FenceEntry> sFences = new HashMap<>();
    private static final Map<SemLocationListener, LocationListener> sListeners = new HashMap<>();
    private static Context sCtx;
    private static HandlerThread sThread;
    private static Handler sHandler;
    private static boolean sRunning = false;

    private static final Runnable sPollTask = new Runnable() {
        @Override
        public void run() {
            evaluateAll();
            synchronized (sFences) {
                if (!sFences.isEmpty() && sHandler != null) {
                    sHandler.postDelayed(this, POLL_MS);
                } else {
                    sRunning = false;
                }
            }
        }
    };

    public static SemAddRemoveGeofenceResult fillResult(List ids, int code) {
        SemAddRemoveGeofenceResult res = new SemAddRemoveGeofenceResult();
        res.hash = new HashMap();
        if (ids != null) {
            for (Object id : ids) {
                if (id != null) res.hash.put(String.valueOf(id), Integer.valueOf(code));
            }
        }
        return res;
    }

    public static int addGeofence(Context ctx, SemGeopointGeofence geo, PendingIntent pi) {
        Context c = RoutinesCompat.resolveContext(ctx);
        if (geo == null || pi == null || c == null) return SemLocationManager.ERROR_ILLEGAL_ARGUMENT;
        synchronized (sFences) {
            sCtx = c;
            String id = geo.getRequestId();
            if (id == null || id.isEmpty()) id = "geo_" + System.currentTimeMillis();
            sFences.put(id, new FenceEntry(geo, pi));
            ensureLoopLocked();
        }
        Log.i(TAG, "addGeofence id=" + geo.getRequestId() + " lat=" + geo.getLatitude() + " lon=" + geo.getLongitude() + " r=" + geo.getRadius());
        return SemLocationManager.OPERATION_SUCCESS;
    }

    public static SemAddRemoveGeofenceResult addGeofenceList(Context ctx, List geos, PendingIntent pi) {
        SemAddRemoveGeofenceResult res = new SemAddRemoveGeofenceResult();
        res.hash = new HashMap();
        if (geos == null) return res;
        for (Object obj : geos) {
            if (obj instanceof SemGeopointGeofence) {
                SemGeopointGeofence g = (SemGeopointGeofence) obj;
                int code = addGeofence(ctx, g, pi);
                res.hash.put(g.getRequestId(), Integer.valueOf(code));
            }
        }
        return res;
    }

    public static int removeGeofence(String id) {
        if (id == null) return SemLocationManager.OPERATION_SUCCESS;
        synchronized (sFences) {
            sFences.remove(id);
            stopLoopIfEmptyLocked();
        }
        return SemLocationManager.OPERATION_SUCCESS;
    }

    public static int removeGeofence(PendingIntent pi) {
        if (pi == null) return SemLocationManager.OPERATION_SUCCESS;
        synchronized (sFences) {
            Iterator<Map.Entry<String, FenceEntry>> it = sFences.entrySet().iterator();
            while (it.hasNext()) {
                if (pi.equals(it.next().getValue().pi)) it.remove();
            }
            stopLoopIfEmptyLocked();
        }
        return SemLocationManager.OPERATION_SUCCESS;
    }

    public static SemAddRemoveGeofenceResult removeGeofences(List ids) {
        SemAddRemoveGeofenceResult res = new SemAddRemoveGeofenceResult();
        res.hash = new HashMap();
        if (ids != null) {
            synchronized (sFences) {
                for (Object idObj : ids) {
                    if (idObj != null) {
                        String id = String.valueOf(idObj);
                        sFences.remove(id);
                        res.hash.put(id, Integer.valueOf(SemLocationManager.OPERATION_SUCCESS));
                    }
                }
                stopLoopIfEmptyLocked();
            }
        }
        return res;
    }

    private static void ensureLoopLocked() {
        if (sThread == null) {
            sThread = new HandlerThread("GeofenceRuntime");
            sThread.start();
            sHandler = new Handler(sThread.getLooper());
        }
        if (!sRunning) {
            sRunning = true;
            sHandler.postDelayed(sPollTask, 500L);
        }
    }

    private static void stopLoopIfEmptyLocked() {
        if (sFences.isEmpty()) {
            sRunning = false;
            if (sHandler != null) sHandler.removeCallbacks(sPollTask);
        }
    }

    private static Location getBestLastLocation(Context ctx) {
        try {
            LocationManager lm = (LocationManager) ctx.getSystemService(Context.LOCATION_SERVICE);
            if (lm == null) return null;
            Location best = null;
            for (String p : lm.getProviders(true)) {
                try {
                    Location l = lm.getLastKnownLocation(p);
                    if (l != null && (best == null || l.getTime() > best.getTime())) {
                        best = l;
                    }
                } catch (SecurityException ignored) {}
            }
            return best;
        } catch (Throwable ignored) {
            return null;
        }
    }

    private static String getConnectedBssid(Context ctx) {
        try {
            WifiManager wm = (WifiManager) ctx.getApplicationContext().getSystemService(Context.WIFI_SERVICE);
            if (wm == null) return "";
            WifiInfo wi = wm.getConnectionInfo();
            String b = wi != null ? wi.getBSSID() : null;
            return b != null ? b.toLowerCase(Locale.US) : "";
        } catch (Throwable ignored) {
            return "";
        }
    }

    private static boolean matchesWifi(Context ctx, String[] bssids) {
        if (bssids == null || bssids.length == 0) return false;
        String conn = getConnectedBssid(ctx);
        for (String target : bssids) {
            if (target != null && !target.isEmpty() && target.equalsIgnoreCase(conn)) return true;
        }
        try {
            WifiManager wm = (WifiManager) ctx.getApplicationContext().getSystemService(Context.WIFI_SERVICE);
            List<ScanResult> scans = wm != null ? wm.getScanResults() : null;
            if (scans != null) {
                for (ScanResult sr : scans) {
                    if (sr == null || sr.BSSID == null) continue;
                    for (String target : bssids) {
                        if (target != null && !target.isEmpty() && target.equalsIgnoreCase(sr.BSSID)) return true;
                    }
                }
            }
        } catch (Throwable ignored) {}
        return false;
    }

    private static void evaluateAll() {
        Context ctx;
        ArrayList<FenceEntry> entries;
        synchronized (sFences) {
            if (sFences.isEmpty() || sCtx == null) return;
            ctx = sCtx;
            entries = new ArrayList<>(sFences.values());
        }
        Location loc = getBestLastLocation(ctx);
        for (FenceEntry fe : entries) {
            boolean inside = false;
            boolean hasSignal = false;
            String[] bssids = fe.geo.getWifiBssidList();
            if (bssids != null && bssids.length > 0) {
                hasSignal = true;
                if (matchesWifi(ctx, bssids)) inside = true;
            }
            if (!inside && loc != null && (fe.geo.getLatitude() != 0.0 || fe.geo.getLongitude() != 0.0)) {
                hasSignal = true;
                float[] d = new float[1];
                Location.distanceBetween(loc.getLatitude(), loc.getLongitude(), fe.geo.getLatitude(), fe.geo.getLongitude(), d);
                if (d[0] <= Math.max(fe.geo.getRadius(), 50)) inside = true;
            }
            if (!hasSignal) continue;
            int newState = inside ? SemLocationManager.GEOFENCE_ENTER : SemLocationManager.GEOFENCE_EXIT;
            if (newState != fe.lastState) {
                fe.lastState = newState;
                int dir = fe.geo.getMonitoringDirection();
                if (dir == 0 || (dir & newState) != 0) {
                    fireGeofence(ctx, fe, newState, loc);
                }
            }
        }
    }

    private static void fireGeofence(Context ctx, FenceEntry fe, int transition, Location loc) {
        try {
            String reqId = fe.geo.getRequestId();
            Location outLoc = loc != null ? loc : new Location("geofence");
            if (loc == null) {
                outLoc.setLatitude(fe.geo.getLatitude());
                outLoc.setLongitude(fe.geo.getLongitude());
            }
            Intent i = new Intent();
            Bundle b = new Bundle();
            b.putString(SemGeopointGeofenceResult.PREFIX_LOCATION_IDS + "0", reqId);
            b.putInt(SemGeopointGeofenceResult.PREFIX_DIRECTION + "0", transition);
            b.putParcelable(SemGeopointGeofenceResult.PREFIX_LOCATION_LOCATIONS + "0", outLoc);
            i.putExtra(SemGeopointGeofenceResult.KEY_BUNDLE_OF_GEOFENCE_RESULTS, b);
            i.putExtra(SemLocationManager.GEOFENCE_REQUEST_ID, reqId);
            i.putExtra(SemLocationManager.GEOFENCE_TRANSITION, transition);
            i.putExtra(SemLocationManager.GEOFENCE_LOCATION, outLoc);
            try {
                i.putExtra("_id", Integer.parseInt(reqId));
            } catch (NumberFormatException ignored) {}
            fe.pi.send(ctx, 0, i);
            Log.i(TAG, "Fired geofence reqId=" + reqId + " transition=" + transition);
        } catch (Throwable t) {
            Log.w(TAG, "fireGeofence err", t);
        }
    }

    public static SemGeopointGeofenceResult createResultFrom(Intent intent) {
        if (intent == null) return null;
        SemGeopointGeofenceResult res = new SemGeopointGeofenceResult();
        res.locations = new HashMap();
        res.transitions = new HashMap();
        Bundle b = intent.getBundleExtra(SemGeopointGeofenceResult.KEY_BUNDLE_OF_GEOFENCE_RESULTS);
        if (b != null) {
            int idx = 0;
            while (b.containsKey(SemGeopointGeofenceResult.PREFIX_LOCATION_IDS + idx)) {
                String id = b.getString(SemGeopointGeofenceResult.PREFIX_LOCATION_IDS + idx);
                int tr = b.getInt(SemGeopointGeofenceResult.PREFIX_DIRECTION + idx, SemGeopointGeofenceResult.TRANSITION_DOES_NOT_EXIST);
                Location loc = b.getParcelable(SemGeopointGeofenceResult.PREFIX_LOCATION_LOCATIONS + idx);
                if (id != null) {
                    res.transitions.put(id, Integer.valueOf(tr));
                    if (loc != null) res.locations.put(id, loc);
                }
                idx++;
            }
        }
        String singleId = intent.getStringExtra(SemLocationManager.GEOFENCE_REQUEST_ID);
        if (singleId != null && !res.transitions.containsKey(singleId)) {
            int tr = intent.getIntExtra(SemLocationManager.GEOFENCE_TRANSITION, SemGeopointGeofenceResult.TRANSITION_DOES_NOT_EXIST);
            Location loc = intent.getParcelableExtra(SemLocationManager.GEOFENCE_LOCATION);
            res.transitions.put(singleId, Integer.valueOf(tr));
            if (loc != null) res.locations.put(singleId, loc);
        }
        return res;
    }

    public static int requestSingleLocation(Context ctx, int accuracy, int timeout, boolean addressNeeded, final PendingIntent pi) {
        final Context c = RoutinesCompat.resolveContext(ctx);
        if (c == null || pi == null) return SemLocationManager.ERROR_ILLEGAL_ARGUMENT;
        Location loc = getBestLastLocation(c);
        if (loc != null) {
            try {
                Intent i = new Intent();
                i.putExtra(SemLocationManager.CURRENT_LOCATION, loc);
                pi.send(c, 0, i);
                return SemLocationManager.OPERATION_SUCCESS;
            } catch (Throwable ignored) {}
        }
        return SemLocationManager.OPERATION_SUCCESS;
    }

    public static int requestSingleLocation(Context ctx, int accuracy, int timeout, boolean addressNeeded, final SemLocationListener listener) {
        Context c = RoutinesCompat.resolveContext(ctx);
        if (c == null || listener == null) return SemLocationManager.ERROR_ILLEGAL_ARGUMENT;
        Location loc = getBestLastLocation(c);
        if (loc != null) {
            try { listener.onLocationChanged(loc); } catch (Throwable ignored) {}
            return SemLocationManager.OPERATION_SUCCESS;
        }
        try {
            final LocationManager lm = (LocationManager) c.getSystemService(Context.LOCATION_SERVICE);
            if (lm != null && lm.isProviderEnabled(LocationManager.FUSED_PROVIDER)) {
                lm.getCurrentLocation(LocationManager.FUSED_PROVIDER, null, c.getMainExecutor(), new java.util.function.Consumer<Location>() {
                    @Override
                    public void accept(Location l) {
                        if (l != null) {
                            try { listener.onLocationChanged(l); } catch (Throwable ignored) {}
                        }
                    }
                });
            }
        } catch (Throwable ignored) {}
        return SemLocationManager.OPERATION_SUCCESS;
    }

    public static int requestLocationUpdates(Context ctx, boolean isHighAccuracy, final SemLocationListener listener) {
        Context c = RoutinesCompat.resolveContext(ctx);
        if (c == null || listener == null) return SemLocationManager.ERROR_ILLEGAL_ARGUMENT;
        try {
            LocationManager lm = (LocationManager) c.getSystemService(Context.LOCATION_SERVICE);
            if (lm == null) return SemLocationManager.ERROR_LOCATION_CURRENTLY_UNAVAILABLE;
            LocationListener ll = new LocationListener() {
                @Override
                public void onLocationChanged(Location l) {
                    if (l != null) {
                        try { listener.onLocationChanged(l); } catch (Throwable ignored) {}
                    }
                }
            };
            String prov = lm.isProviderEnabled(LocationManager.FUSED_PROVIDER) ? LocationManager.FUSED_PROVIDER : LocationManager.NETWORK_PROVIDER;
            lm.requestLocationUpdates(prov, 5000L, 10f, ll, Looper.getMainLooper());
            synchronized (sListeners) { sListeners.put(listener, ll); }
            return SemLocationManager.OPERATION_SUCCESS;
        } catch (Throwable t) {
            Log.w(TAG, "requestLocationUpdates err", t);
            return SemLocationManager.ERROR_LOCATION_CURRENTLY_UNAVAILABLE;
        }
    }

    public static int removeLocationUpdates(SemLocationListener listener) {
        if (listener == null) return SemLocationManager.OPERATION_SUCCESS;
        LocationListener ll;
        synchronized (sListeners) { ll = sListeners.remove(listener); }
        Context c = RoutinesCompat.resolveContext(null);
        if (ll != null && c != null) {
            try {
                LocationManager lm = (LocationManager) c.getSystemService(Context.LOCATION_SERVICE);
                if (lm != null) lm.removeUpdates(ll);
            } catch (Throwable ignored) {}
        }
        return SemLocationManager.OPERATION_SUCCESS;
    }
}
