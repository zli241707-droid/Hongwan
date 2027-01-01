package cn.hongwan;

import static cn.hongwan.Book.*;
import static cn.hongwan.Bridge.*;
import java.util.*;
public class Probe {
    static void assertThat(boolean condition, String detail) {
        if(!condition) throw new AssertionError(detail+" "+view);
    }
    static Session session;
    static void times(int n) { for(int i=0;i<n;i++) session.tick(); }
    static void reload(Embedded e) {
        String id=view.id();
        e.reloadPlayer();
        session=new Session(e.player,e::exec);
        session.tick();
        assertThat(view.id().equals(id),"restore "+id);
    }
    private static int walked;
    static void walkTo(Embedded e,String id) {
        var route=new Route(point(id));
        int pos=route.closest(session.x(),session.z());
        assertThat(pos!=0,"no route to "+id);
        long tok=view.token();
        while(pos!=route.end && tok==view.token()){
            pos=route.via[pos];
            e.exec("tp @s "+Route.x(pos)+" 80 "+Route.z(pos));
            walked++;
            session.tick();
        }
    }
    private static void album(Embedded e) throws Exception {
        var assets=e.world.resolve("resources.zip");
        if (!java.nio.file.Files.exists(assets)) return;
        try(var files=new java.util.zip.ZipFile(assets.toFile())) {
            int n=0;
            for(var page:Ui.Photo.values()) {
                var file=files.getEntry("assets/hongwan/photos/"+page.file+".jpg");
                if(file==null) continue;
                try(var in=files.getInputStream(file)){
                    var img=UiPhotos.decode(page,in);
                    assertThat(img!=null && img.getWidth()==page.width && img.getHeight()==page.height,"photo dimensions");
                    img.flush(); n++;
                }
            }
            assertThat(n==0 || n==2,"partial photo set");
            System.out.println("PASS original JPEG decode using in-game reader, files="+n);
        }
    }
    public static void run(Embedded e) throws Exception {
        album(e);
        UiInput.run();
        Set<String> visited=new HashSet<>();
        for (boolean alt:List.of(false,true)) {
            int count=0;
            e.player.m_19880_().removeIf(k->k.startsWith(Session.PREFIX));
            session=new Session(e.player,e::exec);
            session.tick();
            for(int i=0;i<200 && view.id().equals("load");i++) {e.tick();session.tick();}
            assertThat(view.id().equals("zero"),"intro ");
            if (!alt) e.checkPaths();
            String chapter="";
            for(int n=0;n<steps.size();n++) {
                var q=steps.get(n);
                if(!q.guard().isEmpty() && (alt!=(q.guard().charAt(0)=='+'))) continue;
                visited.add(q.id()); count++;
                assertThat(q.id().equals(view.id()),"expected "+q.id());
                if(!q.ch().equals(chapter)){
                    chapter=q.ch();
                    System.out.println("START "+chapter+" "+q.name()+" alternate="+alt);
                    reload(e);
                }
                if(q.id().equals("roll")) {
                    e.exec("tp @s -39 90 30");
                    send(view.token(),"home");times(1);
                    assertThat(session.dist(point("gate"))<0.8,"missed checkpoint");
                }
                if(q.id().equals("red") && !alt){
                    assertThat(e.exec("execute if entity @e[tag=tee,nbt={item:{tag:{CustomModelData:2014}}}]")>0,"black T-shirt model");
                    times(32);
                    assertThat(e.exec("execute if entity @e[tag=red,nbt={item:{tag:{CustomModelData:2012}}}]")>0,"red ball model");
                }
                if(q.fx().equals("dream") || q.fx().equals("real")){
                    assertThat(e.exec("execute if entity @e[tag=hong,nbt={item:{tag:{CustomModelData:2011}}}]")>0,"plaid model");
                    if(q.fx().equals("real"))assertThat(e.exec("execute if entity @e[tag=cart]")>0,"cart");
                }
                if(q.id().equals("leave")) {
                    reload(e);
                    assertThat(view.line().contains(alt?"截图":"什么"),"choice not persisted");
                }
                if(q.id().equals("now3") || q.id().equals("present2") || q.id().equals("03apush")) reload(e);
                if(q.id().equals("never")) {
                    e.exec("clear @s paper");
                    reload(e);
                    assertThat(e.exec("clear @s paper{CustomModelData:1001} 0")>0,"phone not restored");
                    System.out.println("PASS private response & disk restore: "+view.line());
                }
                long token=view.token();
                if(q.mode().equals("done") || n+1==steps.size()) break;
                if(q.mode().equals("walk")) {
                    if(q.id().equals("zero")) {
                        times(60);
                        e.exec("tp @s -18.5 80 -28.5");
                        times(2);
                        e.exec("tp @s -16.5 80 -28.5");
                    } else walkTo(e,q.at());
                } else if(q.timed()) {
                    if(alt && q.skip()) send(token,"skip");
                } else {
                    if(point(q.at())!=null) session.tp(q.at());
                    times(3);
                    if(q.fx().equals("handin")) e.player.m_150109_().f_35977_=2;
                    if(q.fx().equals("shoot")) {
                        e.player.m_150109_().f_35977_=0;
                        send(token,"ok"); times(2); assertThat(view.token()==token,"shot without ball");
                        e.player.m_150109_().f_35977_=2;
                    }
                    if(q.fx().equals("eat")){
                        e.exec("tp @s -24.5 80 -31.5 104 30");times(2);
                        assertThat(view.hint().equals("食用"),"bed not edible");
                        e.exec("tp @s -24.5 80 -31.5 0 0");times(1);
                    }
                    if(q.fx().equals("cut")){
                        for(int i=0;i<5;i++) e.tick();
                        assertThat(e.exec("execute if block -21 80 -23 repeater[powered=true]")==1,"wire broken at corridor");
                        assertThat(e.exec("execute if block -18 79 -34 redstone_lamp[lit=true]")==1,"desk unlit before cut");
                        send(token,"ok");times(2);assertThat(view.token()==token,"cut without crouch");
                        e.player.m_20260_(true);
                        e.exec("tp @s -19.5 80 -33.5 180 42");
                    }
                    if(q.fx().equals("push")) {
                        assertThat(e.exec("execute if block -20 81 -13 redstone_lamp[lit=true]")==1, "lamp off");
                    }
                    if(q.id().equals("find")) e.player.m_150109_().f_35977_=1;
                    else {
                        send(token,alt && !q.second().isEmpty()?"alt":"ok");
                        send(token,"ok");
                    }
                }
                for(int t=0;t<Math.max(250,q.ticks()+10) && view.token()==token;t++) {session.tick(); if(t%20==0)e.tick();}
                assertThat(view.token()!=token,"stuck");
                if(q.id().equals("cut")){
                    e.player.m_20260_(false);
                    assertThat(e.exec("execute if block -20 80 -34 air")==1,"wire remained");
                }
                if(q.id().equals("click")) {
                    for(int r=0;r<5;r++) e.tick();
                    assertThat(e.exec("execute if block -18 79 -34 redstone_lamp[lit=false]")==1,"desk lamp lit");
                }
                if(q.id().equals("credits")) assertThat(view.id().equals("done"),"missing credits");

            }
            assertThat(view.id().equals("done"),"story stopped early");
            assertThat(e.exec("clear @s paper{hwMemory:1b} 0")==5,"missing mementos");
            System.out.println("PASS "+count+" visited nodes; ending "+view.id()+"; traversed tiles (cumulative) "+walked);
        }
        assertThat(visited.size()==steps.size(),"unvisited branch");
        System.out.println("PASS all "+visited.size()+" distinct nodes, both choice routes");
    }
}
