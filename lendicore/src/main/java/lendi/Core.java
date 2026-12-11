package lendi;

import org.bukkit.*;
import org.bukkit.command.*;
import org.bukkit.configuration.file.YamlConfiguration;
import org.bukkit.entity.Player;
import org.bukkit.event.*;
import org.bukkit.event.player.*;
import org.bukkit.plugin.java.JavaPlugin;

import java.io.File;
import java.util.*;

public class Core extends JavaPlugin implements Listener {
    private final Map<String, String> groupOf = new HashMap<>();
    private final Map<String, List<String>> groups = new LinkedHashMap<>();
    Arenas arenas;
    final Map<String, Deque<UUID>> queues = new HashMap<>();
    final Map<UUID, String> inQ = new HashMap<>();
    private File file;
    private YamlConfiguration data;

    @Override public void onEnable() {
        saveDefaultConfig();
        for (String g : getConfig().getConfigurationSection("groups").getKeys(false)) {
            List<String> ws = getConfig().getStringList("groups." + g);
            groups.put(g, ws);
            for (String w : ws) groupOf.put(w, g);
        }
        file = new File(getDataFolder(), "locations.yml");
        data = YamlConfiguration.loadConfiguration(file);
        Bukkit.getPluginManager().registerEvents(this, this);
        try { Bukkit.getPluginManager().registerEvents(new Forms(this), this); getLogger().info("Bedrock forms ON"); }
        catch (Throwable t) { getLogger().warning("Bedrock forms OFF: " + t); }
        new Bots(this).init();
        arenas = new Arenas(this); arenas.init();
        getLogger().info("LendiCore on: " + groups.keySet());
    }

    @Override public void onDisable() { save(); }

    private void save() { try { data.save(file); } catch (Exception e) { getLogger().warning("save failed: " + e); } }

    private String group(World w) { return w == null ? null : groupOf.get(w.getName()); }

    private void remember(Player p, Location l) {
        String g = group(l.getWorld());
        if (g == null) return;
        data.set(p.getUniqueId() + "." + g, l.getWorld().getName() + "," + l.getX() + "," + l.getY() + "," + l.getZ() + "," + l.getYaw() + "," + l.getPitch());
    }

    private Location parse(String s) {
        if (s == null || s.isEmpty()) return null;
        String[] a = s.split(",");
        World w = Bukkit.getWorld(a[0].trim());
        if (w == null) return null;
        if (a.length < 4) return w.getSpawnLocation();
        return new Location(w, Double.parseDouble(a[1]), Double.parseDouble(a[2]), Double.parseDouble(a[3]),
                a.length > 4 ? Float.parseFloat(a[4]) : 0f, a.length > 5 ? Float.parseFloat(a[5]) : 0f);
    }

    private Location lobby() {
        World w = Bukkit.getWorld(getConfig().getString("lobby-world", "lobby"));
        if (w == null) return null;
        Location l = parse(w.getName() + "," + getConfig().getString("lobby-spawn", "0.5,100,0.5,0,0"));
        return l;
    }

    private Location defaultSpawn(String g) {
        Location l = parse(getConfig().getString("spawns." + g));
        if (l != null) return l;
        for (String w : groups.getOrDefault(g, List.of())) { World x = Bukkit.getWorld(w); if (x != null) return x.getSpawnLocation(); }
        return null;
    }

    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void onTp(PlayerTeleportEvent e) {
        Location from = e.getFrom(), to = e.getTo();
        if (from.getWorld() == null || to == null || to.getWorld() == null) return;
        String gf = group(from.getWorld()), gt = group(to.getWorld());
        if (gf != null && !gf.equals(gt)) remember(e.getPlayer(), from);
    }

    @EventHandler public void onQuit(PlayerQuitEvent e) {
        String qk = inQ.remove(e.getPlayer().getUniqueId()); if (qk != null) queues.getOrDefault(qk, new ArrayDeque<>()).remove(e.getPlayer().getUniqueId());
        remember(e.getPlayer(), e.getPlayer().getLocation());
        save();
    }

    @EventHandler(ignoreCancelled = true) public void onMove(PlayerMoveEvent e) {
        Location to = e.getTo();
        if (to == null || to.getY() >= getConfig().getDouble("void-y", 40)) return;
        if (!to.getWorld().getName().equals(getConfig().getString("lobby-world", "lobby"))) return;
        Location l = lobby();
        if (l == null) return;
        Player p = e.getPlayer();
        p.setFallDistance(0f);
        p.addPotionEffect(new org.bukkit.potion.PotionEffect(org.bukkit.potion.PotionEffectType.RESISTANCE, 60, 4, false, false));
        e.setTo(l);
    }

    @Override public boolean onCommand(CommandSender s, Command c, String label, String[] a) {
        if (c.getName().equals("hub")) {
            if (!(s instanceof Player p)) return true;
            Location l = lobby();
            if (l == null) { p.sendMessage("Lobby abhi load nahi hai."); return true; }
            p.teleportAsync(l);
            return true;
        }
        if (c.getName().equals("lq")) {
            if (!(s instanceof Player p)) return true;
            String arg = a.length > 0 ? a[0].toLowerCase() : "";
            if (arg.equals("leave") || arg.isEmpty()) {
                String k = inQ.remove(p.getUniqueId());
                if (k != null) queues.getOrDefault(k, new ArrayDeque<>()).remove(p.getUniqueId());
                p.sendMessage(k != null ? "§cQueue se bahar aa gaye." : "§7Tum queue me nahi ho.");
                return true;
            }
            if (inQ.containsKey(p.getUniqueId())) { p.sendMessage("§cPehle se queue me ho (§e" + inQ.get(p.getUniqueId()) + "§c). Bahar aane ke liye §f/lq leave"); return true; }
            Deque<UUID> dq = queues.computeIfAbsent(arg, x -> new ArrayDeque<>());
            Player other = null;
            while (!dq.isEmpty()) { Player o = Bukkit.getPlayer(dq.poll()); if (o != null && o.isOnline() && o != p) { other = o; break; } }
            if (other != null) {
                inQ.remove(other.getUniqueId());
                p.sendMessage("§a§lMATCH MIL GAYA! §7vs §f" + other.getName() + " §7(" + arg + ")");
                other.sendMessage("§a§lMATCH MIL GAYA! §7vs §f" + p.getName() + " §7(" + arg + ")");
                Bukkit.dispatchCommand(Bukkit.getConsoleSender(), "duel admin start " + other.getName() + " " + p.getName() + " " + arg);
            } else {
                dq.add(p.getUniqueId()); inQ.put(p.getUniqueId(), arg);
                p.sendMessage("§a§lQUEUE §7» Tum queue me ho (kit §b" + arg + "§7). §eWaiting for another player...");
                p.sendMessage("§7Dusra player aate hi match turant shuru hoga! §8(/lq leave = bahar)");
                p.sendActionBar(net.kyori.adventure.text.Component.text("§eQueue: " + arg + " - waiting for another player..."));
            }
            return true;
        }
        if (c.getName().equals("lendirun")) {
            if (a.length < 2) return true;
            Player p = Bukkit.getPlayerExact(a[0]);
            if (p == null) return true;
            String cmd = String.join(" ", Arrays.copyOfRange(a, 1, a.length));
            Bukkit.getScheduler().runTaskLater(this, () -> p.performCommand(cmd), 5L);
            return true;
        }
        if (c.getName().equals("lendigo")) {
            if (a.length < 2) { s.sendMessage("/lendigo <player> <group>"); return true; }
            Player p = Bukkit.getPlayerExact(a[0]);
            String g = a[1].toLowerCase();
            if (p == null || !groups.containsKey(g)) { s.sendMessage("player/group nahi mila"); return true; }
            Location l = parse(data.getString(p.getUniqueId() + "." + g));
            if (l == null || l.getWorld() == null) l = defaultSpawn(g);
            if (l == null) { s.sendMessage("world abhi load nahi hai: " + g); return true; }
            p.teleportAsync(l);
            return true;
        }
        return false;
    }
}
