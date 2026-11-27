package port.samsung;

import android.app.Activity;
import android.content.Context;
import android.content.Intent;
import android.content.res.Configuration;
import android.graphics.Color;
import android.graphics.drawable.GradientDrawable;
import android.media.AudioManager;
import android.os.Bundle;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.View;
import android.view.Window;
import android.widget.Button;
import android.widget.CheckBox;
import android.widget.LinearLayout;
import android.widget.RadioButton;
import android.widget.RadioGroup;
import android.widget.ScrollView;
import android.widget.SeekBar;
import android.widget.TextView;
import com.samsung.android.sdk.routines.v3.data.ParameterValues;

public class SoundModeVolumeActivity extends Activity {
    private int dp(int v) {
        return Math.round(TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_DIP, v, getResources().getDisplayMetrics()));
    }

    private static int curPct(Context ctx, AudioManager am, int stream, String sysKey, int fallbackPct) {
        try {
            if (am == null) return fallbackPct;
            int max = Math.max(1, am.getStreamMaxVolume(stream));
            int cur = am.getStreamVolume(stream);
            if (cur > 0 && am.getRingerMode() == AudioManager.RINGER_MODE_NORMAL) {
                return Math.round(cur * 100.0f / max);
            }
            if (sysKey != null) {
                int saved = android.provider.Settings.System.getInt(ctx.getContentResolver(), sysKey, -1);
                if (saved > 0 && saved <= max) {
                    return Math.round(saved * 100.0f / max);
                }
            }
            if (cur > 0) return Math.round(cur * 100.0f / max);
        } catch (Throwable ignored) {}
        return fallbackPct;
    }

    private SeekBar addSliderRow(LinearLayout parent, String label, int initialPct, int textColor, int subColor) {
        LinearLayout header = new LinearLayout(this);
        header.setOrientation(LinearLayout.HORIZONTAL);
        LinearLayout.LayoutParams hp = new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT);
        hp.topMargin = dp(12);
        header.setLayoutParams(hp);

        TextView tvName = new TextView(this);
        tvName.setText(label);
        tvName.setTextSize(14);
        tvName.setTextColor(textColor);
        LinearLayout.LayoutParams np = new LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1.0f);
        header.addView(tvName, np);

        final TextView tvVal = new TextView(this);
        tvVal.setText(initialPct + "%");
        tvVal.setTextSize(14);
        tvVal.setTextColor(subColor);
        header.addView(tvVal);
        parent.addView(header);

        SeekBar sb = new SeekBar(this);
        sb.setMax(100);
        sb.setProgress(Math.max(0, Math.min(100, initialPct)));
        sb.setContentDescription(label + " volume slider");
        sb.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
            @Override public void onProgressChanged(SeekBar seekBar, int progress, boolean fromUser) {
                tvVal.setText(progress + "%");
            }
            @Override public void onStartTrackingTouch(SeekBar seekBar) {}
            @Override public void onStopTrackingTouch(SeekBar seekBar) {}
        });
        LinearLayout.LayoutParams sp = new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT);
        sp.topMargin = dp(4);
        parent.addView(sb, sp);
        return sb;
    }

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        requestWindowFeature(Window.FEATURE_NO_TITLE);

        boolean dark = (getResources().getConfiguration().uiMode & Configuration.UI_MODE_NIGHT_MASK)
                == Configuration.UI_MODE_NIGHT_YES;
        int cardBg = dark ? Color.parseColor("#252528") : Color.parseColor("#FCFCFF");
        int textColor = dark ? Color.parseColor("#F5F5F7") : Color.parseColor("#111115");
        int subColor = dark ? Color.parseColor("#A5A5AE") : Color.parseColor("#5F6368");
        int accent = Color.parseColor("#387AFF");

        String raw = getIntent().getStringExtra("parameterValues");
        if (raw == null || raw.isEmpty()) raw = getIntent().getStringExtra("intent_params");
        ParameterValues pv = (raw != null && !raw.isEmpty())
                ? ParameterValues.fromJsonString(raw) : ParameterValues.newInstance();
        if (pv == null) pv = ParameterValues.newInstance();

        AudioManager am = (AudioManager) getSystemService(Context.AUDIO_SERVICE);
        int initMode = Math.round(pv.getNumber("as_sound_mode", Float.valueOf((float) (am != null ? am.getRingerMode() : 2))));
        if (initMode < 0 || initMode > 2) initMode = 2;
        boolean initDnc = Boolean.TRUE.equals(pv.getBoolean("as_do_not_change_volume", Boolean.FALSE));
        Float sRing = pv.getNumber("volume_level_STREAM_RING", null);
        Float sNotif = pv.getNumber("volume_level_STREAM_NOTIFICATION", null);
        Float sSys = pv.getNumber("volume_level_STREAM_SYSTEM", null);
        int initRing = sRing != null ? Math.round(sRing) : curPct(this, am, AudioManager.STREAM_RING, "volume_ring", 70);
        int initNotif = sNotif != null ? Math.round(sNotif) : curPct(this, am, AudioManager.STREAM_NOTIFICATION, "volume_notification", 70);
        int initSys = sSys != null ? Math.round(sSys) : curPct(this, am, AudioManager.STREAM_SYSTEM, "volume_system", 50);

        LinearLayout outer = new LinearLayout(this);
        outer.setOrientation(LinearLayout.VERTICAL);
        outer.setGravity(Gravity.CENTER);
        outer.setPadding(dp(20), dp(24), dp(20), dp(24));

        LinearLayout card = new LinearLayout(this);
        card.setOrientation(LinearLayout.VERTICAL);
        card.setPadding(dp(20), dp(20), dp(20), dp(16));
        GradientDrawable gd = new GradientDrawable();
        gd.setColor(cardBg);
        gd.setCornerRadius(dp(24));
        card.setBackground(gd);

        TextView title = new TextView(this);
        title.setText("Sound mode and volume");
        title.setTextSize(20);
        title.setTextColor(textColor);
        title.getPaint().setFakeBoldText(true);
        card.addView(title);

        final RadioGroup rg = new RadioGroup(this);
        rg.setOrientation(RadioGroup.HORIZONTAL);
        LinearLayout.LayoutParams rgp = new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT);
        rgp.topMargin = dp(14);
        rg.setLayoutParams(rgp);

        final RadioButton rbSound = new RadioButton(this);
        rbSound.setId(2);
        rbSound.setText("Sound");
        rbSound.setTextColor(textColor);
        final RadioButton rbVib = new RadioButton(this);
        rbVib.setId(1);
        rbVib.setText("Vibrate");
        rbVib.setTextColor(textColor);
        final RadioButton rbMute = new RadioButton(this);
        rbMute.setId(0);
        rbMute.setText("Mute");
        rbMute.setTextColor(textColor);

        for (RadioButton rb : new RadioButton[]{rbSound, rbVib, rbMute}) {
            LinearLayout.LayoutParams rbp = new LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1.0f);
            rg.addView(rb, rbp);
        }
        rg.check(initMode);
        card.addView(rg);

        final CheckBox cbDnc = new CheckBox(this);
        cbDnc.setText("Don't change volume");
        cbDnc.setTextColor(subColor);
        cbDnc.setChecked(initDnc);
        LinearLayout.LayoutParams cbp = new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT);
        cbp.topMargin = dp(10);
        card.addView(cbDnc, cbp);

        final LinearLayout slidersBox = new LinearLayout(this);
        slidersBox.setOrientation(LinearLayout.VERTICAL);
        final SeekBar sbRing = addSliderRow(slidersBox, "Ringtone", initRing, textColor, subColor);
        final SeekBar sbNotif = addSliderRow(slidersBox, "Notifications", initNotif, textColor, subColor);
        final SeekBar sbSys = addSliderRow(slidersBox, "System", initSys, textColor, subColor);
        card.addView(slidersBox);

        Runnable syncUi = new Runnable() {
            @Override public void run() {
                boolean isSound = rg.getCheckedRadioButtonId() == 2;
                boolean enableSliders = isSound && !cbDnc.isChecked();
                cbDnc.setEnabled(isSound);
                sbRing.setEnabled(enableSliders);
                sbNotif.setEnabled(enableSliders);
                sbSys.setEnabled(enableSliders);
                slidersBox.setAlpha(enableSliders ? 1.0f : 0.4f);
            }
        };
        syncUi.run();
        rg.setOnCheckedChangeListener(new RadioGroup.OnCheckedChangeListener() {
            @Override public void onCheckedChanged(RadioGroup group, int checkedId) { syncUi.run(); }
        });
        cbDnc.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) { syncUi.run(); }
        });

        LinearLayout btns = new LinearLayout(this);
        btns.setOrientation(LinearLayout.HORIZONTAL);
        btns.setGravity(Gravity.END);
        LinearLayout.LayoutParams bp = new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT);
        bp.topMargin = dp(18);
        btns.setLayoutParams(bp);

        Button btnCancel = new Button(this, null, android.R.attr.borderlessButtonStyle);
        btnCancel.setText("Cancel");
        btnCancel.setTextColor(subColor);
        btnCancel.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) {
                setResult(RESULT_CANCELED);
                finish();
            }
        });
        btns.addView(btnCancel);

        Button btnDone = new Button(this, null, android.R.attr.borderlessButtonStyle);
        btnDone.setText("Done");
        btnDone.setTextColor(accent);
        btnDone.getPaint().setFakeBoldText(true);
        btnDone.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) {
                int selMode = rg.getCheckedRadioButtonId();
                if (selMode < 0 || selMode > 2) selMode = 2;
                ParameterValues out = ParameterValues.newInstance();
                out.put("as_sound_mode", Float.valueOf((float) selMode));
                out.put("as_do_not_change_volume", Boolean.valueOf(cbDnc.isChecked()));
                out.put("volume_level_STREAM_RING", Float.valueOf((float) sbRing.getProgress()));
                out.put("volume_level_STREAM_NOTIFICATION", Float.valueOf((float) sbNotif.getProgress()));
                out.put("volume_level_STREAM_SYSTEM", Float.valueOf((float) sbSys.getProgress()));
                String json = out.toJsonString();
                Intent res = new Intent();
                res.putExtra("parameterValues", json);
                res.putExtra("intent_params", json);
                setResult(RESULT_OK, res);
                finish();
            }
        });
        btns.addView(btnDone);
        card.addView(btns);

        ScrollView sv = new ScrollView(this);
        sv.addView(card, new LinearLayout.LayoutParams(dp(340), LinearLayout.LayoutParams.WRAP_CONTENT));
        outer.addView(sv, new LinearLayout.LayoutParams(LinearLayout.LayoutParams.WRAP_CONTENT, LinearLayout.LayoutParams.WRAP_CONTENT));
        setContentView(outer);
    }
}
