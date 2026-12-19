package lendi;

import org.bukkit.*;
import org.bukkit.entity.Player;
import org.bukkit.event.*;
import org.bukkit.event.player.*;

/** Fantasy lobby: spawn, NPC pedestals (built via API), void rescue. */
public class LobbySetup implements Listener {
    // NPC pedestal centres (block x,z) on the plaza floor y=63; spawn = plaza centre
    static final double[][] PED = {{0.5, 22.5}, {10.5, 28.5}, {10.5, 39.5}, {0.5, 44.5}, {-9.5, 39.5}, {-9.5, 28.5}};
    static final int FLOOR = 63;
    private final Core core;
    LobbySetup(Core c) { core = c; }

    World world() { return Bukkit.getWorld(core.getConfig().getString("lobby-world", "lobby")); }

    void init() {
        Bukkit.getPluginManager().registerEvents(this, core);
        Bukkit.getScheduler().runTaskLater(core, this::apply, 60L);
        Bukkit.getScheduler().runTaskLater(core, this::apply, 400L);
        Bukkit.getScheduler().runTaskTimer(core, () -> {
            World w = world(); if (w == null || !core.isFantasy(w)) return;
            for (Player p : w.getPlayers()) if (p.getLocation().getY() < 35 && p.getGameMode() != GameMode.CREATIVE && p.getGameMode() != GameMode.SPECTATOR) {
                Location l = core.lobby(); if (l != null) { p.setFallDistance(0); p.teleportAsync(l); }
            }
        }, 40L, 10L);
    }

    @EventHandler public void onLoad(org.bukkit.event.world.WorldLoadEvent e) {
        if (e.getWorld().getName().equals(core.getConfig().getString("lobby-world", "lobby"))) Bukkit.getScheduler().runTaskLater(core, this::apply, 40L);
    }

    void apply() {
        World w = world(); if (w == null || !core.isFantasy(w)) return;
        try {
            Location sp = core.lobby();
            if (sp != null) w.setSpawnLocation(sp.getBlockX(), sp.getBlockY(), sp.getBlockZ());
            for (double[] c : PED) pedestal(w, (int) Math.floor(c[0]), (int) Math.floor(c[1]));
            core.getLogger().info("LobbySetup: spawn + " + PED.length + " pedestals ready");
        } catch (Throwable t) { core.getLogger().warning("LobbySetup: " + t); }
    }

    void pedestal(World w, int cx, int cz) {
        for (int dx = -1; dx <= 1; dx++) for (int dz = -1; dz <= 1; dz++) {
            boolean corner = Math.abs(dx) == 1 && Math.abs(dz) == 1, centre = dx == 0 && dz == 0;
            Material m = centre ? Material.CHISELED_POLISHED_BLACKSTONE : corner ? Material.GILDED_BLACKSTONE : Material.POLISHED_BLACKSTONE_BRICKS;
            w.getBlockAt(cx + dx, FLOOR, cz + dz).setType(m, false);
            for (int y = FLOOR + 1; y <= FLOOR + 4; y++) w.getBlockAt(cx + dx, y, cz + dz).setType(Material.AIR, false);
        }
        // soft light ring just outside the pedestal
        for (int[] o : new int[][]{{-2, -2}, {2, -2}, {-2, 2}, {2, 2}}) w.getBlockAt(cx + o[0], FLOOR, cz + o[1]).setType(Material.SEA_LANTERN, false);
    }
}
