package cn.hongwan;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import cn.hongwan.Bridge.View;

/**
 * Offline GUI layout checks with conservative simulated glyph widths (no game, Forge or AWT).
 * From the project root using Java 17 and Python 3.9+:
 * <pre>
 * mkdir -p build/ui
 * python3 -c 'from data.story import export; export("build/ui/story-test.txt")'
 * javac --release 17 -encoding UTF-8 -d build/ui src/cn/hongwan/Ui.java src/cn/hongwan/Bridge.java tests/UiCheck.java
 * java -cp build/ui cn.hongwan.UiCheck build/ui/story-test.txt
 * </pre>
 */
public final class UiCheck extends Ui {
    private String id;
    private final List<Hit> textBounds = new ArrayList<>();
    private final StringBuilder drawn = new StringBuilder();
    private final List<Hit> hits = new ArrayList<>();
    private int mask;
    Photo shown;

    UiCheck(int width, int height) { super(width, height); }
    UiCheck(int width, int height, int mask) { super(width, height); this.mask = mask; }
    @Override int photos() { return mask; }
    @Override void picture(Photo picture, Crop area, int x, int y, int width, int height) {
        require((picture.bit() & mask) != 0, "absent photo");
        require(area.u() >= 0 && area.v() >= 0 && area.u() + area.width() <= picture.width
                && area.v() + area.height() <= picture.height, "outside JPEG");
        require(Math.abs(width - height * (double)area.width()/area.height()) <= 1, "stretched photo");
        if (picture == Photo.DINNER)
            require(area.u() >= 520 && area.u() + area.width() <= 990, "outside portrait");
        rect(x, y, width, height, 0);
        shown = picture;
    }
    private void require(boolean ok, String message) {
        if (!ok) throw new AssertionError(w + "x" + h + " " + id + " " + message);
    }
    private void clear() {
        shown = null;
        textBounds.clear();
        drawn.setLength(0);
        hits.clear();
    }
    @Override int measure(String s) {
        int width = 0;
        for (int i = 0; i < s.length(); i++) width += advance(s.charAt(i));
        return width;
    }
    private static int advance(char ch) { return ch == ' ' ? 4 : ch < 128 ? 6 : 9; }
    @Override String fit(String s, int width) {
        int i = 0;
        while (i < s.length() && (width -= advance(s.charAt(i))) >= 0) i++;
        return s.substring(0, i);
    }
    @Override void rect(int x, int y, int width, int height, int color) {
        require(x >= 0 && y >= 0 && width >= 0 && height >= 0 && x + width <= w && y + height <= h, "outside canvas");
    }
    private void noOverlap(Hit a, Hit b) {
        if (a.x() < b.x() + b.width() && b.x() < a.x() + a.width()
                && a.y() < b.y() + b.height() && b.y() < a.y() + a.height())
            throw new AssertionError(id + " overlap " + a + " " + b);
    }
    @Override void text(String s, int x, int y, int color) {
        if (s.isBlank()) return;
        int width = measure(s);
        rect(x, y, width, 8, color);
        var bounds = new Hit(x, y, width, 8, s);
        for (var b : textBounds) noOverlap(b, bounds);
        textBounds.add(bounds);
        drawn.append(s);
    }
    private boolean has(String id) {
        return hits.stream().anyMatch(b -> b.action().equals(id) && b.covers(b.x() + b.width()/2, b.y() + b.height()/2));
    }
    private void check(View v) {
        id = v.id();
        clear();
        hud(v);
        if (photosUnlocked(v) && mask != 0 && v.speaker().startsWith("红丸"))
            require(shown != null, "missing avatar");
        if (!photosUnlocked(v)) require(shown == null, "early photo");
        if (!v.line().isBlank() && !v.mode().equals("credits"))
            require(drawn.toString().replace(" ", "").contains(v.line().replace(" ", "")), "truncated HUD dialogue");
        clear();
        int limit = phone(v, -1, -1, 0, false, hits);
        for (int i = 0; i < hits.size(); i++)
            for (int j = i + 1; j < hits.size(); j++) noOverlap(hits.get(i), hits.get(j));
        require(has("ok") == interactive(v), "main button");
        require(has("alt") == !v.secondary().isBlank(), "second button");
        require(has("exit") && has("confirm") && has("skip") == v.skippable(), "toolbar");
        require(has("album") == (mask != 0 && photosUnlocked(v)), "album access");
        if (photosUnlocked(v) && mask != 0 && v.speaker().startsWith("红丸"))
            require(shown != null, "missing phone avatar");
        if (interactive(v)) {
            String output = drawn.toString().replace(" ", "");
            require(output.contains(v.line().replace(" ", "")), "latest message clipped");
            if (!v.secondary().isBlank()) {
                require(output.contains(v.primary().replace(" ", "")), "first option clipped");
                require(output.contains(v.secondary().replace(" ", "")), "second option clipped");
            }
        }
        for (int pos : new int[] { limit/2, limit }) {
            clear();
            phone(v, 1, 1, pos, false, hits);
        }
        clear();
        phone(v, -1, -1, 0, true, hits);
        require(has("home") && has("exit") && !has("ok") && !has("alt"), "checkpoint confirmation");
    }

    private void run(List<String> rows, boolean alt) {
        for (int available : new int[]{1,2,3}) {
            mask = available;
            for (var page : Photo.values()) {
                if ((mask & page.bit()) == 0) continue;
                clear();
                album(page, 0, 0, hits);
                require(shown == page && drawn.toString().contains(page.title), "album page");
                require(has("back") && has("prev") == (mask == 3) && has("next") == (mask == 3), "photo controls");
            }
        }
        mask = alt ? 3 : 0;
        var log = new ArrayList<String>();
        int n = 0;
        for (String row : rows) {
            String[] a = row.split("[|]", -1);
            String[] versions = a[11].split("~", -1);
            String line = versions[alt && versions.length > 1 ? 1 : 0];
            if (!a[10].isBlank() && !line.isBlank()) log.add(a[10] + "　" + line);
            if (log.size() > 23) log.remove(0);
            int duration = Integer.parseInt(a[15]);
            String hint = switch (a[14]) {
                case "eat" -> "食用";
                case "zero" -> "在宿舍走几步，低头看看";
                case "select" -> "按 2 切换到手机";
                case "cut" -> "面对红色盒子，按住 Shift 往桌下走";
                default -> a[8].isBlank() ? "" : "前往班务办公室  ·  跟随金色路标";
            };
            check(new View(n + 1, a[0], a[1] + " / " + a[2], a[3], a[9], hint,
                    "右转 · 118 格", a[10], line, log, a[7], a[12], a[13],
                    duration >= 50 && !a[7].equals("credits"), duration / 2, duration, ++n, rows.size()));
        }
        for (int t : new int[] {0, 39, 90, 240, 400}) {
            clear();
            hud(new View(0, "credits", "", "", "", "", "", "", "", List.of(),
                    "credits", "", "", false, t, 480, n, n));
            require(drawn.isEmpty() == (t < 40), "credits timing at " + t);
        }
    }
    public static void main(String[] args) throws Exception {
        var rows = Files.readAllLines(Path.of(args[0]));
        if (rows.isEmpty()) throw new AssertionError("missing story");
        for (int[] dim : new int[][]{{320,240},{354,266},{427,240},{640,360},{854,480},{1920,1080}}) {
            UiCheck check = new UiCheck(dim[0], dim[1]);
            check.run(rows, false);
            check.run(rows, true);
            System.out.println("UI PASS " + dim[0] + "x" + dim[1] + " · " + rows.size() + " nodes x 2 dialogue variants · album and fallback");
        }
    }
}
