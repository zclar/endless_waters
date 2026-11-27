"""Port Java Edition .nbt structures (ships, ruins) to Bedrock .mcstructure files.

Usage:
    python3 tools/port_structure.py <input.nbt|jar:inner/path.nbt> <output_dir> [--name NAME]

Only blocks present in the source are mapped; anything unrecognized is reported
and skipped (air). Chests keep their Java loot tables, remapped onto our
Bedrock tables. Entities are dropped (crew is spawned by the world builder).
"""
import gzip
import io
import json
import struct
import sys
import zipfile
from pathlib import Path

import nbtlib

ROOT = Path(__file__).resolve().parents[1]

# Bedrock facing conventions
FACING_H = {'north': 2, 'south': 3, 'west': 4, 'east': 5}   # facing_direction (2-5)
STAIR_DIR = {'east': 0, 'west': 1, 'south': 2, 'north': 3}  # weirdo_direction
DOOR_DIR = {'east': 0, 'south': 1, 'west': 2, 'north': 3}   # door/trapdoor direction
BED_DIR = {'south': 0, 'west': 1, 'north': 2, 'east': 3}    # bed direction
ANVIL_DIR = {'north': 0, 'east': 1, 'south': 2, 'west': 3}

CHEST_LOOT = {
    'pirates:barrels/sailmaker': 'new_cargo',
    'pirates:barrels/carpenter': 'new_cargo',
    'pirates:barrels/fisher': 'new_cargo',
    'pirates:barrels/cannoneer': 'new_armory',
    'pirates:barrels/cartographer': 'new_navigation',
    'pirates:barrels/sailor': 'new_crew',
    'pirates:barrels/cook': 'new_pantry',
    'minecraft:chests/buried_treasure': 'new_vault',
    'minecraft:chests/shipwreck_treasure': 'new_vault',
}
CONTAINER_ENTITY = {'minecraft:chest': 'Chest', 'minecraft:trapped_chest': 'Chest',
                    'minecraft:barrel': 'Barrel'}


def b_bool(v):
    return str(v).lower() == 'true'


def drop(_):
    return None


def simple_props(p, keep):
    return {k: v for k, v in p.items() if k in keep}


def convert_block(name, p):
    """Return (bedrock_name, bedrock_states) or None to drop the block."""
    n = name.split(':', 1)[1] if ':' in name else name
    p = {k: str(v) for k, v in p.items()}

    # --- modded blocks from Valkyrien Pirates / vs_eureka ---
    if n in ('dispenser_cannon_block', 'cannon_priming_block'):
        return 'minecraft:dispenser', {'facing_direction': FACING_H.get(p.get('facing', 'north'), 2)}
    if n == 'crew_spawner_block' or n == 'motion_invoking_block':
        return None  # crew is spawned by our world builder, physics is not portable
    if n == 'floater':
        return 'minecraft:dark_oak_planks', {}
    if n in ('spruce_ship_helm', 'dark_oak_ship_helm'):
        return 'endless:decor_ocean_ships_wheel', {'minecraft:cardinal_direction': p.get('facing', 'north')}
    if n == 'anchor':
        return 'endless:decor_ocean_anchor', {'minecraft:cardinal_direction': p.get('facing', 'north')}

    # --- stairs: drop shape (Bedrock has no stair shape state) ---
    if n.endswith('_stairs'):
        return f'minecraft:{n}', {'weirdo_direction': STAIR_DIR.get(p.get('facing', 'north'), 3),
                                  'upside_down_bit': b_bool(p.get('half') == 'top')}

    # --- slabs: double -> full block ---
    if n.endswith('_slab'):
        if p.get('type') == 'double':
            full = {'oak_slab': 'oak_planks', 'spruce_slab': 'spruce_planks',
                    'dark_oak_slab': 'dark_oak_planks', 'mangrove_slab': 'mangrove_planks',
                    'acacia_slab': 'acacia_planks', 'nether_brick_slab': 'nether_bricks'}.get(n)
            if full is None:
                full = n[:-5]  # e.g. polished_andesite_slab -> polished_andesite
            return f'minecraft:{full}', {}
        return f'minecraft:{n}', {'vertical_half': 'top' if p.get('type') == 'top' else 'bottom'}

    # --- doors ---
    if n.endswith('_door'):
        return f'minecraft:{n}', {'direction': DOOR_DIR.get(p.get('facing', 'north'), 3),
                                  'door_hinge_bit': p.get('hinge') == 'right',
                                  'open_bit': b_bool(p.get('open')),
                                  'upper_block_bit': p.get('half') == 'upper'}

    # --- trapdoors ---
    if n.endswith('_trapdoor'):
        return f'minecraft:{n}', {'direction': DOOR_DIR.get(p.get('facing', 'north'), 3),
                                  'open_bit': b_bool(p.get('open')),
                                  'upside_down_bit': p.get('half') == 'top'}

    # --- walls: Java up/low/tall -> Bedrock wall_post_bit + wall_connection_type_* ---
    if n.endswith('_wall'):
        states = {'wall_post_bit': b_bool(p.get('up', 'true'))}
        for side in ('north', 'east', 'south', 'west'):
            v = p.get(side, 'none')
            states[f'wall_connection_type_{side}'] = {'none': 'none', 'low': 'short', 'tall': 'tall'}.get(v, 'none')
        return f'minecraft:{n}', states

    # --- fences / panes: Bedrock has no connection states ---
    if n.endswith('_fence') or n.endswith('_pane'):
        return f'minecraft:{n}', {}

    # --- chests / dispensers / furnaces / barrels / ladders / lecterns / etc ---
    if n in ('chest', 'trapped_chest', 'dispenser', 'furnace', 'smoker', 'blast_furnace',
             'ladder', 'stonecutter', 'cartography_table', 'loom', 'lectern'):
        return f'minecraft:{n}', {'facing_direction': FACING_H.get(p.get('facing', 'north'), 2)}

    if n == 'barrel':
        facing = p.get('facing', 'up')
        fd = {'up': 1, 'down': 0}.get(facing, FACING_H.get(facing, 2))
        return 'minecraft:barrel', {'facing_direction': fd, 'open_bit': b_bool(p.get('open'))}

    if n == 'grindstone':
        return 'minecraft:stonecutter', {'facing_direction': FACING_H.get(p.get('facing', 'north'), 2)}

    # --- beds ---
    if n.endswith('_bed'):
        return f'minecraft:{n}', {'direction': BED_DIR.get(p.get('facing', 'south'), 0),
                                  'head_piece_bit': p.get('part') == 'head',
                                  'occupied_bit': b_bool(p.get('occupied'))}

    # --- bells ---
    if n == 'bell':
        return 'minecraft:bell', {'direction': DOOR_DIR.get(p.get('facing', 'north'), 3),
                                  'attachment': p.get('attachment', 'floor')}

    # --- signs ---
    if n.endswith('_wall_sign') or n.endswith('_wall_hanging_sign'):
        return f'minecraft:{n}', {'facing_direction': FACING_H.get(p.get('facing', 'north'), 2)}

    # --- chain / log / wood axes ---
    if n in ('chain',) or n.endswith('_log') or n.endswith('_wood'):
        return f'minecraft:{n}', {'pillar_axis': p.get('axis', 'y')}

    # --- walls with Java wall_sign handled above; hanging sign floor variants ---
    if n.endswith('_hanging_sign'):
        return f'minecraft:{n}', {}

    # --- anvil ---
    if n == 'anvil':
        return 'minecraft:anvil', {'anvil_direction': ANVIL_DIR.get(p.get('facing', 'north'), 0)}

    # --- levers ---
    if n == 'lever':
        face = p.get('face', 'wall')
        facing = p.get('facing', 'north')
        if face == 'floor':
            d = 'up_north_south' if facing in ('north', 'south') else 'up_east_west'
        elif face == 'ceiling':
            d = 'down_north_south' if facing in ('north', 'south') else 'down_east_west'
        else:
            d = facing if facing in ('north', 'south', 'east', 'west') else 'north'
        return 'minecraft:lever', {'lever_direction': d}

    # --- chiseled bookshelf ---
    if n == 'chiseled_bookshelf':
        states = {'facing_direction': FACING_H.get(p.get('facing', 'north'), 2)}
        for i in range(6):
            states[f'slot_{i}_occupied'] = b_bool(p.get(f'slot_{i}_occupied'))
        return 'minecraft:chiseled_bookshelf', states

    # --- simple pass-through with boolean/int coercion ---
    if n == 'redstone_lamp':
        return 'minecraft:redstone_lamp', {'lit': b_bool(p.get('lit'))}
    if n.startswith(('candle',)) or n.endswith('_candle') or n == 'candle':
        states = {}
        if 'candles' in p: states['candles'] = int(p['candles'])
        states['lit'] = b_bool(p.get('lit'))
        return f'minecraft:{n}', states
    if n == 'sea_pickle':
        return 'minecraft:sea_pickle', {'pickles': int(p.get('pickles', '1'))}
    if n == 'note_block':
        return 'minecraft:note_block', {}
    if n == 'suspicious_sand':
        return 'minecraft:suspicious_sand', {}
    if n == 'decorated_pot':
        return 'minecraft:decorated_pot', {}

    # --- default: keep name, keep only simple scalar states with safe types ---
    simple = {}
    for k, v in p.items():
        if k in ('waterlogged',):
            continue
        if v in ('true', 'false'):
            simple[k] = v == 'true'
        elif v.isdigit():
            simple[k] = int(v)
        else:
            simple[k] = v
    return f'minecraft:{n}', simple


def load_structure(path):
    if str(path).endswith('.jar'):
        raise ValueError('pass jar:entry instead')
    raw = Path(path).read_bytes()
    return nbtlib.File.load(io.BytesIO(raw), byteorder='big', gzipped=True)


def convert_file(source, entry=None):
    if entry is not None:
        with zipfile.ZipFile(source) as z:
            raw = z.read(entry)
        f = nbtlib.File.load(io.BytesIO(raw), byteorder='big', gzipped=True)
    else:
        f = load_structure(source)
    size = [int(v) for v in f['size']]
    palette = f['palette']
    blocks = {}
    loot = []
    skipped = {}
    for b in f['blocks']:
        idx = int(b['state'])
        entry_pal = palette[idx]
        name = str(entry_pal['Name'])
        props = entry_pal.get('Properties', {})
        converted = convert_block(name, props)
        if converted is None:
            skipped[name] = skipped.get(name, 0) + 1
            continue
        cname, cstates = converted
        if cname == 'minecraft:air':
            continue
        x, y, z = (int(v) for v in b['pos'])
        blocks[(x, y, z)] = (cname, tuple(sorted(cstates.items())))
        if 'nbt' in b and 'LootTable' in b['nbt'] and cname in CONTAINER_ENTITY:
            table = str(b['nbt']['LootTable'])
            role = CHEST_LOOT.get(table, 'new_cargo')
            loot.append({'position': [x, y, z], 'role': role,
                         'table': f'loot_tables/ships/{role}.json'})
    return size, blocks, loot, skipped


def bedrock_structure(size, blocks, loot, box=None):
    """Serialize to Bedrock .mcstructure bytes. `box` = (x0, y0, z0, x1, y1, z1) sub-box."""
    if box is None:
        box = (0, 0, 0, size[0], size[1], size[2])
    x0, y0, z0, x1, y1, z1 = box
    sx, sy, sz = x1 - x0, y1 - y0, z1 - z0
    sub = {}
    for (x, y, z), v in blocks.items():
        if x0 <= x < x1 and y0 <= y < y1 and z0 <= z < z1:
            sub[(x - x0, y - y0, z - z0)] = v
    sub_loot = []
    for entry in loot:
        x, y, z = entry['position']
        if x0 <= x < x1 and y0 <= y < y1 and z0 <= z < z1:
            sub_loot.append({**entry, 'position': [x - x0, y - y0, z - z0]})
    size = (sx, sy, sz)
    blocks = sub
    loot = sub_loot
    palette = list(dict.fromkeys(v[0] for v in blocks.values()))
    ids = {name: i for i, name in enumerate(palette)}

    def nbt_string(value):
        data = value.encode('utf8')
        return struct.pack('<H', len(data)) + data

    def payload(kind, value):
        if kind in (1, 3, 4):
            if not isinstance(value, int):
                raise TypeError(f'kind {kind} got {type(value).__name__}: {value!r}')
            return struct.pack({1: '<b', 3: '<i', 4: '<q'}[kind], value)
        if kind == 8:
            return nbt_string(value)
        if kind == 9:
            subtype, items = value
            return bytes([subtype]) + struct.pack('<i', len(items)) + b''.join(payload(subtype, i) for i in items)
        if kind == 10:
            return b''.join(bytes([tag]) + nbt_string(key) + payload(tag, val)
                            for key, (tag, val) in value.items()) + b'\0'
        raise ValueError(kind)

    indices = []
    for x in range(sx):
        for y in range(sy):
            for z in range(sz):
                b = blocks.get((x, y, z))
                indices.append(ids[b[0]] if b else -1)

    palette_entries = []
    for name in palette:
        states = {}
        for _, (n, st) in ((p, v) for p, v in blocks.items()):
            if n == name:
                states = dict(st)
                break
        palette_entries.append({
            'name': (8, name),
            'version': (3, 18168865),
            'states': (10, {k: (1 if isinstance(v, bool) else 3 if isinstance(v, int) else 8, v)
                             for k, v in states.items()}),
        })

    block_position_data = {}
    for entry in loot:
        x, y, z = entry['position']
        idx = (x * sy + y) * sz + z
        entity_id = {'minecraft:chest': 'Chest', 'minecraft:trapped_chest': 'Chest',
                     'minecraft:barrel': 'Barrel'}.get(blocks[(x, y, z)][0], 'Chest')
        block_position_data[str(idx)] = (10, {'block_entity_data': (10, {
            'id': (8, entity_id),
            'x': (3, x), 'y': (3, y), 'z': (3, z),
            'isMovable': (1, True),
            'LootTable': (8, entry['table']),
            'LootTableSeed': (4, 0),
        })})

    data = {
        'format_version': (3, 1),
        'size': (9, (3, [sx, sy, sz])),
        'structure_world_origin': (9, (3, [0, 0, 0])),
        'structure': (10, {
            'block_indices': (9, (9, [(3, indices), (3, [-1] * len(indices))])),
            'entities': (9, (10, [])),
            'palette': (10, {'default': (10, {
                'block_palette': (9, (10, palette_entries)),
                'block_position_data': (10, block_position_data),
            })}),
        }),
    }
    return b'\x0a\x00\x00' + payload(10, data)


def main():
    args = sys.argv[1:]
    if len(args) < 2:
        print(__doc__)
        return 1
    src, out_dir = args[0], Path(args[1])
    entry = None
    if ':' in src and src.endswith('.jar') is False and Path(src.split(':', 1)[0]).suffix == '.jar':
        src, entry = src.split(':', 1)
    name = Path(entry or src).stem
    out_dir.mkdir(parents=True, exist_ok=True)
    size, blocks, loot, skipped = convert_file(src, entry)
    print(f'{name}: size {size}, blocks {len(blocks)}, chests {len(loot)}')
    if skipped:
        print('   dropped:', dict(sorted(skipped.items(), key=lambda kv: -kv[1])))
    MAX = 64  # Bedrock structure footprint limit per horizontal axis
    xs = list(range(0, size[0], MAX))
    zs = list(range(0, size[2], MAX))
    parts = []
    if len(xs) == 1 and len(zs) == 1:
        data = bedrock_structure(size, blocks, loot)
        out = out_dir / f'{name}.mcstructure'
        out.write_bytes(data)
        print('   wrote', out, len(data), 'bytes')
        parts.append({'file': out.name, 'offset': [0, 0, 0], 'size': list(size)})
    else:
        for xi, x0 in enumerate(xs):
            for zi, z0 in enumerate(zs):
                box = (x0, 0, z0, min(x0 + MAX, size[0]), size[1], min(z0 + MAX, size[2]))
                part_name = f'{name}_{xi}_{zi}'
                if not any(box[0] <= p[0] < box[3] and box[2] <= p[2] < box[5] for p in blocks):
                    print(f'   skip empty piece {part_name}')
                    continue
                data = bedrock_structure(size, blocks, loot, box)
                (out_dir / f'{part_name}.mcstructure').write_bytes(data)
                parts.append({'file': f'{part_name}.mcstructure',
                              'offset': [box[0], box[1], box[2]],
                              'size': [box[3] - box[0], box[4] - box[1], box[5] - box[2]]})
                print('   wrote', out_dir / f'{part_name}.mcstructure', len(data), 'bytes')
    palette = list(dict.fromkeys(v[0] for v in blocks.values()))
    idx = {b: i for i, b in enumerate(palette)}
    states_of = {}
    for b in palette:
        for _, (n, st) in blocks.items():
            if n == b:
                states_of[b] = dict(st)
                break
    (out_dir / f'{name}.json').write_text(json.dumps({
        'size': size,
        'parts': parts,
        'palette': [{'name': b, 'states': states_of[b]} for b in palette],
        'blocks': [[*p, idx[v[0]]] for p, v in blocks.items()],
        'loot': loot,
    }))
    return 0


if __name__ == '__main__':
    sys.exit(main())
