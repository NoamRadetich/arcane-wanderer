"""inventory and spell,element needed to craft is the key
list --> quantity of the element, key to craft, spell crafted, quantity of the spell"""

dust_and_magic = {
    "Fire Dust": [0, "1", "Fire Spell", 2, "z"],
    "River Dust": [0, "2", "River Spell", 2, "x"],
    "Magic Dust": [0, "3", "Storm Spell", 2, "c"],
    "bonepile": [0, "4", "Necromancer Spell", 2, "v"],
    "Blood Dust": [0, "5", "Blood Spell", 10, "b"],
}


inventory = {
    "Healing Potion": 0,
    "Mana Potion": 0,
    "Coin": 0,
    "Keys": 0,
}

# Tier 2 spells require specific tier 1 spells to be unlocked

tier_two_spells = {
    "Steam Burst": [("Fire Dust", "River Dust"), "a"],
    # "Ashen Grasp": False,
    # "Guided Flame": False,
}

# Tier 3 spells require specific tier 2 spells to be unlocked

tier_three_spells = {
    "Dragon Fire Spell": False,
    "Tempest Roar": False,
    "Enchanted Fire": False,
}

# Tier 4 spells require special unlock

tier_four_spells = {
    "Inferno Maelstrom": False,
    "Glacial Citadel": False,
}
