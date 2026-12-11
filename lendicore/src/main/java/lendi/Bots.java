package lendi;

import org.bukkit.*;
import org.bukkit.attribute.Attribute;
import org.bukkit.command.*;
import org.bukkit.entity.*;
import org.bukkit.event.*;
import org.bukkit.event.entity.*;
import org.bukkit.inventory.EquipmentSlot;
import org.bukkit.inventory.ItemStack;
import org.bukkit.persistence.PersistentDataType;

import java.util.*;

/** Practice bots: geared, never die, fight like a player. */
public class Bots implements Listener, CommandExecutor {
    private final Core core;
    private final NamespacedKey key;
    public Bots(Core c) { core = c; key = new NamespacedKey(c, "bot"); }

    void init() {
        Bukkit.getPluginManager().registerEvents(this, core);
        core.getCommand("bot").setExecutor(this);
        Bukkit.getScheduler().runTaskTimer(core, () -> {
            for (World w : Bukkit.getWorlds()) for (Mob z : w.getEntitiesByClass(Mob.class)) if (isBot(z)) {
                double max = z.getAttribute(Attribute.MAX_HEALTH).getValue();
                if (z.getHealth() < max) z.setHealth(max);
                z.setFireTicks(0);
                if (z.getTarget() == null || !z.getTarget().isValid()) {
                    Player near = null; double d = 900;
                    for (Player p : z.getWorld().getPlayers()) if (p.getGameMode() == GameMode.SURVIVAL || p.getGameMode() == GameMode.ADVENTURE) { double x = p.getLocation().distanceSquared(z.getLocation()); if (x < d) { d = x; near = p; } }
                    if (near != null) z.setTarget(near);
                }
            }
        }, 20L, 10L);
    }

    private boolean isBot(Entity e) { return e.getPersistentDataContainer().has(key, PersistentDataType.BYTE); }

    private ItemStack it(String n, Material fb) { Material m = Material.matchMaterial(n); return new ItemStack(m != null ? m : fb); }

    @Override public boolean onCommand(CommandSender s, Command c, String l, String[] a) {
        if (!(s instanceof Player p)) return true;
        List<String> ws = core.getConfig().getStringList("bot-worlds");
        World pw = Bukkit.getWorld("pvp");
        if (!ws.contains(p.getWorld().getName())) { p.sendMessage("§cBots sirf PvP/Lobby area me."); return true; }
        boolean arena = a.length > 0 && a[0].equalsIgnoreCase("arena");
        if (!p.getWorld().getName().equals("pvp") && pw != null && (arena || a.length == 0 || !a[0].equalsIgnoreCase("clear"))) {
            if (core.arenas.spots.isEmpty()) core.arenas.onCommand(Bukkit.getConsoleSender(), null, "", new String[0]);
            List<Location[]> all = new ArrayList<>(core.arenas.spots.values());
            if (!all.isEmpty()) { Location[] pick = all.get(new Random().nextInt(all.size())); p.teleport(pick[0]); p.sendMessage("§aPractice arena me aa gaye!"); }
        }
        if (arena) a = new String[0];
        if (a.length > 0 && a[0].equalsIgnoreCase("clear")) {
            int n = 0;
            for (Mob z : p.getWorld().getEntitiesByClass(Mob.class)) if (isBot(z)) { z.remove(); n++; }
            p.sendMessage("§aBots hata diye: " + n); return true;
        }
        int n = 1;
        try { if (a.length > 0) n = Math.max(1, Math.min(5, Integer.parseInt(a[0]))); } catch (Exception ignored) {}
        String[] w = {"NETHERITE_SWORD", "MACE", "NETHERITE_AXE", "NETHERITE_SPEAR", "NETHERITE_SWORD"};
        for (int i = 0; i < n; i++) {
            double ang = Math.random() * Math.PI * 2;
            Location loc = p.getLocation().add(Math.cos(ang) * 6, 0, Math.sin(ang) * 6);
            Location sf = core.arenas.safe(p.getWorld(), loc.getX(), loc.getZ(), 0f); if (sf == null || Math.abs(sf.getY() - p.getLocation().getY()) > 8) sf = p.getLocation().clone().add(2, 0, 0); loc = sf;
            Zombie z = (Zombie) p.getWorld().spawnEntity(loc, EntityType.ZOMBIE);
            z.setAdult(); z.setShouldBurnInDay(false); z.setCanPickupItems(false); z.setRemoveWhenFarAway(false); z.setPersistent(true);
            z.getAttribute(Attribute.MAX_HEALTH).setBaseValue(100); z.setHealth(100);
            z.getAttribute(Attribute.ATTACK_DAMAGE).setBaseValue(7);
            z.customName(net.kyori.adventure.text.Component.text("§c⚔ Practice Bot"));
            z.setCustomNameVisible(true);
            var eq = z.getEquipment();
            eq.setHelmet(it("NETHERITE_HELMET", Material.DIAMOND_HELMET)); eq.setChestplate(it("NETHERITE_CHESTPLATE", Material.DIAMOND_CHESTPLATE));
            eq.setLeggings(it("NETHERITE_LEGGINGS", Material.DIAMOND_LEGGINGS)); eq.setBoots(it("NETHERITE_BOOTS", Material.DIAMOND_BOOTS));
            eq.setItemInMainHand(it(w[i % w.length], Material.NETHERITE_SWORD));
            eq.setItemInOffHand(new ItemStack(Material.TOTEM_OF_UNDYING));
            for (EquipmentSlot sl : EquipmentSlot.values()) eq.setDropChance(sl, 0f);
            z.getPersistentDataContainer().set(key, PersistentDataType.BYTE, (byte) 1);
            z.setTarget(p);
        }
        p.sendMessage("§a" + n + " practice bot aa gaye! §7(/bot clear = hatao, /bot 3 = 3 bots)");
        return true;
    }

    @EventHandler public void onDmg(EntityDamageEvent e) {
        if (!isBot(e.getEntity()) || !(e.getEntity() instanceof LivingEntity le)) return;
        EntityDamageEvent.DamageCause c = e.getCause();
        if (c == EntityDamageEvent.DamageCause.VOID) { e.setCancelled(true); return; }
        if (e.getFinalDamage() >= le.getHealth() - 1) e.setDamage(0.001);
    }

    @EventHandler public void onDeath(EntityDeathEvent e) { if (isBot(e.getEntity())) { e.getDrops().clear(); e.setDroppedExp(0); } }

    @EventHandler public void onQuit(org.bukkit.event.player.PlayerQuitEvent e) {
        for (Mob z : e.getPlayer().getWorld().getEntitiesByClass(Mob.class)) if (isBot(z) && e.getPlayer().getWorld().getPlayers().size() <= 1) z.remove();
    }
}
