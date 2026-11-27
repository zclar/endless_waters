# Ported structures

Java `.nbt` structures converted to Bedrock `.mcstructure` by
`tools/port_structure.py`. Previews are in
`experiments/structure_previews/dreadwake/ported_*.png`.

## Sources (re-download to re-run the port)

| Source | License | URL | SHA-256 |
| --- | --- | --- | --- |
| Valkyrien Pirates 1.9.3 (Forge) | MIT | https://modrinth.com/mod/valkyrien-pirates | `12d17b46d44ef959eea0f235cb98ea185ef32c362d75b496f9d1514df91a2b8f` |
| Oceanopolis 1.0.0 | MIT | https://modrinth.com/mod/oceanopolis | `5784f9ebef73fbf5ecf220b81b534fc511c75086b6301dc730bba9345017707e` |

Keep the jars outside the repo (or in a scratch dir); they are not committed.

## What is here

- 19 Valkyrien Pirates structures: 13 ships (incl. `whydah`, the merchant
  vessel with a wandering trader and two llamas, plus `midnight-barracuda` and
  `deep-sea-moray`, each with a captive villager among the pirate spawners),
  4 wrecks (`wrecked-*`), plus `wreckerideal` (flying ship) and `friendly_raft`.
- 10 Oceanopolis structures: `big_raft`, `small_boat`, six sail rafts,
  `damaged_sphere`, `og_seaopolis_sphere` (the "Drowned Reliquary" — a chest
  with the full dive set + prismarine was added; loot table
  `loot_tables/ships/reliquary.json`).
- Each `.mcstructure` has a `.json` sidecar: size, palette, block list, loot
  chests (mapped to `loot_tables/ships/*`), spawner positions and entity
  counts from the Java original.

## Notes and limits

- Spawner blocks were dropped; crew spawning belongs to the world-generation
  pass (positions recorded in the sidecars).
- Oversize structures are split into ≤64-block pieces (`*_0_0`, `*_0_1`, …)
  because Bedrock structure blocks cap the footprint.
- `wrecked-antelope` (100×105×87) and `wrecked-whydah` (83×99×88) are split
  into four pieces each; `wrecked-midnight-barracuda` fits in one piece.
- Stair/slab/door/trapdoor/wall/bed state mappings follow Bedrock's
  conventions (`weirdo_direction`, `vertical_half`, `upside_down_bit`, …).
  These have **not** been verified in-game yet — check stairs/doors visually
  when you first load one.
- The `.mcworld` showcase with all of these is **not built yet**; see
  `experiments/structure_candidates.md` and the git log for status.

## Regenerating

```sh
python3 tools/port_structure.py '<jar>:data/.../structure.nbt' experiments/ported_ships
```
