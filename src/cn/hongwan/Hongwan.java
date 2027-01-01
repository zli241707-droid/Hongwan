package cn.hongwan;

import java.nio.file.Files;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.storage.LevelResource;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.server.ServerStoppingEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/** Only the supplied single-player template opts in. Never change an unrelated save. */
@Mod("hongwan")
@Mod.EventBusSubscriber(modid="hongwan")
public final class Hongwan {
    private static MinecraftServer active;
    private static ServerPlayer owner;
    private static Session session;
    private static boolean enabled;

    @SubscribeEvent public static void tick(TickEvent.ServerTickEvent ev) {
        if (ev.phase!=TickEvent.Phase.END) return;
        MinecraftServer server=ev.getServer();
        if (active!=server) {
            clear();
            active=server;
            enabled=server.m_236731_()!=null && Files.isRegularFile(server.m_129843_(LevelResource.f_78182_).resolve("hongwan.story"));
        }
        if (!enabled) return;
        var players=server.m_6846_().m_11314_();
        if (players.size()!=1 || !players.get(0).m_36316_().getId().equals(server.m_236731_().getId())) {
            Bridge.view=null; session=null; owner=null; return;
        }
        var p=players.get(0);
        if (p.m_284548_()!=server.m_129783_() || !p.m_6084_()) { Bridge.view=null; return; }
        if (owner!=p) {owner=p;session=new Session(p);}
        session.tick();
    }
    @SubscribeEvent public static void stop(ServerStoppingEvent ev) { clear(); }
    private static void clear() {
        owner=null; session=null; active=null; enabled=false;
        Bridge.view=null; Bridge.inputs.clear();
    }
}
