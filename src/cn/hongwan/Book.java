package cn.hongwan;

import java.io.*;
import java.util.*;
import java.nio.charset.StandardCharsets;

final class Book {
    record Point(int x, int z, String label) {
        double cx() { return x + 0.5; }
        double cz() { return z + 0.5; }
    }
    record Step(String id, String ch, String name, String place, int time, String warp, String actors,
            String mode, String at, String goal, String who, String text, String first, String second,
            String fx, int ticks, String item, String guard) {
        boolean phone() { return Set.of("mini","close","phone","choice").contains(mode); }
        boolean timed() { return mode.equals("auto") || mode.equals("credits"); }
        boolean skip() { return timed() && ticks >= 50 && !fx.equals("credits"); }
    }

    static List<String> lines(String name) {
        try (var in = Objects.requireNonNull(Book.class.getResourceAsStream("/hongwan/"+name))) {
            return new BufferedReader(new InputStreamReader(in,StandardCharsets.UTF_8)).lines().toList();
        } catch (IOException ex) { throw new IllegalStateException(name,ex); }
    }
    static final List<Step> steps = new ArrayList<>();
    static final Map<String,Point> points = new LinkedHashMap<>();
    static final Map<String,Integer> index = new HashMap<>();
    static {
        for(String s: lines("points.txt")) {
            String[] a = s.split("[|]");
            points.put(a[0],new Point(Integer.parseInt(a[1]),Integer.parseInt(a[2]),a[3]));
        }
        for(String s: lines("story.txt")) {
            String[] a = s.split("[|]",-1);
            if (a.length!=18 || index.put(a[0],steps.size())!=null) throw new IllegalArgumentException(s);
            steps.add(new Step(a[0],a[1],a[2],a[3],Integer.parseInt(a[4]),a[5],a[6],a[7],a[8],a[9],a[10],a[11],a[12],a[13],a[14],Integer.parseInt(a[15]),a[16],a[17]));
        }
    }
    static Point point(String k) { return points.get(k); }
}
