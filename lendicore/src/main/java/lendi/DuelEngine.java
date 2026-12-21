package lendi;

import com.google.gson.*;
import net.kyori.adventure.text.Component;
import org.bukkit.*;
import org.bukkit.command.*;
import org.bukkit.configuration.file.YamlConfiguration;
import org.bukkit.enchantments.Enchantment;
import org.bukkit.entity.*;
import org.bukkit.event.*;
import org.bukkit.event.block.*;
import org.bukkit.event.entity.*;
import org.bukkit.event.player.*;
import org.bukkit.inventory.EquipmentSlot;
import org.bukkit.inventory.Inventory;
import org.bukkit.inventory.InventoryHolder;
import org.bukkit.event.inventory.InventoryClickEvent;
import org.bukkit.inventory.ItemStack;
import org.bukkit.persistence.PersistentDataType;
import org.bukkit.scheduler.BukkitTask;

import java.io.File;
import java.nio.file.Files;
import java.util.*;

/** Own 1v1 duel + queue + practice-dummy engine (replaces Duels plugin). */
public class DuelEngine implements Listener, CommandExecutor {
    static class Arena { String name, world; double[] a, b, border; float ya, yb; boolean used; double[] pp; float py; List<double[]> bots = new ArrayList<>(); }
    static class Match { Player p1, p2; Arena ar; String kit; boolean live, ending, complete; BukkitTask task; int round = 1, s1, s2; static final int MAX = 3; }
    static class Req { UUID from; String kit; long exp; }

    final Core core; final File snapDir; final NamespacedKey botKey, starKey;
    String worldName = "duels";
    final Map<UUID, Long> ffaProt = new HashMap<>();
    final Set<UUID> ffa = new HashSet<>();
    String ffaWorld; final List<double[]> ffaSpawns = new ArrayList<>(); double[] ffaBorder;
    final List<Arena> arenas = new ArrayList<>();
    final Map<UUID, Match> matches = new HashMap<>();
    final Map<UUID, Arena> practice = new HashMap<>();
    final Map<UUID, List<UUID>> bots = new HashMap<>();
    final Map<UUID, Req> reqs = new HashMap<>();
    final Random rnd = new Random();
    static final List<String> KITS = List.of("classic", "diamond", "archer", "axe", "netherite", "mace", "nethpot", "sword");
    final Map<UUID, Integer> pops = new HashMap<>();
    static final String BOT_NAME = "§b§lYodha §7[Practice Bot]";

    DuelEngine(Core c) { core = c; snapDir = new File(c.getDataFolder(), "snaps"); snapDir.mkdirs(); botKey = new NamespacedKey(c, "dummy"); starKey = new NamespacedKey(c, "star"); }

    void init() {
        load();
        for (String n : new String[]{"lq", "bot", "duel", "accept", "deny", "leave", "stats", "ffa"}) { PluginCommand pc = core.getCommand(n); if (pc != null) pc.setExecutor(this); }
        Bukkit.getPluginManager().registerEvents(this, core);
        Bukkit.getScheduler().runTaskTimer(core, this::queueTick, 20L, 20L);
        Bukkit.getScheduler().runTaskTimer(core, this::ffaTick, 10L, 10L);
        Bukkit.getScheduler().runTaskTimer(core, () -> {
            for (World w : Bukkit.getWorlds()) for (LivingEntity m : w.getLivingEntities()) if (isBot(m)) {
                var at = m.getAttribute(org.bukkit.attribute.Attribute.MAX_HEALTH);
                if (at != null && m.getHealth() < at.getValue()) m.setHealth(at.getValue());
            }
        }, 20L, 10L);
        Bukkit.getScheduler().runTaskLater(core, () -> { for (Arena ar : ready()) cleanBarriers(ar); }, 2400L);
        Bukkit.getScheduler().runTaskLater(core, () -> {
            for (Arena ar : arenas) { World w = Bukkit.getWorld(ar.world); if (w != null) for (LivingEntity m : w.getLivingEntities()) if (isBot(m)) m.remove(); }
        }, 100L);
    }

    void load() {
        try {
            File f = new File(core.getDataFolder(), "duel-arenas.json");
            if (!f.exists()) { core.getLogger().warning("duel-arenas.json missing"); return; }
            JsonObject o = JsonParser.parseString(Files.readString(f.toPath())).getAsJsonObject();
            for (JsonElement e : o.getAsJsonArray("arenas")) {
                JsonObject j = e.getAsJsonObject(); Arena a = new Arena();
                a.name = j.get("name").getAsString(); a.world = j.get("world").getAsString(); a.a = d3(j.getAsJsonArray("a")); a.b = d3(j.getAsJsonArray("b"));
                a.ya = j.get("yawa").getAsFloat(); a.yb = j.get("yawb").getAsFloat();
                a.pp = d3(j.getAsJsonArray("player")); a.py = j.get("pyaw").getAsFloat(); for (JsonElement b : j.getAsJsonArray("bots")) a.bots.add(d3(b.getAsJsonArray()));
                if (j.has("border")) a.border = d3(j.getAsJsonArray("border"));
                arenas.add(a);
            }
            JsonObject ff = o.getAsJsonObject("ffa");
            if (ff != null) { ffaWorld = ff.get("world").getAsString(); for (JsonElement e : ff.getAsJsonArray("spawns")) ffaSpawns.add(d3(e.getAsJsonArray())); ffaBorder = d3(ff.getAsJsonArray("border")); }
            core.getLogger().info("DuelEngine: " + arenas.size() + " arenas, ffa spawns " + ffaSpawns.size());
        } catch (Exception ex) { core.getLogger().warning("DuelEngine load failed: " + ex); ex.printStackTrace(); }
    }
    List<Arena> ready() { List<Arena> r = new ArrayList<>(); for (Arena a : arenas) if (Bukkit.getWorld(a.world) != null) r.add(a); return r; }
    static double[] d3(JsonArray a) { return new double[]{a.get(0).getAsDouble(), a.get(1).getAsDouble(), a.get(2).getAsDouble()}; }
    Location loc(Arena ar, double[] d, float yaw) { return new Location(Bukkit.getWorld(ar.world), d[0], d[1], d[2], yaw, 0f); }
    boolean isBot(Entity e) { return e.getPersistentDataContainer().has(botKey, PersistentDataType.BYTE); }
    boolean busy(Player p) { return matches.containsKey(p.getUniqueId()) || practice.containsKey(p.getUniqueId()) || ffa.contains(p.getUniqueId()); }

    // ---------- snapshots
    File sf(UUID u) { return new File(snapDir, u + ".yml"); }
    void snap(Player p) {
        if (sf(p.getUniqueId()).exists()) return;
        YamlConfiguration y = new YamlConfiguration();
        y.set("inv", Base64.getEncoder().encodeToString(ItemStack.serializeItemsAsBytes(p.getInventory().getContents())));
        y.set("hp", p.getHealth()); y.set("food", p.getFoodLevel()); y.set("sat", (double) p.getSaturation());
        y.set("lvl", p.getLevel()); y.set("exp", (double) p.getExp()); y.set("gm", p.getGameMode().name());
        try { y.save(sf(p.getUniqueId())); } catch (Exception e) { core.getLogger().warning("snap save " + e); }
    }
    void restore(Player p) {
        File f = sf(p.getUniqueId());
        if (!f.exists()) return;
        try {
            YamlConfiguration y = YamlConfiguration.loadConfiguration(f);
            p.getInventory().clear();
            p.getInventory().setContents(ItemStack.deserializeItemsFromBytes(Base64.getDecoder().decode(y.getString("inv"))));
            for (var ef : p.getActivePotionEffects()) p.removePotionEffect(ef.getType());
            var at = p.getAttribute(org.bukkit.attribute.Attribute.MAX_HEALTH);
            double max = at != null ? at.getValue() : 20;
            p.setHealth(Math.min(max, Math.max(1, y.getDouble("hp", max)))); p.setFoodLevel(y.getInt("food", 20)); p.setSaturation((float) y.getDouble("sat", 5));
            p.setLevel(y.getInt("lvl")); p.setExp((float) y.getDouble("exp"));
            try { p.setGameMode(GameMode.valueOf(y.getString("gm", "SURVIVAL"))); } catch (Exception ignored) {}
            f.delete();
        } catch (Exception e) { core.getLogger().warning("snap restore " + e); }
    }
    void reset(Player p) {
        p.getInventory().clear(); p.setGameMode(GameMode.SURVIVAL);
        for (var ef : p.getActivePotionEffects()) p.removePotionEffect(ef.getType());
        var at = p.getAttribute(org.bukkit.attribute.Attribute.MAX_HEALTH);
        p.setHealth(at != null ? at.getValue() : 20); p.setFoodLevel(20); p.setSaturation(20f); p.setFireTicks(0); p.setFallDistance(0f);
        p.setLevel(0); p.setExp(0f);
    }
    void toLobby(Player p) { Location l = core.lobby(); if (l != null) tp(p, l); }

    // ---------- kits
    Enchantment en(String k) { return org.bukkit.Registry.ENCHANTMENT.get(NamespacedKey.minecraft(k)); }
    ItemStack it(String mat, int n, Object... ench) {
        Material m = Material.matchMaterial(mat); if (m == null) return null;
        ItemStack s = new ItemStack(m, n);
        for (int i = 0; i + 1 < ench.length; i += 2) { Enchantment e = en((String) ench[i]); if (e != null) s.addUnsafeEnchantment(e, (Integer) ench[i + 1]); }
        return s;
    }
    ItemStack rockets(int n) {
        ItemStack s = new ItemStack(Material.FIREWORK_ROCKET, n); var m = (org.bukkit.inventory.meta.FireworkMeta) s.getItemMeta();
        m.setPower(3); s.setItemMeta(m); return s;
    }
    void put(Player p, int slot, ItemStack s) { if (s != null) p.getInventory().setItem(slot, s); }
    void give(Player p, String kit) {
        var inv = p.getInventory(); inv.clear();
        switch (kit) {
            case "classic" -> {
                inv.setArmorContents(new ItemStack[]{it("IRON_BOOTS", 1), it("IRON_LEGGINGS", 1), it("IRON_CHESTPLATE", 1), it("IRON_HELMET", 1)});
                put(p, 0, it("IRON_SWORD", 1)); put(p, 1, it("BOW", 1)); put(p, 2, it("GOLDEN_APPLE", 4)); put(p, 3, it("COOKED_BEEF", 16)); put(p, 9, it("ARROW", 24)); inv.setItemInOffHand(it("SHIELD", 1));
            }
            case "diamond" -> {
                inv.setArmorContents(new ItemStack[]{it("DIAMOND_BOOTS", 1, "protection", 2), it("DIAMOND_LEGGINGS", 1, "protection", 2), it("DIAMOND_CHESTPLATE", 1, "protection", 2), it("DIAMOND_HELMET", 1, "protection", 2)});
                put(p, 0, it("DIAMOND_SWORD", 1, "sharpness", 2)); put(p, 1, it("BOW", 1, "power", 2)); put(p, 2, it("GOLDEN_APPLE", 8)); put(p, 3, it("ENDER_PEARL", 4)); put(p, 4, it("COOKED_BEEF", 32)); put(p, 9, it("ARROW", 32)); inv.setItemInOffHand(it("SHIELD", 1));
            }
            case "archer" -> {
                inv.setArmorContents(new ItemStack[]{it("LEATHER_BOOTS", 1), it("CHAINMAIL_LEGGINGS", 1), it("CHAINMAIL_CHESTPLATE", 1), it("LEATHER_HELMET", 1)});
                put(p, 0, it("STONE_SWORD", 1)); put(p, 1, it("BOW", 1, "power", 3, "punch", 1)); put(p, 2, it("GOLDEN_APPLE", 3)); put(p, 3, it("COOKED_BEEF", 16)); put(p, 9, it("ARROW", 64));
            }
            case "axe" -> {
                inv.setArmorContents(new ItemStack[]{it("IRON_BOOTS", 1), it("IRON_LEGGINGS", 1), it("IRON_CHESTPLATE", 1), it("IRON_HELMET", 1)});
                put(p, 0, it("DIAMOND_AXE", 1, "sharpness", 2)); put(p, 1, it("GOLDEN_APPLE", 6)); put(p, 2, it("COOKED_BEEF", 16)); inv.setItemInOffHand(it("SHIELD", 1));
            }
            case "mace" -> {
                nethArmor(p);
                put(p, 0, it("NETHERITE_SWORD", 1, "sharpness", 5, "unbreaking", 3)); put(p, 1, it("MACE", 1, "density", 5, "unbreaking", 3, "mending", 1, "wind_burst", 3));
                put(p, 2, it("WIND_CHARGE", 64)); put(p, 3, it("ENDER_PEARL", 8)); put(p, 4, it("ENCHANTED_GOLDEN_APPLE", 8)); put(p, 5, it("GOLDEN_APPLE", 16)); put(p, 6, it("COOKED_BEEF", 64)); put(p, 7, it("SHIELD", 1)); put(p, 8, it("NETHERITE_AXE", 1, "sharpness", 5)); put(p, 9, it("TOTEM_OF_UNDYING", 4));
                put(p, 10, it("NETHERITE_SPEAR", 1, "lunge", 3, "sharpness", 5, "unbreaking", 3, "mending", 1, "fire_aspect", 2, "looting", 3)); put(p, 11, it("ELYTRA", 1, "unbreaking", 3, "mending", 1)); put(p, 12, rockets(64));
                inv.setItemInOffHand(it("TOTEM_OF_UNDYING", 1));
            }
            case "nethpot" -> {
                nethArmor(p);
                put(p, 0, it("NETHERITE_SWORD", 1, "sharpness", 5, "unbreaking", 3, "fire_aspect", 2)); put(p, 1, it("ENDER_PEARL", 16)); put(p, 2, it("GOLDEN_APPLE", 16));
                for (int i = 3; i <= 5; i++) { ItemStack pt = potion("SPLASH_POTION", "strong_healing", 1); put(p, i, pt); }
                put(p, 6, potion("POTION", "strong_swiftness", 1)); put(p, 7, potion("POTION", "strong_strength", 1)); put(p, 8, it("COOKED_BEEF", 64));
                for (int i = 9; i < 27; i++) put(p, i, potion("SPLASH_POTION", "strong_healing", 1));
                inv.setItemInOffHand(it("TOTEM_OF_UNDYING", 1)); put(p, 27, it("TOTEM_OF_UNDYING", 3));
            }
            case "sword" -> {
                inv.setArmorContents(new ItemStack[]{it("DIAMOND_BOOTS", 1, "protection", 3), it("DIAMOND_LEGGINGS", 1, "protection", 3), it("DIAMOND_CHESTPLATE", 1, "protection", 3), it("DIAMOND_HELMET", 1, "protection", 3)});
                put(p, 0, it("DIAMOND_SWORD", 1, "sharpness", 4, "unbreaking", 3)); put(p, 1, it("GOLDEN_APPLE", 8)); put(p, 2, it("COOKED_BEEF", 32)); inv.setItemInOffHand(it("SHIELD", 1));
            }
            default -> netherite(p, false);
        }
    }
    void nethArmor(Player p) {
        p.getInventory().setArmorContents(new ItemStack[]{
            it("NETHERITE_BOOTS", 1, "protection", 4, "unbreaking", 3, "mending", 1, "feather_falling", 4),
            it("NETHERITE_LEGGINGS", 1, "protection", 4, "unbreaking", 3, "mending", 1),
            it("NETHERITE_CHESTPLATE", 1, "protection", 4, "unbreaking", 3, "mending", 1),
            it("NETHERITE_HELMET", 1, "protection", 4, "unbreaking", 3, "mending", 1, "respiration", 3)});
    }
    ItemStack potion(String mat, String type, int n) {
        ItemStack s = it(mat, n); if (s == null) return null;
        try {
            var pt = org.bukkit.Registry.POTION.get(NamespacedKey.minecraft(type));
            if (pt != null && s.getItemMeta() instanceof org.bukkit.inventory.meta.PotionMeta pm) { pm.setBasePotionType(pt); s.setItemMeta(pm); }
        } catch (Throwable ignored) {}
        return s;
    }
    // ---------- practice kit star
    ItemStack star() {
        ItemStack s = new ItemStack(Material.NETHER_STAR);
        var m = s.getItemMeta(); m.displayName(Component.text("§e§l★ Kit Selector §7(Right Click)"));
        m.getPersistentDataContainer().set(starKey, PersistentDataType.BYTE, (byte) 1); s.setItemMeta(m); return s;
    }
    boolean isStar(ItemStack s) { return s != null && s.getType() == Material.NETHER_STAR && s.hasItemMeta() && s.getItemMeta().getPersistentDataContainer().has(starKey, PersistentDataType.BYTE); }
    void giveKitPractice(Player p, String kit) { give(p, kit); p.getInventory().setItem(8, star()); p.sendMessage("§a§lKIT §7» §b" + kit + " §7mil gayi. Badalne ke liye §e★ star§7 pe right click."); }
    static class KitMenu implements InventoryHolder { public Inventory getInventory() { return null; } }
    void openKits(Player p) {
        Inventory inv = Bukkit.createInventory(new KitMenu(), 27, Component.text("§8Practice Kits"));
        String[] mats = {"IRON_SWORD", "DIAMOND_SWORD", "BOW", "DIAMOND_AXE", "NETHERITE_CHESTPLATE", "MACE", "SPLASH_POTION", "SHIELD"};
        for (int i = 0; i < KITS.size(); i++) {
            ItemStack s = it(mats[i], 1); var m = s.getItemMeta(); m.displayName(Component.text("§b§l" + KITS.get(i).toUpperCase())); m.lore(List.of(Component.text("§7Click = yeh kit lo")));
            m.getPersistentDataContainer().set(starKey, PersistentDataType.STRING, KITS.get(i)); s.setItemMeta(m); inv.setItem(10 + i, s);
        }
        p.openInventory(inv);
    }
    @EventHandler public void onStarUse(PlayerInteractEvent e) {
        if (e.getHand() != EquipmentSlot.HAND || !(e.getAction() == org.bukkit.event.block.Action.RIGHT_CLICK_AIR || e.getAction() == org.bukkit.event.block.Action.RIGHT_CLICK_BLOCK)) return;
        if (!isStar(e.getItem())) return;
        e.setCancelled(true);
        if (practice.containsKey(e.getPlayer().getUniqueId())) openKits(e.getPlayer()); else e.getPlayer().sendMessage("§cStar sirf practice mode me chalta hai.");
    }
    @EventHandler public void onKitClick(InventoryClickEvent e) {
        if (!(e.getWhoClicked() instanceof Player p)) return;
        if (e.getInventory().getHolder() instanceof KitMenu) {
            e.setCancelled(true);
            ItemStack c = e.getCurrentItem();
            if (c == null || !c.hasItemMeta()) return;
            String k = c.getItemMeta().getPersistentDataContainer().get(starKey, PersistentDataType.STRING);
            if (k != null && practice.containsKey(p.getUniqueId())) { p.closeInventory(); giveKitPractice(p, k); }
            return;
        }
        if (practice.containsKey(p.getUniqueId()) && (isStar(e.getCurrentItem()) || isStar(e.getCursor()))) e.setCancelled(true);
    }
    void netherite(Player p, boolean practiceExtras) {
        var inv = p.getInventory(); inv.clear();
        inv.setArmorContents(new ItemStack[]{
            it("NETHERITE_BOOTS", 1, "protection", 4, "unbreaking", 3, "mending", 1, "feather_falling", 4),
            it("NETHERITE_LEGGINGS", 1, "protection", 4, "unbreaking", 3, "mending", 1),
            it("NETHERITE_CHESTPLATE", 1, "protection", 4, "unbreaking", 3, "mending", 1),
            it("NETHERITE_HELMET", 1, "protection", 4, "unbreaking", 3, "mending", 1, "respiration", 3)});
        put(p, 0, it("NETHERITE_SWORD", 1, "sharpness", 5, "unbreaking", 3, "mending", 1, "fire_aspect", 2, "sweeping_edge", 3));
        put(p, 1, it("BOW", 1, "power", 5, "unbreaking", 3, "infinity", 1)); put(p, 2, it("GOLDEN_APPLE", 16)); put(p, 3, it("ENDER_PEARL", 16));
        put(p, 4, it("WIND_CHARGE", 64)); put(p, 5, it("COOKED_BEEF", 64));
        put(p, 6, it("MACE", 1, "density", 5, "unbreaking", 3, "mending", 1, "wind_burst", 3));
        put(p, 7, it("NETHERITE_SPEAR", 1, "lunge", 3, "sharpness", 5, "unbreaking", 3, "mending", 1, "fire_aspect", 2, "looting", 3)); put(p, 8, it("NETHERITE_AXE", 1, "sharpness", 5, "efficiency", 5, "unbreaking", 3));
        put(p, 9, it("ARROW", 64)); put(p, 10, it("TOTEM_OF_UNDYING", 4)); put(p, 11, it("SHIELD", 1, "unbreaking", 3)); put(p, 12, it("ENCHANTED_GOLDEN_APPLE", 8)); put(p, 13, it("GOLDEN_CARROT", 32));
        inv.setItemInOffHand(it("TOTEM_OF_UNDYING", 1));
    }

    // ---------- commands
    @Override public boolean onCommand(CommandSender s, Command c, String l, String[] a) {
        if (!(s instanceof Player p)) return true;
        switch (c.getName()) {
            case "lq" -> queueCmd(p, a.length > 0 ? a[0].toLowerCase() : "");
            case "bot" -> botCmd(p, a);
            case "ffa" -> ffaJoin(p);
            case "stats" -> p.sendMessage("§6§lDUEL STATS §7» " + statLine(p));
            case "leave" -> { if (!leaveAll(p, true)) p.sendMessage("§7Tum kisi duel/practice me nahi ho."); }
            case "duel" -> duelCmd(p, a);
            case "accept" -> acceptCmd(p);
            case "deny" -> { Req r = reqs.remove(p.getUniqueId()); p.sendMessage(r != null ? "§cRequest reject kar di." : "§7Koi request nahi hai."); }
        }
        return true;
    }
    boolean hubWorld(Player p) { String g = core.groupName(p.getWorld()); return "hub".equals(g); }

    // ---------- queue (kit queues + "random" queue that matches with anyone)
    static final String ANY = "random";
    int waiting(String kit) { Deque<UUID> d = core.queues.get(kit); return d == null ? 0 : (int) d.stream().filter(u -> { Player o = Bukkit.getPlayer(u); return o != null && o.isOnline(); }).count(); }
    int waitingAll() { int n = 0; for (String k : core.queues.keySet()) n += waiting(k); return n; }
    void leaveQueue(Player p, boolean msg) {
        String k = core.inQ.remove(p.getUniqueId());
        if (k != null) { Deque<UUID> d = core.queues.get(k); if (d != null) d.remove(p.getUniqueId()); }
        queuedAt.remove(p.getUniqueId());
        if (msg) p.sendMessage(k != null ? "§c§lQUEUE §7» Queue se bahar aa gaye." : "§7Tum queue me nahi ho.");
    }
    final Map<UUID, Long> queuedAt = new HashMap<>();
    /** poll the oldest valid waiting player from the given queue (null if none) */
    Player pollValid(String queue, Player self) {
        Deque<UUID> dq = core.queues.get(queue); if (dq == null) return null;
        while (!dq.isEmpty()) {
            Player o = Bukkit.getPlayer(dq.poll());
            if (o != null && o.isOnline() && o != self && !busy(o) && hubWorld(o) && queue.equals(core.inQ.get(o.getUniqueId()))) return o;
        }
        return null;
    }
    void queueCmd(Player p, String arg) {
        if (arg.isEmpty() || arg.equals("leave")) { leaveQueue(p, true); return; }
        if (arg.equals("any")) arg = ANY;
        if (!KITS.contains(arg) && !arg.equals(ANY)) { p.sendMessage("§cKit nahi mila. Kits: §f" + String.join(", ", KITS) + ", random"); return; }
        if (busy(p)) { p.sendMessage("§cPehle §f/leave §ckaro."); return; }
        if (!hubWorld(p)) { p.sendMessage("§cDuels sirf lobby se. Pehle §e/lobby"); return; }
        if (ready().isEmpty()) { p.sendMessage("§cArena maps abhi load ho rahe hain (pehli baar 2-3 min lagte hain). Thodi der baad try karo."); return; }
        if (core.inQ.containsKey(p.getUniqueId())) { p.sendMessage("§cPehle se queue me ho (§e" + core.inQ.get(p.getUniqueId()) + "§c). Bahar: §f/lq leave"); return; }
        Player other = null; String kit = arg;
        if (arg.equals(ANY)) {
            for (String k : new ArrayList<>(core.queues.keySet())) { other = pollValid(k, p); if (other != null) { kit = k.equals(ANY) ? KITS.get(rnd.nextInt(KITS.size())) : k; break; } }
        } else {
            other = pollValid(arg, p);
            if (other == null) { other = pollValid(ANY, p); }
        }
        if (other != null) { core.inQ.remove(other.getUniqueId()); queuedAt.remove(other.getUniqueId()); core.getLogger().info("[Duels] match " + p.getName() + " vs " + other.getName() + " kit=" + kit); start(other, p, kit); return; }
        core.queues.computeIfAbsent(arg, x -> new ArrayDeque<>()).add(p.getUniqueId()); core.inQ.put(p.getUniqueId(), arg); queuedAt.put(p.getUniqueId(), System.currentTimeMillis());
        core.getLogger().info("[Duels] " + p.getName() + " queued " + arg);
        p.sendMessage("§a§lQUEUE §7» Queue join: §b" + arg + "§7. Dusra player aate hi match shuru! §8(/lq leave = bahar)");
        p.playSound(p.getLocation(), Sound.BLOCK_NOTE_BLOCK_PLING, 1f, 1.5f);
        final String qk = arg;
        Bukkit.getScheduler().runTaskLater(core, () -> { if (p.isOnline() && qk.equals(core.inQ.get(p.getUniqueId()))) p.sendMessage("§e§lQUEUE §7» Abhi koi aur queue me nahi hai. Tab tak §c/bot §7se Yodha practice bot ke saath practice karo, ya dost ko bolo §f/lq " + qk); }, 300L);
    }
    void queueTick() {
        long now = System.currentTimeMillis();
        for (UUID u : new ArrayList<>(core.inQ.keySet())) {
            Player p = Bukkit.getPlayer(u);
            if (p == null || !p.isOnline() || busy(p)) { core.inQ.remove(u); queuedAt.remove(u); continue; }
            long sec = (now - queuedAt.getOrDefault(u, now)) / 1000;
            p.sendActionBar(Component.text("§b§lQUEUE §7" + core.inQ.get(u) + " §8| §f" + (sec / 60) + ":" + String.format("%02d", sec % 60) + " §8| §7Queue me: §f" + waitingAll() + " §8| §c/lq leave"));
        }
    }
    // ---------- stats
    File statsFile() { return new File(core.getDataFolder(), "duel-stats.yml"); }
    YamlConfiguration stats;
    void stat(UUID u, boolean win) {
        try {
            if (stats == null) stats = YamlConfiguration.loadConfiguration(statsFile());
            String b = u.toString();
            int w = stats.getInt(b + ".w"), l = stats.getInt(b + ".l"), st = stats.getInt(b + ".streak"), best = stats.getInt(b + ".best");
            if (win) { w++; st++; best = Math.max(best, st); } else { l++; st = 0; }
            stats.set(b + ".w", w); stats.set(b + ".l", l); stats.set(b + ".streak", st); stats.set(b + ".best", best); stats.save(statsFile());
        } catch (Exception ex) { core.getLogger().warning("stats " + ex); }
    }
    String statLine(Player p) {
        if (stats == null) stats = YamlConfiguration.loadConfiguration(statsFile());
        String b = p.getUniqueId().toString(); int w = stats.getInt(b + ".w"), l = stats.getInt(b + ".l");
        return "§aWins: §f" + w + " §8| §cLosses: §f" + l + " §8| §eW/L: §f" + (l == 0 ? w : String.format("%.2f", (double) w / l)) + " §8| §6Streak: §f" + stats.getInt(b + ".streak") + " §8(best " + stats.getInt(b + ".best") + ")";
    }
    /** safe teleport: async with chunk load, logs if it fails */
    void tp(Player p, Location l) {
        if (l == null || l.getWorld() == null) { core.getLogger().warning("[Duels] tp to null/unloaded world for " + p.getName()); return; }
        p.teleportAsync(l).thenAccept(ok -> { if (!ok) core.getLogger().warning("[Duels] teleport failed for " + p.getName() + " -> " + l); });
    }
    void duelCmd(Player p, String[] a) {
        if (a.length == 0) { p.sendMessage("§e/duel <player> [kit]  §7| §e/lq <kit> §7(queue)"); return; }
        Player t = Bukkit.getPlayerExact(a[0]);
        if (t == null || t == p) { p.sendMessage("§cPlayer online nahi hai."); return; }
        String kit = a.length > 1 ? a[1].toLowerCase() : "netherite";
        if (!KITS.contains(kit)) { p.sendMessage("§cKit: §f" + String.join(", ", KITS)); return; }
        if (busy(p) || busy(t) || !hubWorld(p) || !hubWorld(t)) { p.sendMessage("§cDono players lobby me aur free hone chahiye."); return; }
        Req r = new Req(); r.from = p.getUniqueId(); r.kit = kit; r.exp = System.currentTimeMillis() + 60000; reqs.put(t.getUniqueId(), r);
        p.sendMessage("§aDuel request bhej di: §f" + t.getName() + " §7(" + kit + ")");
        t.sendMessage("§e" + p.getName() + " §7ne tumhe duel ke liye bulaya (§b" + kit + "§7). §a/accept §7ya §c/deny §7(60s)");
    }
    void acceptCmd(Player p) {
        Req r = reqs.remove(p.getUniqueId());
        if (r == null || r.exp < System.currentTimeMillis()) { p.sendMessage("§cKoi valid request nahi hai."); return; }
        Player f = Bukkit.getPlayer(r.from);
        if (f == null || busy(f) || busy(p) || !hubWorld(f) || !hubWorld(p)) { p.sendMessage("§cMatch start nahi ho sakta."); return; }
        if (ready().isEmpty()) { p.sendMessage("§cArena maps abhi load ho rahe hain, thodi der baad try karo."); return; }
        start(f, p, r.kit);
    }

    // ---------- match
    Arena freeArena() {
        List<Arena> rd = ready(); List<Arena> fr = new ArrayList<>(); for (Arena a : rd) if (!a.used) fr.add(a);
        if (fr.isEmpty()) fr = rd;
        return fr.get(rnd.nextInt(fr.size()));
    }
    void start(Player p1, Player p2, String kit) {
        Arena ar = freeArena(); ar.used = true;
        Match m = new Match(); m.p1 = p1; m.p2 = p2; m.ar = ar; m.kit = kit;
        matches.put(p1.getUniqueId(), m); matches.put(p2.getUniqueId(), m);
        for (Player p : new Player[]{p1, p2}) { snap(p); core.inQ.remove(p.getUniqueId()); }
        p1.sendMessage("§a§lMATCH MIL GAYA! §7vs §f" + p2.getName() + " §7(" + kit + ", arena " + ar.name + ")");
        p2.sendMessage("§a§lMATCH MIL GAYA! §7vs §f" + p1.getName() + " §7(" + kit + ", arena " + ar.name + ")");
        Bukkit.getScheduler().runTaskLater(core, () -> beginRound(m), 20L);
    }
    void beginRound(Match m) {
        Player p1 = m.p1, p2 = m.p2; Arena ar = m.ar;
        if (m.ending || !matches.containsKey(p1.getUniqueId()) || !p1.isOnline() || !p2.isOnline()) return;
        m.live = false; cleanBarriers(ar);
        for (Player p : new Player[]{p1, p2}) { if (p.isDead()) p.spigot().respawn(); }
        reset(p1); reset(p2); give(p1, m.kit); give(p2, m.kit);
        tp(p1, loc(ar, ar.a, ar.ya)); tp(p2, loc(ar, ar.b, ar.yb));
        final int[] n = {m.round == 1 ? 5 : 3};
        final String sub = "§7Round §f" + m.round + "§7/" + Match.MAX + " §8| §a" + m.s1 + " §7- §c" + m.s2;
        m.task = Bukkit.getScheduler().runTaskTimer(core, () -> {
            if (m.ending) { if (m.task != null) m.task.cancel(); return; }
            if (n[0] > 0) { for (Player p : new Player[]{p1, p2}) p.sendTitle("§e" + n[0], sub, 0, 25, 0); n[0]--; }
            else { m.live = true; for (Player p : new Player[]{p1, p2}) p.sendTitle("§a§lFIGHT!", "§7Round " + m.round + "/" + Match.MAX, 0, 30, 10); m.task.cancel(); }
        }, 10L, 20L);
    }
    final Set<String> barrierDone = new HashSet<>();
    /** removes invisible barrier blocks around both spawn points (budgeted over ticks). */
    void cleanBarriers(Arena ar) {
        World w = Bukkit.getWorld(ar.world); if (w == null || !barrierDone.add(ar.world + "/" + ar.name)) return;
        final int R = 36, H = 34, W = 2 * R + 1; final long per = (long) W * W * H; final long total = per * 2;
        new org.bukkit.scheduler.BukkitRunnable() { long i = 0; int removed = 0;
            public void run() {
                long end = Math.min(total, i + 14000);
                for (; i < end; i++) {
                    double[] c = i < per ? ar.a : ar.b; long k = i % per;
                    int dx = (int) (k % W) - R, dz = (int) ((k / W) % W) - R, dy = (int) (k / ((long) W * W)) - 10;
                    int y = (int) c[1] + dy; if (y < w.getMinHeight() || y >= w.getMaxHeight()) continue;
                    var b = w.getBlockAt((int) Math.floor(c[0]) + dx, y, (int) Math.floor(c[2]) + dz);
                    if (b.getType() == Material.BARRIER) { b.setType(Material.AIR, false); removed++; }
                }
                if (i >= total) { core.getLogger().info("[Duels] barriers removed in " + ar.name + ": " + removed); cancel(); }
            }
        }.runTaskTimer(core, 1L, 1L);
    }
    boolean hasTotem(Player p) {
        return p.getInventory().getItemInMainHand().getType() == Material.TOTEM_OF_UNDYING || p.getInventory().getItemInOffHand().getType() == Material.TOTEM_OF_UNDYING;
    }
    /** one player lost a round: lightning on the loser, inventory emptied, next round or end of match. */
    void roundKill(Match m, Player loser) {
        if (m.ending || !m.live) return; m.live = false;
        Player w = other(m, loser);
        if (w.getUniqueId().equals(m.p1.getUniqueId())) m.s1++; else m.s2++;
        Location l = loser.getLocation();
        if (l.getWorld() != null) { l.getWorld().strikeLightningEffect(l); l.getWorld().playSound(l, Sound.ENTITY_LIGHTNING_BOLT_THUNDER, 1f, 1f); }
        var inv = loser.getInventory(); inv.clear(); inv.setArmorContents(new ItemStack[4]); inv.setItemInOffHand(null);
        var at = loser.getAttribute(org.bukkit.attribute.Attribute.MAX_HEALTH);
        if (!loser.isDead()) loser.setHealth(at != null ? at.getValue() : 20);
        for (Player p : new Player[]{m.p1, m.p2}) if (p.isOnline()) {
            boolean won = p == w;
            p.sendTitle(won ? "§a§lROUND JEET!" : "§c§lROUND HAAR", "§a" + m.s1 + " §7- §c" + m.s2 + " §8(" + m.round + "/" + Match.MAX + ")", 0, 40, 10);
        }
        if (m.round >= Match.MAX) {
            m.complete = true; Player win = m.s1 > m.s2 ? m.p1 : m.p2;
            end(m, win, "§7Final score §a" + m.s1 + " §7- §c" + m.s2); return;
        }
        m.round++;
        Bukkit.getScheduler().runTaskLater(core, () -> beginRound(m), 60L);
    }

    // ---------- rematch
    final Map<UUID, Object[]> last = new HashMap<>();   // player -> {opponent uuid, kit, expiry}
    NamespacedKey rematchKey() { return new NamespacedKey(core, "rematch"); }
    void giveRematch(Player p, Player opp, String kit) {
        last.put(p.getUniqueId(), new Object[]{opp.getUniqueId(), kit, System.currentTimeMillis() + 120000});
        ItemStack st = new ItemStack(Material.NETHER_STAR); var im = st.getItemMeta();
        im.displayName(Component.text("§a§lREMATCH §7(right-click)")); im.getPersistentDataContainer().set(rematchKey(), org.bukkit.persistence.PersistentDataType.STRING, "1");
        st.setItemMeta(im); p.getInventory().addItem(st);
        p.sendMessage("§a§lREMATCH §7- §f" + opp.getName() + " §7ke saath dobara khelne ke liye Nether Star pe right-click karo (2 min).");
    }
    @EventHandler public void onRematchUse(PlayerInteractEvent e) {
        if (e.getHand() != EquipmentSlot.HAND || (e.getAction() != Action.RIGHT_CLICK_AIR && e.getAction() != Action.RIGHT_CLICK_BLOCK)) return;
        ItemStack st = e.getItem(); if (st == null || !st.hasItemMeta() || !st.getItemMeta().getPersistentDataContainer().has(rematchKey())) return;
        e.setCancelled(true); Player p = e.getPlayer();
        Object[] d = last.get(p.getUniqueId());
        if (d == null || (long) d[2] < System.currentTimeMillis()) { p.sendMessage("§cRematch ka time khatam."); st.setAmount(0); return; }
        Player t = Bukkit.getPlayer((UUID) d[0]); String kit = (String) d[1];
        if (t == null || !t.isOnline()) { p.sendMessage("§cOpponent online nahi hai."); return; }
        if (busy(p) || busy(t) || !hubWorld(p) || !hubWorld(t)) { p.sendMessage("§cDono players lobby me aur free hone chahiye."); return; }
        Req in = reqs.get(p.getUniqueId());
        if (in != null && in.from.equals(t.getUniqueId()) && in.exp > System.currentTimeMillis()) { acceptCmd(p); return; }
        Req r = new Req(); r.from = p.getUniqueId(); r.kit = kit; r.exp = System.currentTimeMillis() + 60000; reqs.put(t.getUniqueId(), r);
        p.sendMessage("§aRematch request bhej di: §f" + t.getName());
        t.showTitle(net.kyori.adventure.title.Title.title(Component.text("§e§lREMATCH?"), Component.text("§f" + p.getName() + " §7dobara khelna chahta hai"), net.kyori.adventure.title.Title.Times.times(java.time.Duration.ofMillis(200), java.time.Duration.ofSeconds(4), java.time.Duration.ofMillis(500))));
        t.playSound(t.getLocation(), Sound.BLOCK_NOTE_BLOCK_PLING, 1f, 1.6f);
        t.sendMessage(Component.text("§e" + p.getName() + " §7ne rematch maanga hai  ").append(Component.text("§a§l[ACCEPT]").clickEvent(net.kyori.adventure.text.event.ClickEvent.runCommand("/accept"))).append(Component.text("  ")).append(Component.text("§c§l[DENY]").clickEvent(net.kyori.adventure.text.event.ClickEvent.runCommand("/deny"))));
    }
    void end(Match m, Player winner, String why) {
        if (m.ending) return; m.ending = true; m.live = false;
        if (m.task != null) m.task.cancel();
        for (Player p : new Player[]{m.p1, m.p2}) if (p != null && p.isOnline()) {
            boolean w = p == winner; stat(p.getUniqueId(), w);
            p.sendTitle(w ? "§a§lVICTORY!" : "§c§lDEFEAT", why, 0, 50, 10);
            p.sendMessage((w ? "§a§lJEET GAYE! " : "§c§lHAAR GAYE. ") + "§7Winner: §f" + (winner != null ? winner.getName() : "-"));
        }
        Bukkit.getScheduler().runTaskLater(core, () -> {
            for (Player p : new Player[]{m.p1, m.p2}) if (p != null) {
                matches.remove(p.getUniqueId());
                if (p.isOnline()) { reset(p); restore(p); toLobby(p); }
            }
            m.ar.used = false;
            if (m.complete && m.p1.isOnline() && m.p2.isOnline()) Bukkit.getScheduler().runTaskLater(core, () -> { giveRematch(m.p1, m.p2, m.kit); giveRematch(m.p2, m.p1, m.kit); }, 20L);
        }, 60L);
    }
    Player other(Match m, Player p) { return m.p1.getUniqueId().equals(p.getUniqueId()) ? m.p2 : m.p1; }

    boolean leaveAll(Player p, boolean msg) {
        boolean any = false;
        Match m = matches.get(p.getUniqueId());
        if (m != null) { any = true; if (!m.ending) end(m, other(m, p), "Opponent ne leave kiya"); }
        if (practice.containsKey(p.getUniqueId())) { any = true; clearBots(p); practice.remove(p.getUniqueId()); reset(p); restore(p); toLobby(p); }
        if (ffa.remove(p.getUniqueId())) { any = true; reset(p); restore(p); toLobby(p); }
        if (core.inQ.containsKey(p.getUniqueId())) { leaveQueue(p, false); any = true; }
        if (any && msg) p.sendMessage("§aBahar aa gaye.");
        return any;
    }

    // ---------- FFA (universal arena, everyone netherite)
    double[] ffaSpawn() { return ffaSpawns.get(rnd.nextInt(ffaSpawns.size())); }
    void ffaJoin(Player p) {
        World w = ffaWorld == null ? null : Bukkit.getWorld(ffaWorld);
        if (w == null || ffaSpawns.isEmpty()) { p.sendMessage("§cFFA map abhi load ho raha hai (pehli baar 2-3 min). Thodi der baad try karo."); return; }
        if (busy(p)) { p.sendMessage("§cPehle §f/leave §ckaro."); return; }
        if (!hubWorld(p)) { p.sendMessage("§cPehle §e/lobby §cjao."); return; }
        leaveQueue(p, false);
        snap(p); reset(p); give(p, "netherite"); ffa.add(p.getUniqueId());
        double[] sp = ffaSpawn(); tp(p, new Location(w, sp[0], sp[1], sp[2], rnd.nextInt(360), 0f));
        ffaProt.put(p.getUniqueId(), System.currentTimeMillis() + 4000);
        p.sendMessage("§6§lFFA §7» Universal arena me aa gaye! Sab players netherite kit ke saath. Kill karo = health refill. Bahar: §f/leave");
    }
    void ffaDeath(Player p, Player killer) {
        double[] sp = ffaSpawn(); World w = Bukkit.getWorld(ffaWorld);
        reset(p); give(p, "netherite");
        p.setHealth(p.getAttribute(org.bukkit.attribute.Attribute.MAX_HEALTH).getValue()); p.setFallDistance(0f);
        if (w != null) tp(p, new Location(w, sp[0], sp[1], sp[2], rnd.nextInt(360), 0f));
        ffaProt.put(p.getUniqueId(), System.currentTimeMillis() + 3000);
        String msg = killer != null ? "§6FFA §7» §e" + killer.getName() + " §7ne §c" + p.getName() + " §7ko maara" : "§6FFA §7» §c" + p.getName() + " §7mar gaya";
        for (UUID u : ffa) { Player o = Bukkit.getPlayer(u); if (o != null) o.sendMessage(msg); }
        if (killer != null && ffa.contains(killer.getUniqueId())) {
            killer.setHealth(killer.getAttribute(org.bukkit.attribute.Attribute.MAX_HEALTH).getValue()); killer.setFoodLevel(20);
            killer.addPotionEffect(new org.bukkit.potion.PotionEffect(org.bukkit.potion.PotionEffectType.ABSORPTION, 200, 1)); stat(killer.getUniqueId(), true); stat(p.getUniqueId(), false);
        }
    }
    void ffaTick() {
        for (UUID u : new ArrayList<>(ffa)) { Player p = Bukkit.getPlayer(u); if (p == null || !p.isOnline()) { ffa.remove(u); continue; }
            if (p.getLocation().getY() < 5) ffaDeath(p, null); }
    }

    // ---------- practice
    void botCmd(Player p, String[] a) {
        if (a.length > 0 && a[0].equalsIgnoreCase("clear")) { clearBots(p); p.sendMessage("§aDummies hata diye."); return; }
        if (matches.containsKey(p.getUniqueId())) { p.sendMessage("§cMatch ke beech me nahi."); return; }
        int n = 1; try { if (a.length > 0) n = Math.max(1, Math.min(5, Integer.parseInt(a[0]))); } catch (Exception ignored) {}
        if (!practice.containsKey(p.getUniqueId())) {
            if (!hubWorld(p)) { p.sendMessage("§cPehle §e/lobby §cjao."); return; }
            if (ready().isEmpty()) { p.sendMessage("§cArena maps abhi load ho rahe hain, thodi der baad try karo."); return; }
            List<Arena> pa = ready();
            Arena ar = pa.get(rnd.nextInt(pa.size()));
            snap(p); reset(p); give(p, "netherite"); p.getInventory().setItem(8, star());
            practice.put(p.getUniqueId(), ar); tp(p, loc(ar, ar.pp, ar.py));
            p.sendMessage("§a§lPRACTICE §7» Random arena me aa gaye (§f" + ar.name + "§7). Netherite kit mil gayi. §e★ Nether Star §7se kit badlo.");
            p.sendMessage("§7Bahar jaane ke liye §f/leave §7ya §f/lobby");
        }
        Arena ar = practice.get(p.getUniqueId());
        List<UUID> mine = bots.computeIfAbsent(p.getUniqueId(), x -> new ArrayList<>());
        int cur = mine.size(), add = Math.min(n, 6 - cur);
        for (int i = 0; i < add; i++) {
            double[] d = ar.bots.get((cur + i) % ar.bots.size());
            Location bl = loc(ar, d, 0f);
            bl.setYaw((float) Math.toDegrees(Math.atan2(-(p.getLocation().getX() - bl.getX()), p.getLocation().getZ() - bl.getZ())));
            Mannequin mq = bl.getWorld().spawn(bl, Mannequin.class, m -> {
                m.getPersistentDataContainer().set(botKey, PersistentDataType.BYTE, (byte) 1);
                m.setPersistent(false); m.setRemoveWhenFarAway(false); m.setCanPickupItems(false);
                m.customName(Component.text(BOT_NAME)); m.setCustomNameVisible(true);
                try { m.setImmovable(false); } catch (Throwable ignored) {}
                var at = m.getAttribute(org.bukkit.attribute.Attribute.MAX_HEALTH); if (at != null) { at.setBaseValue(40); m.setHealth(40); }
                var eq = m.getEquipment();
                eq.setHelmet(it("NETHERITE_HELMET", 1)); eq.setChestplate(it("NETHERITE_CHESTPLATE", 1)); eq.setLeggings(it("NETHERITE_LEGGINGS", 1)); eq.setBoots(it("NETHERITE_BOOTS", 1));
                eq.setItemInMainHand(it("NETHERITE_SWORD", 1, "sharpness", 5)); eq.setItemInOffHand(it("TOTEM_OF_UNDYING", 1));
            });
            mine.add(mq.getUniqueId());
        }
        p.sendMessage("§a" + (cur + add) + " Yodha practice bot(s) khade hain. §7(/bot 3 = aur bulao, /bot clear = hatao)");
    }
    void clearBots(Player p) {
        List<UUID> l = bots.remove(p.getUniqueId());
        if (l != null) for (UUID u : l) { Entity e = Bukkit.getEntity(u); if (e != null) e.remove(); }
    }

    // ---------- events
    @EventHandler(priority = EventPriority.HIGHEST) public void onDamage(EntityDamageEvent e) {
        Entity en = e.getEntity();
        if (isBot(en)) {
            if (en instanceof LivingEntity le && e.getFinalDamage() >= le.getHealth()) {
                e.setDamage(0.001);
                le.getWorld().spawnParticle(Particle.TOTEM_OF_UNDYING, le.getLocation().add(0, 1, 0), 40, 0.4, 0.8, 0.4, 0.3);
                le.getWorld().playSound(le.getLocation(), Sound.ITEM_TOTEM_USE, 1f, 1f);
                if (e instanceof EntityDamageByEntityEvent be && be.getDamager() instanceof Player dp) {
                    int n = pops.merge(dp.getUniqueId(), 1, Integer::sum);
                    dp.sendActionBar(Component.text("§6Yodha ka totem pop! §7(" + n + ")"));
                }
            }
            return;
        }
        if (!(en instanceof Player p)) return;
        if (ffa.contains(p.getUniqueId())) {
            if (ffaProt.getOrDefault(p.getUniqueId(), 0L) > System.currentTimeMillis()) { e.setCancelled(true); return; }
            Player killer = null;
            if (e instanceof EntityDamageByEntityEvent be) { Entity d = be.getDamager(); if (d instanceof Projectile pr && pr.getShooter() instanceof Entity sh) d = sh; if (d instanceof Player dp && ffa.contains(dp.getUniqueId()) && dp != p) killer = dp; else if (d instanceof Player) { e.setCancelled(true); return; } }
            if (e.getFinalDamage() >= p.getHealth() + p.getAbsorptionAmount() && !hasTotem(p)) { e.setCancelled(true); ffaDeath(p, killer); }
            return;
        }
        Match m = matches.get(p.getUniqueId());
        if (m != null) {
            if (!m.live || m.ending) { e.setCancelled(true); return; }
            if (e instanceof EntityDamageByEntityEvent be) {
                Entity d = be.getDamager(); if (d instanceof Projectile pr && pr.getShooter() instanceof Entity sh) d = sh;
                if (!(d instanceof Player dp) || !other(m, p).getUniqueId().equals(dp.getUniqueId())) { e.setCancelled(true); return; }
            }
            double hp = p.getHealth() + p.getAbsorptionAmount();
            if (e.getFinalDamage() >= hp && !hasTotem(p)) { e.setCancelled(true); roundKill(m, p); }
            return;
        }
        Arena ar = practice.get(p.getUniqueId());
        if (ar != null) {
            if (e instanceof EntityDamageByEntityEvent be && !(be.getDamager() instanceof Player)) { }
            if (e.getFinalDamage() >= p.getHealth() + p.getAbsorptionAmount() && !hasTotem(p)) {
                e.setCancelled(true); p.setHealth(p.getAttribute(org.bukkit.attribute.Attribute.MAX_HEALTH).getValue()); p.setFallDistance(0f);
                tp(p, loc(ar, ar.pp, ar.py));
            }
        }
    }
    @EventHandler public void onPvpDummy(EntityDamageByEntityEvent e) {
        // players cannot hurt each other in practice
        if (e.getEntity() instanceof Player v && practice.containsKey(v.getUniqueId()) && e.getDamager() instanceof Player) e.setCancelled(true);
    }
    @EventHandler public void onDeath(PlayerDeathEvent e) {
        Player p = e.getEntity(); Match m = matches.get(p.getUniqueId());
        if (m == null && !practice.containsKey(p.getUniqueId())) return;
        e.setKeepInventory(true); e.getDrops().clear(); e.setKeepLevel(true); e.setDroppedExp(0);
        if (m != null && !m.ending) roundKill(m, p);
    }
    @EventHandler public void onRespawn(PlayerRespawnEvent e) {
        Player p = e.getPlayer();
        if (matches.containsKey(p.getUniqueId()) || practice.containsKey(p.getUniqueId()) || sf(p.getUniqueId()).exists()) {
            Location l = core.lobby(); if (l != null) e.setRespawnLocation(l);
            Bukkit.getScheduler().runTaskLater(core, () -> { if (!matches.containsKey(p.getUniqueId())) { leaveAll(p, false); restore(p); } }, 5L);
        }
    }
    @EventHandler public void onQuit(PlayerQuitEvent e) { Player p = e.getPlayer(); leaveAllQuiet(p); }
    void leaveAllQuiet(Player p) {
        if (ffa.remove(p.getUniqueId())) { reset(p); restore(p); }
        Match m = matches.get(p.getUniqueId());
        if (m != null && !m.ending) { Player o = other(m, p); end(m, o, "Opponent disconnect"); }
        if (practice.containsKey(p.getUniqueId())) { clearBots(p); practice.remove(p.getUniqueId()); reset(p); restore(p); }
        String k = core.inQ.remove(p.getUniqueId()); if (k != null) core.queues.getOrDefault(k, new ArrayDeque<>()).remove(p.getUniqueId());
    }
    @EventHandler public void onJoin(PlayerJoinEvent e) {
        Player p = e.getPlayer();
        Bukkit.getScheduler().runTaskLater(core, () -> {
            if (p.isOnline() && sf(p.getUniqueId()).exists() && !busy(p)) { reset(p); restore(p); toLobby(p); }
        }, 10L);
    }
    @EventHandler(ignoreCancelled = true) public void onMove(PlayerMoveEvent e) {
        Match m = matches.get(e.getPlayer().getUniqueId());
        if (m != null && !m.live && !m.ending && e.getTo() != null && (e.getFrom().getX() != e.getTo().getX() || e.getFrom().getZ() != e.getTo().getZ())) {
            Location t = e.getFrom().clone(); t.setYaw(e.getTo().getYaw()); t.setPitch(e.getTo().getPitch()); e.setTo(t);
        }
    }
    @EventHandler public void onBreak(BlockBreakEvent e) { if (busy(e.getPlayer())) e.setCancelled(true); }
    @EventHandler public void onPlace(BlockPlaceEvent e) { if (busy(e.getPlayer())) e.setCancelled(true); }
    @EventHandler public void onDrop(PlayerDropItemEvent e) { if (busy(e.getPlayer())) e.setCancelled(true); }
    @EventHandler public void onFood(FoodLevelChangeEvent e) { if (e.getEntity() instanceof Player p && busy(p)) e.setCancelled(true); }
    @EventHandler public void onCmd(PlayerCommandPreprocessEvent e) {
        Player p = e.getPlayer(); if (!busy(p) || p.isOp()) return;
        String c = e.getMessage().substring(1).split(" ")[0].toLowerCase();
        if (!List.of("leave", "lobby", "hub", "l", "bot", "bots", "practice", "msg", "r", "tell").contains(c)) { e.setCancelled(true); p.sendMessage("§cMatch/practice me sirf §f/leave §cchalta hai."); }
        else if (List.of("lobby", "hub", "l").contains(c)) { e.setCancelled(true); leaveAll(p, true); }
    }
    void shutdown() { for (UUID u : new ArrayList<>(practice.keySet())) { Player p = Bukkit.getPlayer(u); if (p != null) { clearBots(p); reset(p); restore(p); } } for (Match m : new HashSet<>(matches.values())) for (Player p : new Player[]{m.p1, m.p2}) if (p != null && p.isOnline()) { reset(p); restore(p); } }
}
