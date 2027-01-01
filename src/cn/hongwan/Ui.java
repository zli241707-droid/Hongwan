package cn.hongwan;

import java.util.ArrayList;
import java.util.List;
import cn.hongwan.Bridge.View;

/** A tiny pixel canvas in GUI units. No hard-coded framebuffer size or external fonts. */
abstract class Ui {
    static final int INK = 0xff1b2434, SHADOW = 0x68101824, NIGHT = 0xf0192437;
    static final int PAPER = 0xfffff8e8, MILK = 0xfffffdf7, FAWN = 0xffeee6d6;
    static final int CORAL = 0xffff745e, BRICK = 0xffac362d, MINT = 0xff96e2c7;
    static final int GOLD = 0xffffd37d, PEWTER = 0xffbccbd8, SLATE = 0xff46546a;
    final int w, h;
    Ui(int w, int h) { this.w = w; this.h = h; }

    abstract void rect(int x, int y, int width, int height, int color);
    abstract void text(String s, int x, int y, int color);
    abstract int measure(String s);
    abstract String fit(String text, int width);

    /** Source coordinates in the two optional JPEGs. Only the viewports below are drawn. */
    record Crop(int u, int v, int width, int height) {}
    enum Photo {
        DORM("dorm", "307 · 还没起床", 720, 1280, new Crop(64,330,456,700), new Crop(78,441,440,440)),
        DINNER("dinner", "饭局 · 这把稳了", 1707, 1280, new Crop(520,210,470,790), new Crop(525,358,460,460));

        final String file, title;
        final int width, height;
        final Crop portrait, avatar;
        Photo(String file, String title, int width, int height, Crop portrait, Crop avatar) {
            this.file = file;
            this.title = title;
            this.width = width;
            this.height = height;
            this.portrait = portrait;
            this.avatar = avatar;
        }
        int bit() { return 1 << ordinal(); }
        Photo other() { return this == DORM ? DINNER : DORM; }
    }
    static boolean photosUnlocked(View v) {
        return !v.mode().equals("credits") && !v.id().equals("zero") && !v.id().equals("find")
                && !(v.id().equals("load") && v.mode().equals("auto"));
    }
    int photos() { return 0; }
    void picture(Photo photo, Crop area, int x, int y, int width, int height) {}
    private Photo avatar;

    private void choosePhoto(View v) {
        avatar = null;
        if (photos() == 0 || !photosUnlocked(v)) return;
        boolean dinner = v.place().contains("公共休息室") || v.chapter().startsWith("02")
                || v.chapter().startsWith("04") || v.chapter().startsWith("06") || v.chapter().startsWith("B");
        Photo preferred = dinner ? Photo.DINNER : Photo.DORM;
        avatar = (photos() & preferred.bit()) != 0 ? preferred : preferred.other();
    }

    record Hit(int x, int y, int width, int height, String action) {
        boolean covers(double px, double py) {
            return px >= x && px < x + width && py >= y && py < y + height;
        }
    }

    static boolean interactive(View v) {
        return switch (v.mode()) {
            case "phone", "choice", "mini", "close" -> true;
            default -> false;
        };
    }

    private String shortLine(String s, int width) {
        if (measure(s) <= width) return s;
        return fit(s, Math.max(0, width - measure("…"))) + "…";
    }

    private void center(String s, int cx, int y, int color) {
        text(s, cx - measure(s) / 2, y, color);
    }

    private List<String> wrap(String s, int width) {
        if (s.isBlank()) return List.of();
        List<String> lines = new ArrayList<>();
        for (String p : s.split("\\n")) {
            while (!p.isEmpty()) {
                String t = fit(p, width);
                if (t.isEmpty()) t = p.substring(0, Character.charCount(p.codePointAt(0)));
                int n = t.length();
                if (n > 1 && n < p.length() && "。，、；：？！…”」）".indexOf(p.charAt(n)) >= 0)
                    n = t.offsetByCodePoints(n, -1);
                if (n == 0) n = t.length();
                lines.add(p.substring(0, n));
                p = p.substring(n).stripLeading();
            }
        }
        return lines;
    }

    private void panel(int x, int y, int width, int height, int color) {
        rect(x + 1, y, width - 2, 1, color);
        rect(x, y + 1, width, height - 2, color);
        rect(x + 1, y + height - 1, width - 2, 1, color);
    }

    private void face(int x, int y, String name) {
        String who = name.startsWith("寝室群 · ") || name.startsWith("收件人 · ")
                ? name.substring(6) : name.split(" · ", 2)[0];
        if (who.equals("红丸") && avatar != null) {
            picture(avatar, avatar.avatar, x, y, 16, 16);
            return;
        }
        int hair = switch (who) {
            case "红丸" -> 0xff542f2b;
            case "陶安然", "方阳", "阿凯" -> 0xff713f34;
            case "唐清禾", "小柚", "初月" -> 0xff353245;
            default -> 0xff273644;
        };
        int shirt = switch (who) {
            case "红丸" -> CORAL;
            case "陶安然" -> 0xffa1cce8;
            case "初月" -> 0xffb26247;
            case "唐清禾" -> 0xff3f9f96;
            case "小柚" -> 0xffc0a5dd;
            case "青棠" -> 0xff547eaf;
            case "方阳" -> GOLD;
            case "文翰" -> MINT;
            case "子睿" -> 0xff455275;
            case "周老师" -> 0xff9767ae;
            case "阿凯" -> 0xff484457;
            default -> 0xff7d96ae;
        };
        if (who.equals("物品栏") || who.equals("系统") || who.contains("通知") || who.contains("提醒") || who.contains("记录")) {
            panel(x, y, 16, 16, SLATE);
            rect(x + 3, y + 4, 10, 8, GOLD);
            rect(x + 4, y + 5, 8, 1, INK);
            rect(x + 5, y + 6, 6, 1, INK);
            rect(x + 6, y + 7, 4, 1, INK);
            return;
        }
        int skin = 0xffffd6ab;
        panel(x, y, 16, 16, shirt);
        rect(x + 3, y + 2, 10, 11, hair);
        rect(x + 4, y + 6, 8, 7, skin);
        rect(x + 6, y + 8, 1, 2, INK);
        rect(x + 10, y + 8, 1, 2, INK);
        rect(x + 7, y + 11, 2, 1, BRICK);
        rect(x + 7, y + 13, 2, 1, skin);
        int bang = x + 4 + Math.floorMod(who.hashCode(), 6);
        rect(bang, y + 6, 2, 1, hair);
        switch (who) {
            case "红丸" -> {
                rect(x + 2, y + 3, 12, 2, CORAL);
                rect(x + 7, y + 3, 2, 2, GOLD);
                rect(x + 3, y + 7, 1, 2, skin);
                rect(x + 12, y + 7, 1, 2, skin);
            }
            case "陶安然","初月","唐清禾" -> {
                rect(x + 2, y + 4, 2, 10, hair);
                rect(x + 12, y + 4, 2, 10, hair);
                if (who.equals("陶安然")) rect(x + 11, y + 5, 3, 1, PAPER);
                if (who.equals("唐清禾")) rect(x + 5, y + 1, 5, 2, hair);
                if (who.equals("初月")) {
                    rect(x + 2, y + 2, 11, 3, BRICK);
                    rect(x + 4, y + 1, 5, 2, BRICK);
                    rect(x + 10, y + 3, 2, 1, GOLD);
                }
            }
            case "子睿","周老师" -> {
                rect(x + 5, y + 9, 7, 1, INK);
                rect(x + 6, y + 9, 2, 1, MILK);
                rect(x + 9, y + 9, 2, 1, MILK);
            }
            case "方阳" -> {
                rect(x + 3, y + 1, 10, 3, BRICK);
                rect(x + 3, y + 4, 12, 1, CORAL);
            }
            case "小柚" -> {
                rect(x + 1, y + 5, 2, 6, CORAL);
                rect(x + 13, y + 5, 2, 6, CORAL);
            }
            case "青棠", "阿凯" -> rect(x + 3, y + 13, 10, 2, GOLD);
        }
    }

    private void track(int x, int y, int width, int now, int max, int color) {
        rect(x, y, width, 1, SLATE);
        rect(x, y, Math.max(1, Math.min(width, width * now / Math.max(1,max))), 1, color);
    }

    void hud(View v) {
        choosePhoto(v);
        if (v.mode().equals("credits")) { credits(v); return; }
        if (v.id().equals("quiet")) return;
        boolean building = v.id().equals("load") && v.mode().equals("auto");
        if (v.id().equals("rewind") || building) {
            rect(0, 0, w, h, 0xf5172030);
            int cx = w / 2, cy = h / 2;
            center("红   丸   往   事", cx, cy - 29, CORAL);
            center(v.objective(), cx, cy - 5, PAPER);
            center(building ? v.hint() : v.line(), cx, cy + 13, PEWTER);
            track(cx - 60, cy + 35, 120, v.ticks(), v.duration(), GOLD);
            if (v.skippable()) key(w - 54, h - 27, "K", "跳过", GOLD);
            return;
        }
        int edge = w >= 420 ? 12 : 6;
        int card = Math.min(247, w - 2 * edge - 78);
        if (v.mode().equals("done")) card = Math.min(card, Math.max(150, measure(v.chapter()) + 30));
        List<String> quest = wrap(v.objective(), card - 17);
        int qh = 35 + 11 * quest.size();
        panel(edge + 1, edge + 2, card, qh, SHADOW);
        panel(edge, edge, card, qh, NIGHT);
        // Folded page marker.
        rect(edge + 6, edge - 1, 8, 13, CORAL);
        rect(edge + 6, edge + 12, 2, 1, CORAL);
        rect(edge + 12, edge + 12, 2, 1, CORAL);
        rect(edge + 8, edge + 4, 4, 2, PAPER);
        text(shortLine(v.chapter(), card - 24), edge + 19, edge + 5, GOLD);
        int row = edge + 18;
        for (String line : quest) {
            text(line, edge + 8, row, PAPER);
            row += 11;
        }
        int avail = card - 15;
        String distance = shortLine(v.distance(), avail);
        int space = avail - measure(distance) - 6;
        if (space > 20) text(shortLine(v.place(), space), edge + 8, row + 2, PEWTER);
        text(distance, edge + card - 7 - measure(distance), row + 2, MINT);
        track(edge + 1, edge + qh - 1, card - 2, v.stage(), v.total(), CORAL);

        int rx = w - edge - 68;
        panel(rx, edge, 68, (v.skippable() ? 46 : 33) + (avatar != null ? 13 : 0), NIGHT);
        key(rx + 5, edge + 5, "J", "手机", PAPER);
        key(rx + 5, edge + 18, "H", "检查点", PAPER);
        if (avatar != null) key(rx + 5, edge + 31, "P", "相册", MINT);
        if (v.skippable()) key(rx + 5, edge + (avatar == null ? 31 : 44), "K", "跳过", GOLD);

        // Leave the crosshair and all nine hotbar slots uncovered.
        int width = Math.min(366, w - edge * 2), x = (w - width) / 2;
        boolean speech = !v.line().isBlank();
        String action = interactive(v) ? "打开手机" : v.primary();
        boolean head = !v.speaker().isBlank() || !action.isBlank();
        List<String> lines = wrap(v.line(), width - 22);
        boolean bed = v.hint().equals("食用");
        if (bed) {
            panel(w / 2 - 17, h / 2 + 10, 34, 16, NIGHT);
            center(v.hint(), w / 2, h / 2 + 14, GOLD);
        }
        List<String> hint = bed ? List.of() : wrap(v.hint(), width - 22);
        int height = (head ? 23 : 6) + lines.size() * 11 + hint.size() * 11 + 5;
        if (!lines.isEmpty() && !hint.isEmpty()) height += 3;
        if (!head && !speech && hint.isEmpty()) return;
        int y = h - 28 - height;
        if (v.id().equals("zero") || v.id().equals("find")) {
            // The dorm notification sits over the addressee until the same moment in chapter 5.
            panel(x + 7, y - 16, width - 14, 16, PAPER);
            text("致", x + 14, y - 12, SLATE);
            panel(x + 27, y - 14, 27, 15, INK);
            rect(x + 27, y - 3, 27, 4, INK);
            text("我想再问你一次……", x + 60, y - 12, INK);
            text("未发送", x + width - 45, y - 12, BRICK);
        }
        panel(x + 1, y + 2, width, height, SHADOW);
        panel(x, y, width, height, NIGHT);
        rect(x + 1, y + 3, 2, height - 6, speech ? CORAL : MINT);
        int ty = y + 6;
        if (head) {
            String key = action.isBlank() ? "" : shortLine("右键 / R   " + action, width * 2 / 3);
            if (!v.speaker().isBlank()) {
                face(x + 7, y + 3, v.speaker());
                text(shortLine(v.speaker(), width - 42 - measure(key)), x + 28, ty + 1, GOLD);
            }
            text(key, x + width - 9 - measure(key), ty + 1, MINT);
            ty = y + 23;
        }
        for (String s : lines) {
            text(s, x + 10, ty, PAPER);
            ty += 11;
        }
        if (!lines.isEmpty() && !hint.isEmpty()) ty += 3;
        for (String s : hint) {
            text(s, x + 10, ty, speech ? PEWTER : PAPER);
            ty += 11;
        }
        if (v.duration() > 0) track(x + 3, y + height - 1, width - 5, v.ticks(), v.duration(), GOLD);
    }

    private void key(int x, int y, String key, String label, int color) {
        panel(x, y, 13, 11, SLATE);
        center(key, x + 7, y + 2, color);
        text(label, x + 19, y + 2, color);
    }

    private void button(List<Hit> hits, int mx, int my, String id, String label,
                        int x, int y, int width, int height, int bg, int fg) {
        Hit hit = new Hit(x, y, width, height, id);
        hits.add(hit);
        boolean hover = hit.covers(mx, my);
        panel(x, y + 1, width, height, SHADOW);
        panel(x, y, width, height, hover ? GOLD : bg);
        center(shortLine(label, width - 6), x + width / 2, y + (height - 8) / 2, hover ? INK : fg);
    }

    private void bubble(String who, List<String> lines, int x, int y, int width, int top, int bottom) {
        boolean mine = who.equals("红丸") || who.startsWith("红丸 · ");
        int size = 0;
        for (String s : lines) size = Math.max(size, measure(s));
        int bw = size + 12, bh = lines.size() * 11 + 6;
        int bx = mine ? x + width - 21 - bw : x + 21;
        if (y >= top && y + 16 <= bottom) face(mine ? x + width - 16 : x, y, who);
        if (y >= top && y + 9 <= bottom) {
            String name = shortLine(who, width - 42);
            text(name, mine ? x + width - 21 - measure(name) : x + 21, y, mine ? BRICK : SLATE);
        }
        int by = y + 11;
        if (by >= top && by + bh <= bottom) {
            panel(bx, by, bw, bh, mine ? MINT : MILK);
            rect(mine ? bx + bw : bx - 2, by + 2, 2, 3, mine ? MINT : MILK);
        } else if (by < bottom && by + bh > top) {
            int clipped = Math.max(top, by);
            rect(bx, clipped, bw, Math.min(by + bh, bottom) - clipped, mine ? MINT : MILK);
        }
        int ty = by + 4;
        for (String s : lines) {
            if (ty >= top && ty + 9 <= bottom) text(s, bx + 6, ty, INK);
            ty += 11;
        }
    }

    /** Returns max scroll offset in GUI pixels. Hit boxes always use final text positions. */
    int phone(View v, int mx, int my, int scroll, boolean home, List<Hit> hits) {
        choosePhoto(v);
        hits.clear();
        rect(0, 0, w, h, 0x880d1523);
        boolean game = v.mode().equals("mini") || v.mode().equals("close");
        boolean open = interactive(v);
        int pw = Math.min(264, Math.min(w - 14, 220 + h / 9));
        int ph = Math.min(374, h - 12);
        int x = (w - pw) / 2, y = (h - ph) / 2;
        int left = x + 10, width = pw - 20;
        panel(x + 1, y + 3, pw + 1, ph, SHADOW);
        panel(x, y, pw, ph, INK);
        rect(x - 2, y + 31, 2, 12, SLATE);
        rect(x - 2, y + 48, 2, 12, SLATE);
        rect(x + pw, y + 36, 2, 22, SLATE);
        panel(x + 3, y + 3, pw - 6, ph - 6, FAWN);
        panel(x + 3, y + 3, pw - 6, 25, game ? BRICK : INK);
        panel(x + pw / 2 - 13, y + 2, 26, 2, SLATE);
        if (game && !home) {
            panel(left, y + 10, 11, 11, MILK);
            for (int i = 0; i < 3; i++) rect(left + 2 + 3*i, y + 12 + 3*i, 2, 2, BRICK);
        } else for (int i = 0; i < 3; i++)
            rect(left + i * 3, y + 17 - i * 2, 2, 3 + i * 2, MINT);
        String title = home ? "检查点" : game ? "真心话 / 大冒险" : open ? "消息" : "聊天记录";
        text(title, left + 14, y + 12, PAPER);
        if (avatar != null && !home)
            button(hits, mx, my, "album", "P  相册", left + width - 107, y + 7, 49, 16, MINT, INK);
        button(hits, mx, my, "exit", home ? "取消" : v.mode().equals("close") ? "关闭游戏" : "收起", left + width - 54, y + 7, 54, 16, SLATE, MILK);

        if (home) {
            center("回到当前检查点？", w / 2, h / 2 - 23, INK);
            center("已完成的剧情会保留。", w / 2, h / 2 - 5, SLATE);
            button(hits, mx, my, "home", "确认返回  [H]", left, h / 2 + 17, width, 22, INK, PAPER);
            return 0;
        }
        int foot = y + ph - 25;
        if (v.skippable())
            button(hits, mx, my, "skip", "K  跳过", left + width - 64, foot, 64, 16, SLATE, PAPER);
        button(hits, mx, my, "confirm", "H  检查点", left, foot, 68, 16, SLATE, PAPER);
        int by = foot - 5;
        if (open) {
            String label = v.mode().equals("close") ? "关闭小游戏，返回聊天" : v.primary();
            if (label.isBlank()) label = "继续";
            if (v.secondary().isBlank()) {
                by -= 21;
                button(hits, mx, my, "ok", "R   " + label, left, by, width, 21, INK, GOLD);
            } else {
                int split = (width - 4) / 2;
                boolean stack = Math.max(measure(label), measure(v.secondary())) + 19 > split;
                by -= stack ? 44 : 21;
                button(hits, mx, my, "ok", "1  " + label, left, by, stack ? width : split, 21, INK, GOLD);
                button(hits, mx, my, "alt", "2  " + v.secondary(), stack ? left : left + split + 4,
                        stack ? by + 23 : by, stack ? width : split, 21, BRICK, MILK);
            }
        }
        String prompt = switch (v.mode()) {
            case "close" -> "你可以关掉小游戏了。";
            case "mini" -> "选一个发给对方";
            default -> v.id().equals("repeat") ? "未发送    我想再问你一次……" : v.objective();
        };
        List<String> objective = wrap(prompt, width - 4);
        by -= objective.size() * 11 + 3;
        int offset = by;
        for (String s : objective) {
            text(s, left + 1, offset, SLATE);
            offset += 11;
        }
        rect(left, by - 6, width, 1, 0xffcfbfa7);
        center(shortLine(v.place(), width), w / 2, y + 33, SLATE);

        int top = y + 46, bottom = by - 11;
        List<String> messages = v.log();
        if (messages.isEmpty() && !v.line().isBlank())
            messages = List.of(v.speaker() + "　" + v.line());
        if (messages.isEmpty()) center("还没有消息", w / 2, (top + bottom) / 2 - 4, SLATE);
        List<List<String>> wrapped = new ArrayList<>(messages.size());
        int total = 0;
        for (String s : messages) {
            var lines = wrap(s.substring(s.indexOf('　') + 1), width - 52);
            wrapped.add(lines);
            total += 23 + 11 * lines.size();
        }
        int limit = Math.max(0, total - (bottom - top));
        int visible = Math.max(0, Math.min(limit, scroll));
        int dy = bottom + visible;
        for (int i = messages.size() - 1; i >= 0 && dy > top; i--) {
            dy -= 23 + 11 * wrapped.get(i).size();
            if (dy < top && visible == 0 && i < messages.size() - 1) break;
            if (dy < bottom) {
                String s = messages.get(i);
                int space = s.indexOf('　');
                String who = space < 0 ? "" : s.substring(0, space);
                if (i < messages.size() - 1) who = who.replace(" · 草稿", "");
                bubble(who, wrapped.get(i), left, dy, width - 4, top, bottom);
            }
        }
        if (limit > 0) {
            int thumb = Math.max(6, (bottom - top) * (bottom - top) / total);
            int sy = bottom - thumb - visible * (bottom - top - thumb) / limit;
            rect(left + width - 1, sy, 1, thumb, BRICK);
            center("滚轮翻阅", w / 2, foot + 4, SLATE);
        }
        return limit;
    }

    void album(Photo page, int mx, int my, List<Hit> hits) {
        hits.clear();
        rect(0, 0, w, h, 0xe20c1321);
        boolean both = photos() == 3;
        Crop source = page.portrait;
        double scale = Math.min((h - 77.0) / source.height, (w - 38.0) / source.width);
        int pw = (int)Math.round(source.width * scale), ph = (int)Math.round(source.height * scale);
        int width = Math.max(282, pw + 24), left = (w - width)/2, cx = w/2;
        int top = (h - ph)/2, px = (w-pw)/2;
        panel(left + 1, top - 31, width, ph + 67, SHADOW);
        panel(left, top - 33, width, ph + 66, INK);
        text("红丸相册", left + 9, top - 23, MINT);
        center(both ? (page.ordinal()+1) + " / 2" : "1 / 1", cx, top - 23, PEWTER);
        button(hits, mx, my, "back", "Esc  返回", left + width - 70, top - 27, 62, 16, SLATE, PAPER);
        rect(px-2, top-2, pw+4, ph+4, PAPER);
        picture(page, source, px, top, pw, ph);
        int foot = top + ph + 9;
        if (both) {
            button(hits, mx, my, "prev", "←  上一张", left + 8, foot, 62, 17, SLATE, MILK);
            button(hits, mx, my, "next", "下一张  →", left + width - 70, foot, 62, 17, SLATE, MILK);
        }
        center(page.title, cx, foot + 5, GOLD);
    }

    private void credits(View v) {
        rect(0, 0, w, h, 0xff080c14);
        int t = v.ticks() - 40;
        if (t < 0) return; // Give the falling ball the first two seconds.
        int span = Math.max(3, v.duration() > 40 ? v.duration() - 40 : 440);
        int phase = Math.min(2, t * 3 / span);
        int f = Math.min(t - phase * span / 3, (phase + 1) * span / 3 - t);
        int alpha = Math.min(255, Math.max(0, f * 14));
        if (alpha < 8) return;
        int cream = (PAPER & 0xffffff) | (alpha << 24);
        int red = (CORAL & 0xffffff) | (alpha << 24);
        int soft = (PEWTER & 0xffffff) | (alpha << 24);
        int cx = w / 2, cy = h / 2;
        switch (phase) {
            case 0 -> {
                panel(cx - 5, cy - 31, 10, 10, red);
                rect(cx - 5, cy - 27, 10, 1, 0xff080c14);
                rect(cx - 1, cy - 31, 1, 10, 0xff080c14);
                center("红  丸  往  事", cx, cy - 3, cream);
                center("片尾", cx, cy + 18, soft);
            }
            case 1 -> {
                center("出场", cx, cy - 44, red);
                center("红丸　文翰　方阳", cx, cy - 24, cream);
                center("来串门的子睿", cx, cy - 9, soft);
                center("陶安然    唐清禾    小柚", cx, cy + 12, cream);
                center("青棠    初月", cx, cy + 27, cream);
            }
            default -> {
                rect(cx - 8, cy - 19, 16, 1, red);
                center("谢  幕", cx, cy - 4, cream);
                center(Bridge.hasLocalTheme ? "片尾曲    陈奕迅《淘汰》" : "红丸往事", cx, cy + 13, soft);
            }
        }
    }
}
