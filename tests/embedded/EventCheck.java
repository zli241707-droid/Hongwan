package cn.hongwan;

import com.mojang.authlib.GameProfile;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Set;
import java.util.UUID;
import net.minecraft.SharedConstants;
import net.minecraft.network.Connection;
import net.minecraft.network.PacketSendListener;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.PacketFlow;
import net.minecraft.server.Bootstrap;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.ServerGamePacketListenerImpl;
import net.minecraft.world.entity.Entity;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.server.ServerLifecycleEvent;
import net.minecraftforge.event.server.ServerStoppingEvent;
import net.minecraftforge.eventbus.api.BusBuilder;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.fml.LogicalSide;

/** Real Forge events and @SubscribeEvent dispatch on a local vanilla SRG test world.
 * This deliberately skips the launcher, the FML mod-discovery phase and the client. */
public final class EventCheck {
    private final Embedded e;
    private final IEventBus bus;

    private EventCheck(Embedded e) {
        this.e = e;
        // In this untransformed JVM, initialize each real event's listener list through
        // its own instance. The launcher normally adds synthetic zero-argument constructors.
        new TickEvent(TickEvent.Type.SERVER, LogicalSide.SERVER, TickEvent.Phase.START).getListenerList();
        new ServerLifecycleEvent(e.server).getListenerList();
        tickEvent(TickEvent.Phase.END).getListenerList();
        new ServerStoppingEvent(e.server).getListenerList();
        bus = BusBuilder.builder().build();
        bus.register(Hongwan.class);
    }

    private TickEvent.ServerTickEvent tickEvent(TickEvent.Phase phase) {
        return new TickEvent.ServerTickEvent(phase, () -> true, e.server);
    }
    private void require(boolean ok, String detail) {
        if (!ok) throw new AssertionError(detail+" view="+Bridge.view);
    }
    private void tick() {
        var before = Bridge.view;
        bus.post(tickEvent(TickEvent.Phase.START));
        require(Bridge.view == before, "START should not advance the story");
        e.tick();
        bus.post(tickEvent(TickEvent.Phase.END));
    }
    private void stop() {
        bus.post(new ServerStoppingEvent(e.server));
        require(Bridge.view == null && Bridge.inputs.isEmpty(), "stale bridge after stop");
    }
    private void until(String id, int limit) {
        while (limit-- > 0 && (Bridge.view == null || !id.equals(Bridge.view.id()))) tick();
        require(Bridge.view != null && id.equals(Bridge.view.id()), "did not reach "+id);
    }
    private void plain() {
        e.server.m_236740_(e.player.m_36316_());
        e.exec("setblock -20 79 -28 diamond_block");
        e.exec("item replace entity @s hotbar.0 with stick 3");
        e.exec("gamerule doDaylightCycle true");
        e.exec("tag @s add keep_me");
        var before = Set.copyOf(e.player.m_19880_());
        for (int i=0; i<48; i++) tick();
        require(Bridge.view == null && Bridge.inputs.isEmpty(), "unmarked save activated");
        require(e.exec("execute if block -20 79 -28 diamond_block") == 1, "block changed");
        require(e.exec("gamerule doDaylightCycle") == 1, "gamerule changed");
        require(e.exec("clear @s stick 0") == 3, "inventory changed");
        require(before.equals(e.player.m_19880_()), "player tags changed");
        stop();
        System.out.println("PASS unmarked save protected: blocks, inventory, tags, gamerule, bridge");
    }
    private void story() throws Exception {
        e.server.m_236740_(e.player.m_36316_());
        tick();
        require(Bridge.view != null && "load".equals(Bridge.view.id()), "no initial map generation");
        until("zero", 250);
        require(e.exec("execute if block 0 70 0 emerald_block") == 1, "map completion marker missing");
        require(e.exec("clear @s paper{CustomModelData:1001} 0") == 1, "phone missing");
        System.out.println("PASS Forge ServerTickEvent START/END via @SubscribeEvent: map and zero");
        e.exec("tp @s -18.5 80 -28.5"); tick();
        e.exec("tp @s -16.5 80 -28.5"); tick();
        until("find", 90);
        e.player.m_150109_().f_35977_ = 1;
        until("mine", 75);
        for (int i=0; i<4; i++) tick();
        Bridge.send(Bridge.view.token(), "ok");
        until("history", 8);
        var saved = Bridge.view;
        e.reloadPlayer();
        tick();
        require(Bridge.view != null && saved.id().equals(Bridge.view.id())
                && Bridge.view.token() != saved.token(), "restored owner did not resume");
        require(e.player.m_19880_().stream().anyMatch(t -> t.startsWith(Session.PREFIX+saved.id()+".")),
                "checkpoint not in playerdata");
        Files.writeString(Path.of(".saved-player"),e.player.m_36316_().getId().toString());
        Bridge.send(Bridge.view.token(),"ok");
        require(!Bridge.inputs.isEmpty(), "queued click missing");
        stop();
        System.out.println("PASS playerdata reload at " + saved.id() + " and ServerStoppingEvent clears pending input");
        tick();
        require(Bridge.view != null && saved.id().equals(Bridge.view.id()), "re-enter after stop");
        stop();
        System.out.println("PASS fresh event session resumes checkpoint");
    }
    private void reopen() throws Exception {
        // Use the exact local test UUID written by the previous JVM. No online profile,
        // network connection or launcher credentials are involved in either run.
        var id = UUID.fromString(Files.readString(Path.of(".saved-player")));
        var players = e.server.m_6846_();
        players.m_11314_().remove(e.player);
        e.level.m_143261_(e.player,Entity.RemovalReason.UNLOADED_WITH_PLAYER);
        var p = new ServerPlayer(e.server,e.level,new GameProfile(id,"HW_Test"));
        p.f_8906_ = new ServerGamePacketListenerImpl(e.server,new Connection(PacketFlow.SERVERBOUND),p) {
            @Override public void m_9829_(Packet<?> packet) {}
            @Override public void m_243119_(Packet<?> packet, PacketSendListener callback) {}
        };
        require(players.m_11224_(p) != null, "prior playerdata missing");
        e.player = p;
        players.m_11314_().add(p);
        e.level.m_8834_(p);
        e.server.m_236740_(p.m_36316_());
        require(e.exec("execute if block 0 70 0 emerald_block") == 1, "map not on disk");
        require(e.exec("clear @s paper{CustomModelData:1001} 0") == 1, "phone not on disk");
        tick();
        require(Bridge.view != null && "history".equals(Bridge.view.id()), "new JVM did not resume");
        stop();
        System.out.println("PASS cold reopen: world, phone and checkpoint restored in a new JVM");
    }

    public static void main(String[] args) {
        int status = 1;
        try {
            if (args.length != 1 || !Files.isRegularFile(Path.of(".event-check-fixture")))
                throw new IllegalStateException("Use events.py in a temporary directory");
            boolean marked = !args[0].equals("plain");
            SharedConstants.m_142977_();
            Bootstrap.m_135870_();
            var constructor = Embedded.class.getDeclaredConstructor();
            constructor.setAccessible(true);
            try (Embedded e = constructor.newInstance()) {
                if (marked != Files.isRegularFile(e.world.resolve("hongwan.story")))
                    throw new AssertionError("wrong fixture");
                var check = new EventCheck(e);
                if (!marked) check.plain();
                else if (args[0].equals("reopen")) check.reopen();
                else check.story();
            }
            status = 0;
        } catch (Throwable t) { t.printStackTrace(); }
        finally { System.exit(status); }
    }
}
