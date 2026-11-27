# Ocean structure candidates — researched 2026-11-02

Research only: no structures or third-party executable code have been added.
All candidates below are Java content and need asset inspection, conversion to
Bedrock, block/state and loot translation, and tests with our generator.

The current direction is the [detailed structure plan](structure_plan.md):
large furnished ships, raft villages, wrecks, crashed submarines, abandoned
underwater bases and ancient ruins. Basic wreck templates do not meet the
user's requested detail level.

## First candidate: Trek

- Project: https://modrinth.com/datapack/trek
- Author repository: https://github.com/hotsu0p/Trek
- License: https://github.com/hotsu0p/Trek/blob/main/license (MIT text).
- Author lists ships, ancient buildings, ruins and water islands among 150+
  structures. Select only ships/ruins compatible with the all-ocean design.
- GitHub holds issue tracking/docs; inspect the downloaded datapack and its
  included license for the selected assets before copying them. No assets have
  yet been inspected or validated for Bedrock.

## Legacy Boat Ruins — rejected after preview

- https://modrinth.com/mod/legacy-boat-ruins
- https://github.com/425913490bb-gif/boat_ruins_mod
- Three actual NBT templates were inspected and rendered as approximate
  previews. The user rejected them as too basic; do not convert or integrate.
- The downloaded archive's actual LICENSE is MIT, copyright 2026
  425913490bb-gif, despite the README's CC0 wording. The notice and asset hashes
  are retained with the archived previews.

## Later candidate: YUNG's Better Ocean Monuments

- https://github.com/YUNG-GANG/YUNGs-Better-Ocean-Monuments
- Repository declares LGPL-3.0. Check asset-specific notices and retain the
  applicable license/source/attribution with any adaptation.
- Larger monuments are a later project: size, multi-piece layout, guardians and
  water placement need more work than a small wreck. Not a drop-in Bedrock pack.

## Rejected or deferred

- TONI's Better Shipwrecks: description/search excerpts mention MIT but the
  actual CurseForge project currently labels All Rights Reserved. Defer pending
  a clear license for the actual builds.
- Hopo and Moog intake assets were already excluded after license review.

## Placement requirements

Our final generation pass removes above-water blocks. Surface vessels must be
placed after terrain cleanup, with tests showing they survive generation and
reload. Seabed structures must fit actual floor depth without flattening caves
or leaving air bubbles. Use vanilla supplies with restrained loot, several
rotations/variants, and enough spacing for meaningful exploration. Verify a
small set in-engine before expanding it.

---

## 2026-11-27 findings (license-audited)

Rule used: bundling requires a permissive license (MIT/Apache/CC0/CC-BY). "All
Rights Reserved" packs cannot be included, ported or repackaged; they can only be
recommended to players or used after the author grants written permission.

### Bedrock addons (all checked, none bundlable as-is)

| Pack | What it has | License | Usable how |
| --- | --- | --- | --- |
| Lost World: Forgotten Structures (Blackeagleeee) | 15 structures incl. giant pirate shipwreck, sunken ocean temple, lighthouse island; vanilla blocks, script-placed | All Rights Reserved | Recommend to players; or ask author for permission to port the wreck/temple |
| Abandoned & Ruin Structures (NicoTheKid) | Lost Ship, Ocean Guardian Fort, huts, tombs, forts; jigsaw gen, loot, spawners | All Rights Reserved | Recommend only; or ask permission |
| Aqueous Depths (Rune_The_Shadowmage, Ocean Overhaul port) | Marble ruins, merfolk bastion, trial chambers, soul forge | All Rights Reserved | Recommend only; same author family as our MIT ocean-overhaul adaptation — our porting rights do NOT extend to it |
| Salt & Ships (Vadcon09) | Full pirate gameplay: sailable ships, 5 structures, naval combat | All Rights Reserved | Recommend only |
| Monster Structures (XiaoCraft) | Boss-disguised vanilla structures | All Rights Reserved | Not relevant to our design |
| Beneath The Sea (SolsBros) | Drowned expedition, 10 sites, Leviathan | All Rights Reserved | Recommend only |
| Ocean Biomes Add-On (HorizonBlocks) | Paid Marketplace pack, ocean structures | Paid / ARR | Skip |
| Ocean Monument Expansion (V01DR4V3) | Ocean monument expansion, WIP | All Rights Reserved | Skip |
| Gräf Ships (Alexgraf047) | Sailable ships, ship-building gameplay | All Rights Reserved | Skip |

### Java mods (port candidates, need Java→Bedrock conversion)

| Mod | License | Content | Verdict |
| --- | --- | --- | --- |
| Trek | MIT | 150+ structures: ships, ruins, water islands | Best legal source. Port a few structures only; needs block-state and jigsaw→manual conversion |
| YUNG's Better Ocean Monuments | LGPL-3.0 | Bigger ocean monuments | Possible with LGPL notices kept; heavy port; low priority |
| Hopo Better Underwater Ruins | AGPL-3.0 | Ocean cities, ruins, fossils | Avoid: copyleft would contaminate the addon; also we already rejected its textures |
| Revamped Shipwrecks | CC BY-NC-SA 4.0 | Jigsaw shipwrecks | Non-commercial + share-alike; skip |
| TONI's Better Shipwrecks | Listed as ARR on CurseForge now | Galleons/brigs/longships | Skip (license unusable) |

### Recommended path

1. **Short term:** document the ARR packs above as "recommended companion packs" in the README; players install them alongside Endless Waters. Zero legal risk, instant content.
2. **Ask permission** on the two best fits (Lost World's shipwreck; Abandoned & Ruin's Lost Ship / Ocean Guardian Fort) — small ARR authors often grant free use to a fellow free addon with credit.
3. **Port from Trek (MIT)** for the structures we want in-repo: pick 2–3 (a galleon wreck, a small ruin, a sea island). Each is a manual NBT→Bedrock port; budget real time per structure.
4. **Keep building originals** (the Dreadwake pipeline works and is fully ours) for anything we need exactly as we want it.

Nothing from any of these is included yet; nothing here changes the build.

---

## 2026-11-27 — verified candidates (downloaded and inspected)

### Oceanopolis (MIT) — RECOMMENDED, port-ready
- Modrinth `oceanopolis`, MIT, 1.0.0 (2022-12-30), Java, ~86 KB jar.
- Contains 10 small structures (all ~200–3400 blocks):
  small_boat, big_raft, raft_{red,blue,black,brown,pink,white}_sail,
  og_seaopolis_sphere, damaged_sphere.
- Palettes are vanilla + its own `driftwood_*` blocks. Our addon already has
  near-identical blocks, so porting is a name swap:

  | oceanopolis | endless waters |
  | --- | --- |
  | driftwood_planks | `endless:driftwood_plank` |
  | driftwood_slab / stairs / fence / fence_gate / trapdoor / wall | `endless:decor_ocean_driftwood_plank_*` |
  | driftwood_crate | `endless:decor_sealed_crate` / `decor_open_crate` |
  | driftwood_log | **missing** — add one driftwood log block (or reuse stripped oak) |
  | driftwood_door | **missing** — or swap for spruce_door |
  | sphere (terracotta/glass) | vanilla, copy verbatim |

- Rafts + raft village potential matches the "raft settlement" plan item; the
  two spheres are a "sunken sea dome" that could anchor a ruin biome.
- MIT: port freely with attribution (keep copyright notice + list in THIRD_PARTY_NOTICES).

### Trek (MIT) — inspected, mostly NOT ocean content
- Modrinth `trek` (B0.6.2.1, 2026-10), MIT. 903 structure files, but they are
  villages (408), woodland mansions (74), end cities, pillager outposts.
  Only ~4 ship-ish pieces (end_city ship, ship_pillager). Not useful for the
  ocean plan beyond what we already have.

### Hopo Better Underwater Ruins (LGPL-3.0-or-later)
- Modrinth `hopo-better-underwater-ruins`, 11.9M downloads, updated 2026-09.
  Deep-ocean ruins/cities, fossils, drowned variants. LGPL allows porting with
  notices kept on the ported files; the whole addon does NOT become LGPL, but
  the ported structures must carry LGPL notices. Largest content win after
  Oceanopolis if we want "more ruins" without building from scratch.

### Moog's Ocean Structures — do not use
- Modrinth license is "LGPL-3.0 with structures ARR": code is LGPL, the actual
  structure data is All Rights Reserved. Not portable. (Already excluded.)

### TONI / Revamped Shipwrecks / Hopo-as-ARR claims
- Licensing either inconsistent (ARR on CurseForge despite MIT claims) or
  CC BY-NC-SA. Do not port.

### Bedrock-native packs (all ARR — recommend-only, cannot bundle)
Lost World: Forgotten Structures; Abandoned & Ruin Structures; Aqueous Depths;
Salt & Ships; Monster Structures; Beneath The Sea; Ocean Biomes Add-On (paid).
These can be listed in the README as companion packs, or permission can be
requested from their authors. Nothing from these may be copied into this repo.

### Net plan
1. Port Oceanopolis (MIT): 10 structures, ~1-2 days incl. placement + loot.
2. If more ruins wanted: port selected Hopo BUR structures (LGPL notices kept).
3. Everything else stays original (Dreadwake pipeline) or recommended-not-bundled.

---

## 2026-11-27 (2nd pass) — downloaded and inspected candidates

Everything below was actually downloaded and parsed (palettes counted, block
namespaces listed). Sizes are uncompressed block counts.

### Valkyrien Pirates (MIT) — best source of full ships
- Modrinth `valkyrien-pirates`, MIT, v1.9.3, Forge 1.20.1.
- 45 structures. Ships (14): whydah, queen-annes-revenge (~40k blocks),
  midnight-barracuda (~60k), hispaniola, the-heart-attack, whydah-ghost,
  phantom-leviathan, revenge, eye-of-horus, deep-sea-moray, antelope,
  barnacle-hopper, anetum-contatum, plus 3 full-size wrecks
  (wrecked-whydah ~153k blocks, wrecked-midnight-barracuda ~60k,
  wrecked-antelope) and friendly_raft.
- Palettes are almost entirely vanilla. Modded blocks per ship (2–5 total):
  `vs_eureka:floater` (physics anchor, 1), `pirates:dispenser_cannon_block`,
  `pirates:cannon_priming_block`, `pirates:crew_spawner_block`,
  `pirates:motion_invoking_block`, `vs_eureka:*_ship_helm`. All are
  replaceable with vanilla stand-ins (e.g. helm -> composter/oak fence,
  cannons -> blackstone/anvil) or dropped.
- MIT: port freely with attribution. Conversion is Java .nbt -> Bedrock
  .mcstructure (nbt-to-mcstructure exists; state mapping needed for a handful
  of blocks). Best effort/benefit ratio for "more ships".

### Oceanopolis (MIT) — rafts and boats, trivially portable
- Modrinth `oceanopolis`, MIT, v1.0.0. 10 structures: big_raft, 8 sail-color
  rafts, small_boat, plus 2 sea-dome spheres (terracotta/glass).
- Uses only vanilla + its own `driftwood_*` blocks, which map 1:1 onto our
  `endless:driftwood_plank` and `endless:decor_ocean_driftwood_*` set.
  Porting is a find/replace plus a Java->Bedrock NBT conversion.

### Pirates Awakened (MIT) — small set, still useful
- Modrinth `pirates-awakened`, MIT, v1.0.0. 4 structures: shipwreck_rock,
  cannon_tower, house, campfire. Small, vanilla-ish, cheap to port.

### Hopo Better Underwater Ruins (LGPL-3.0-or-later) — big underwater content
- Modrinth `hopo-better-underwater-ruins`, 11.9M downloads, updated 2026-09.
  Underwater ruins, cities, fossils; per-file license headers required in a
  port. Largest ready-made underwater library that is legally portable.

### YUNG's Better Ocean Monuments (LGPL-3.0)
- ~200 structure pieces (kelp/monument pieces). Monument-focused, not ships.
  Only if we want to rebuild ocean monuments; low priority for this project.

### Moog's Ocean Structures — excluded (structures are ARR)
### Atlantis (LGPL-3.0) — ocean dimension + shipwreck w/ treasure; heavy port, low priority
### Trek (MIT) — 903 structures but 90% villages/outposts; only ~4 ship pieces. Not useful for us.

### Bedrock-native packs — all All Rights Reserved (cannot bundle; permission or recommendation only)
Lost World: Forgotten Structures; Abandoned & Ruin Structures; Salt & Ships;
Monster Structures; Aqueous Depths; Beneath The Sea; Gräf Ships; Ocean
Monument Expansion. None can be included without the author's written OK.

### Suggested order (pending user's pick)
1. Oceanopolis (MIT) — 10 structures, hours of work, fills "rafts/boats" gap.
2. Valkyrien Pirates (MIT) — pick 2-3 ships/wrecks to convert (whydah,
   queen-annes-revenge, wrecked-whydah). Days of work, highest payoff.
3. Hopo BUR (LGPL) — port 2-3 ruins if we want ancient ruins fast.
4. Ask permission on 1-2 Bedrock-native packs for structures we love;
   fall back to original builds otherwise.

## 2026-11-27 (3rd pass) — ported and committed

`experiments/ported_ships/` now holds 29 converted structures (19 Valkyrien
Pirates, 10 Oceanopolis), all MIT-licensed, converted by `tools/port_structure.py`
with attribution in `THIRD_PARTY_NOTICES.md` and source pins in
`experiments/ported_ships/README.md`. Loot tables are wired to our ships'
tables; `og_seaopolis_sphere` is now "The Drowned Reliquary" (full dive set).
Spawner positions are preserved in the JSON sidecars for the world-gen pass.
Not yet in-game: structures are not referenced by the addon or any world; the
showcase world is still pending (needs a Bedrock server or an offline world
builder).
