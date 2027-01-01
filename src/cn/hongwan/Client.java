package cn.hongwan;

import cn.hongwan.Bridge.View;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.InputEvent;
import net.minecraftforge.client.event.RenderGuiEvent;
import net.minecraftforge.client.event.RenderGuiOverlayEvent;
import net.minecraftforge.client.gui.overlay.VanillaGuiOverlay;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import static org.lwjgl.glfw.GLFW.*;

/** Client-only glue for Forge 47.4.29. All game methods use 1.20.1 production SRG names. */
@Mod.EventBusSubscriber(modid = "hongwan", value = Dist.CLIENT)
public final class Client {
    private static final long NONE = Long.MIN_VALUE;
    private static long opened = NONE;
    private static final Set<Integer> held = new HashSet<>();

    private Client() {}

    private static final class Canvas extends Ui {
        final GuiGraphics g;
        final net.minecraft.client.gui.Font font;
        Canvas(GuiGraphics g) {
            super(g.m_280182_(), g.m_280206_());
            this.g = g;
            font = Minecraft.m_91087_().f_91062_;
        }
        @Override void rect(int x, int y, int width, int height, int color) {
            if (width > 0 && height > 0) g.m_280509_(x, y, x + width, y + height, color);
        }
        @Override void text(String s, int x, int y, int color) {
            if (!s.isEmpty()) g.m_280056_(font, s, x, y, color, false);
        }
        @Override int measure(String s) { return font.m_92895_(s); }
        @Override String fit(String s, int width) { return font.m_92834_(s, width); }
        @Override int photos() { return UiPhotos.available(); }
        @Override void picture(Photo page, Crop area, int x, int y, int width, int height) {
            var id = UiPhotos.texture(page);
            if (id == null) return;
            // Flush the buffered backdrop before blit() submits the textured quad directly.
            g.m_280262_();
            g.m_280411_(id, x, y, width, height, area.u(), area.v(),
                    area.width(), area.height(), page.width, page.height);
        }
        @SuppressWarnings("deprecation") // In 1.20.1 drawManaged batches each run of solid pixel shapes.
        void draw(Runnable paint) {
            var pose = g.m_280168_();
            pose.m_85836_();
            try {
                pose.m_252880_(0f, 0f, 410f);
                g.m_286007_(paint);
            } finally {
                pose.m_85849_();
            }
        }
    }

    private static boolean inWorld(Minecraft mc) {
        return mc.f_91074_ != null && mc.f_91073_ != null && mc.m_91265_() == null;
    }

    @SubscribeEvent
    public static void tick(TickEvent.ClientTickEvent event) {
        if (event.phase != TickEvent.Phase.END) return;
        Minecraft mc = Minecraft.m_91087_();
        View v = Bridge.view;
        if (v == null || mc.f_91074_ == null || mc.f_91073_ == null) {
            UiPhotos.clear(mc);
            Bridge.hasLocalTheme=false;
            opened = NONE;
            held.clear();
            if (mc.f_91080_ instanceof Phone || mc.f_91080_ instanceof Credits) mc.m_91152_(null);
            return;
        }
        if (!mc.m_91302_()) held.clear(); // A key release may have gone to another window.
        if (!inWorld(mc)) {
            UiPhotos.clear(mc); // A resource reload may replace the active save's resource pack.
            return;
        }
        if (Ui.photosUnlocked(v)) UiPhotos.load(mc);
        if (v.mode().equals("credits")) {
            if (mc.f_91080_ == null || mc.f_91080_ instanceof Phone) {
                Bridge.hasLocalTheme = mc.m_91098_().m_213713_(new ResourceLocation("hongwan","sounds/ending.ogg")).isPresent()
                    && mc.m_91098_().m_213713_(new ResourceLocation("hongwan","sounds.json")).isPresent();
                mc.m_91152_(new Credits());
            }
        } else if (mc.f_91080_ instanceof Credits) {
            mc.m_91152_(null);
        } else if (mc.f_91080_ instanceof Phone phone) {
            if (phone.token != v.token()) {
                if (Ui.interactive(v)) {
                    phone.follow(v);
                    opened = v.token();
                } else mc.m_91152_(null);
            }
        } else if (mc.f_91080_ == null && Ui.interactive(v) && opened != v.token()) {
            open(mc, v, false);
        }
    }

    private static void open(Minecraft mc, View v, boolean home) {
        opened = v.token();
        mc.m_91152_(new Phone(v, home));
    }

    @SubscribeEvent
    public static void trim(RenderGuiOverlayEvent.Pre event) {
        if (Bridge.view == null) return;
        var overlay = event.getOverlay();
        if (overlay == VanillaGuiOverlay.PLAYER_HEALTH.type()
                || overlay == VanillaGuiOverlay.FOOD_LEVEL.type()
                || overlay == VanillaGuiOverlay.EXPERIENCE_BAR.type()
                || overlay == VanillaGuiOverlay.ITEM_NAME.type()
                || overlay == VanillaGuiOverlay.ARMOR_LEVEL.type())
            event.setCanceled(true);
    }

    @SubscribeEvent
    public static void overlay(RenderGuiEvent.Post event) {
        View v = Bridge.view;
        if (v == null) return;
        Minecraft mc = Minecraft.m_91087_();
        if (!inWorld(mc) || mc.f_91080_ != null || mc.f_91066_.f_92062_) return;
        Canvas canvas = new Canvas(event.getGuiGraphics());
        canvas.draw(() -> canvas.hud(v));
    }

    private static void interact(Minecraft mc, View v) {
        if (Ui.interactive(v)) open(mc, v, false);
        else if (!v.primary().isBlank()) Bridge.send(v.token(), "ok");
    }

    @SubscribeEvent
    public static void key(InputEvent.Key event) {
        View v = Bridge.view;
        if (v == null) return;
        int key = event.getKey();
        if (event.getAction() == GLFW_RELEASE) {
            held.remove(key);
            return;
        }
        if (event.getAction() != GLFW_PRESS || v.mode().equals("credits")) return;
        Minecraft mc = Minecraft.m_91087_();
        if (!inWorld(mc) || !mc.m_91302_() || mc.f_91080_ != null) return;
        if (key != GLFW_KEY_R && key != GLFW_KEY_J && key != GLFW_KEY_H && key != GLFW_KEY_K
                && key != GLFW_KEY_P) return;
        if (glfwGetKey(mc.m_91268_().m_85439_(), GLFW_KEY_F3) == GLFW_PRESS) return;
        switch (key) {
            case GLFW_KEY_R -> { held.add(key); interact(mc, v); }
            case GLFW_KEY_J, GLFW_KEY_H -> { held.add(key); open(mc, v, key == GLFW_KEY_H); }
            case GLFW_KEY_K -> { if (v.skippable()) Bridge.send(v.token(), "skip"); }
            case GLFW_KEY_P -> {
                if (Ui.photosUnlocked(v) && UiPhotos.available() != 0) {
                    // In 1.20.1 P defaults to Social Interactions. Only consume it in this solo save.
                    var social = mc.f_91066_.f_92101_;
                    if (social.m_90832_(key, event.getScanCode())) social.m_90859_();
                    held.add(key);
                    Phone phone = new Phone(v, false);
                    phone.showAlbum(UiPhotos.available(), true);
                    mc.m_91152_(phone);
                }
            }
        }
    }

    // GLFW emits one PRESS per click, unlike vanilla use-item polling while held.
    @SubscribeEvent
    public static void rightClick(InputEvent.MouseButton.Pre event) {
        View v = Bridge.view;
        if (v == null || event.getButton() != GLFW_MOUSE_BUTTON_RIGHT
                || event.getAction() != GLFW_PRESS) return;
        Minecraft mc = Minecraft.m_91087_();
        if (!inWorld(mc) || !mc.m_91302_() || !mc.f_91067_.m_91600_() || mc.f_91080_ != null) return;
        event.setCanceled(true);
        if (!v.mode().equals("credits")) interact(mc, v);
    }

    @SubscribeEvent
    public static void blockVanillaUse(InputEvent.InteractionKeyMappingTriggered event) {
        if (Bridge.view != null && event.isUseItem()) {
            event.setCanceled(true);
            event.setSwingHand(false);
        }
    }

    /** Separate screen keeps the cut to black even when F1 has hidden vanilla HUD events. */
    static final class Credits extends Screen {
        Credits() { super(Component.m_237113_("红丸往事 · 片尾")); }
        @Override public boolean m_7043_() { return false; }
        @Override public void m_88315_(GuiGraphics g, int mx, int my, float partial) {
            View v = Bridge.view;
            if (v == null || !v.mode().equals("credits")) return;
            Canvas canvas = new Canvas(g);
            canvas.draw(() -> canvas.hud(v));
        }
        @Override public void m_7379_() {
            super.m_7379_();
            Minecraft.m_91087_().m_91358_(false);
        }
    }

    static final class Phone extends Screen {
        private final List<Ui.Hit> hits = new ArrayList<>();
        private long token;
        private int scroll, limit;
        private boolean home, rendered;
        private Ui.Photo page;
        private int photoMask;
        private boolean fromWorld;

        Phone(View v, boolean home) {
            super(Component.m_237113_("红丸的手机"));
            follow(v);
            this.home = home;
        }

        private void follow(View v) {
            token = v.token();
            home = rendered = false;
            page = null;
            photoMask = 0;
            fromWorld = false;
            scroll = limit = 0;
            hits.clear();
        }

        private void showAlbum(int mask, boolean direct) {
            if (mask == 0) return;
            photoMask = mask;
            page = (mask & Ui.Photo.DORM.bit()) != 0 ? Ui.Photo.DORM : Ui.Photo.DINNER;
            fromWorld = direct;
            rendered = false;
        }

        // Only the private album pauses single player. Phone replies require live server ticks.
        @Override public boolean m_7043_() { return page != null; }

        @Override public void m_88315_(GuiGraphics g, int mx, int my, float partial) {
            Canvas canvas = new Canvas(g);
            canvas.draw(() -> layout(canvas, mx, my));
        }

        void layout(Ui canvas, int mx, int my) {
            View v = Bridge.view;
            if (v == null || v.token() != token) return;
            photoMask = Ui.photosUnlocked(v) ? canvas.photos() : 0;
            if (page != null && (photoMask & page.bit()) == 0) {
                page = null;
                fromWorld = false;
            }
            if (page != null) {
                canvas.album(page, mx, my, hits);
                rendered = true;
                return;
            }
            limit = canvas.phone(v, mx, my, scroll, home, hits);
            scroll = Math.min(scroll, limit);
            rendered = true;
        }

        private void act(String id) {
            View v = Bridge.view;
            if (v == null || token != v.token() || !rendered) return;
            if (page != null) {
                if (id.equals("back")) {
                    page = null;
                    rendered = false;
                    if (fromWorld) m_7379_();
                    fromWorld = false;
                } else if ((id.equals("prev") || id.equals("next")) && (photoMask & page.other().bit()) != 0) {
                    page = page.other();
                    rendered = false;
                }
                return; // Nothing in the album may choose or send a story reply.
            }
            switch (id) {
                case "album" -> { if (!home && Ui.photosUnlocked(v)) showAlbum(photoMask, false); }
                case "confirm" -> { home = true; rendered = false; }
                case "exit" -> {
                    if (home) { home = false; rendered = false; }
                    else if (v.mode().equals("close")) Bridge.send(token, "ok");
                    else m_7379_();
                }
                case "home" -> { Bridge.send(token, "home"); m_7379_(); }
                case "skip" -> { if (v.skippable()) Bridge.send(token, id); }
                case "ok" -> { if (!home && Ui.interactive(v)) Bridge.send(token, id); }
                case "alt" -> {
                    if (!home && Ui.interactive(v) && !v.secondary().isBlank()) Bridge.send(token, id);
                }
            }
        }

        @Override public boolean m_6375_(double x, double y, int button) {
            if (button == GLFW_MOUSE_BUTTON_LEFT) {
                for (Ui.Hit hit : hits) {
                    if (hit.covers(x, y)) { act(hit.action()); return true; }
                }
            } else if (button == GLFW_MOUSE_BUTTON_RIGHT) {
                View v = Bridge.view;
                if (v != null && v.secondary().isBlank()) act("ok");
            }
            return true;
        }

        @Override public boolean m_6050_(double x, double y, double delta) {
            if (page != null) return true;
            if (delta != 0.0) scroll = Math.max(0, Math.min(limit, scroll + (delta > 0 ? 16 : -16)));
            return true;
        }

        @Override public boolean m_7920_(int key, int scanCode, int mods) {
            held.remove(key);
            return true;
        }

        @Override public boolean m_7933_(int key, int scanCode, int mods) {
            if (!held.add(key)) return true;
            if (page != null) {
                switch (key) {
                    case GLFW_KEY_ESCAPE, GLFW_KEY_J, GLFW_KEY_P -> act("back");
                    case GLFW_KEY_LEFT -> act("prev");
                    case GLFW_KEY_RIGHT -> act("next");
                }
            }
            else if (key == GLFW_KEY_P) act("album");
            else if (key == GLFW_KEY_ESCAPE || key == GLFW_KEY_J) act("exit");
            else if (key == GLFW_KEY_H) act(home ? "home" : "confirm");
            else if (home) {
                if (key == GLFW_KEY_ENTER || key == GLFW_KEY_KP_ENTER) act("home");
            } else switch (key) {
                case GLFW_KEY_K -> act("skip");
                case GLFW_KEY_1, GLFW_KEY_KP_1 -> act("ok");
                case GLFW_KEY_2, GLFW_KEY_KP_2 -> act("alt");
                case GLFW_KEY_R, GLFW_KEY_ENTER, GLFW_KEY_KP_ENTER -> {
                    View v = Bridge.view;
                    if (v != null && v.secondary().isBlank()) act("ok");
                }
                case GLFW_KEY_UP, GLFW_KEY_PAGE_UP -> scroll = Math.min(limit, scroll + 28);
                case GLFW_KEY_DOWN, GLFW_KEY_PAGE_DOWN -> scroll = Math.max(0, scroll - 28);
            }
            return true;
        }
    }
}
