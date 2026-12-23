package lendi;

import org.bukkit.Bukkit;
import java.io.File;
import java.util.*;

/** Self-setup: after the file stage wrote .configs-ready, runs all console setup once (worlds, lobby, perms, NPCs). */
public class Bootstrap {
    final Core core; final List<String[]> steps = new ArrayList<>(); int i = 0;
    Bootstrap(Core c) { core = c; }
    void a(int sec, String cmd) { steps.add(new String[]{String.valueOf(sec), cmd}); }

    void init() {
        File dir = core.getDataFolder(); dir.mkdirs();
        File ready = new File(dir, ".configs-ready"), done = new File(dir, ".bootstrap-done");
        if (!ready.exists() || done.exists()) return;
        core.getLogger().info("Bootstrap: starting self-setup");
        a(2, "mv import lobby normal --generator VoidGen --no-adjust-spawn --skip-folder-check");
        a(2, "mv setspawn lobby:0.5,64,33.5,0,0 --unsafe");
        for (String s : new String[]{"set pvp false", "set difficulty peaceful", "set gamemode adventure", "set respawn-world lobby"}) a(1, "mv modify lobby " + s);
        for (String w : new String[]{"survival", "lifesteal"})
            for (String[] e : new String[][]{{"", "normal"}, {"_nether", "nether"}, {"_the_end", "the_end"}}) {
                a(8, "mv create " + w + e[0] + " " + e[1]);
                a(1, "mv modify " + w + e[0] + " set difficulty " + (w.equals("lifesteal") ? "hard" : "normal"));
            }
        for (String w : new String[]{"bw_solo", "bw_duo", "bw_squad"}) a(4, "mv import " + w + " normal -g VoidGen --skip-folder-check");
        a(6, "mv import smp normal --skip-folder-check"); a(5, "mv import smp_nether nether --skip-folder-check"); a(5, "mv import smp_the_end the_end --skip-folder-check");
        a(1, "gamerule max_command_sequence_length 2000000");
        for (String w : new String[]{"bw_solo", "bw_duo", "bw_squad"}) a(1, "mv modify " + w + " set respawn-world lobby");
        for (String x : new String[]{"time set day", "weather clear", "gamerule advance_time false", "gamerule spawn_mobs false"}) a(1, "execute in minecraft:lobby run " + x);
        for (String t : new String[]{"cow", "pig", "sheep", "chicken"}) a(1, "execute in minecraft:lobby run kill @e[type=minecraft:" + t + "]");
        for (String w : new String[]{"bw_solo", "bw_duo", "bw_squad"}) {
            a(2, "execute in minecraft:" + w + " run forceload add 0 0");
            a(1, "execute in minecraft:" + w + " run fill -4 150 -4 4 150 4 minecraft:white_stained_glass");
            a(1, "execute in minecraft:" + w + " run fill -5 151 -5 5 153 5 minecraft:glass hollow");
            a(1, "execute in minecraft:" + w + " run fill -4 151 -4 4 152 4 minecraft:air");
            a(1, "execute in minecraft:" + w + " run gamerule spawn_mobs false");
        }
        a(2, "execute in minecraft:smp positioned -13 64 20 positioned over motion_blocking run setworldspawn ~ ~ ~");
        a(2, "datapack enable \"file/lendi\"");
        String nodes = "essentials.spawn essentials.home essentials.home.others essentials.sethome essentials.sethome.multiple essentials.sethome.multiple.unlimited essentials.delhome essentials.back essentials.back.ondeath "
            + "essentials.tpa essentials.tpaccept essentials.tpdeny essentials.tpahere essentials.tpacancel essentials.tptoggle essentials.msg essentials.mail essentials.mail.send "
            + "essentials.list essentials.help essentials.rules essentials.ignore essentials.warp essentials.warp.list essentials.balance essentials.pay essentials.afk essentials.motd essentials.realname essentials.msg.color "
            + "multiverse.access.* multiverse.teleport.self.* prismspawn.use prismspawn.spawn prismspawn.menu prismspawn.compass prismspawn.hub prismspawn.lobby "
            + "bskyblock.island bskyblock.island.* aoneblock.island aoneblock.island.* bentobox.island.* oneblock.island.* "
            + "griefprevention.createclaims griefprevention.claims griefprevention.trapped griefprevention.abandonclaim "
            + "bw.* misat11.bw.* screamingbedwars.use lendicore.use duels.* duels.command.*";
        for (String n : nodes.split(" ")) a(0, "lp group default permission set " + n + " true");
        String[][] npcs = {{"bedwars", "0.5", "22.5"}, {"duels", "10.5", "28.5"}, {"lifesteal", "10.5", "39.5"}, {"smp", "0.5", "44.5"}, {"skyblock", "-9.5", "39.5"}, {"oneblock", "-9.5", "28.5"}};
        for (String[] n : npcs) {
            a(1, "npc create " + n[0] + " --location " + n[1] + " 64 " + n[2] + " --world lobby");
        }
        a(2, "npc save"); a(1, "mv reload"); a(1, "mv list");
        a(0, "#DONE");
        next();
    }

    void next() {
        if (i >= steps.size()) return;
        String[] s = steps.get(i++);
        Bukkit.getScheduler().runTaskLater(core, () -> {
            try {
                if (s[1].equals("#DONE")) {
                    new File(core.getDataFolder(), ".bootstrap-done").createNewFile();
                    core.getLogger().info("Bootstrap: DONE (" + steps.size() + " steps). Stop+Start once so NPC/config files apply.");
                    return;
                }
                Bukkit.dispatchCommand(Bukkit.getConsoleSender(), s[1]);
            } catch (Throwable t) { core.getLogger().warning("Bootstrap step failed: " + s[1] + " " + t); }
            next();
        }, Math.max(1, Integer.parseInt(s[0]) * 20L));
    }
}
