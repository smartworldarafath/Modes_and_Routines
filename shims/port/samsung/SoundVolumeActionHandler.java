package port.samsung;

import android.app.NotificationManager;
import android.content.Context;
import android.media.AudioDeviceInfo;
import android.media.AudioManager;
import android.os.Build;
import android.util.Log;
import com.samsung.android.sdk.routines.v3.data.ActionResult;
import com.samsung.android.sdk.routines.v3.data.ActionValidity;
import com.samsung.android.sdk.routines.v3.data.ParameterValues;
import com.samsung.android.sdk.routines.v3.data.SupportStatus;

public class SoundVolumeActionHandler implements v20.c {
    private static final String TAG = "SoundVolumeActionHandler";
    private final String mDefaultTag;

    public SoundVolumeActionHandler() {
        this.mDefaultTag = "as_volume";
    }

    public SoundVolumeActionHandler(String tag) {
        this.mDefaultTag = tag != null ? tag : "as_volume";
    }

    private String resolveTag(String tag) {
        return (tag != null && !tag.isEmpty()) ? tag : mDefaultTag;
    }

    private static float getStreamPct(AudioManager am, int stream) {
        try {
            int max = Math.max(1, am.getStreamMaxVolume(stream));
            int cur = am.getStreamVolume(stream);
            return (float) Math.round(cur * 100.0f / max);
        } catch (Throwable t) {
            return 50.0f;
        }
    }

    private static void setStreamPct(AudioManager am, int stream, float pct) {
        try {
            int max = Math.max(1, am.getStreamMaxVolume(stream));
            int target = Math.max(0, Math.min(max, Math.round(pct * max / 100.0f)));
            if (pct > 0.0f && target == 0) target = 1;
            am.setStreamVolume(stream, target, 0);
        } catch (Throwable t) {
            Log.w(TAG, "setStreamPct stream=" + stream + " failed: " + t);
        }
    }

    private static String pickActiveMusicKey(AudioManager am, ParameterValues pv) {
        try {
            if (Build.VERSION.SDK_INT >= 23 && am != null) {
                AudioDeviceInfo[] devs = am.getDevices(AudioManager.GET_DEVICES_OUTPUTS);
                boolean hasBt = false;
                boolean hasUsbOrWired = false;
                if (devs != null) {
                    for (AudioDeviceInfo d : devs) {
                        if (d == null) continue;
                        int type = d.getType();
                        if (type == AudioDeviceInfo.TYPE_BLUETOOTH_A2DP
                                || type == 26 /* TYPE_BLE_HEADSET */
                                || type == 27 /* TYPE_BLE_SPEAKER */) {
                            hasBt = true;
                        } else if (type == AudioDeviceInfo.TYPE_USB_DEVICE
                                || type == AudioDeviceInfo.TYPE_USB_HEADSET
                                || type == AudioDeviceInfo.TYPE_WIRED_HEADSET
                                || type == AudioDeviceInfo.TYPE_WIRED_HEADPHONES) {
                            hasUsbOrWired = true;
                        }
                    }
                }
                if (hasBt && pv.getNumber("volume_level_STREAM_MUSIC_BLUETOOTH", null) != null) {
                    return "volume_level_STREAM_MUSIC_BLUETOOTH";
                }
                if (hasUsbOrWired && pv.getNumber("volume_level_STREAM_MUSIC_USB_HEADSET", null) != null) {
                    return "volume_level_STREAM_MUSIC_USB_HEADSET";
                }
            }
        } catch (Throwable ignored) {}
        return "volume_level_STREAM_MUSIC_SPEAKER";
    }

    private static String getStr(Context ctx, String name, String fallback) {
        try {
            int id = ctx.getResources().getIdentifier(name, "string", ctx.getPackageName());
            if (id != 0) return ctx.getString(id);
        } catch (Throwable ignored) {}
        return fallback;
    }

    @Override
    public com.samsung.android.sdk.routines.v3.data.f a(int code, long id, Context ctx, String tag) {
        return null;
    }

    @Override
    public void b(Context ctx, String tag, ParameterValues pv, long id, v20.b cb) {
        if (cb != null) {
            cb.a(new com.samsung.android.sdk.routines.v3.data.c(ActionValidity.Validity.VALID));
        }
    }

    @Override
    public SupportStatus e(Context ctx, String tag) {
        return SupportStatus.SUPPORTED;
    }

    @Override
    public void d(Context ctx, String tag, ParameterValues pv, long id, v20.b cb) {
        ParameterValues cur = ParameterValues.newInstance();
        try {
            Context c = RoutinesCompat.resolveContext(ctx);
            AudioManager am = c != null ? (AudioManager) c.getSystemService(Context.AUDIO_SERVICE) : null;
            if (am != null) {
                String t = resolveTag(tag);
                if ("as_media_volume".equals(t)) {
                    float pct = getStreamPct(am, AudioManager.STREAM_MUSIC);
                    cur.put("volume_level_STREAM_MUSIC_SPEAKER", Float.valueOf(pct));
                    cur.put("volume_level_STREAM_MUSIC_BLUETOOTH", Float.valueOf(pct));
                    cur.put("volume_level_STREAM_MUSIC_USB_HEADSET", Float.valueOf(pct));
                } else {
                    int mode = am.getRingerMode();
                    cur.put("as_sound_mode", Float.valueOf((float) mode));
                    cur.put("volume_level_STREAM_RING", Float.valueOf(getStreamPct(am, AudioManager.STREAM_RING)));
                    cur.put("volume_level_STREAM_NOTIFICATION", Float.valueOf(getStreamPct(am, AudioManager.STREAM_NOTIFICATION)));
                    cur.put("volume_level_STREAM_SYSTEM", Float.valueOf(getStreamPct(am, AudioManager.STREAM_SYSTEM)));
                    if (pv != null) {
                        Boolean dnc = pv.getBoolean("as_do_not_change_volume", Boolean.FALSE);
                        cur.put("as_do_not_change_volume", dnc != null ? dnc : Boolean.FALSE);
                    }
                }
            }
        } catch (Throwable t) {
            Log.w(TAG, "getCurrentParameterValues failed: " + t);
        }
        if (cb != null) cb.a(cur);
    }

    @Override
    public void g(Context ctx, String tag, ParameterValues pv, long id, v20.a cb) {
        apply(ctx, tag, pv, cb);
    }

    @Override
    public void c(Context ctx, String tag, ParameterValues pv, long id, v20.a cb) {
        apply(ctx, tag, pv, cb);
    }

    private void apply(Context ctx, String tag, ParameterValues pv, v20.a cb) {
        ActionResult.ResultCode rc = ActionResult.ResultCode.SUCCESS;
        try {
            Context c = RoutinesCompat.resolveContext(ctx);
            AudioManager am = c != null ? (AudioManager) c.getSystemService(Context.AUDIO_SERVICE) : null;
            if (am == null || pv == null) {
                rc = ActionResult.ResultCode.FAIL_INVALID_PARAMETER;
            } else {
                String t = resolveTag(tag);
                if ("as_media_volume".equals(t)) {
                    String key = pickActiveMusicKey(am, pv);
                    Float pct = pv.getNumber(key, null);
                    if (pct == null) pct = pv.getNumber("volume_level_STREAM_MUSIC_SPEAKER", null);
                    if (pct == null) pct = pv.getNumber("volume_level_STREAM_MUSIC_BLUETOOTH", null);
                    if (pct == null) pct = pv.getNumber("volume_level_STREAM_MUSIC_USB_HEADSET", null);
                    if (pct != null && pct >= 0.0f) {
                        setStreamPct(am, AudioManager.STREAM_MUSIC, pct);
                    }
                } else {
                    Float modeObj = pv.getNumber("as_sound_mode", Float.valueOf(-1.0f));
                    int mode = modeObj != null ? Math.round(modeObj) : -1;
                    Boolean dnc = pv.getBoolean("as_do_not_change_volume", Boolean.FALSE);
                    boolean doNotChangeVol = Boolean.TRUE.equals(dnc);

                    if (mode == AudioManager.RINGER_MODE_SILENT
                            || mode == AudioManager.RINGER_MODE_VIBRATE
                            || mode == AudioManager.RINGER_MODE_NORMAL) {
                        if (mode == AudioManager.RINGER_MODE_SILENT && Build.VERSION.SDK_INT >= 23) {
                            NotificationManager nm = (NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE);
                            if (nm != null && !nm.isNotificationPolicyAccessGranted()) {
                                Log.w(TAG, "DND policy access not granted; trying setRingerMode(SILENT)");
                            }
                        }
                        am.setRingerMode(mode);
                    }

                    if (!doNotChangeVol && (mode == AudioManager.RINGER_MODE_NORMAL || mode < 0)) {
                        Float ring = pv.getNumber("volume_level_STREAM_RING", null);
                        Float notif = pv.getNumber("volume_level_STREAM_NOTIFICATION", null);
                        Float sys = pv.getNumber("volume_level_STREAM_SYSTEM", null);
                        // Apply system/notification before ring so zeroed secondary streams
                        // cannot drop Vivo's AudioService back into vibrate and wipe ring volume.
                        if (sys != null && sys >= 0.0f) setStreamPct(am, AudioManager.STREAM_SYSTEM, sys);
                        if (notif != null && notif >= 0.0f) setStreamPct(am, AudioManager.STREAM_NOTIFICATION, notif);
                        if (mode == AudioManager.RINGER_MODE_NORMAL && am.getRingerMode() != AudioManager.RINGER_MODE_NORMAL) {
                            try { am.setRingerMode(AudioManager.RINGER_MODE_NORMAL); } catch (Throwable ignored) {}
                        }
                        if (ring != null && ring >= 0.0f) setStreamPct(am, AudioManager.STREAM_RING, ring);
                        if (mode == AudioManager.RINGER_MODE_NORMAL && am.getRingerMode() != AudioManager.RINGER_MODE_NORMAL) {
                            try { am.setRingerMode(AudioManager.RINGER_MODE_NORMAL); } catch (Throwable ignored) {}
                        }
                    }
                }
            }
        } catch (Throwable t) {
            Log.e(TAG, "apply failed: " + t, t);
            rc = ActionResult.ResultCode.FAIL_NOT_AVAILABLE;
        }
        if (cb != null) {
            cb.a(new com.samsung.android.sdk.routines.v3.data.a(rc, null));
        }
    }

    @Override
    public void i(Context ctx, String tag, ParameterValues pv, long id, v20.b cb) {
        if (cb == null) return;
        String label = "";
        try {
            String t = resolveTag(tag);
            if (pv != null) {
                if ("as_media_volume".equals(t)) {
                    Float pct = pv.getNumber("volume_level_STREAM_MUSIC_SPEAKER", null);
                    if (pct == null) pct = pv.getNumber("volume_level_STREAM_MUSIC_BLUETOOTH", null);
                    if (pct == null) pct = pv.getNumber("volume_level_STREAM_MUSIC_USB_HEADSET", null);
                    if (pct != null && pct >= 0.0f) {
                        label = Math.round(pct) + "%";
                    }
                } else {
                    Float modeObj = pv.getNumber("as_sound_mode", Float.valueOf(-1.0f));
                    int mode = modeObj != null ? Math.round(modeObj) : -1;
                    Boolean dnc = pv.getBoolean("as_do_not_change_volume", Boolean.FALSE);
                    if (mode == AudioManager.RINGER_MODE_SILENT) {
                        label = getStr(ctx, "volume_control_check_button_mute", "Mute");
                    } else if (mode == AudioManager.RINGER_MODE_VIBRATE) {
                        label = getStr(ctx, "volume_control_check_button_vibrate", "Vibrate");
                    } else if (mode == AudioManager.RINGER_MODE_NORMAL) {
                        label = getStr(ctx, "volume_control_check_button_sound", "Sound");
                        if (!Boolean.TRUE.equals(dnc)) {
                            Float ring = pv.getNumber("volume_level_STREAM_RING", null);
                            if (ring != null && ring >= 0.0f) {
                                label = label + " (" + getStr(ctx, "volume_control_row_item_name_ringtone", "Ringtone") + " " + Math.round(ring) + "%)";
                            }
                        }
                    }
                }
            }
        } catch (Throwable ignored) {}
        cb.a(label);
    }
}
