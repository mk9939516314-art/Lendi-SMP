package lendi;

import com.destroystokyo.paper.event.server.PaperServerListPingEvent;
import net.kyori.adventure.bossbar.BossBar;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.minimessage.MiniMessage;
import net.kyori.adventure.title.Title;
import org.bukkit.*;
import org.bukkit.entity.Player;
import org.bukkit.event.*;
import org.bukkit.event.player.*;
import org.bukkit.scoreboard.*;

import java.time.Duration;
import java.util.*;

/** Branding: animated MOTD, tab, bossbar, lobby sidebar, join title, client border resync. */
public class Premium implements Listener {
    private static final MiniMessage MM = MiniMessage.miniMessage();
    private static final String IP = "paid40.skilloraclouds.com:20055";
    private final Core core;
    private final BossBar bar = BossBar.bossBar(Component.empty(), 1f, BossBar.Color.RED, BossBar.Overlay.PROGRESS);
    private final Map<UUID, Scoreboard> boards = new HashMap<>();
    private int tick = 0;

    static final String[] FEATURES = {
        "⚔ <gradient:#ff6b6b:#ffd36b>Hypixel-style Duels, Queue & FFA</gradient>",
        "✦ <gradient:#6bd5ff:#b36bff>BedWars Solo · Duo · Squad</gradient>",
        "❤ <gradient:#ff4b6b:#ff9aa8>Lifesteal Hearts Arena</gradient>",
        "✦ <gradient:#7dff8a:#e8ff6b>OneBlock & SkyBlock</gradient>",
        "✦ <gradient:#ffd36b:#ff9a3d>Private SMP with Friends</gradient>",
        "✦ <gradient:#6bffea:#6b9bff>Java + Bedrock Cross-Play</gradient>"
    };

    private final List<org.bukkit.util.CachedServerIcon> icons = new ArrayList<>();
    Premium(Core core) { this.core = core; }
    private void loadIcons() {
        java.io.File d = new java.io.File(core.getDataFolder(), "icons");
        for (int i = 0; i < 64; i++) {
            java.io.File f = new java.io.File(d, "f" + i + ".png");
            if (!f.exists()) break;
            try { icons.add(Bukkit.loadServerIcon(javax.imageio.ImageIO.read(f))); } catch (Throwable t) { core.getLogger().warning("icon " + i + ": " + t); }
        }
        core.getLogger().info("server icon frames: " + icons.size());
    }

    static String sc(String s) {
        String a = "abcdefghijklmnopqrstuvwxyz", b = "ᴀʙᴄᴅᴇꜰɢʜɪᴊᴋʟᴍɴᴏᴘǫʀꜱᴛᴜᴠᴡxʏᴢ";
        StringBuilder o = new StringBuilder();
        for (char c : s.toCharArray()) { int i = a.indexOf(Character.toLowerCase(c)); o.append(i >= 0 ? b.charAt(i) : c); }
        return o.toString();
    }
    static Component grad(String text, double phase) {
        String ph = String.format(Locale.US, "%.2f", ((phase % 2) + 2) % 2 - 1);
        return MM.deserialize("<gradient:#ff3b3b:#ffb347:#fff1b8:#ffb347:#ff3b3b:" + ph + ">" + text + "</gradient>");
    }

    void init() {
        Bukkit.getPluginManager().registerEvents(this, core);
        loadIcons();
        // make sure the lobby world has a normal border
        Bukkit.getScheduler().runTaskLater(core, () -> {
            World w = Bukkit.getWorld(core.getConfig().getString("lobby-world", "lobby"));
            if (w != null && w.getWorldBorder().getSize() < 1e6) { var wb = w.getWorldBorder(); wb.setCenter(0, 0); wb.setSize(59999968); wb.setWarningDistance(0); }
        }, 60L);
        Bukkit.getScheduler().runTaskTimer(core, this::run, 40L, 4L);
    }

    // ---------- server list
    @EventHandler public void onPing(PaperServerListPingEvent e) {
        long t = System.currentTimeMillis();
        double phase = (t / 350.0) % 2;
        int f = (int) ((t / 4000) % FEATURES.length);
        Component l1 = grad("<bold>✦  " + sc("Lendi SMP") + "  ✦</bold>", phase).append(MM.deserialize("  <dark_gray>|</dark_gray> <gray>" + sc("premium network") + "</gray>"));
        Component l2 = MM.deserialize(FEATURES[f] + "  <dark_gray>·</dark_gray> <gray>" + sc("join now") + "</gray>");
        e.motd(l1.appendNewline().append(l2));
        if (!icons.isEmpty()) { try { e.setServerIcon(icons.get((int) ((t / 700) % icons.size()))); } catch (Throwable ignored) {} }
    }

    // ---------- join
    @EventHandler public void onJoin(PlayerJoinEvent e) {
        Player p = e.getPlayer();
        Bukkit.getScheduler().runTaskLater(core, () -> {
            if (!p.isOnline()) return;
            p.showTitle(Title.title(grad("<bold>" + sc("Lendi SMP") + "</bold>", 0.4), MM.deserialize("<gray>" + sc("welcome") + " <white>" + p.getName() + "</white></gray>"),
                Title.Times.times(Duration.ofMillis(300), Duration.ofMillis(2200), Duration.ofMillis(600))));
            p.playSound(p.getLocation(), Sound.ENTITY_PLAYER_LEVELUP, 0.6f, 1.4f);
            bar.addViewer(p);
        }, 30L);
        fixBorder(p, 20L); fixBorder(p, 80L);
    }
    @EventHandler public void onQuit(PlayerQuitEvent e) { boards.remove(e.getPlayer().getUniqueId()); bar.removeViewer(e.getPlayer()); }
    @EventHandler public void onWorld(PlayerChangedWorldEvent e) { fixBorder(e.getPlayer(), 3L); fixBorder(e.getPlayer(), 40L); }
    @EventHandler public void onRespawn(PlayerRespawnEvent e) { fixBorder(e.getPlayer(), 5L); }
    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true) public void onTp(PlayerTeleportEvent e) {
        if (e.getTo() != null && e.getTo().getWorld() != e.getFrom().getWorld()) fixBorder(e.getPlayer(), 5L);
    }

    /** Client keeps a stale (small) border after some world changes; toggle a virtual huge border so the server resends the real one. */
    void fixBorder(Player p, long delay) {
        Bukkit.getScheduler().runTaskLater(core, () -> {
            if (!p.isOnline()) return;
            try {
                if (p.getWorld().getWorldBorder().getSize() > 1e6) {
                    WorldBorder vb = Bukkit.createWorldBorder(); vb.setCenter(0, 0); vb.setSize(59999968); vb.setWarningDistance(0);
                    p.setWorldBorder(vb);
                    Bukkit.getScheduler().runTaskLater(core, () -> { if (p.isOnline()) p.setWorldBorder(null); }, 2L);
                } else p.setWorldBorder(null);
            } catch (Throwable t) { core.getLogger().warning("fixBorder: " + t); }
        }, delay);
    }

    // ---------- animation loop
    private void run() {
        tick++;
        double phase = (tick * 0.06) % 2;
        int sec = tick * 4 / 20;
        int fi = (sec / 5) % FEATURES.length;
        bar.name(MM.deserialize(FEATURES[fi]));
        bar.progress(Math.max(0f, Math.min(1f, 1f - ((tick * 4 % 100) / 100f))));
        BossBar.Color[] cols = {BossBar.Color.RED, BossBar.Color.BLUE, BossBar.Color.PINK, BossBar.Color.GREEN, BossBar.Color.YELLOW, BossBar.Color.PURPLE};
        bar.color(cols[fi % cols.length]);
        Component head = grad("\n<bold>✦  " + sc("Lendi SMP") + "  ✦</bold>\n", phase).append(MM.deserialize("<gray>" + sc("java + bedrock") + "</gray>\n"));
        int online = Bukkit.getOnlinePlayers().size();
        Component foot = MM.deserialize("\n<gray>" + sc("online") + " <white>" + online + "</white>  <dark_gray>|</dark_gray>  <gray>" + sc("ip") + " <yellow>" + IP + "</yellow></gray>\n");
        String lobbyWorld = core.getConfig().getString("lobby-world", "lobby");
        for (Player p : Bukkit.getOnlinePlayers()) {
            p.sendPlayerListHeaderAndFooter(head, foot.append(MM.deserialize("<gray>" + sc("ping") + " <green>" + p.getPing() + "ms</green></gray>\n")));
            boolean inLobby = p.getWorld().getName().equals(lobbyWorld);
            Scoreboard sb = boards.get(p.getUniqueId());
            if (inLobby) {
                if (sb == null || p.getScoreboard() != sb) { sb = newBoard(); boards.put(p.getUniqueId(), sb); p.setScoreboard(sb); }
                updateBoard(sb, p, phase, tick % 5 == 0);
            } else if (sb != null) {
                if (p.getScoreboard() == sb) p.setScoreboard(Bukkit.getScoreboardManager().getMainScoreboard());
                boards.remove(p.getUniqueId());
            }
        }
    }

    private static final String[] ENT = {"§0§r", "§1§r", "§2§r", "§3§r", "§4§r", "§5§r", "§6§r", "§7§r", "§8§r", "§9§r"};
    private Scoreboard newBoard() {
        Scoreboard sb = Bukkit.getScoreboardManager().getNewScoreboard();
        Objective o = sb.registerNewObjective("lendi", Criteria.DUMMY, Component.text("Lendi"));
        o.setDisplaySlot(DisplaySlot.SIDEBAR);
        for (int i = 0; i < ENT.length; i++) { Team t = sb.registerNewTeam("l" + i); t.addEntry(ENT[i]); o.getScore(ENT[i]).setScore(ENT.length - i); }
        return sb;
    }
    private void updateBoard(Scoreboard sb, Player p, double phase, boolean lines) {
        Objective o = sb.getObjective("lendi");
        if (o == null) return;
        o.displayName(grad("<bold>" + sc("Lendi SMP") + "</bold>", phase));
        if (!lines) return;
        String[] L = {
            "<dark_gray>" + java.time.LocalDate.now(java.time.ZoneId.of("Asia/Kolkata")) + "</dark_gray>",
            "",
            "<gray>" + sc("player") + "  <white>" + p.getName() + "</white></gray>",
            "<gray>" + sc("online") + "  <green>" + Bukkit.getOnlinePlayers().size() + "</green></gray>",
            "<gray>" + sc("ping") + "  <green>" + p.getPing() + "ms</green></gray>",
            "",
            "<gold>" + sc("/smp") + "</gold> <gray>" + sc("survival") + "</gray>",
            "<gold>" + sc("/duels") + "</gold> <gray>" + sc("pvp & ffa") + "</gray>",
            "",
            "<yellow>" + IP.replace(":20055", "") + "</yellow>"
        };
        for (int i = 0; i < L.length; i++) sb.getTeam("l" + i).prefix(MM.deserialize(L[i]));
    }
}
