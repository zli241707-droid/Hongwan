package cn.hongwan;

import com.mojang.authlib.GameProfile;
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayDeque;
import java.util.Collection;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.UUID;
import java.util.zip.ZipFile;
import net.minecraft.SharedConstants;
import net.minecraft.Util;
import net.minecraft.client.renderer.block.model.BlockModel;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.gametest.framework.GameTestBatch;
import net.minecraft.gametest.framework.GameTestServer;
import net.minecraft.gametest.framework.TestFunction;
import net.minecraft.nbt.NbtOps;
import net.minecraft.network.Connection;
import net.minecraft.network.PacketSendListener;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.PacketFlow;
import net.minecraft.resources.RegistryOps;
import net.minecraft.server.Bootstrap;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.WorldLoader;
import net.minecraft.server.WorldStem;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.ServerGamePacketListenerImpl;
import net.minecraft.server.packs.repository.PackRepository;
import net.minecraft.server.packs.repository.ServerPacksSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.storage.LevelStorageSource;
import net.minecraft.world.level.storage.PlayerDataStorage;
import net.minecraft.world.level.storage.WorldData;
import net.minecraft.world.phys.AABB;

/** Vanilla SRG GameTestServer. Only the network sink and test inputs are synthetic. */
public final class Embedded implements AutoCloseable {
    public final MinecraftServer server;
    public final ServerLevel level;
    public ServerPlayer player;
    public final Path world = Path.of("saves/hw");
    private final PlayerDataStorage storage;
    private final GameProfile profile = new GameProfile(UUID.randomUUID(), "HW_Test");
    private int parsed;

    private Embedded() throws Exception {
        var session = LevelStorageSource.m_78242_(world.getParent()).m_78260_("hw");
        var packs = ServerPacksSource.m_247728_(session);
        // GameTestServer requires a non-empty test list. The harness ticks the level directly.
        var sentinel = new TestFunction("hw", "probe", "hw:probe", 1, 0L, true, x -> {});
        var batch = new GameTestBatch("hw", List.of(sentinel), null, null);
        boolean template = Boolean.getBoolean("hw.template");
        var game = template ? fromTemplate(session, packs, batch)
                : GameTestServer.m_206606_(Thread.currentThread(), session, packs,
                       List.of(batch), new BlockPos(-20, 80, -28));
        if (!game.m_7038_()) throw new IllegalStateException("Failed to start GameTestServer");
        server = game;
        level = server.m_129783_();
        storage = session.m_78301_();
        attach(false);
        if (template) {
            var data = server.m_129910_();
            System.out.printf("PASS GameTestServer loaded template: %s, flat=%s, mode=%s, seed=%d, marker=%s%n",
                    data.m_5462_(), data.m_5961_(), data.m_5464_(), level.m_7328_(),
                    Files.isRegularFile(world.resolve("hongwan.story")));
            var pack = world.resolve("resources.zip");
            if (Files.isRegularFile(pack)) readModels(pack);
        }
    }

    // GameTestServer's public factory ignores level.dat and generates a fresh flat world.
    // Load the supplied save through vanilla RegistryOps + WorldLoader instead. There is
    // deliberately no "new world" fallback if level.dat is missing or cannot be decoded.
    private static GameTestServer fromTemplate(LevelStorageSource.LevelStorageAccess session,
                                                PackRepository packs, GameTestBatch batch) throws Exception {
        var summary = Objects.requireNonNull(session.m_78308_(), "Invalid world summary");
        if (summary.m_193020_() || !summary.m_193021_())
            throw new IllegalArgumentException("Unsupported world version");
        var config = Objects.requireNonNull(session.m_247706_(), "No world data configuration");
        var init = new WorldLoader.InitConfig(new WorldLoader.PackConfig(packs, config, false, false),
                Commands.CommandSelection.INTEGRATED, 4);
        WorldStem stem = Util.<WorldStem>m_214679_(executor ->
                WorldLoader.<WorldData,WorldStem>m_214362_(init, ctx -> {
                    var ops = RegistryOps.m_255058_(NbtOps.f_128958_, ctx.f_244104_());
                    var dimensions = ctx.f_243759_().m_175515_(Registries.f_256862_);
                    var save = Objects.requireNonNull(session.m_246049_(ops, ctx.f_244127_(),
                            dimensions, ctx.f_244104_().m_211816_()), "level.dat did not load");
                    return new WorldLoader.DataLoadOutput<>(save.getFirst(),save.getSecond().m_245593_());
                }, WorldStem::new, Util.m_183991_(), executor)).get();
        var data = stem.f_206895_();
        if (!summary.m_78361_().equals(data.m_5462_()) || summary.m_78367_() != data.m_5464_())
            throw new AssertionError("Save metadata and WorldStem disagree");
        var spawn = data.m_5996_();
        var pos = new BlockPos(spawn.m_6789_(),spawn.m_6527_(),spawn.m_6526_());
        var ctor = GameTestServer.class.getDeclaredConstructor(Thread.class,
                LevelStorageSource.LevelStorageAccess.class, PackRepository.class, WorldStem.class,
                Collection.class, BlockPos.class);
        ctor.setAccessible(true);
        return ctor.newInstance(Thread.currentThread(), session, packs, stem, List.of(batch), pos);
    }

    private static void readModels(Path zip) throws Exception {
        int count=0, boxes=0;
        try (var files = new ZipFile(zip.toFile())) {
            for (var entry : files.stream().toList()) {
                if (!entry.getName().matches("assets/[^/]+/models/item/.+\\.json")) continue;
                try (var in = new InputStreamReader(files.getInputStream(entry),StandardCharsets.UTF_8)) {
                    boxes += BlockModel.m_111461_(in).m_111436_().size();
                }
                count++;
            }
        }
        System.out.println("PASS template item model parser, files="+count+" elements="+boxes);
    }

    private void attach(boolean fromDisk) {
        player = new ServerPlayer(server, level, profile);
        // Do not open a socket or send any packets. Commands still run against a real player.
        player.f_8906_ = new ServerGamePacketListenerImpl(server, new Connection(PacketFlow.SERVERBOUND), player) {
            @Override public void m_9829_(Packet<?> packet) {}
            @Override public void m_243119_(Packet<?> packet, PacketSendListener callback) {}
        };
        if (fromDisk && storage.m_78435_(player) == null) throw new AssertionError("No player save loaded");
        server.m_6846_().m_11314_().add(player);
        level.m_8834_(player);
    }
    private void detach() {
        server.m_6846_().m_11314_().remove(player);
        level.m_143261_(player, Entity.RemovalReason.UNLOADED_WITH_PLAYER);
    }
    public void reloadPlayer() {
        storage.m_78433_(player);
        if (!Files.isRegularFile(world.resolve("playerdata/" + profile.getId() + ".dat")))
            throw new AssertionError("No player save written");
        detach();
        attach(true);
    }
    public void tick() { level.m_8793_(() -> true); }
    private record Tile(int x, int z) {}
    private boolean blocked(double x, double z, double x2, double z2, double minY, double maxY) {
        var box = new AABB(Math.min(x,x2)+0.2, minY, Math.min(z,z2)+0.2,
                           Math.max(x,x2)+0.8, maxY, Math.max(z,z2)+0.8);
        return level.m_186434_(player, box).iterator().hasNext();
    }
    public void checkPaths() {
        try (var in = Objects.requireNonNull(Embedded.class.getResourceAsStream("/hongwan/points.txt"))) {
            checkPaths(new BufferedReader(new InputStreamReader(in, StandardCharsets.UTF_8)).lines().toList());
        } catch (java.io.IOException ex) { throw new IllegalStateException(ex); }
    }
    // A conservative four-neighbour search: solid support and a clear 0.6 x 1.8 block sweep.
    // It does not use jumps, doors or pathfinding around moving mobs.
    private void checkPaths(List<String> lines) {
        Map<String,Tile> points = new LinkedHashMap<>();
        for (String s : lines) {
            if (s.isBlank() || s.startsWith("#")) continue;
            var f = s.split("[|]");
            points.put(f[0], new Tile(Integer.parseInt(f[1]), Integer.parseInt(f[2])));
        }
        Tile start = Objects.requireNonNull(points.get("dorm"));
        var queue = new ArrayDeque<Tile>();
        Map<Tile,Integer> cost = new HashMap<>();
        queue.add(start);
        cost.put(start, 0);
        while (!queue.isEmpty()) {
            var here = queue.remove();
            for (int d=0; d<4; d++) {
                int x = here.x + (d==0 ? -1 : d==1 ? 1 : 0);
                int z = here.z + (d==2 ? -1 : d==3 ? 1 : 0);
                Tile there = new Tile(x,z);
                if (cost.containsKey(there) || Math.abs(x)>60 || Math.abs(z)>60) continue;
                if (!blocked(x,z,x,z,79.99,80.0)) continue;
                if (blocked(here.x,here.z,x,z,80.0626,81.8626)) continue;
                cost.put(there,cost.get(here)+1);
                queue.add(there);
            }
        }
        Map<String,Integer> result = new LinkedHashMap<>();
        points.forEach((id,point) -> result.put(id,cost.get(point)));
        if (result.containsValue(null)) throw new AssertionError("Unreachable tiles: "+result);
        System.out.println("PASS collision routes from dorm: " + result);
    }
    public void check(String command) {
        if (command.startsWith("/")) command = command.substring(1);
        var parsedCommand = server.m_129892_().m_82094_().parse(command, source());
        var context = parsedCommand.getContext();
        while(context.getChild() != null) context = context.getChild();
        if (parsedCommand.getReader().canRead() || context.getCommand() == null) {
            throw new IllegalArgumentException("Invalid command at " + parsedCommand.getReader().getCursor()
                    + ": " + command + " " + parsedCommand.getExceptions().values());
        }
        parsed++;
    }
    public int exec(String command) {
        check(command);
        return server.m_129892_().m_230957_(source(), command);
    }
    private CommandSourceStack source() { return player.m_20203_().m_81325_(4).m_81324_(); }
    public void close() {
        detach();
        server.close();
    }
    private void smoke() {
        if(exec("tag @s add hw_probe") != 1 || exec("execute if entity @a[tag=hw_probe]") != 1)
            throw new AssertionError("Player or tag not visible");
        if(exec("setblock 0 150 0 gold_block") != 1 || exec("execute if block 0 150 0 gold_block") != 1)
            throw new AssertionError("World not writable");
        tick();
        reloadPlayer();
        if (!player.m_19880_().contains("hw_probe") || exec("tag @s remove hw_probe") != 1)
            throw new AssertionError("Player tag not saved");
        exec("setblock 0 150 0 air");
        System.out.println("PASS real block, player selector, tick and playerdata roundtrip");
    }
    private void file(Path file, boolean execute) throws Exception {
        int count = 0, nonzero = 0;
        for (String line : Files.readAllLines(file)) {
            String cmd = line.strip();
            if (cmd.isEmpty() || cmd.startsWith("#")) continue;
            count++;
            if (execute) {
                if (exec(cmd) != 0) nonzero++;
                else if (count-nonzero < 20) System.out.println("ZERO " + count + " " + cmd);
            }
            else check(cmd);
        }
        System.out.println("PASS " + file + " parsed=" + count + (execute ? " executed=" + count + " nonzero=" + nonzero : ""));
    }
    public static void main(String[] args) {
        int status = 1;
        try {
            SharedConstants.m_142977_();
            Bootstrap.m_135870_();
            try (Embedded e = new Embedded()) {
                e.smoke();
                for (String arg : args) {
                    if (arg.equals("--probe")) {
                        var method = Class.forName("cn.hongwan.Probe").getDeclaredMethod("run", Embedded.class);
                        method.setAccessible(true);
                        method.invoke(null, e);
                    } else if (arg.startsWith("check:")) e.file(Path.of(arg.substring(6)), false);
                    else if (arg.startsWith("exec:")) e.file(Path.of(arg.substring(5)), true);
                    else if (arg.startsWith("paths:")) e.checkPaths(Files.readAllLines(Path.of(arg.substring(6))));
                    else throw new IllegalArgumentException(arg);
                }
                System.out.println("PASS Embedded. Commands explicitly parsed: " + e.parsed);
            }
            status = 0;
        } catch (Throwable t) {
            t.printStackTrace();
        } finally {
            System.exit(status);
        }
    }
}
