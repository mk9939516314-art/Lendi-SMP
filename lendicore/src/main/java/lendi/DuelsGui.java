package lendi;

import net.kyori.adventure.text.Component;
import org.bukkit.*;
import org.bukkit.command.*;
import org.bukkit.entity.Player;
import org.bukkit.event.*;
import org.bukkit.event.inventory.InventoryClickEvent;
import org.bukkit.event.inventory.InventoryDragEvent;
import org.bukkit.inventory.Inventory;
import org.bukkit.inventory.InventoryHolder;
import org.bukkit.inventory.ItemStack;
import org.bukkit.inventory.meta.ItemMeta;
import org.bukkit.inventory.meta.SkullMeta;
import org.bukkit.persistence.PersistentDataType;

import java.util.*;

/** Own duel menus (no DeluxeMenus / no console indirection): every click calls the engine directly. */
public class DuelsGui implements Listener, CommandExecutor {
    static class H implements InventoryHolder { final String id; H(String id) { this.id = id; } public Inventory getInventory() { return null; } }
    final Core core; final DuelEngine e; final NamespacedKey act;
    static final String[] KIT_MATS = {"IRON_SWORD", "DIAMOND_SWORD", "BOW", "DIAMOND_AXE", "NETHERITE_CHESTPLATE", "MACE", "SPLASH_POTION", "SHIELD"};
    static final String[] KIT_DESC = {"Iron armor, sword, bow, shield", "Diamond armor, sword, bow, pearls", "Bow + power + infinite style arrows", "Axe fight, shield-breaker", "Full netherite, golden apples, totems", "Mace + wind charges, high mobility", "Potion PvP: healing, speed, strength", "Diamond + shield, classic sword duel"};

    DuelsGui(Core c, DuelEngine eng) { core = c; e = eng; act = new NamespacedKey(c, "gui_act"); }
    void init() {
        for (String n : new String[]{"duelsmenu", "duels", "pvp"}) { PluginCommand pc = core.getCommand(n); if (pc != null) pc.setExecutor(this); }
        Bukkit.getPluginManager().registerEvents(this, core);
    }
    @Override public boolean onCommand(CommandSender s, Command c, String l, String[] a) {
        if (!(s instanceof Player p)) { s.sendMessage("players only"); return true; }
        open(p, "main"); return true;
    }
    ItemStack item(Material m, String name, List<String> lore, String action) {
        ItemStack s = new ItemStack(m); ItemMeta im = s.getItemMeta();
        im.displayName(Component.text(name)); List<Component> lc = new ArrayList<>(); for (String x : lore) lc.add(Component.text(x)); im.lore(lc);
        im.getPersistentDataContainer().set(act, PersistentDataType.STRING, action); s.setItemMeta(im); return s;
    }
    ItemStack item(String mat, String name, List<String> lore, String action) { Material m = Material.matchMaterial(mat); return item(m == null ? Material.PAPER : m, name, lore, action); }
    void filler(Inventory inv) { ItemStack g = new ItemStack(Material.GRAY_STAINED_GLASS_PANE); ItemMeta im = g.getItemMeta(); im.displayName(Component.text(" ")); g.setItemMeta(im); for (int i = 0; i < inv.getSize(); i++) inv.setItem(i, g); }

    void open(Player p, String id) {
        Inventory inv;
        switch (id) {
            case "kits" -> {
                inv = Bukkit.createInventory(new H(id), 45, Component.text("§8§lDuels §8» §bKit chuno"));
                filler(inv);
                for (int i = 0; i < DuelEngine.KITS.size(); i++) {
                    String k = DuelEngine.KITS.get(i);
                    inv.setItem(10 + i + (i > 6 ? 2 : 0), item(KIT_MATS[i], "§b§l" + k.toUpperCase(), List.of("§7" + KIT_DESC[i], "", "§7Queue me: §f" + e.waiting(k), "§eClick = queue join"), "q:" + k));
                }
                inv.setItem(31, item(Material.NETHER_STAR, "§d§lRANDOM KIT §7(fast match)", List.of("§7Kisi bhi kit wale se match", "§7Sabse jaldi opponent milta hai", "", "§7Queue me (sab): §f" + e.waitingAll(), "§eClick = queue join"), "q:random"));
                inv.setItem(40, item(Material.ARROW, "§7« Back", List.of(), "open:main"));
            }
            case "challenge" -> {
                inv = Bukkit.createInventory(new H(id), 54, Component.text("§8§lDuels §8» §eFriend ko challenge"));
                filler(inv); int slot = 0;
                for (Player o : Bukkit.getOnlinePlayers()) {
                    if (o == p || slot >= 45) continue;
                    ItemStack h = new ItemStack(Material.PLAYER_HEAD); SkullMeta sm = (SkullMeta) h.getItemMeta();
                    try { sm.setOwningPlayer(o); } catch (Throwable ignored) {}
                    sm.displayName(Component.text("§e" + o.getName())); sm.lore(List.of(Component.text("§7Click = netherite duel request"), Component.text("§8Kit badalna ho: /duel " + o.getName() + " <kit>")));
                    sm.getPersistentDataContainer().set(act, PersistentDataType.STRING, "c:" + o.getName()); h.setItemMeta(sm); inv.setItem(slot++, h);
                }
                if (slot == 0) inv.setItem(22, item(Material.BARRIER, "§cKoi aur player online nahi hai", List.of(), "none"));
                inv.setItem(49, item(Material.ARROW, "§7« Back", List.of(), "open:main"));
            }
            default -> {
                inv = Bukkit.createInventory(new H("main"), 45, Component.text("§8§lLendi Duels"));
                filler(inv);
                boolean q = core.inQ.containsKey(p.getUniqueId());
                inv.setItem(11, item(Material.DIAMOND_SWORD, "§b§l1v1 QUEUE", List.of("§7Random arena, kit chuno,", "§7opponent milte hi match shuru.", "", "§7Queue me abhi: §f" + e.waitingAll(), "§eClick = kit menu"), "open:kits"));
                inv.setItem(13, item(Material.NETHERITE_HELMET, "§c§lPRACTICE MODE", List.of("§7Random arena me Yodha bot ke saath", "§7practice. Bot: full netherite + totems.", "§7★ Nether Star se kit badlo.", "", "§eClick = practice shuru"), "practice"));
                inv.setItem(15, item(Material.PLAYER_HEAD, "§e§lCHALLENGE FRIEND", List.of("§7Online player ko duel bhejo", "", "§eClick = player list"), "open:challenge"));
                inv.setItem(22, item(Material.NETHERITE_SWORD, "§6§lFFA ARENA", List.of("§7Bada universal PvP map: sab players", "§7ek saath, netherite kit.", "§7Kill = health refill.", "", "§eClick = FFA join"), "ffa"));
                inv.setItem(29, item(Material.BOOK, "§6§lTUMHARE STATS", List.of(e.statLine(p)), "stats"));
                inv.setItem(31, item(Material.BARRIER, q ? "§c§lQUEUE SE BAHAR" : "§c§lLEAVE", List.of("§7Queue / practice / match chhodo"), "leave"));
                inv.setItem(33, item(Material.COMPASS, "§a§lLOBBY", List.of("§7Wapas lobby spawn"), "lobby"));
            }
        }
        p.openInventory(inv);
    }

    @EventHandler public void onClick(InventoryClickEvent ev) {
        if (!(ev.getView().getTopInventory().getHolder() instanceof H)) return;
        ev.setCancelled(true);
        if (!(ev.getWhoClicked() instanceof Player p)) return;
        if (ev.getClickedInventory() == null || ev.getClickedInventory() != ev.getView().getTopInventory()) return;
        ItemStack cur = ev.getCurrentItem(); if (cur == null || !cur.hasItemMeta()) return;
        String a = cur.getItemMeta().getPersistentDataContainer().get(act, PersistentDataType.STRING);
        if (a == null || a.equals("none")) return;
        Bukkit.getScheduler().runTask(core, () -> run(p, a));
    }
    @EventHandler public void onDrag(InventoryDragEvent ev) { if (ev.getView().getTopInventory().getHolder() instanceof H) ev.setCancelled(true); }

    void run(Player p, String a) {
        try {
            core.getLogger().info("[DuelsGui] " + p.getName() + " clicked " + a);
            if (a.startsWith("open:")) { open(p, a.substring(5)); return; }
            p.closeInventory();
            if (a.startsWith("q:")) e.queueCmd(p, a.substring(2));
            else if (a.startsWith("c:")) e.duelCmd(p, new String[]{a.substring(2), "netherite"});
            else switch (a) {
                case "ffa" -> e.ffaJoin(p);
                case "practice" -> e.botCmd(p, new String[0]);
                case "leave" -> { if (!e.leaveAll(p, true)) p.sendMessage("§7Tum queue/practice/match me nahi ho."); }
                case "stats" -> p.sendMessage("§6§lDUEL STATS §7» " + e.statLine(p));
                case "lobby" -> { e.leaveAll(p, false); Location l = core.lobby(); if (l != null) e.tp(p, l); }
                default -> p.sendMessage("§cUnknown action: " + a);
            }
        } catch (Throwable t) {
            core.getLogger().severe("[DuelsGui] action " + a + " failed: " + t); t.printStackTrace();
            p.sendMessage("§cError: " + t.getClass().getSimpleName() + " - admin ko batao (console log me detail hai).");
        }
    }
}
