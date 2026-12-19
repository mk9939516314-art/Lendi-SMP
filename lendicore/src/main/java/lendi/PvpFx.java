package lendi;

import org.bukkit.*;
import org.bukkit.attribute.Attribute;
import org.bukkit.attribute.AttributeInstance;
import org.bukkit.entity.Player;
import org.bukkit.event.*;
import org.bukkit.event.entity.EntityDamageByEntityEvent;
import org.bukkit.event.player.*;
import org.bukkit.plugin.Plugin;
import net.kyori.adventure.text.minimessage.MiniMessage;

import java.util.*;

/** 1.8-style PvP feel + effects in pvp worlds, and optional BedWars-only resource pack. */
public class PvpFx implements Listener {
    private final Core core; private final Set<String> worlds = new HashSet<>();
    private final Map<UUID, int[]> combo = new HashMap<>(); // {count, lastTick}
    private final Map<UUID, Long> last = new HashMap<>();
    private String packUrl, packSha; private final Set<String> packWorlds = new HashSet<>(); private final Set<UUID> hasPack = new HashSet<>();
    private static final MiniMessage MM = MiniMessage.miniMessage();

    PvpFx(Core c) { core = c; }

    void init() {
        var cfg = core.getConfig();
        worlds.addAll(cfg.getStringList("pvp-worlds"));
        packUrl = cfg.getString("bedwars-pack-url", ""); packSha = cfg.getString("bedwars-pack-sha1", "");
        packWorlds.addAll(cfg.getStringList("bedwars-worlds"));
        Bukkit.getPluginManager().registerEvents(this, core);
        Bukkit.getScheduler().runTaskTimer(core, () -> { for (Player p : Bukkit.getOnlinePlayers()) sync(p); }, 40L, 20L);
        core.getLogger().info("PvpFx worlds=" + worlds + " pack=" + (packUrl.isEmpty() ? "off" : "on"));
    }

    private void sync(Player p) {
        AttributeInstance a = p.getAttribute(Attribute.ATTACK_SPEED);
        if (a != null) { double want = worlds.contains(p.getWorld().getName()) ? 100.0 : 4.0; if (a.getBaseValue() != want) a.setBaseValue(want); }
        if (!packUrl.isEmpty()) {
            boolean inBw = packWorlds.contains(p.getWorld().getName());
            if (inBw && hasPack.add(p.getUniqueId())) {
                try { p.setResourcePack(packUrl, packSha.isEmpty() ? null : packSha, false); } catch (Throwable t) { core.getLogger().warning("pack: " + t); }
            } else if (!inBw && hasPack.remove(p.getUniqueId())) {
                try { p.removeResourcePacks(); } catch (Throwable ignored) {}
            }
        }
    }
    @EventHandler public void onWorld(PlayerChangedWorldEvent e) { Bukkit.getScheduler().runTaskLater(core, () -> sync(e.getPlayer()), 5L); }
    @EventHandler public void onJoin(PlayerJoinEvent e) { Bukkit.getScheduler().runTaskLater(core, () -> sync(e.getPlayer()), 40L); }
    @EventHandler public void onQuit(PlayerQuitEvent e) { combo.remove(e.getPlayer().getUniqueId()); hasPack.remove(e.getPlayer().getUniqueId()); }

    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void onHit(EntityDamageByEntityEvent e) {
        if (!(e.getDamager() instanceof Player a) || !(e.getEntity() instanceof org.bukkit.entity.LivingEntity v)) return;
        if (!worlds.contains(a.getWorld().getName())) return;
        Location l = v.getLocation().add(0, 1, 0);
        l.getWorld().spawnParticle(Particle.CRIT, l, 10, 0.25, 0.4, 0.25, 0.15);
        a.playSound(a.getLocation(), Sound.ENTITY_PLAYER_ATTACK_STRONG, 0.5f, 1.3f);
        int now = Bukkit.getCurrentTick(); int[] c = combo.computeIfAbsent(a.getUniqueId(), k -> new int[]{0, 0});
        c[0] = (now - c[1] <= 40) ? c[0] + 1 : 1; c[1] = now;
        if (c[0] >= 2) a.sendActionBar(MM.deserialize("<gradient:#ff4b4b:#ffd36b><bold>COMBO x" + c[0] + "</bold></gradient> <gray>·</gray> <red>" + String.format(Locale.US, "%.1f", e.getFinalDamage() / 2) + "♥</red>"));
        double hp = v.getHealth() + (v instanceof Player pv ? pv.getAbsorptionAmount() : 0);
        if (e.getFinalDamage() >= hp) {
            l.getWorld().spawnParticle(Particle.FLAME, l, 40, 0.4, 0.6, 0.4, 0.08);
            l.getWorld().spawnParticle(Particle.END_ROD, l, 25, 0.3, 0.8, 0.3, 0.12);
            l.getWorld().playSound(l, Sound.ENTITY_LIGHTNING_BOLT_THUNDER, 0.4f, 1.6f);
            a.playSound(a.getLocation(), Sound.ENTITY_PLAYER_LEVELUP, 0.7f, 1.8f);
            combo.remove(a.getUniqueId());
        }
    }

    // ---- fire: no burning animation / screen flames, only small flat damage
    private final Set<UUID> burning = new HashSet<>();
    private void tickDmg(Player p, double d) {
        if (!p.isOnline() || p.isDead()) return;
        if (p.getHealth() - d <= 0.5) p.damage(d); else p.setHealth(p.getHealth() - d);
    }
    @EventHandler(priority = EventPriority.HIGH)
    public void onCombust(org.bukkit.event.entity.EntityCombustEvent e) {
        if (!(e.getEntity() instanceof Player p) || !worlds.contains(p.getWorld().getName())) return;
        e.setCancelled(true); p.setFireTicks(0);
        if (!burning.add(p.getUniqueId())) return;
        new org.bukkit.scheduler.BukkitRunnable() { int n = 0;
            public void run() { if (!p.isOnline() || ++n > 3) { burning.remove(p.getUniqueId()); cancel(); return; } tickDmg(p, 1.0); }
        }.runTaskTimer(core, 20L, 20L);
    }
    @EventHandler(priority = EventPriority.HIGH)
    public void onFireDmg(org.bukkit.event.entity.EntityDamageEvent e) {
        if (!(e.getEntity() instanceof Player p) || !worlds.contains(p.getWorld().getName())) return;
        var c = e.getCause();
        if (c == org.bukkit.event.entity.EntityDamageEvent.DamageCause.FIRE_TICK || c == org.bukkit.event.entity.EntityDamageEvent.DamageCause.FIRE) {
            e.setCancelled(true); p.setFireTicks(0);
        } else if (c == org.bukkit.event.entity.EntityDamageEvent.DamageCause.LAVA) {
            e.setDamage(Math.min(e.getDamage(), 2.0)); Bukkit.getScheduler().runTaskLater(core, () -> p.setFireTicks(0), 1L);
        }
    }
}
