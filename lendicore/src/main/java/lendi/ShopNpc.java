package lendi;

import net.kyori.adventure.text.Component;
import org.bukkit.*;
import org.bukkit.entity.*;
import org.bukkit.event.*;
import org.bukkit.event.entity.EntityDamageEvent;
import org.bukkit.event.player.PlayerInteractEntityEvent;
import org.bukkit.persistence.PersistentDataType;
import org.bukkit.plugin.java.JavaPlugin;

import java.util.*;

/** BedWars shop villager -> invisible; uske upar Hypixel jaisa fixed player-NPC (Mannequin). Click forward hota hai. */
public class ShopNpc implements Listener {
    final JavaPlugin pl; final NamespacedKey key; final Set<String> worlds;
    ShopNpc(JavaPlugin pl) {
        this.pl = pl; key = new NamespacedKey(pl, "shopnpc");
        worlds = new HashSet<>(pl.getConfig().getStringList("bedwars-worlds"));
    }
    void init() {
        Bukkit.getPluginManager().registerEvents(this, pl);
        Bukkit.getScheduler().runTaskTimer(pl, this::tick, 40L, 40L);
    }
    boolean isNpc(Entity e) { return e instanceof Mannequin && e.getPersistentDataContainer().has(key, PersistentDataType.BYTE); }

    void tick() {
        for (String wn : worlds) {
            World w = Bukkit.getWorld(wn); if (w == null) continue;
            List<Villager> vs = new ArrayList<>(w.getEntitiesByClass(Villager.class));
            for (Villager v : vs) {
                if (!v.isInvisible()) { v.setInvisible(true); v.setSilent(true); v.setCollidable(false); v.setInvulnerable(true); v.setAI(false); }
                boolean has = false;
                for (Entity n : v.getNearbyEntities(1.2, 2, 1.2)) if (isNpc(n)) { has = true; break; }
                if (!has) spawnNpc(v);
            }
            for (Mannequin m : new ArrayList<>(w.getEntitiesByClass(Mannequin.class))) {
                if (!isNpc(m)) continue;
                boolean has = false;
                for (Villager v : vs) if (v.getLocation().distanceSquared(m.getLocation()) < 4) { has = true; break; }
                if (!has) m.remove();
            }
        }
    }
    void spawnNpc(Villager v) {
        Location l = v.getLocation();
        Mannequin mq = l.getWorld().spawn(l, Mannequin.class, m -> {
            m.getPersistentDataContainer().set(key, PersistentDataType.BYTE, (byte) 1);
            m.setPersistent(false); m.setRemoveWhenFarAway(false); m.setInvulnerable(true); m.setSilent(true);
            m.customName(Component.text("§e§lITEM SHOP")); m.setCustomNameVisible(true);
        });
        mq.setRotation(l.getYaw(), 0f);
    }

    @EventHandler(priority = EventPriority.LOWEST) public void onClick(PlayerInteractEntityEvent e) {
        if (!isNpc(e.getRightClicked())) return;
        e.setCancelled(true);
        for (Entity n : e.getRightClicked().getNearbyEntities(1.5, 2, 1.5))
            if (n instanceof Villager v) { Bukkit.getPluginManager().callEvent(new PlayerInteractEntityEvent(e.getPlayer(), v, e.getHand())); return; }
    }
    @EventHandler(priority = EventPriority.HIGHEST) public void onDmg(EntityDamageEvent e) { if (isNpc(e.getEntity())) e.setCancelled(true); }
}
