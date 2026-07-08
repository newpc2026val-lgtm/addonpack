// Z-Virus: Dead Silence — Integration Scripts
// | Перекладено @CubeCraftStudio

import { world, system, ItemStack } from "@minecraft/server";
import { ActionFormData, ModalFormData } from "@minecraft/server-ui";

// ═══ Dynamic Light — Автоматичний torch в руці ═══
system.runInterval(() => {
    for (const player of world.getAllPlayers()) {
        const inventory = player.getComponent("minecraft:inventory");
        if (!inventory) continue;
        const container = inventory.container;
        if (!container) continue;
        let hasTorch = false;
        for (let i = 0; i < container.size; i++) {
            const item = container.getItem(i);
            if (item && item.typeId === "minecraft:torch") {
                hasTorch = true;
                break;
            }
        }
        if (hasTorch) {
            player.addEffect("minecraft:night_vision", 40, { amplifier: 0, showParticles: false });
        }
    }
}, 20);

// ═══ Connected Glass — Авто-заміна скла ═══
world.beforeEvents.playerInteractWithBlock.subscribe((event) => {
    const player = event.player;
    const itemStack = event.itemStack;
    if (!itemStack) return;
    if (itemStack.typeId === "minecraft:glass") {
        system.run(() => {
            try {
                const block = event.block;
                const dimension = player.dimension;
                dimension.runCommand(`setblock ${block.x} ${block.y} ${block.z} cc:connected_glass`);
                const inventory = player.getComponent("minecraft:inventory");
                if (inventory && inventory.container) {
                    const handItem = inventory.container.getItem(player.selectedSlotIndex);
                    if (handItem && handItem.amount > 1) {
                        handItem.amount -= 1;
                        inventory.container.setItem(player.selectedSlotIndex, handItem);
                    } else {
                        inventory.container.setItem(player.selectedSlotIndex, undefined);
                    }
                }
            } catch (e) {}
        });
    }
});

// ═══ Ласкаво просимо повідомлення ═══
world.afterEvents.playerSpawn.subscribe((event) => {
    const player = event.player;
    if (event.initialSpawn) {
        system.runTimeout(() => {
            player.sendMessage("§c§l╔══════════════════════════════════════╗");
            player.sendMessage("§c§l║   Z-Virus: Dead Silence v1.0.0      ║");
            player.sendMessage("§c§l║   Zombie Apocalypse & Survival       ║");
            player.sendMessage("§c§l║   | Перекладено @CubeCraftStudio     ║");
            player.sendMessage("§c§l╚══════════════════════════════════════╝");
            player.sendMessage("§7Ласкаво просимо до зомбі-апокаліпсису!");
            player.sendMessage("§7Виживи. Досліджуй. Перемагай.");
        }, 40);
    }
});

// ═══ Scythe — Збір кастомних культур ═══
world.beforeEvents.playerBreakBlock.subscribe((event) => {
    const player = event.player;
    const itemStack = event.itemStack;
    const block = event.block;
    if (!itemStack) return;
    if (itemStack.typeId.includes("scythe") || itemStack.typeId.includes("sickle")) {
        const blockId = block.typeId;
        const cropBlocks = [
            "minecraft:wheat", "minecraft:carrots", "minecraft:potatoes",
            "minecraft:beetroot", "minecraft:nether_wart", "minecraft:melon_block",
            "minecraft:pumpkin", "minecraft:sweet_berry_bush", "minecraft:cocoa",
        ];
        const customCrops = [
            "of:cotton", "of:corn", "of:tomato", "of:lettuce",
            "of:onion", "of:rice", "of:strawberry",
        ];
        if (cropBlocks.includes(blockId) || customCrops.includes(blockId)) {
            system.run(() => {
                const pos = block.location;
                for (let dx = -1; dx <= 1; dx++) {
                    for (let dz = -1; dz <= 1; dz++) {
                        try {
                            const nearbyBlock = player.dimension.getBlock({
                                x: pos.x + dx, y: pos.y, z: pos.z + dz
                            });
                            if (nearbyBlock && (cropBlocks.includes(nearbyBlock.typeId) || customCrops.includes(nearbyBlock.typeId))) {
                                nearbyBlock.dimension.runCommand(
                                    `setblock ${nearbyBlock.x} ${nearbyBlock.y} ${nearbyBlock.z} air destroy`
                                );
                            }
                        } catch (e) {}
                    }
                }
            });
        }
    }
});

console.log("[Z-Virus] Core integration scripts loaded!");
