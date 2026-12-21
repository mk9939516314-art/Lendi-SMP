package lendi;

import org.bukkit.*;
import org.bukkit.entity.Player;
import org.bukkit.event.*;
import org.bukkit.event.block.BlockBreakEvent;
import org.bukkit.event.player.*;
import org.bukkit.inventory.ItemStack;
import org.bukkit.inventory.PlayerInventory;
import org.bukkit.inventory.meta.ItemMeta;

import java.util.*;

/** Hypixel-style BedWars helpers on top of Screaming BedWars: full armor sets on purchase, starter wooden sword, bed-break fallback. */
public class BwFx implements Listener {
    private final Core core; private final Set<String> worlds = new HashSet<>();
    private final Map<UUID, Integer> tier = new HashMap<>();        // 1 chain, 2 iron, 3 diamond (permanent, re-applied after death)
    private final Map<UUID, Location> spawn = new HashMap<>();
    static final double[][] BEDS = {{34, -45}, {-38, -45}, {-36, 41}, {36, 41}, {0, 77}, {-2, -82}};
    static final int BED_Y = 73, GAME_MAX_Y = 130;
    BwFx(Core c) { core = c; }

    void init() {
        worlds.addAll(core.getConfig().getStringList("bedwars-worlds"));
        Bukkit.getPluginManager().registerEvents(this, core);
        Bukkit.getScheduler().runTaskTimer(core, this::tick, 40L, 10L);
        core.getLogger().info("BwFx worlds=" + worlds);
    }

    private boolean inGame(Player p) {
        return worlds.contains(p.getWorld().getName()) && p.getGameMode() == GameMode.SURVIVAL && p.getLocation().getY() < GAME_MAX_Y && !p.isDead();
    }
    private static int tierOf(Material m) {
        String n = m.name();
        if (n.startsWith("CHAINMAIL_")) return 1; if (n.startsWith("IRON_")) return 2; if (n.startsWith("DIAMOND_")) return 3; return 0;
    }
    private static Material[] set(int t) {
        return switch (t) { case 1 -> new Material[]{Material.CHAINMAIL_LEGGINGS, Material.CHAINMAIL_BOOTS};
            case 2 -> new Material[]{Material.IRON_LEGGINGS, Material.IRON_BOOTS};
            default -> new Material[]{Material.DIAMOND_LEGGINGS, Material.DIAMOND_BOOTS}; };
    }
    private static ItemStack perm(Material m) { ItemStack s = new ItemStack(m); ItemMeta im = s.getItemMeta(); im.setUnbreakable(true); s.setItemMeta(im); return s; }

    private void tick() {
        for (Player p : Bukkit.getOnlinePlayers()) {
            if (!worlds.contains(p.getWorld().getName())) continue;
            if (!inGame(p)) { if (p.getLocation().getY() >= GAME_MAX_Y) { tier.remove(p.getUniqueId()); spawn.remove(p.getUniqueId()); } continue; }
            spawn.putIfAbsent(p.getUniqueId(), p.getLocation().clone());
            PlayerInventory inv = p.getInventory();
            int cur = tier.getOrDefault(p.getUniqueId(), 0);
            // purchased boots (any loose boots tier>=1) => whole permanent set
            ItemStack[] c = inv.getStorageContents();
            for (int i = 0; i < c.length; i++) {
                ItemStack s = c[i]; if (s == null) continue;
                if (s.getType().name().endsWith("_BOOTS") && tierOf(s.getType()) > 0) { cur = Math.max(cur, tierOf(s.getType())); inv.setItem(i, null); }
            }
            if (cur > 0) {
                tier.put(p.getUniqueId(), cur);
                Material[] st = set(cur); ItemStack l = inv.getLeggings(), b = inv.getBoots();
                if (l == null || tierOf(l.getType()) < cur) inv.setLeggings(perm(st[0]));
                if (b == null || tierOf(b.getType()) < cur) { inv.setBoots(perm(st[1])); p.playSound(p.getLocation(), Sound.ITEM_ARMOR_EQUIP_IRON, 1f, 1f); }
            }
            // wooden sword only when no better sword (Hypixel)
            boolean hasOther = false, hasWood = false, hasAny = inv.getItemInOffHand().getType().name().endsWith("_SWORD");
            for (ItemStack s : inv.getStorageContents()) { if (s == null) continue; String n = s.getType().name();
                if (n.equals("WOODEN_SWORD")) { hasWood = true; hasAny = true; } else if (n.endsWith("_SWORD")) { hasOther = true; hasAny = true; } }
            if (hasOther && hasWood) inv.remove(Material.WOODEN_SWORD);
            else if (!hasAny) { ItemStack w = new ItemStack(Material.WOODEN_SWORD); ItemMeta im = w.getItemMeta(); im.setUnbreakable(true); w.setItemMeta(im); inv.addItem(w); }
        }
    }

    @EventHandler public void onWorld(PlayerChangedWorldEvent e) { tier.remove(e.getPlayer().getUniqueId()); spawn.remove(e.getPlayer().getUniqueId()); }
    @EventHandler public void onQuit(PlayerQuitEvent e) { tier.remove(e.getPlayer().getUniqueId()); spawn.remove(e.getPlayer().getUniqueId()); }

    // ---- bed break: diagnostics + fallback if the BedWars plugin refused to break an ENEMY bed
    @EventHandler(priority = EventPriority.HIGHEST)
    public void onBed(BlockBreakEvent e) {
        Player p = e.getPlayer(); var b = e.getBlock();
        if (!worlds.contains(b.getWorld().getName()) || !b.getType().name().endsWith("_BED")) return;
        double[] near = null; double nd = 1e9;
        for (double[] bd : BEDS) { double d = Math.hypot(b.getX() - bd[0], b.getZ() - bd[1]); if (d < nd) { nd = d; near = bd; } }
        core.getLogger().info("[BwFx] bed break by " + p.getName() + " at " + b.getX() + "," + b.getY() + "," + b.getZ() + " cancelled=" + e.isCancelled() + " nearestBed=" + nd);
        if (!e.isCancelled() || near == null || nd > 3.5 || p.getGameMode() != GameMode.SURVIVAL || p.getLocation().getY() >= GAME_MAX_Y) return;
        Location sp = spawn.get(p.getUniqueId());
        if (sp != null && Math.hypot(sp.getX() - near[0], sp.getZ() - near[1]) < 14) return;     // own bed
        e.setCancelled(false); e.setDropItems(false);
        for (Player q : b.getWorld().getPlayers()) {
            q.playSound(q.getLocation(), Sound.ENTITY_ENDER_DRAGON_GROWL, 1f, 1f);
            q.sendMessage("§c§lBED DESTRUCTION §7> §fEk team ka bed §e" + p.getName() + " §fne tod diya!");
        }
    }
}
