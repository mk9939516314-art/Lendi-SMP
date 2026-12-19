package lendi;

import org.bukkit.*;
import org.bukkit.block.data.BlockData;
import org.bukkit.generator.ChunkGenerator;

import java.io.File;
import java.nio.file.Files;
import java.util.*;

/** Creates one void world per duel arena and pastes its map (from plugins/LendiCore/maps/<world>.boxes) through the Bukkit API. */
public class MapManager {
    /** generates nothing = void */
    public static class VoidGen extends ChunkGenerator { }
    final Core core; final File dir;
    final Deque<Job> jobs = new ArrayDeque<>();
    final Map<String, BlockData> cache = new HashMap<>();
    static class Job { World w; String name; List<int[]> boxes = new ArrayList<>(); List<String> states = new ArrayList<>(); int i, bx, by, bz; long placed; File marker; double[] verify; }

    MapManager(Core c) { core = c; dir = new File(c.getDataFolder(), "maps"); dir.mkdirs(); }

    World ensureWorld(String name) {
        World w = Bukkit.getWorld(name);
        if (w != null) return w;
        try {
            w = new WorldCreator(name).generator(new VoidGen()).environment(World.Environment.NORMAL).generateStructures(false).createWorld();
        } catch (Throwable t) { core.getLogger().severe("[Maps] create world " + name + " failed: " + t); }
        return w;
    }

    /** spec: world name, verify point (floor under spawn A), border [cx,cz,size] */
    void ensure(String name, double[] feet, double[] border) {
        World w = ensureWorld(name);
        if (w == null) return;
        File box = new File(dir, name + ".boxes"), marker = new File(dir, name + ".done");
        w.setSpawnLocation((int) feet[0], (int) feet[1], (int) feet[2]);
        w.setPVP(true); w.setDifficulty(Difficulty.NORMAL); w.setTime(6000);
        if (border != null) { var wb = w.getWorldBorder(); wb.setCenter(border[0], border[1]); wb.setSize(border[2]); }
        for (String gr : new String[]{"spawn_mobs false", "advance_time false", "advance_weather false"})
            Bukkit.dispatchCommand(Bukkit.getConsoleSender(), "execute in minecraft:" + name + " run gamerule " + gr);
        boolean need = !marker.exists();
        if (!need) {
            Material m = w.getBlockAt((int) Math.floor(feet[0]), (int) feet[1] - 1, (int) Math.floor(feet[2])).getType();
            if (m.isAir()) { need = true; core.getLogger().warning("[Maps] " + name + ": marker exists but floor missing -> repaste"); }
        }
        if (!need) { core.getLogger().info("[Maps] " + name + " ready"); return; }
        if (!box.exists()) { core.getLogger().warning("[Maps] " + name + ": map file missing " + box); return; }
        Job j = new Job(); j.w = w; j.name = name; j.marker = marker; j.verify = feet;
        try {
            for (String ln : Files.readAllLines(box.toPath())) {
                String[] p = ln.split(" ", 8); if (p.length < 8 || !p[0].equals("fill")) continue;
                j.boxes.add(new int[]{Integer.parseInt(p[1]), Integer.parseInt(p[2]), Integer.parseInt(p[3]), Integer.parseInt(p[4]), Integer.parseInt(p[5]), Integer.parseInt(p[6])});
                j.states.add(p[7]);
            }
        } catch (Exception ex) { core.getLogger().severe("[Maps] read " + box + ": " + ex); return; }
        j.bx = j.by = j.bz = Integer.MIN_VALUE;
        core.getLogger().info("[Maps] pasting " + name + ": " + j.boxes.size() + " boxes");
        jobs.add(j); pump();
    }
    boolean running;
    void pump() {
        if (running) return; running = true;
        Bukkit.getScheduler().runTaskTimer(core, t -> {
            Job j = jobs.peek();
            if (j == null) { running = false; t.cancel(); return; }
            long end = System.nanoTime() + 25_000_000L;
            while (System.nanoTime() < end && j.i < j.boxes.size()) {
                int[] b = j.boxes.get(j.i);
                BlockData d = cache.computeIfAbsent(j.states.get(j.i), s -> { try { return Bukkit.createBlockData(s); } catch (Throwable e) { core.getLogger().warning("[Maps] bad state " + s); return Material.STONE.createBlockData(); } });
                if (j.bx == Integer.MIN_VALUE) { j.bx = b[0]; j.by = b[1]; j.bz = b[2]; }
                // advance through the box block by block, resumable
                outer:
                for (; j.bx <= b[3]; j.bx++) { for (; j.by <= b[4]; j.by++) { for (; j.bz <= b[5]; j.bz++) {
                    j.w.getBlockAt(j.bx, j.by, j.bz).setBlockData(d, false); j.placed++;
                    if ((j.placed & 1023) == 0 && System.nanoTime() > end) { j.bz++; break outer; }
                } j.bz = b[2]; } j.by = b[1]; }
                if (j.bx > b[3]) { j.i++; j.bx = j.by = j.bz = Integer.MIN_VALUE; }
                else if (System.nanoTime() > end) break;
            }
            if (j.i >= j.boxes.size()) {
                jobs.poll();
                try { j.w.save(); Files.writeString(j.marker.toPath(), "done " + j.placed + "\n"); } catch (Exception ex) { core.getLogger().warning("[Maps] marker: " + ex); }
                Material m = j.w.getBlockAt((int) Math.floor(j.verify[0]), (int) j.verify[1] - 1, (int) Math.floor(j.verify[2])).getType();
                core.getLogger().info("[Maps] DONE " + j.name + ": " + j.placed + " blocks, floor under spawn = " + m);
            }
        }, 1L, 1L);
    }
}
