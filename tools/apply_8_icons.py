#!/usr/bin/env python3
# Run from the repo root: python3 tools/apply_8_icons.py
import re, pathlib
base = pathlib.Path("app/src/main")
SLOT = '''<ImageView
            android:id="@+id/app_switcher_%d"
            android:layout_width="22dp"
            android:layout_height="22dp"
            android:layout_marginStart="4dp"
            android:scaleType="fitCenter"
            android:visibility="gone"
            android:contentDescription="@string/app_switcher_desc"/>
'''
pat = re.compile(r'(<ImageView\s+android:id="@\+id/app_switcher_3".*?/>\n?)', re.S)
for name in ["widget_bar", "widget_midcard", "widget_wide", "widget_mega"]:
    p = base / "res/layout" / (name + ".xml")
    s = p.read_text(encoding="utf-8")
    if "app_switcher_8" in s:
        print("skip", name); continue
    m = pat.search(s)
    assert m, name
    add = "".join(SLOT % i for i in range(4, 9))
    s = s[:m.end()] + add + s[m.end():]
    p.write_text(s, encoding="utf-8"); print("patched", name)

kt = base / "kotlin/com/meo/mediawidget"
p = kt / "MediaMemory.kt"
s = p.read_text(encoding="utf-8")
assert "MAX_ENTRIES = 6" in s
p.write_text(s.replace("MAX_ENTRIES = 6", "MAX_ENTRIES = 8"), encoding="utf-8")

p = kt / "MediaWidgetProvider.kt"
s = p.read_text(encoding="utf-8")
old_sig = "ctx: Context, rv: RemoteViews, bucket: Bucket, shown: Shown, widgetId: Int\n    ) {\n        val slotIds = listOf(R.id.app_switcher_1, R.id.app_switcher_2, R.id.app_switcher_3)"
new_sig = ("ctx: Context, rv: RemoteViews, bucket: Bucket, shown: Shown, widgetId: Int, widthDp: Float\n    ) {\n"
 "        val slotIds = listOf(\n            R.id.app_switcher_1, R.id.app_switcher_2, R.id.app_switcher_3, R.id.app_switcher_4,\n"
 "            R.id.app_switcher_5, R.id.app_switcher_6, R.id.app_switcher_7, R.id.app_switcher_8\n        )\n"
 "        // 22dp icon + 4dp gap; at least 3 as before, at most 8\n"
 "        val maxIcons = ((widthDp - 24f) / 26f).toInt().coerceIn(3, slotIds.size)")
assert old_sig in s
s = s.replace(old_sig, new_sig)
assert "bindAppSwitchers(ctx, rv, bucket, shown, widgetId)" in s
s = s.replace("bindAppSwitchers(ctx, rv, bucket, shown, widgetId)", "bindAppSwitchers(ctx, rv, bucket, shown, widgetId, widthDp)")
assert "pkgs.take(slotIds.size)" in s
s = s.replace("pkgs.take(slotIds.size)", "pkgs.take(maxIcons)")
p.write_text(s, encoding="utf-8")
print("done")
