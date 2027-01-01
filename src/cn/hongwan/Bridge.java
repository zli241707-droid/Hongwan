package cn.hongwan;

import java.util.List;
import java.util.concurrent.ConcurrentLinkedQueue;

/** Single-player only. No game object crosses the server/client thread boundary. */
public final class Bridge {
    private Bridge() {}
    public record View(long token, String id, String chapter, String place,
            String objective, String hint, String distance, String speaker, String line,
            List<String> log, String mode, String primary, String secondary,
            boolean skippable, int ticks, int duration, int stage, int total) {}
    public record Input(long token, String action) {}
    public static volatile View view;
    public static volatile boolean hasLocalTheme;
    static final ConcurrentLinkedQueue<Input> inputs = new ConcurrentLinkedQueue<>();
    public static void send(long token, String action) {
        View snapshot=view;
        if (snapshot != null && snapshot.token == token && inputs.size() < 12) inputs.offer(new Input(token,action));
    }
}
