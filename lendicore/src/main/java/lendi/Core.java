package lendi;

import org.bukkit.*;
import org.bukkit.command.*;
import org.bukkit.configuration.file.YamlConfiguration;
import org.bukkit.entity.Player;
import org.bukkit.event.*;
import org.bukkit.event.player.*;
import org.bukkit.NamespacedKey;
import org.bukkit.plugin.java.JavaPlugin;

import java.io.File;
import java.util.*;

public class Core extends JavaPlugin implements Listener {
    private final Map<String, String> groupOf = new HashMap<>();
    private final Map<String, List<String>> groups = new LinkedHashMap<>();
    MapManager maps; DuelEngine engine; Set<String> smpAllowed = new HashSet<>();
    final Map<String, Deque<UUID>> queues = new HashMap<>();
    final Map<UUID, String> inQ = new HashMap<>();
    private File file;
    private YamlConfiguration data;
    NamespacedKey heartsKey;
    Set<String> lsWorlds = new HashSet<>();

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
        heartsKey = new NamespacedKey(this, "ls_hearts");
        lsWorlds.addAll(getConfig().getStringList("lifesteal-worlds"));
        Bukkit.getScheduler().runTaskTimer(this, () -> { for (Player p : Bukkit.getOnlinePlayers()) applyHearts(p); }, 100L, 100L);
        engine = new DuelEngine(this); engine.init(); new DuelsGui(this, engine).init(); new Premium(this).init(); new PvpFx(this).init(); new LobbySetup(this).init(); new BwFx(this).init(); Bukkit.getScheduler().runTaskLater(this, () -> new Bootstrap(this).init(), 200L); maps = new MapManager(this); Bukkit.getScheduler().runTaskLater(this, this::setupMaps, 40L); Bukkit.getScheduler().runTaskLater(this, this::buildBwLobbies, 60L); new ShopNpc(this).init();
        smpAllowed = new HashSet<>(); for (String n : getConfig().getStringList("smp-allowed")) smpAllowed.add(n.toLowerCase());
        getLogger().info("LendiCore on: " + groups.keySet());
    }

    @Override public void onDisable() { if (engine != null) engine.shutdown(); save(); }

    private void save() { try { data.save(file); } catch (Exception e) { getLogger().warning("save failed: " + e); } }

    String groupName(World w) { return group(w); }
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

    private boolean fantasy = false;
    boolean isFantasy(World w) {
        if (fantasy) return true;
        try { fantasy = w.getBlockAt(0, 63, 33).getType() == Material.ORANGE_STAINED_GLASS; } catch (Throwable t) { }
        return fantasy;
    }
    Location lobby() {
        World w = Bukkit.getWorld(getConfig().getString("lobby-world", "lobby"));
        if (w == null) return null;
        String sp = isFantasy(w) ? getConfig().getString("lobby-spawn", "0.5,64.0,33.5,0,0") : "0.5,101.0,0.5,180,0";
        return parse(w.getName() + "," + sp);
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

    @EventHandler public void onJoin(org.bukkit.event.player.PlayerJoinEvent e) {
        Player p = e.getPlayer();
        Bukkit.getScheduler().runTaskLater(this, () -> {
            if (!p.isOnline()) return;
            Location l = lobby();
            if (l != null && (engine == null || !engine.busy(p))) p.teleportAsync(l);
            applyHearts(p);
        }, 10L);
    }

    void setupMaps() {
        try {
            for (DuelEngine.Arena a : engine.arenas) maps.ensure(a.world, a.a, a.border);
            if (engine.ffaWorld != null && !engine.ffaSpawns.isEmpty()) maps.ensure(engine.ffaWorld, engine.ffaSpawns.get(0), engine.ffaBorder);
        } catch (Throwable t) { getLogger().severe("setupMaps: " + t); t.printStackTrace(); }
    }
    // ---------- BedWars waiting lobby (platform at y=150, built via API so it always exists)
    void buildBwLobbies() {
        for (String wn : getConfig().getStringList("bedwars-worlds")) {
            World w = Bukkit.getWorld(wn); if (w == null) continue;
            try { buildBwLobby(w); } catch (Throwable t) { getLogger().warning("bw lobby " + wn + ": " + t); }
        }
    }
    void buildBwLobby(World w) {
        int y = 150, r = 12;
        for (int x = -r; x <= r; x++) for (int z = -r; z <= r; z++) {
            boolean edge = Math.abs(x) == r || Math.abs(z) == r;
            w.getBlockAt(x, y, z).setType(edge ? Material.SEA_LANTERN : ((x + z) % 2 == 0 ? Material.WHITE_CONCRETE : Material.LIGHT_GRAY_CONCRETE), false);
            w.getBlockAt(x, y - 1, z).setType(Material.BARRIER, false);
            for (int h = 1; h <= 6; h++) w.getBlockAt(x, y + h, z).setType(edge ? Material.BARRIER : Material.AIR, false);
            if (edge) w.getBlockAt(x, y + 1, z).setType(Material.WHITE_STAINED_GLASS, false);
        }
        for (int h = 1; h <= 3; h++) { w.getBlockAt(0, y + h, 0).setType(Material.AIR, false); }
        getLogger().info("BedWars waiting lobby built in " + w.getName());
    }
    @EventHandler public void onWorldLoadBw(org.bukkit.event.world.WorldLoadEvent e) { if (getConfig().getStringList("bedwars-worlds").contains(e.getWorld().getName())) Bukkit.getScheduler().runTaskLater(this, () -> buildBwLobby(e.getWorld()), 20L); }

    // ---------- Lifesteal (own, guaranteed only in lifesteal worlds)
    int hearts(Player p) { return p.getPersistentDataContainer().getOrDefault(heartsKey, org.bukkit.persistence.PersistentDataType.INTEGER, 10); }
    boolean isLs(World w) { return w != null && lsWorlds.contains(w.getName()); }
    void applyHearts(Player p) {
        var at = p.getAttribute(org.bukkit.attribute.Attribute.MAX_HEALTH);
        if (at == null) return;
        for (var m : new ArrayList<>(at.getModifiers())) at.removeModifier(m);
        double want = isLs(p.getWorld()) ? hearts(p) * 2.0 : 20.0;
        if (at.getBaseValue() != want) at.setBaseValue(want);
        if (p.getHealth() > want) p.setHealth(want);
    }
    @EventHandler public void onWorldChange(PlayerChangedWorldEvent e) { Player p = e.getPlayer(); Bukkit.getScheduler().runTaskLater(this, () -> applyHearts(p), 2L); }
    @EventHandler public void onLsDeath(org.bukkit.event.entity.PlayerDeathEvent e) {
        Player v = e.getEntity();
        if (!isLs(v.getWorld())) return;
        int hv = Math.max(1, hearts(v) - 1);
        v.getPersistentDataContainer().set(heartsKey, org.bukkit.persistence.PersistentDataType.INTEGER, hv);
        v.sendMessage("§c-1 heart §7(ab " + hv + " hearts)");
        Player k = v.getKiller();
        if (k != null && k != v && isLs(k.getWorld())) {
            int hk = Math.min(20, hearts(k) + 1);
            k.getPersistentDataContainer().set(heartsKey, org.bukkit.persistence.PersistentDataType.INTEGER, hk);
            k.sendMessage("§a+1 heart §7(ab " + hk + " hearts)");
            applyHearts(k);
        }
    }
    @EventHandler public void onLsRespawn(PlayerRespawnEvent e) { Player p = e.getPlayer(); Bukkit.getScheduler().runTaskLater(this, () -> applyHearts(p), 2L); }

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

    @EventHandler public void onCmdSend(PlayerCommandSendEvent e) {
        Player p = e.getPlayer();
        if (p.isOp() || p.hasPermission("lendicore.admin")) return;
        Set<String> ok = new HashSet<>(); for (String x : getConfig().getStringList("visible-commands")) ok.add(x.toLowerCase());
        e.getCommands().removeIf(c -> !ok.contains(c.toLowerCase()));
    }

    @Override public boolean onCommand(CommandSender s, Command c, String label, String[] a) {
        if (c.getName().equals("hub")) {
            if (!(s instanceof Player p)) return true;
            Location l = lobby();
            if (engine != null && engine.busy(p)) { engine.leaveAll(p, true); return true; }
            if (l == null) { p.sendMessage("Lobby abhi load nahi hai."); return true; }
            p.teleportAsync(l);
            return true;
        }
        if (c.getName().equals("smp")) {
            if (!(s instanceof Player p)) return true;
            if (!p.isOp() && !getConfig().getBoolean("smp-open", false) && !smpAllowed.contains(p.getName().toLowerCase())) { p.sendMessage("§cPrivate SMP sirf allowed players ke liye hai."); return true; }
            if (engine != null && engine.busy(p)) { p.sendMessage("§cPehle /leave karo."); return true; }
            Location l = parse(data.getString(p.getUniqueId() + ".smp"));
            if (l == null || l.getWorld() == null || !"smp".equals(group(l.getWorld()))) l = defaultSpawn("smp");
            if (l == null) { p.sendMessage("§cSMP world abhi load nahi hai."); return true; }
            p.teleportAsync(l);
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
            if (l == null || l.getWorld() == null || !g.equals(group(l.getWorld()))) l = defaultSpawn(g);
            if (l == null) { s.sendMessage("world abhi load nahi hai: " + g); return true; }
            p.teleportAsync(l);
            return true;
        }
        return false;
    }
}
