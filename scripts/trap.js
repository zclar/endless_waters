// Booby trap: the vault's "strongbox" is wired with a spring needle.
// Right-clicking any trapped chest inside the vault antechamber springs it.
import { world } from '@minecraft/server';

const ZONE = { x0: 21, x1: 27, y0: 5, y1: 8, z0: 90, z1: 93 };
const COOLDOWN_MS = 8000;
const lastFired = new Map();

world.afterEvents.playerInteractWithBlock.subscribe(event => {
    const block = event.block;
    if (!block) return;
    // Fires on the rigged strongbox (works on plain chests too, so the loot
    // payload survives Bedrock chest block-entity quirks).
    if (block.typeId !== 'minecraft:trapped_chest' && block.typeId !== 'minecraft:chest') return;
    const { x, y, z } = block.location;
    if (x < ZONE.x0 || x > ZONE.x1 || z < ZONE.z0 || z > ZONE.z1) return;
    const player = event.player;
    if (!player) return;
    const now = Date.now();
    if (now - (lastFired.get(player.id) ?? 0) < COOLDOWN_MS) return;
    lastFired.set(player.id, now);
    try {
        player.addEffect('poison', 140, { amplifier: 0, showParticles: true });
        player.addEffect('slowness', 140, { amplifier: 1, showParticles: true });
        player.addEffect('nausea', 100, { amplifier: 0, showParticles: true });
    } catch { /* effects are best-effort */ }
    try { player.applyDamage(2); } catch { /* older API without applyDamage */ }
    const dimension = player.dimension;
    try { dimension.playSound('random.bowhit', { x: x + 0.5, y: y + 0.5, z: z + 0.5 }); } catch {}
    try { dimension.spawnParticle('minecraft:crit', { x: x + 0.5, y: y + 1, z: z + 0.5 }); } catch {}
    player.sendMessage('A spring-loaded needle sinks into your hand. The strongbox was rigged.');
});
