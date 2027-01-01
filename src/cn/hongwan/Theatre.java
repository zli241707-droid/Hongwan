package cn.hongwan;

import java.util.*;
import static cn.hongwan.Book.*;

final class Theatre {
    final Session s;
    String cast=null;
    Theatre(Session session) { s=session; }
    void run(String command) { s.run(command); }
    void sound(String key, double vol,double pitch) {
        run("playsound minecraft:"+key+" player @s ~ ~ ~ "+vol+" "+pitch);
    }
    void item(int slot,int code,String label) {
        String data="paper{CustomModelData:"+code+",hw:1b,hwLabel:'"+label+"',hwMemory:"+(slot>=3?"1":"0")+"b,display:{Name:'{\"text\":\""+label+"\",\"italic\":false}'}}";
        run("execute unless entity @s[nbt={Inventory:[{Slot:"+slot+"b,tag:{CustomModelData:"+code+",hwLabel:'"+label+"'}}]}] run item replace entity @s hotbar."+slot+" with "+data);
    }
    void repair(Step q) {
        item(0,1002,"兽太 · 空手");
        item(1,1001,"红丸的手机");
        String v=q.item();
        if (v.isEmpty()) run("execute if entity @s[nbt={Inventory:[{Slot:2b,tag:{hw:1b}}]}] run item replace entity @s hotbar.2 with air");
        else item(2,v.contains("球")?2013:v.contains("礼物")?1003:v.contains("伞")?1006:v.contains("小票")?1005:
                 v.contains("箱")?1007:1004,v);
        if(s.reached("never")) item(3,1006,s.alt("caption")?"01 · 我在领跑":"01 · 唯一跟上我的裁判");
        if(s.reached("route")) item(4,1007,s.alt("yum")?"02 · 两只挨着的小狗":"02 · 读过十七遍的谢谢");
        if(s.reached("shut")) item(5,1004,s.alt("year2")?"03 · 打码毕业照":"03 · 最后一排的合影");
        if(s.reached("army3")) item(6,1005,"04 · 绑在钥匙上的红绳");
        if(s.reached("keep")) item(7,1003,s.alt("choose")?"05 · 月亮印章的试印纸":"05 · 留白的第一页");
        run("kill @e[type=item,nbt={Item:{tag:{hw:1b}}}]");
    }
    void model(String tag,int id,double x,double y,double z,int heading) {
        run("summon item_display "+x+" "+y+" "+z+" {Tags:[\"hw_actor\",\""+tag+"\"],Rotation:["+heading+"f,0f],item_display:\"none\",item:{id:\"minecraft:paper\",Count:1b,tag:{CustomModelData:"+id+"}},view_range:1.5f,shadow_radius:0.32f}");
    }
    void actors(String spec) {
        if (Objects.equals(spec,cast)) return;
        cast=spec;
        run("kill @e[tag=hw_actor]");
        if (spec.isBlank()) return;
        List<String> keys=List.of("li","dan","mei","yun","qiu","shu","qi","mo","zhou","kai","hong","red","ball","tee");
        for(String a:spec.split(",")) {
            String[] pair=a.split("@");
            String tag=pair[0];
            int code=2001+keys.indexOf(tag);
            Point point=point(pair[1]);
            if (point!=null) model(tag,code,point.cx()+1,81,point.cz()-1,0);
            else {
                String[] pos=pair[1].split(":");
                model(tag,code,Double.parseDouble(pos[0]),81,Double.parseDouble(pos[1]),Integer.parseInt(pos[2]));
            }
        }
    }
    private Route route;
    private boolean sawBed;
    private double releaseX, releaseZ;

    private static String dec(double f) { return Double.toString(Math.round(f*1000)/1000.0); }
    void move(String tag,double x,double y,double z,int yaw) {
        run("tp @e[tag="+tag+"] "+dec(x)+" "+dec(y)+" "+dec(z)+" "+yaw+" 0");
    }
    double angle(Point p) {
        double x=p.cx(),z=p.cz();
        if (route!=null) {
            int pos=route.closest(s.x(),s.z());
            if(pos!=0) {
                pos=route.ahead(pos,3);
                x=Route.x(pos);z=Route.z(pos);
            }
        }
        return Math.toDegrees(Math.atan2(s.x()-x,z-s.z()));
    }
    void guide(Point dest,int t) {
        if (dest==null || t%10!=1) return;
        run("particle minecraft:dust 1.0 0.71 0.21 1.2 "+dest.cx()+" 81 "+dest.cz()+" 0.22 0.6 0.22 0 16 force @s");
        int pos=route.closest(s.x(),s.z());
        if(pos==0) return;
        for(int i=1;i<=18 && pos!=route.end;i++) {
            pos=route.via[pos];
            if(i%2==0) run("particle minecraft:dust 1.0 0.73 0.18 0.9 "+Route.x(pos)+" 80.22 "+Route.z(pos)+" 0.04 0.02 0.04 0 2 force @s");
        }
    }
    void desk(boolean live) {
        if(live) {
            // The same strip runs under the lounge table, through two doors, and under the desk.
            run("fill -21 80 -33 -21 80 -14 redstone_wire");
            run("setblock -21 80 -23 repeater[facing=south,delay=1]");
            run("setblock -21 82 -34 lever[face=floor,facing=south,powered=false]");
        } else {
            run("fill -21 80 -33 -21 80 -14 air replace redstone_wire");
            run("setblock -21 80 -23 air");
            run("setblock -21 82 -34 air");
        }
        run("setblock -18 79 -34 redstone_lamp");
        run("setblock -22 79 -34 "+(live?"redstone_block":"birch_planks"));
        run("setblock -20 80 -34 redstone_wire");
    }
    // Three electrically isolated pieces join into a single run at the last lever.
    void lamps(int count) {
        if (count<3) for(int x:new int[]{-21,-19}) run("setblock "+x+" 80 -13 air");
        for(int i=0;i<3;i++){
            int x=-22+i*2;
            run("setblock "+x+" 82 -16 lever[face=floor,facing=south,powered="+(i<count)+"]");
            run("setblock "+x+" 79 -13 "+(i<count?"redstone_block":"orange_terracotta"));
            run("setblock "+x+" 80 -13 redstone_wire");
        }
        if(count>=3) for(int x:new int[]{-21,-19}) run("setblock "+x+" 80 -13 redstone_wire");
        run("setblock -20 81 -14 "+(count==3?"redstone_block":"stripped_dark_oak_log[axis=x]"));
        run("setblock -20 81 -13 redstone_lamp[lit="+(count==3)+"]");
        run("setblock -20 82 -13 stone_button[face=floor,facing=south,powered=false]");
        if(count>0) sound("block.lever.click",0.8,0.64+count*0.2);
    }
    void prepareReplay(Step q) {
        run("kill @e[tag=hw_extra]");
        run("kill @e[tag=yun]");
        run("kill @e[tag=hong]");
        model("hong",2011,-5,81,0.5,-90);
        model("yun",2004,5,81,1.24,90);
        run("tp @s 1.9 80 8.5 167 3");
        boolean dream=q.fx().equals("dream");
        run("setblock 0 81 5 lever[face=floor,facing=south,powered="+dream+"]");
        run("time set "+(dream?11600:8300));
        sound("block.lever.click",0.8,1.0);
        if (dream) {
            for(int k=-6;k<=6;k+=2) run("summon villager "+(k+.5)+" 80 -1.5 {Tags:[\"hw_extra\"],Silent:1b,Invulnerable:1b,NoAI:1b,PersistenceRequired:1b,Rotation:[0f,0f]}");
        } else run("summon minecart -9 80 -2.5 {Tags:[\"hw_extra\",\"cart\"],Invulnerable:1b}");
    }
    void replay(Step q,int t) {
        double u=Math.min(1.0,t/(double)q.ticks());
        move("hong",-5+10*u,81+0.035*Math.sin(18*Math.PI*u),0.5,-90);
        move("yun",5-10*u,81+0.035*Math.sin(18*Math.PI*u),1.24,90);
        if (q.fx().equals("dream")) {
            if(t%8==0) run("time set "+(11600+t*3));
            if(t%2==0) run("particle minecraft:cherry_leaves 0 83 0 4 1 1 0.02 15 force @s");
            if(t%30==1) run("particle minecraft:heart 0 82 0 2 0.4 0.8 0 5 force @s");
        } else {
            move("cart",-9+18*u,80.1,-2.5,90);
            if(t==q.ticks()/2) {sound("block.anvil.land",.46,1.34);sound("entity.minecart.riding",.6,.95);}
        }
    }
    void enter(Step q,boolean loading) {
        Point dest=point(q.at());
        route=dest==null?null:new Route(dest);
        if(loading) {
            run("kill @e[tag=hw_extra]");
            run("effect clear @s minecraft:slowness");
        }
        actors(q.actors());
        if (loading || !q.warp().isEmpty()) {
            run("time set "+q.time());run("weather clear");
        }
        repair(q);
        if(q.phone() && !q.who().startsWith("红丸")) sound("block.note_block.bit",0.25,1.55);
        switch(q.fx()) {
            case "start" -> sound("entity.firework_rocket.launch",.4,1.3);
            case "flag" -> {
                run("kill @e[tag=li]");
                model("li",2001,1.5,81,40,0);
                run("tp @s 0.5 80 47.5 180 4");
            }
            case "cap" -> sound("entity.snowball.throw",.75,1);
            case "found","buzz","zero" -> sound("block.note_block.bit",0.5,1.4);
            case "paper","rewind" -> sound("item.book.page_turn",1,0.75);
            case "clap" -> sound("entity.player.attack.strong",0.6,1.5);
            case "clear" -> run("weather clear");
            case "heavy" -> run("effect give @s slowness 120 0 true");
            case "snap" -> sound("block.tripwire.click_on",0.7,1.1);
            case "reset" -> lamps(0);
            case "lamp1","lamp2","lamp3" -> lamps(q.fx().charAt(4)-'0');
            case "push" -> {if(loading) lamps(3);}
            case "sent" -> {
                sound("block.stone_button.click_on",1,1);
                run("setblock -20 82 -13 stone_button[face=floor,facing=south,powered=true]");
            }
            case "fridge" -> { run("stopsound @s");sound("block.beacon.ambient",0.34,0.52); }
            case "eat" -> sawBed=false;
            case "panic" -> {
                run("kill @e[tag=red]");
                run("tp @s -19.5 80 -26.5 180 15");
                model("tee",2014,-20,81,-30,0);
                sound("block.note_block.bit",0.45,1.8);
            }
            case "dream","real","cross" -> prepareReplay(q);
            case "pass" -> {run("kill @e[tag=qiu]");model("qiu",2005,-6.5,81,0.5,-90);}
            case "packing" -> sound("block.shulker_box.open",0.8,1);
            case "deskpower","cut" -> {
                desk(true);
                if(q.fx().equals("deskpower")) sound("block.lever.click",0.7,0.8);
            }
            case "click" -> {
                run("setblock -20 80 -34 air");
                run("setblock -22 79 -34 birch_planks");
                run("particle minecraft:block redstone_block -19.5 80.3 -33.5 0.3 0.1 0.3 0.1 14 force @s");
                sound("block.stone.break",0.6,1);
                run("tp @s -19.5 80 -31.5 180 32");
            }
            case "out" -> sound("entity.item.pickup",0.55,0.9);
            case "shot","release" -> {
                releaseX=s.x();releaseZ=s.z();
                run("kill @e[tag=ball]");
                model("ball",2013,releaseX,81.5,releaseZ-1,0);
                sound("entity.snowball.throw",0.4,0.85);

            }
            case "catch" -> {
                move("shu",28.55,81,18.9,34);
                run("kill @e[tag=ball]");
                model("ball",2013,28.05,81.1,19.2,0);
            }
            case "laugh" -> sound("entity.player.levelup",0.18,1.6);
            case "credits" -> run("stopsound @s");
        }
        if (q.place().contains("小雨") && !q.fx().equals("clear")) run("weather rain 4000");
        if (q.id().endsWith("sit") || q.id().equals("hand") || q.id().equals("food") || q.id().equals("whoops")) run("setblock -20 80 -11 air");
        if (q.id().endsWith("lamp1") || (loading && (q.fx().startsWith("lamp") || q.fx().equals("push")))) {
            run("tp @s -19.5 81 -10.5 180 10");
            run("setblock -20 80 -11 stripped_spruce_log");
        }
        if (q.id().equals("zero")) {
            desk(false);
            run("setblock -19 82 -34 red_shulker_box");
            run("setblock -20 80 -11 air");
        }
        if (q.id().equals("present1")) run("setblock -19 82 -34 air");
        if (q.id().equals("boxit")) run("setblock -19 82 -34 red_shulker_box");
        if (q.id().equals("firstball") || q.id().equals("practice")) run("time set "+q.time());
        if (q.id().equals("balltime")) {
            move("shu",-21.1,81,-31.8,-74);
            run("tp @s -19.5 80 -31.5 100 2");
        }
    }
    void ball(int t) {
        // Free flight to the front rim, rebound onto the court, then a damped bounce.
        double u=t/22.0;
        if (t<=22) {
            move("ball",releaseX+(27.5-releaseX)*u,81.52+2.42*u+6.4*u*(1-u),
                 releaseZ-0.8+(13.6-releaseZ)*u,t*18);
            if(t==22) sound("block.anvil.land",0.55,1.55);
        } else if(t<=43) {
            double v=(t-22)/21.;
            move("ball",27.5+1.4*v,83.94-3.7*v*v,12.8+4.7*v,t*18);
            if(t==43) sound("block.wood.hit",1,.6);
        } else {
            double v=Math.min(1.,(t-43)/14.);
            move("ball",28.9,80.24+3.5*v*(1-v),17.5+v,t*10);
            if(t==57) sound("block.wood.hit",.76,.65);
            if (t>=48) move("shu",30-Math.min(1.45,(t-48)/22.),81,17+Math.min(1.9,(t-48)/17.),34);
        }
    }
    private boolean lookingAtBed() {
        double vx=-26.5-s.x(),vz=-32.0-s.z(),vy=80.45-(s.y()+1.62);
        double r=Math.sqrt(vx*vx+vy*vy+vz*vz);
        double a=Math.toRadians(s.yaw()),b=Math.toRadians(s.pitch());
        return r<5 && (Math.cos(b)*(-vx*Math.sin(a)+vz*Math.cos(a))-vy*Math.sin(b))/r>0.965;
    }
    private boolean aim() {
        double target=Math.toDegrees(Math.atan2(s.x()-27.5,12.5-s.z()));
        return Math.cos(Math.toRadians(target-s.yaw()))>0.93 && s.pitch()<14 && s.pitch()>-48;
    }
    private boolean under() { return s.sneaking() && Math.abs(s.x()+19.5)<1.35 && Math.abs(s.z()+33.5)<0.85; }
    void animate(Step q,int t) {
        guide(point(q.at()),t);
        String fx=q.fx();
        if (fx.startsWith("night") && t%6==1) {
            int part=fx.charAt(5)-'1';
            run("time set "+(13800+part*1920+Math.min(1600,t*8)));
        }
        switch(fx) {
            case "follow","pair","classmate" -> {
                if(t%3==0) run("execute at @s rotated ~ 0 run tp @e[tag="+(fx.equals("pair")?"yun":fx.equals("classmate")?"mei":"li")+"] ^1.15 ^1 ^0.6 ~ ~");
            }
            case "flag" -> move("li",1.5,81+0.04*Math.sin(t*.35),40+Math.min(5.35,t*.082),0);
            case "relay" -> { if(t%13==0) sound("block.grass.step",0.33,1.12); }
            case "clap" -> {if(t<32 && t%6==0) sound("entity.player.attack.strong",0.6,1.5);}
            case "eat" -> { if(lookingAtBed()) sawBed=true; }
            case "pass" -> move("qiu",-6.5+0.14*t,81+.04*Math.sin(t*.47),.5,-90);
            case "panic" -> {
                if(t<30) { if(t%5==0) move("tee",-20,81,-30,t%10-5); break; }
                if(t==30) {
                    run("kill @e[tag=tee]");
                    model("red",2012,-20,80.34,-30,0);
                    run("particle minecraft:poof -20 80.7 -30 0.32 0.36 0.32 0.02 14 force @s");
                }
                move("red",-20+4.7*Math.sin(t*.15),80.34+.57*Math.abs(Math.sin(t*.3)),-30.4+1.55*Math.cos(t*.28),t*24);
                if(t%20==0) sound("block.note_block.bit",.45,1.8);
            }
            case "cross","dream","real" -> replay(q,t);
            case "click" -> {
                if(t==30) {run("setblock -21 82 -34 lever[face=floor,facing=south,powered=true]");run("setblock -22 79 -34 redstone_block");sound("block.lever.click",.75,1);}
                if(t==45) move("shu",-21.1,81,-31.8,-74);
            }
            case "shot","release" -> ball(t);
            case "credits" -> {
                if(t==12 || t==23 || t==30) sound("block.wood.hit",1.2-t*.028,0.59+t*.006);
                if(t==43 && Bridge.hasLocalTheme) run("playsound hongwan:ending record @s ~ ~ ~ 0.8 1");
                if(!Bridge.hasLocalTheme && (t==56 || t==70 || t==87 || t==109)) sound("block.wood.step",.28,0.95);
                if(!Bridge.hasLocalTheme && (t==154 || t==260 || t==376)) sound("block.grass.step",.23,.63);
            }
        }
    }
    boolean allowed(Step q) {
        return switch(q.fx()) {
            case "select" -> s.slot()==1;
            case "handin" -> s.slot()==2;
            case "shoot" -> s.slot()==2 && aim();
            case "cut" -> under();
            case "eat" -> sawBed && !lookingAtBed();
            default -> true;
        };
    }
    String hint(Step q,int t) {
        if(q.ch().equals("03") && q.place().contains("周末") && s.dist(point("bed"))<2.8)
            return "你现在不能休息，附近有一条新消息。";
        return switch(q.fx()) {
            case "handin" -> s.slot()==2?"现在可以交了":"按 3 拿起物品";
            case "cut" -> under()?"线路就在脚下 · 右键拆掉":"面对红色盒子，按住 Shift 往桌下走";
            case "eat" -> lookingAtBed()?"食用":sawBed?"好了，走吧":"看一眼红床的枕头";
            case "shoot" -> s.slot()!=2?"按 3 拿篮球":aim()?"可以出手了":"面朝北侧篮筐，稍微抬头";
            case "push" -> "这次也要自己按";
            default -> q.mode().equals("done") && s.slot()>=3 && s.slot()<=7?
                List.of("留给你的那场掌声，直到下课铃响。","那天终于把球衣穿去打球了。","她面试过了。我的月亮是个路灯。",
                        "那一秒，矿车刚好开过。","盒盖上写着「毕业再说」。").get(s.slot()-3):"";
        };
    }
    void exit(Step q) {
        switch(q.fx()) {
            case "heavy" -> run("effect clear @s minecraft:slowness");
            case "fridge" -> run("stopsound @s player minecraft:block.beacon.ambient");
            case "cross","real","dream" -> {
                run("tp @e[tag=hw_extra,type=villager] 0 -53 0");
                run("kill @e[tag=hw_extra]");
                run("kill @e[tag=yun]");
                run("kill @e[tag=hong]");
                run("time set "+q.time());
            }
            case "panic" -> { run("kill @e[tag=red]"); run("kill @e[tag=tee]"); }
            case "pass" -> run("kill @e[tag=qiu]");
            case "shot","release","catch" -> { run("kill @e[tag=ball]"); }
            case "sent" -> {
                run("setblock -20 82 -13 stone_button[face=floor,facing=south,powered=false]");
                run("setblock -20 80 -11 air");
            }
            case "cut" -> run("setblock -20 80 -34 air");
            case "paper" -> sound("item.book.page_turn",0.55,1.1);
            case "snap" -> sound("block.tripwire.click_off",0.6,.9);
        }
    }
}
