package lendi;

import com.google.gson.*;
import org.bukkit.*;
import org.bukkit.block.Block;
import org.bukkit.command.*;

import java.io.File;
import java.nio.file.Files;
import java.util.*;

/** Finds safe standing spots near each Duels arena position and writes a repaired arenas.json. */
public class Arenas implements CommandExecutor {
    private final Core core;
    final Map<String, Location[]> spots = new LinkedHashMap<>();
    public Arenas(Core c) { core = c; }

    void init() { core.getCommand("lendiscan").setExecutor(this); }

    static boolean solid(Block b) {
        Material m = b.getType();
        if (!m.isSolid()) return false;
        String n = m.name();
        return !(n.contains("LEAVES") || n.contains("ICE") || n.contains("BARRIER") || n.contains("GLASS") || n.contains("FENCE") || n.contains("WALL") || n.contains("SLAB") || n.contains("STAIRS") || n.contains("SIGN") || n.contains("TRAPDOOR") || n.contains("CARPET") || n.contains("CAMPFIRE") || n.contains("CACTUS") || n.contains("MAGMA") || n.contains("POWDER_SNOW"));
    }
    static boolean air(Block b) { return b.getType().isAir() || (b.isPassable() && !b.isLiquid()); }

    Location safe(World w, double ax, double az, float yaw) {
        int cx = (int) Math.floor(ax), cz = (int) Math.floor(az);
        for (int r = 0; r <= 40; r++) {
            for (int dx = -r; dx <= r; dx++) for (int dz = -r; dz <= r; dz++) {
                if (Math.max(Math.abs(dx), Math.abs(dz)) != r) continue;
                int x = cx + dx, z = cz + dz;
                for (int y = 120; y > 40; y--) {
                    Block b = w.getBlockAt(x, y, z);
                    if (!solid(b)) continue;
                    if (air(w.getBlockAt(x, y + 1, z)) && air(w.getBlockAt(x, y + 2, z)) && air(w.getBlockAt(x, y + 3, z))
                            && !w.getBlockAt(x, y, z).isLiquid()) return new Location(w, x + .5, y + 1, z + .5, yaw, 0f);
                    break; // topmost solid is not standable -> try next column
                }
            }
        }
        return null;
    }

    String profile(World w, int x, int z) {
        StringBuilder sb = new StringBuilder(); String last = ""; int start = 0;
        for (int y = 130; y >= 40; y--) {
            String t = w.getBlockAt(x, y, z).getType().name();
            if (!t.equals(last)) { if (!last.isEmpty() && !last.equals("AIR")) sb.append(last).append("@").append(y + 1).append("-").append(start).append(" "); last = t; start = y; }
        }
        return sb.toString();
    }

    @Override public boolean onCommand(CommandSender s, Command c, String l, String[] a) {
        try {
            File duels = new File(core.getDataFolder().getParentFile(), "Duels/arenas.json");
            JsonArray arr = JsonParser.parseString(Files.readString(duels.toPath())).getAsJsonArray();
            spots.clear();
            for (JsonElement el : arr) {
                JsonObject o = el.getAsJsonObject(); String name = o.get("name").getAsString();
                JsonObject pos = o.getAsJsonObject("positions");
                Location[] ls = new Location[2];
                for (int i = 1; i <= 2; i++) {
                    JsonObject p = pos.getAsJsonObject("" + i);
                    World w = Bukkit.getWorld(p.get("world").getAsString());
                    float yaw = p.get("yaw").getAsFloat();
                    double x = p.get("x").getAsDouble(), z = p.get("z").getAsDouble();
                    core.getLogger().info("SCAN " + name + "#" + i + " old=" + x + "," + p.get("y").getAsDouble() + "," + z + " profile: " + profile(w, (int) Math.floor(x), (int) Math.floor(z)));
                    Location f = safe(w, x, z, yaw);
                    core.getLogger().info("SCAN " + name + "#" + i + " safe=" + (f == null ? "NONE" : f.getX() + "," + f.getY() + "," + f.getZ()));
                    if (f != null) { p.addProperty("x", f.getX()); p.addProperty("y", f.getY()); p.addProperty("z", f.getZ()); ls[i - 1] = f; }
                    else ls[i - 1] = new Location(w, x, p.get("y").getAsDouble(), z, yaw, 0);
                }
                spots.put(name, ls);
            }
            Files.writeString(new File(core.getDataFolder(), "arenas.fixed.json").toPath(), new GsonBuilder().setPrettyPrinting().create().toJson(arr));
            core.getLogger().info("SCAN DONE arenas=" + spots.size());
        } catch (Exception e) { core.getLogger().warning("SCAN FAIL " + e); }
        return true;
    }
}
