"""Shared Samsung Modes & Routines patcher used by both port_turbo.py and live_test rebuilds."""

import os
import axml_patcher

ROUTINES_APP_NAME = "Samsung_Modes_and_Routines"

ROUTINES_EXTRA_TARGETS = {
    "classes3.dex": [
        "Lz2/a;",
        "Lz2/e;",
        "Lcom/bumptech/glide/c;",
        "Lcom/samsung/android/app/routines/datamodel/tag/ActionTag;",
    ],
    "classes5.dex": [
        "Lcom/samsung/android/app/routines/domainmodel/metadata/MetadataLoadService;",
        "Lcom/samsung/android/app/routines/repository/preference/Pref;",
        "Lcom/samsung/android/app/routines/preloadproviders/common/application/apppicker/apppair/AppPairAppPicker;",
        "Lcom/samsung/android/app/routines/preloadproviders/lockscreen/lockscreenshortcut/actions/LockScreenShortcutAppPickerActivity;",
        "Lsq/g;",
        "Lzd/b;",
        "Len/a;",
        "Len/d;",
        "Lak/c;",
        "Lln/b;",
        "Ln60/a;",
        "Ly5/m;",
        "Ly5/d;",
        "Lps/a;",
        "Lss/n;",
        "Lss/t;",
        "Lgd/o;",
        "Lss/w;",
    ],
    "classes6.dex": [
        "Ll80/d;",
    ],
}

ROUTINES_EXTRA_PERMS = [
    "android.permission.KILL_BACKGROUND_PROCESSES",
]

ROUTINES_EXTRA_ACTIVITIES = [
    {
        "name": "port.samsung.PickWifiNetworkActivity",
        "action": "com.samsung.android.net.wifi.PICK_WIFI_NETWORK_RESULT",
        "exported": True,
    },
    {"name": "port.samsung.SoundModeVolumeActivity", "exported": False},
    {"name": "port.samsung.MediaVolumeActivity", "exported": False},
]


def get_routines_extra_dex_path(base_dir):
    """Return path to compiled Routines-only extra DEX (SoundVolumeActionHandler & volume UIs)."""
    return os.path.join(base_dir, "work", "routines_extra_dex", "classes.dex")


def merge_dirty_targets(dirty_by_dex):
    """Ensure all custom-patched Routines classes are included in dirty DEX targets."""
    for dn, cls_list in ROUTINES_EXTRA_TARGETS.items():
        s = set(dirty_by_dex.get(dn, []))
        s.update(cls_list)
        dirty_by_dex[dn] = sorted(s)
    return dirty_by_dex


def make_smali_resolver():
    """Return a cached resolver handling Windows case-collided dirs/files in apktool smali output."""
    dir_cache = {}

    def list_dir_cached(d):
        res = dir_cache.get(d)
        if res is None:
            try:
                res = os.listdir(d)
            except OSError:
                res = []
            dir_cache[d] = res
        return res

    def resolve_smali_candidates(root_dir, rel_no_ext):
        parts = rel_no_ext.split("/")
        cur_dirs = [root_dir]
        for seg in parts[:-1]:
            sl = seg.lower()
            nxt = []
            for cd_dir in cur_dirs:
                for entry in list_dir_cached(cd_dir):
                    el = entry.lower()
                    if el == sl or (el.startswith(sl + ".") and el[len(sl) + 1:].isdigit()):
                        full_sub = os.path.join(cd_dir, entry)
                        if os.path.isdir(full_sub):
                            nxt.append(full_sub)
            cur_dirs = nxt
            if not cur_dirs:
                return []
        leaf = parts[-1].lower()
        hits = []
        for cd_dir in cur_dirs:
            for entry in list_dir_cached(cd_dir):
                el = entry.lower()
                if el == leaf + ".smali" or (el.startswith(leaf + ".") and el.endswith(".smali")):
                    mid = el[len(leaf) + 1:-6]
                    if mid == "" or mid.isdigit():
                        hits.append(os.path.join(cd_dir, entry))
        return hits

    return resolve_smali_candidates


def _replace_one(path, old, new, label):
    txt = open(path, "r", encoding="utf-8").read()
    if new in txt:
        print(f"[PATCH] Already applied: {label}")
        return
    assert old in txt, f"Target not found for {label} in {path}!"
    open(path, "w", encoding="utf-8").write(txt.replace(old, new, 1))
    print(f"[PATCH] Applied: {label}")


def patch_routines_smali(dex_dec_dir, orig_to_sdir, resolve_fn=None):
    """Apply all 11 Samsung Modes & Routines compatibility & feature smali patches."""
    if resolve_fn is None:
        resolve_fn = make_smali_resolver()

    def find_file(rel_no_ext):
        for orig_dn, sdir in orig_to_sdir.items():
            sd_full = os.path.join(dex_dec_dir, sdir)
            cands = resolve_fn(sd_full, rel_no_ext)
            if cands:
                return cands[0]
            p = os.path.join(sd_full, *(rel_no_ext.split("/")[:-1]), rel_no_ext.split("/")[-1] + ".smali")
            if os.path.exists(p):
                return p
        return None

    # Patch 1: MetadataLoadService.onStartCommand startForeground(id, notif, 0x400 -> 0x40000000)
    mls = find_file("com/samsung/android/app/routines/domainmodel/metadata/MetadataLoadService")
    assert mls, "MetadataLoadService.smali not found!"
    _replace_one(
        mls,
        "    const/16 v0, 0x400\n\n    sget v1, Lcom/samsung/android/app/routines/domainmodel/metadata/MetadataLoadService;->c:I\n\n    invoke-virtual {p0, v1, p3, v0}, Landroid/app/Service;->startForeground(ILandroid/app/Notification;I)V",
        "    const/high16 v0, 0x40000000\n\n    sget v1, Lcom/samsung/android/app/routines/domainmodel/metadata/MetadataLoadService;->c:I\n\n    invoke-virtual {p0, v1, p3, v0}, Landroid/app/Service;->startForeground(ILandroid/app/Notification;I)V",
        "MetadataLoadService startForeground 0x400 -> 0x40000000",
    )

    # Patch 2: Pref.getSharedPrefsData -> default add_icon_app_screen to "true" when null
    pref = find_file("com/samsung/android/app/routines/repository/preference/Pref")
    assert pref, "Pref.smali not found!"
    ptxt = open(pref, encoding="utf-8").read()
    old_sig = (
        ".method public static getSharedPrefsData(Landroid/content/Context;Ljava/lang/String;)Ljava/lang/String;\n"
        "    .locals 9\n"
    )
    new_sig = (
        ".method public static getSharedPrefsData(Landroid/content/Context;Ljava/lang/String;)Ljava/lang/String;\n"
        "    .locals 10\n"
    )
    old_body_top = "    :cond_0\n    invoke-virtual {p0}, Landroid/content/Context;->getContentResolver()Landroid/content/ContentResolver;\n"
    new_body_top = "    :cond_0\n    move-object v9, p1\n\n    invoke-virtual {p0}, Landroid/content/Context;->getContentResolver()Landroid/content/ContentResolver;\n"
    old_ret = "    :cond_2\n    return-object v1\n"
    new_ret = (
        "    :cond_2\n"
        "    if-nez v1, :cond_ret_pref\n\n"
        "    const-string v0, \"add_icon_app_screen\"\n\n"
        "    invoke-virtual {v0, v9}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z\n\n"
        "    move-result v0\n\n"
        "    if-eqz v0, :cond_ret_pref\n\n"
        "    const-string/jumbo v1, \"true\"\n\n"
        "    :cond_ret_pref\n"
        "    return-object v1\n"
    )
    if ":cond_ret_pref" not in ptxt:
        assert old_sig in ptxt and old_body_top in ptxt and old_ret in ptxt, "Pref.smali pattern mismatch!"
        ptxt = ptxt.replace(old_sig, new_sig, 1).replace(old_body_top, new_body_top, 1).replace(old_ret, new_ret, 1)
        open(pref, "w", encoding="utf-8").write(ptxt)
        print("[PATCH] Defaulted Pref add_icon_app_screen to true when unset")

    # Patch 3: AppWatcherRuntime hooks in sq/g.smali
    sqg = find_file("sq/g")
    assert sqg, "sq/g.smali not found!"
    gtxt = open(sqg, "r", encoding="utf-8").read()
    changed_sqg = False
    reg_hook = "    invoke-static {p0, v2}, Lport/samsung/AppWatcherRuntime;->register(Ljava/lang/Object;Ljava/lang/Object;)V"
    unreg_hook = "    invoke-static {p0}, Lport/samsung/AppWatcherRuntime;->unregister(Ljava/lang/Object;)V"
    if reg_hook not in gtxt:
        t_reg = "    iput-object v2, p0, Lsq/c;->f:Lsq/e;"
        assert gtxt.count(t_reg) == 1, f"sq/g register target mismatch ({gtxt.count(t_reg)})"
        gtxt = gtxt.replace(t_reg, t_reg + "\n\n" + reg_hook, 1)
        changed_sqg = True
    if unreg_hook not in gtxt:
        t_unreg = "    iput-object v0, p0, Lsq/c;->f:Lsq/e;"
        assert gtxt.count(t_unreg) == 1, f"sq/g unregister target mismatch ({gtxt.count(t_unreg)})"
        gtxt = gtxt.replace(t_unreg, unreg_hook + "\n\n" + t_unreg, 1)
        changed_sqg = True
    if changed_sqg:
        open(sqg, "w", encoding="utf-8").write(gtxt)
        print("[PATCH] Hooked sq/g.smali to AppWatcherRuntime")

    # Patch 4: Font size UI fallback crash (entry_7_step_font_size -> entryvalues_7_step_font_size)
    ena = find_file("en/a")
    assert ena, "en/a.smali not found!"
    _replace_one(
        ena,
        "    sget v0, Lhs/b;->entry_7_step_font_size:I",
        "    sget v0, Lhs/b;->entryvalues_7_step_font_size:I",
        "Font size array values fix (en/a)",
    )

    # Patch 5: Font scale execution via Settings.System.FONT_SCALE in en/d.m
    end = find_file("en/d")
    assert end, "en/d.smali not found!"
    _replace_one(
        end,
        ".method public static m(FLandroid/content/Context;)V\n    .locals 10\n\n    const-string v0, \"context\"\n\n    invoke-static {p1, v0}, Lkotlin/jvm/internal/Intrinsics;->checkNotNullParameter(Ljava/lang/Object;Ljava/lang/String;)V",
        ".method public static m(FLandroid/content/Context;)V\n    .locals 10\n\n    const-string v0, \"context\"\n\n    invoke-static {p1, v0}, Lkotlin/jvm/internal/Intrinsics;->checkNotNullParameter(Ljava/lang/Object;Ljava/lang/String;)V\n\n    invoke-static {p1, p0}, Lport/samsung/RoutinesCompat;->setFontScaleCompat(Landroid/content/Context;F)V",
        "Font scale compat write (en/d)",
    )

    # Patch 6: Screen zoom forced display density via AOSP WindowManagerGlobal (z2/e.a)
    z2e = find_file("z2/e")
    assert z2e, "z2/e.smali not found!"
    _replace_one(
        z2e,
        ".method public static a(II)V\n    .locals 10",
        ".method public static a(II)V\n    .locals 10\n\n    invoke-static {p0, p1}, Lport/samsung/RoutinesCompat;->applyForcedDisplayDensityCompat(II)Z\n\n    move-result v0\n\n    if-eqz v0, :cond_orig_density\n\n    return-void\n\n    :cond_orig_density",
        "Screen zoom forced display density compat (z2/e.a)",
    )

    # Patch 7: Close an app process killer fallback (ak/c.b)
    akc = find_file("ak/c")
    assert akc, "ak/c.smali not found!"
    _replace_one(
        akc,
        ".method public static b(Landroid/content/Context;ILjava/lang/String;)V\n    .locals 6\n\n    const-string v0, \"activity\"",
        ".method public static b(Landroid/content/Context;ILjava/lang/String;)V\n    .locals 6\n\n    invoke-static {p0, p2}, Lport/samsung/RoutinesCompat;->killPackageCompat(Landroid/content/Context;Ljava/lang/String;)V\n\n    const-string v0, \"activity\"",
        "Close an app killPackageCompat (ak/c.b)",
    )

    # Patch 8: Screen orientation forward + reverse via AOSP Settings.System (ln/b.l)
    lnb = find_file("ln/b")
    assert lnb, "ln/b.smali not found!"
    _replace_one(
        lnb,
        "    invoke-static {p0, p1}, Lln/a;->a(Landroid/content/Context;Lcom/samsung/android/sdk/routines/v3/data/ParameterValues;)Lln/l;\n\n    move-result-object p1",
        "    invoke-static {p0, p1}, Lln/a;->a(Landroid/content/Context;Lcom/samsung/android/sdk/routines/v3/data/ParameterValues;)Lln/l;\n\n    move-result-object p1\n\n    iget v0, p1, Lln/l;->a:I\n\n    iget v1, p1, Lln/l;->b:I\n\n    invoke-static {p0, v0, v1, p2}, Lport/samsung/RoutinesCompat;->setRotationCompat(Landroid/content/Context;IIZ)V\n\n    return-void",
        "Screen orientation forward+reverse compat (ln/b.l)",
    )

    # Patch 9: Sound mode & volume / Media volume handler routing in n60/a.l
    n60a = find_file("n60/a")
    assert n60a, "n60/a.smali not found!"
    _replace_one(
        n60a,
        ".method public static l(Ljava/lang/String;)Lv20/c;\n    .locals 4\n\n    const-string/jumbo v0, \"tag\"\n\n    invoke-static {p0, v0}, Lkotlin/jvm/internal/Intrinsics;->checkNotNullParameter(Ljava/lang/Object;Ljava/lang/String;)V",
        ".method public static l(Ljava/lang/String;)Lv20/c;\n    .locals 4\n\n    const-string/jumbo v0, \"tag\"\n\n    invoke-static {p0, v0}, Lkotlin/jvm/internal/Intrinsics;->checkNotNullParameter(Ljava/lang/Object;Ljava/lang/String;)V\n\n    const-string v0, \"as_volume\"\n\n    invoke-virtual {v0, p0}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z\n\n    move-result v0\n\n    if-nez v0, :cond_sound_vol\n\n    const-string v0, \"as_media_volume\"\n\n    invoke-virtual {v0, p0}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z\n\n    move-result v0\n\n    if-eqz v0, :cond_orig_handler\n\n    :cond_sound_vol\n    new-instance v0, Lport/samsung/SoundVolumeActionHandler;\n\n    invoke-direct {v0, p0}, Lport/samsung/SoundVolumeActionHandler;-><init>(Ljava/lang/String;)V\n\n    return-object v0\n\n    :cond_orig_handler",
        "SoundVolumeActionHandler dispatch (n60/a.l)",
    )

    # Patch 10-11: ActionTag packageName com.android.settings -> com.samsung.android.app.routines for MediaVolume & SoundModeAndVolume
    at = find_file("com/samsung/android/app/routines/datamodel/tag/ActionTag")
    assert at, "ActionTag.smali not found!"
    _replace_one(
        at,
        "    const-string v2, \"as_media_volume\"\n\n    const-string v3, \"MediaVolume\"\n\n    invoke-direct {v0, v1, v3, v5, v2}, Lcom/samsung/android/app/routines/datamodel/tag/ActionTag;-><init>(ILjava/lang/String;Ljava/lang/String;Ljava/lang/String;)V",
        "    const-string v2, \"as_media_volume\"\n\n    const-string v3, \"MediaVolume\"\n\n    invoke-direct {v0, v1, v3, v4, v2}, Lcom/samsung/android/app/routines/datamodel/tag/ActionTag;-><init>(ILjava/lang/String;Ljava/lang/String;Ljava/lang/String;)V",
        "ActionTag.MediaVolume packageName -> routines",
    )
    _replace_one(
        at,
        "    const-string v2, \"as_volume\"\n\n    const-string v3, \"SoundModeAndVolume\"\n\n    invoke-direct {v0, v1, v3, v5, v2}, Lcom/samsung/android/app/routines/datamodel/tag/ActionTag;-><init>(ILjava/lang/String;Ljava/lang/String;Ljava/lang/String;)V",
        "    const-string v2, \"as_volume\"\n\n    const-string v3, \"SoundModeAndVolume\"\n\n    invoke-direct {v0, v1, v3, v4, v2}, Lcom/samsung/android/app/routines/datamodel/tag/ActionTag;-><init>(ILjava/lang/String;Ljava/lang/String;Ljava/lang/String;)V",
        "ActionTag.SoundModeAndVolume packageName -> routines",
    )

    # Patch 12: Skip DiffUtil move detection O(N^2) overhead during rapid Search list updates (ps/a)
    psa = find_file("ps/a")
    assert psa, "ps/a.smali not found!"
    _replace_one(
        psa,
        "    invoke-direct {v3, v2, p1}, Lqs/a;-><init>(Ljava/util/List;Ljava/util/List;)V\n\n    invoke-static {v3, v1}, Landroidx/recyclerview/widget/DiffUtil;->calculateDiff(Landroidx/recyclerview/widget/DiffUtil$Callback;Z)Landroidx/recyclerview/widget/DiffUtil$DiffResult;",
        "    invoke-direct {v3, v2, p1}, Lqs/a;-><init>(Ljava/util/List;Ljava/util/List;)V\n\n    const/4 v2, 0x0\n\n    invoke-static {v3, v2}, Landroidx/recyclerview/widget/DiffUtil;->calculateDiff(Landroidx/recyclerview/widget/DiffUtil$Callback;Z)Landroidx/recyclerview/widget/DiffUtil$DiffResult;",
        "Search DiffUtil detectMoves=false (ps/a)",
    )

    # Patch 13: Only announceForAccessibility on visible NEW badges in Action & Condition ViewHolders (ss/n, ss/t)
    ssn = find_file("ss/n")
    assert ssn, "ss/n.smali not found!"
    _replace_one(
        ssn,
        "    invoke-virtual {v3, v5}, Landroid/widget/ImageView;->setVisibility(I)V\n\n    sget v5, Lhs/m;->new_item_added:I\n\n    invoke-virtual {v2, v5}, Landroid/content/Context;->getString(I)Ljava/lang/String;\n\n    move-result-object v5\n\n    invoke-virtual {v3, v5}, Landroid/view/View;->announceForAccessibility(Ljava/lang/CharSequence;)V",
        "    invoke-virtual {v3, v5}, Landroid/widget/ImageView;->setVisibility(I)V\n\n    if-nez v5, :cond_skip_a11y_n\n\n    sget v5, Lhs/m;->new_item_added:I\n\n    invoke-virtual {v2, v5}, Landroid/content/Context;->getString(I)Ljava/lang/String;\n\n    move-result-object v5\n\n    invoke-virtual {v3, v5}, Landroid/view/View;->announceForAccessibility(Ljava/lang/CharSequence;)V\n\n    :cond_skip_a11y_n",
        "Guard announceForAccessibility when badge gone (ss/n)",
    )
    sst = find_file("ss/t")
    assert sst, "ss/t.smali not found!"
    _replace_one(
        sst,
        "    invoke-virtual {v2, v4}, Landroid/widget/ImageView;->setVisibility(I)V\n\n    invoke-virtual {v2}, Landroid/view/View;->getContext()Landroid/content/Context;\n\n    move-result-object v4\n\n    sget v7, Lhs/m;->new_item_added:I\n\n    invoke-virtual {v4, v7}, Landroid/content/Context;->getString(I)Ljava/lang/String;\n\n    move-result-object v4\n\n    invoke-virtual {v2, v4}, Landroid/view/View;->announceForAccessibility(Ljava/lang/CharSequence;)V",
        "    invoke-virtual {v2, v4}, Landroid/widget/ImageView;->setVisibility(I)V\n\n    if-nez v4, :cond_skip_a11y_t\n\n    invoke-virtual {v2}, Landroid/view/View;->getContext()Landroid/content/Context;\n\n    move-result-object v4\n\n    sget v7, Lhs/m;->new_item_added:I\n\n    invoke-virtual {v4, v7}, Landroid/content/Context;->getString(I)Ljava/lang/String;\n\n    move-result-object v4\n\n    invoke-virtual {v2, v4}, Landroid/view/View;->announceForAccessibility(Ljava/lang/CharSequence;)V\n\n    :cond_skip_a11y_t",
        "Guard announceForAccessibility when badge gone (ss/t)",
    )


def patch_routines_resources(raw_wwh_bytes, raw_contract_bytes):
    """Patch res/wwh.xml and assets/provide_contract_items.xml to wire local Sound/Media volume UIs."""
    patched_wwh, wwh_added = axml_patcher.patch_builtin_actions_xml(
        raw_wwh_bytes,
        [
            {
                "category": "sound_vibration",
                "icon_id": 0x7F08039E,
                "label_id": 0x7F120DA9,
                "reversible": True,
                "tag": "as_volume",
                "version": 1,
                "targetUi": "port.samsung.SoundModeVolumeActivity",
            },
            {
                "category": "sound_vibration",
                "icon_id": 0x7F0802F7,
                "label_id": 0x7F1205A7,
                "reversible": True,
                "tag": "as_media_volume",
                "version": 1,
                "targetUi": "port.samsung.MediaVolumeActivity",
            },
        ],
    )
    contract_txt = raw_contract_bytes.decode("utf-8")
    for vol_tag in ("as_volume", "as_media_volume"):
        old_line = f'<item packageName="com.android.settings" tag="{vol_tag}"'
        new_line = f'<item packageName="com.samsung.android.app.routines" tag="{vol_tag}"'
        if old_line in contract_txt:
            contract_txt = contract_txt.replace(old_line, new_line, 1)
    return patched_wwh, wwh_added, contract_txt.encode("utf-8")
