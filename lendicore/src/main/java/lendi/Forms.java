package lendi;

import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;
import org.bukkit.Bukkit;
import org.bukkit.block.BlockState;
import org.bukkit.block.DoubleChest;
import org.bukkit.entity.Entity;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.inventory.*;
import org.bukkit.inventory.Inventory;
import org.bukkit.inventory.InventoryHolder;
import org.bukkit.inventory.InventoryView;
import org.bukkit.inventory.ItemStack;
import org.geysermc.cumulus.form.SimpleForm;
import org.geysermc.geyser.api.GeyserApi;
import org.geysermc.geyser.api.connection.GeyserConnection;

import java.util.*;

/** Bedrock players: chest GUIs -> native one-tap forms. A tap = one normal left click on that slot. */
public class Forms implements Listener {
    private final Core core;
    private final Map<UUID, Integer> token = new HashMap<>();
    public Forms(Core c) { core = c; }

    private static String plain(Component c) { return c == null ? "" : PlainTextComponentSerializer.plainText().serialize(c); }

    private GeyserConnection conn(Player p) {
        try { return GeyserApi.api().connectionByUuid(p.getUniqueId()); } catch (Throwable t) { return null; }
    }

    private boolean ok(Inventory inv) {
        if (inv == null) return false;
        switch (inv.getType()) { case CHEST, HOPPER, DISPENSER, DROPPER, SHULKER_BOX, BARREL -> {} default -> { return false; } }
        InventoryHolder h = inv.getHolder(false);
        if (h instanceof BlockState || h instanceof Entity || h instanceof DoubleChest) return false;
        return true;
    }

    @EventHandler(priority = EventPriority.MONITOR)
    public void onOpen(InventoryOpenEvent e) {
        if (!(e.getPlayer() instanceof Player p) || conn(p) == null || !ok(e.getInventory())) return;
        Bukkit.getScheduler().runTaskLater(core, () -> show(p), 4L);
    }

    @EventHandler public void onClose(InventoryCloseEvent e) {
        if (e.getPlayer() instanceof Player p) {
            token.merge(p.getUniqueId(), 1, Integer::sum);
            GeyserConnection c = conn(p);
            try { if (c != null && c.hasFormOpen()) c.closeForm(); } catch (Throwable ignored) {}
        }
    }

    private void show(Player p) {
        GeyserConnection c = conn(p);
        if (c == null || !p.isOnline()) return;
        InventoryView v = p.getOpenInventory();
        Inventory top = v.getTopInventory();
        if (!ok(top)) return;
        List<Integer> slots = new ArrayList<>();
        SimpleForm.Builder b = SimpleForm.builder().title(plain(v.title()));
        for (int i = 0; i < top.getSize(); i++) {
            ItemStack it = top.getItem(i);
            if (it == null || it.getType().isAir()) continue;
            String name = it.getItemMeta() != null && it.getItemMeta().hasDisplayName() ? plain(it.getItemMeta().displayName())
                    : it.getType().name().toLowerCase().replace('_', ' ');
            if (name.isBlank() || name.strip().length() < 1) continue;
            String lore = "";
            if (it.getItemMeta() != null && it.getItemMeta().hasLore()) {
                StringBuilder sb = new StringBuilder();
                for (Component l : it.getItemMeta().lore()) { String t = plain(l).strip(); if (!t.isEmpty()) { if (sb.length() > 0) sb.append(" | "); sb.append(t); if (sb.length() > 70) break; } }
                lore = sb.toString();
            }
            String amt = it.getAmount() > 1 ? " x" + it.getAmount() : "";
            b.button(name + amt + (lore.isEmpty() ? "" : "\n" + lore));
            slots.add(i);
        }
        if (slots.isEmpty()) return;
        final int my = token.merge(p.getUniqueId(), 1, Integer::sum);
        b.validResultHandler(r -> Bukkit.getScheduler().runTask(core, () -> {
            if (token.getOrDefault(p.getUniqueId(), 0) != my) return;
            InventoryView cv = p.getOpenInventory();
            int idx = r.clickedButtonId();
            if (idx < 0 || idx >= slots.size() || cv.getTopInventory() != top) return;
            int slot = slots.get(idx);
            InventoryClickEvent ev = new InventoryClickEvent(cv, cv.getSlotType(slot), slot, ClickType.LEFT, InventoryAction.PICKUP_ALL);
            Bukkit.getPluginManager().callEvent(ev);
            // reshow after the plugin handled the click (category switch / purchase), if the GUI is still open
            Bukkit.getScheduler().runTaskLater(core, () -> {
                if (p.isOnline() && ok(p.getOpenInventory().getTopInventory())) show(p);
            }, 3L);
        }));
        b.closedOrInvalidResultHandler(() -> Bukkit.getScheduler().runTask(core, () -> {
            if (token.getOrDefault(p.getUniqueId(), 0) == my && ok(p.getOpenInventory().getTopInventory())) p.closeInventory();
        }));
        try { c.sendForm(b.build()); } catch (Throwable t) { core.getLogger().warning("form send failed: " + t); }
    }
}
