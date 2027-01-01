package cn.hongwan;

import java.util.ArrayList;
import java.util.List;
import cn.hongwan.Bridge.View;
import static org.lwjgl.glfw.GLFW.*;

/** Real MC Screen callbacks + UiCheck's simulated font. No GLFW window or event loop. */
public final class UiInput {
    private static View frame(String mode, long token) {
        return new View(token, "game", "01", "宿舍", "小游戏", "", "", "陶安然", "选哪个？",
                List.of("陶安然　选哪个？"), mode, "真心话", mode.equals("mini") ? "大冒险" : "",
                false, 8, 0, 16, 293);
    }
    private static void expect(String action) {
        var result = Bridge.inputs.poll();
        if (!(action == null ? result == null : new Bridge.Input(Bridge.view.token(), action).equals(result))
                || !Bridge.inputs.isEmpty()) throw new AssertionError(action + " expected, got " + result);
    }
    private static void key(Client.Phone phone, int key, String action) {
        phone.m_7933_(key, 0, 0);
        phone.m_7933_(key, 0, 0);  // same held key must not produce a second input
        phone.m_7920_(key, 0, 0);
        expect(action);
    }
    private static void mouse(Client.Phone p, View v, String id, String action) {
        var boxes = new ArrayList<Ui.Hit>();
        new UiCheck(320,240).phone(v, -1, -1, 0, false, boxes);
        click(p, boxes, id, action);
    }
    private static void click(Client.Phone p, List<Ui.Hit> boxes, String id, String action) {
        var hit = boxes.stream().filter(b -> b.action().equals(id)).findFirst().orElseThrow();
        p.m_6375_(hit.x()+hit.width()/2.0, hit.y()+hit.height()/2.0, GLFW_MOUSE_BUTTON_LEFT);
        expect(action);
    }
    private static void album(Client.Phone phone, View v) {
        var boxes = new ArrayList<Ui.Hit>();
        var canvas = new UiCheck(320, 240, 3);
        phone.layout(canvas, 0, 0);
        new UiCheck(320,240,3).phone(v, 0, 0, 0, false, boxes);
        click(phone, boxes, "album", null);
        canvas = new UiCheck(320, 240, 3);
        phone.layout(canvas, 0, 0);
        if (!phone.m_7043_() || canvas.shown != Ui.Photo.DORM) throw new AssertionError("album not open");
        key(phone, GLFW_KEY_R, null);
        key(phone, GLFW_KEY_1, null);
        key(phone, GLFW_KEY_H, null);
        key(phone, GLFW_KEY_RIGHT, null);
        canvas = new UiCheck(320, 240, 3);
        phone.layout(canvas, 0, 0);
        if (canvas.shown != Ui.Photo.DINNER) throw new AssertionError("album next");
        new UiCheck(320,240,3).album(Ui.Photo.DINNER, 0, 0, boxes);
        click(phone, boxes, "prev", null);
        canvas = new UiCheck(320, 240, 3);
        phone.layout(canvas, 0, 0);
        if (canvas.shown != Ui.Photo.DORM) throw new AssertionError("album prev");
        key(phone, GLFW_KEY_ESCAPE, null);
        phone.layout(new UiCheck(320,240,3), 0, 0);
        if (phone.m_7043_()) throw new AssertionError("album still paused");
        key(phone, GLFW_KEY_P, null);
        phone.layout(new UiCheck(320,240,3), 0, 0);
        key(phone, GLFW_KEY_P, null);
        phone.layout(new UiCheck(320,240,3), 0, 0);
        if (phone.m_7043_()) throw new AssertionError("P did not toggle");
    }
    public static void run() {
        if (!Bridge.inputs.isEmpty()) throw new AssertionError("unexpected input before UI probe");
        var old = Bridge.view;
        try {
            var v = Bridge.view = frame("mini", 120);
            var p = new Client.Phone(v, false);
            if (p.m_7043_() || new Client.Credits().m_7043_()) throw new AssertionError("story tick paused");
            key(p, GLFW_KEY_1, null); // not painted yet
            p.layout(new UiCheck(320,240), -1, -1);
            key(p, GLFW_KEY_R, null);
            key(p, GLFW_KEY_ENTER, null);
            key(p, GLFW_KEY_1, "ok");
            key(p, GLFW_KEY_2, "alt");
            mouse(p, v, "ok", "ok");
            mouse(p, v, "alt", "alt");
            key(p, GLFW_KEY_H, null);
            p.layout(new UiCheck(320,240), -1, -1);
            key(p, GLFW_KEY_ESCAPE, null); // cancel checkpoint
            p.layout(new UiCheck(320,240), -1, -1);
            v = Bridge.view = frame("close", 121);
            key(p, GLFW_KEY_1, null); // stale UI
            p = new Client.Phone(v, false);
            p.layout(new UiCheck(320,240), -1, -1);
            album(p, v); // closing the album must not close the game or forward its reply
            expect(null);
            key(p, GLFW_KEY_ESCAPE, "ok");
            mouse(p, v, "exit", "ok");
            v = Bridge.view = frame("phone", 122);
            p = new Client.Phone(v, false);
            p.layout(new UiCheck(320,240), -1, -1);
            key(p, GLFW_KEY_ENTER, "ok");
            key(p, GLFW_KEY_R, "ok");
            key(p, GLFW_KEY_2, null);
            key(p, GLFW_KEY_K, null);
            p.m_6375_(24, 23, GLFW_MOUSE_BUTTON_RIGHT);
            expect("ok");
            if (UiPhotos.abgr(0xff123456) != 0xff563412) throw new AssertionError("JPEG color channels");
            System.out.println("PASS MC Screen callbacks, button hit tests, held keys, choice, close, stale input, album mode");
        } finally {
            Bridge.view = old;
        }
    }
    public static void main(String[] args) { run(); }
}
