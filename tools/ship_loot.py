"""Native Bedrock loot tables: rolls happen on first access and persist normally.

Odds model, per variant (same structure for every role):
  - base table: role-specific weighted entries; quantities scale down with decay
  - 'empty' weight rises sharply for worse ships (dead chests are the norm below deck)
  - a second pool grants a rare find (diamond / heart of the sea / golden apple);
    abandoned ships lose the heart of the sea and almost never roll anything good
  - abandoned ships also get junk entries (bone, rotten flesh, sticks, spider eyes)
"""
from sea_life import save

ROLES = {
 'crew':[('bread',8,1,4),('string',6,1,5),('paper',5,1,4),('emerald',1,1,2)],
 'supplies':[('iron_ingot',5,1,5),('copper_ingot',6,2,8),('coal',8,2,8),('torch',8,3,12),('leather',5,1,4)],
 'cargo':[('spruce_planks',9,4,20),('iron_nugget',7,3,14),('string',7,2,9),('coal',7,2,9),('gold_ingot',1,1,3)],
 'salvage':[('bone',8,1,8),('rotten_flesh',7,1,5),('iron_nugget',7,1,10),('amethyst_shard',3,1,4),('emerald',1,1,3)],
 'pantry':[('endless:food_kelp_roll',7,1,4),('endless:food_salted_cod',7,1,4),('endless:food_seafood_stew',2,1,2),('bread',7,1,5),('carrot',5,1,5)],
 'armory':[('arrow',12,5,20),('gunpowder',8,2,8),('iron_ingot',5,1,4),('crossbow',1,1,1),('iron_sword',1,1,1)],
 'vault':[('gold_ingot',8,2,7),('emerald',8,2,8),('amethyst_shard',7,2,7),('iron_ingot',6,3,8),('gold_nugget',10,5,18)],
 'captain':[('emerald',6,1,5),('gold_ingot',6,1,4),('book',5,1,4),('compass',2,1,1),('amethyst_shard',5,1,4)],
 'navigation':[('paper',9,3,12),('book',5,1,3),('compass',3,1,1),('spyglass',2,1,1),('clock',1,1,1)],
 'trap':[('gold_ingot',8,3,9),('emerald',6,2,6),('amethyst_shard',6,4,8),('golden_carrot',2,2,4)],
}

# Decay profile per variant: empty weight, quantity scale, roll range, rare-find pool.
VARIANTS = {
 'new':      {'empty': 3,  'qty': 1.0, 'rolls': (2, 6), 'dive_empty': 88,
              'rare': [('minecraft:diamond',6,1,2),('minecraft:heart_of_the_sea',1,1,1),('minecraft:golden_apple',3,1,1)],
              'rare_empty': 90, 'junk': []},
 'tattered': {'empty': 9,  'qty': 0.7, 'rolls': (2, 5), 'dive_empty': 92,
              'rare': [('minecraft:diamond',3,1,1),('minecraft:golden_apple',1,1,1)],
              'rare_empty': 94, 'junk': [('minecraft:bone',3,1,3),('minecraft:rotten_flesh',2,1,3)]},
 'abandoned':{'empty': 18, 'qty': 0.5, 'rolls': (1, 4), 'dive_empty': 96,
              'rare': [('minecraft:diamond',1,1,1)],
              'rare_empty': 97, 'junk': [('minecraft:bone',5,2,5),('minecraft:rotten_flesh',4,2,5),
                                          ('minecraft:stick',3,2,6),('minecraft:spider_eye',2,1,2)]},
}

def scaled(n, factor, floor=1):
    return max(floor, int(n * factor + 0.5))

def build(bp):
    for variant, prof in VARIANTS.items():
        for role, choices in ROLES.items():
            entries = []
            for name, weight, lo, hi in choices:
                lo2, hi2 = scaled(lo, prof['qty']), scaled(hi, prof['qty'])
                entries.append({'type': 'item',
                                'name': name if ':' in name else 'minecraft:' + name,
                                'weight': weight,
                                'functions': [{'function': 'set_count',
                                               'count': {'min': lo2, 'max': hi2}}]})
            for name, weight, lo, hi in prof['junk']:
                entries.append({'type': 'item',
                                'name': name,
                                'weight': weight,
                                'functions': [{'function': 'set_count',
                                               'count': {'min': lo, 'max': hi}}]})
            entries.append({'type': 'empty', 'weight': prof['empty']})
            rolls = {'min': prof['rolls'][0], 'max': prof['rolls'][1] if role in ['vault', 'cargo'] else prof['rolls'][1] - 1}
            pools = [{'rolls': rolls, 'entries': entries}]
            if role in ['armory', 'vault', 'cargo']:
                pools.append({'rolls': 1, 'entries': [
                    {'type': 'item', 'name': 'endless:deep_sea_helmet', 'weight': 2},
                    {'type': 'item', 'name': 'endless:oxygen_tank', 'weight': 2},
                    {'type': 'item', 'name': 'endless:flippers', 'weight': 2},
                    {'type': 'item', 'name': 'endless:dive_leggings', 'weight': 2},
                    {'type': 'empty', 'weight': prof['dive_empty']},
                ]})
            if role in ['vault', 'captain', 'salvage', 'trap']:
                pools.append({'rolls': 1,
                              'entries': [{'type': 'empty', 'weight': prof['rare_empty']}] +
                                         [{'type': 'item', 'name': n, 'weight': w,
                                            'functions': [{'function': 'set_count', 'count': {'min': lo, 'max': hi}}]}
                                          for n, w, lo, hi in prof['rare']]})
            save(bp / f'loot_tables/ships/{variant}_{role}.json', {'pools': pools})
    # The Drowned Reliquary (oceanopolis sphere): all four dive pieces guaranteed.
    save(bp / 'loot_tables/ships/reliquary.json', {'pools': [
        {'rolls': 1, 'entries': [
            {'type': 'item', 'name': 'endless:deep_sea_helmet'},
            {'type': 'item', 'name': 'endless:oxygen_tank'},
            {'type': 'item', 'name': 'endless:flippers'},
            {'type': 'item', 'name': 'endless:dive_leggings'},
        ]},
        {'rolls': 1, 'entries': [
            {'type': 'item', 'name': 'minecraft:heart_of_the_sea', 'weight': 1},
            {'type': 'item', 'name': 'minecraft:prismarine_crystals', 'weight': 4,
             'functions': [{'function': 'set_count', 'count': {'min': 2, 'max': 6}}]},
            {'type': 'item', 'name': 'minecraft:prismarine_shard', 'weight': 6,
             'functions': [{'function': 'set_count', 'count': {'min': 4, 'max': 10}}]},
            {'type': 'empty', 'weight': 3},
        ]},
    ]})

if __name__ == '__main__':
    # Print the effective odds so the tables can be eyeballed without the game.
    for variant, prof in VARIANTS.items():
        print(f'== {variant} (empty {prof["empty"]}, qty x{prof["qty"]}, rolls {prof["rolls"]}, rare pool empty {prof["rare_empty"]})')
        for role in ROLES:
            weights = [w for _, w, _, _ in ROLES[role]] + [j[1] for j in prof['junk']] + [prof['empty']]
            total = sum(weights)
            p_empty = round(100 * prof['empty'] / total, 1)
            print(f'  {role:11s} empty {p_empty:5.1f}%  total weight {total}')
