package cn.hongwan;

import java.util.*;

import java.util.function.ToIntFunction;
import net.minecraft.server.level.ServerPlayer;
import static cn.hongwan.Book.*;

/** A story session belongs to one local player. Saves live in vanilla playerdata. */
final class Session {
    static final String PREFIX = "hw2.";
    private static long serial;
    private final ServerPlayer p;
    private final ToIntFunction<String> dispatch;
    private final Theatre stage;
    private int cursor, age;
    private long token;
    private int build = -1;
    private final Set<String> choices = new TreeSet<>();
    private List<String> history = List.of();
    private double lastX, lastZ, walked;
    private int tick;
    private boolean started;
    private static final List<String> map = Book.lines("map.mcfunction");

    Session(ServerPlayer player) {
        this(player,cmd -> player.m_20194_().m_129892_().m_230957_(player.m_20203_().m_81325_(4).m_81324_(),cmd));
    }
    Session(ServerPlayer player,ToIntFunction<String> command) {
        p = player;
        dispatch = command;
        stage = new Theatre(this);
    }
    int run(String s) { return dispatch.applyAsInt(s); }
    Step step() { return steps.get(cursor); }
    boolean alt(String key) { return choices.contains(key); }
    boolean reached(String key) { return cursor>=index.get(key); }
    boolean included(Step q) {
        return q.guard().isEmpty() || alt(q.guard().substring(1))==(q.guard().charAt(0)=='+');
    }
    double x() { return p.m_20185_(); }
    double z() { return p.m_20189_(); }
    double y() { return p.m_20186_(); }
    double yaw() { return p.m_146908_(); }
    double pitch() { return p.m_146909_(); }
    double dist(Point q) { return Math.hypot(x()-q.cx(),z()-q.cz()); }
    boolean sneaking() { return p.m_6144_(); }
    int slot() { return p.m_150109_().f_35977_; }
    void tp(Point q, int heading) { run("tp @s "+q.cx()+" 80 "+q.cz()+" "+heading+" 4"); }
    void tp(String key) {
        if (key.equals("table") && (step().fx().startsWith("lamp") || step().fx().equals("push"))) {
            run("tp @s -19.5 81 -10.5 180 10");
            return;
        }
        tp(point(key), switch(key) {
            case "gate","dorm","desk","court","park","table","window" -> 180;
            case "bed" -> 90;
            default -> 0;
        });
    }

    private void start() {
        started = true;
        Bridge.inputs.clear();
        for (var tag : p.m_19880_()) if (tag.startsWith(PREFIX)) {
            String[] a=tag.substring(PREFIX.length()).split("[.]");
            cursor=index.getOrDefault(a[0],0);
            for(int i=1;i<a.length;i++) choices.add(a[i]);
        }
        run("forceload add -64 -64 63 63");
        for (String rule : List.of("doDaylightCycle false","doWeatherCycle false","fallDamage false",
                "doMobSpawning false","doFireTick false","doImmediateRespawn true","mobGriefing false",
                "keepInventory true","sendCommandFeedback false","doTileDrops false","doEntityDrops false","spawnRadius 0"))
            run("gamerule "+rule);
        run("difficulty peaceful");
        run("gamemode adventure @s");
        run("spawnpoint @s -20 80 -28 180");
        run("setworldspawn -20 80 -28 180");
        run("stopsound @s music");
        if (run("execute if block 0 70 0 emerald_block")==0) {
            build=0; token=++serial;
            run("kill @e[tag=hw_scene]");
            run("setblock -20 79 -28 stone");
            tp("dorm");
        } else enter(true);
    }
    private void buildMap() {
        int end=Math.min(build+75,map.size());
        for(;build<end;build++) run(map.get(build));
        if (build<map.size()) {
            if (tick%10==0) tp("dorm");
            Bridge.view = new Bridge.View(token,"load","红丸往事","校区布置中","铺设红石  "+(build*100/map.size())+"%",
                    "初次进入需稍候","","","",List.of(),"auto","","",false,build,map.size(),0,steps.size());
            return;
        }
        run("setblock 0 70 0 emerald_block");
        build=-1;
        tp("dorm");
        enter(false);
    }
    private void save() {
        p.m_19880_().removeIf(k -> k.startsWith(PREFIX));
        p.m_19880_().add(PREFIX+step().id()+"."+String.join(".",choices));
    }
    private String line(int n) {
        String[] parts=steps.get(n).text().split("~",-1);
        if (parts.length>1) for (int j=n-1;j>=0;j--) {
            var q=steps.get(j);
            if (included(q) && !q.second().isEmpty()) return parts[alt(q.id())?1:0];
        }
        return parts[0];
    }
    private void enter(boolean loading) {
        token=++serial;
        age=0;
        walked=0;
        Step q=step();
        if (!loading && !q.warp().isEmpty()) tp(q.warp());
        if (loading && q.id().equals("cut")) tp("desk");
        if (loading && (y()<77 || y()>87 || Math.abs(x())>60 || Math.abs(z())>60)) home();
        lastX=x(); lastZ=z();
        var l=new ArrayList<String>();
        for(int i=Math.max(0,cursor-22);i<=cursor;i++) {
            Step o=steps.get(i);
            if (included(o) && !o.who().isEmpty() && !o.text().isEmpty()) l.add(o.who()+"　"+line(i));
        }
        history=List.copyOf(l);
        save();
        stage.enter(q,loading);
        update();
    }
    private void home() {
        for(int i=cursor;i>=0;i--) {
            Step q=steps.get(i);
            if (!included(q)) continue;
            if (!q.warp().isEmpty() && (i!=cursor || !q.mode().equals("act"))) {tp(q.warp());return;}
            if (point(q.at())!=null && (!q.mode().equals("walk") || i<cursor)) {tp(q.at());return;}
        }
        tp("dorm");
    }
    private void next(boolean other) {
        if (cursor+1>=steps.size()) return;
        if (!step().second().isEmpty() && other) choices.add(step().id());
        stage.exit(step());
        do { cursor++; } while (!included(step()));
        enter(false);
    }
    void tick() {
        tick++;
        if (!started) start();
        if (build>=0) { buildMap();return; }
        age++;
        if (tick%20==0 && (y()<77 || y()>86 || Math.abs(x())>59 || Math.abs(z())>59)) home();
        if (tick%100==0) {
            stage.repair(step());
            run("stopsound @s music");
        }
        double delta=Math.hypot(x()-lastX,z()-lastZ);
        lastX=x();lastZ=z();
        if (delta<3) walked+=delta;
        var s=step();
        stage.animate(s,age);
        Point q=point(s.at());
        boolean near=q==null || (dist(q)<=2.05 && Math.abs(y()-80)<1.35);
        if (s.timed() && age>=s.ticks()
                || s.fx().equals("zero") && age>=60 && (walked>=3 || age>=240)
                || s.fx().equals("select") && slot()==1 && age>=8
                || s.mode().equals("walk") && q!=null && near && age>=6) {next(false);return;}
        Bridge.Input in;
        while ((in=Bridge.inputs.poll())!=null) {
            if (in.token()!=token) continue;
            String a=in.action();
            if (a.equals("home")) { home(); stage.repair(s); continue; }
            if (a.equals("skip") && s.skip()) {next(false);return;}
            if (!(a.equals("ok") || a.equals("alt") && !s.second().isEmpty())) continue;
            if (s.mode().equals("walk") || s.timed() || s.mode().equals("done") || !near || age<3) continue;
            if (stage.allowed(s)) {next(a.equals("alt"));return;}
        }
        update();
    }
    private void update() {
        Step s=step();
        String distance="",hint="";
        Point q=point(s.at());
        if ("self".equals(s.at()) || "out".equals(s.fx())) distance="目标距离 0 格";
        else if(q!=null) {
            double d=dist(q);
            double angle=stage.angle(q)-yaw();
            double rel=angle-360*Math.floor((angle+180)/360);
            String dir=Math.abs(rel)<24?"前方":Math.abs(rel)>150?"身后":(rel<0?"左转":"右转");
            distance=d<=2.05?"已到达":dir+" · "+(int)Math.ceil(d)+" 格";
        }
        if (q!=null && dist(q)>2.05) hint="前往"+q.label()+"  ·  跟随金色路标";
        if (s.fx().equals("zero")) hint=age<100?"":"在宿舍走几步，低头看看";
        if (s.fx().equals("select")) hint="按 2 切换到手机";
        if (s.fx().equals("out")) hint="去露天球场 · 跟随金色路标";
        String extra=stage.hint(s,age);
        if (!extra.isEmpty()) hint=extra;
        Bridge.view=new Bridge.View(token,s.id(),s.ch()+" / "+s.name(),s.place(),s.goal(),hint,distance,
                s.who(),line(cursor),history,s.mode(),s.first(),s.second(),s.skip(),age,s.ticks(),cursor+1,steps.size());
    }
}
