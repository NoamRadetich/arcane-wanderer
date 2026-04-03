# Arcane Wanderer - Game Design Document

## Game Overview

**Genre**: Adventure RPG with Collectible Card Game mechanics  
**Platform**: Desktop (Python)  
**Target Audience**: Card game and RPG enthusiasts  
**Core Inspiration**: Magic: The Gathering (1997) - Shandalar

Arcane Wanderer combines overworld exploration, resource management, and tactical card-based combat [page:1]. Players traverse a procedurally generated world map, collecting cards and resources while preventing rival mages from conquering the realm through strategic duels.

---

## Game Type & Core Mechanics

### Game Type
- **Primary**: Adventure RPG with card battle system
- **Secondary**: Collectible deck-builder
- **Perspective**: Top-down 2D tile-based map
- **Progression**: Non-linear exploration with story gates

### Core Gameplay Loop
1. Explore the overworld map to discover locations
2. Collect resources 
3. Engage in card-based duels when triggered
4. Upgrade deck and character abilities
5. Complete objectives to progress story
6. use different types of dust to craft cards
7. Player can either shoot at simple enemies (2d platform style) or fight special enemies in card duels (card game style)

---

## Exploration System

### World Map
- **Structure**: Tile-based grid with fog-of-war
- **Movement**: Real-time click-to-move or WASD controls
- **Visibility**: Tiles reveal as player approaches (exploration mechanic) [page:1]

### Points of Interest
- **Cities/Towns**: Trading hubs, quest givers, card shops, healing
- **Dungeons**: Multi-floor challenges with cumulative damage [page:1]
- **Enemy Strongholds**: Boss locations for story progression
- **Random Encounters**: Roaming enemies that trigger duels
- **Special Events**: Riddles, treasure chests, shrines

### Encounter System
- Enemies patrol map 
- Interception triggers duel mode [page:1]
- Option to pay gold to avoid combat
- Terrain restrictions: enemies stay in matching zones [page:1]

---

## Resource Management

### Primary Resources
- **Gold**: Currency for purchasing cards, food, and items
- **Cards**: Collected through victories, purchases, and discoveries
- **Health Points**: Persistent across exploration; restored in cities
- **Food/Supplies**: Prevents movement penalties [page:1]
- **Color Gems/Amulets**: Special currency for rare cards and abilities [page:1]

### Inventory System
- Card collection (deck builder interface)
- Consumable items (healing, teleportation scrolls)
- Quest items and artifacts
- Equipped abilities/enhancements

---

## Trading & Interaction

### City Mechanics
- **Card Shops**: Buy/sell cards based on city's color alignment [page:1]
- **Quests**: Fetch quests, bounties, delivery missions
- **Services**: Healing, deck advice, storage
- **News**: Intel about enemy movements and dungeon locations

### Economy
- Dynamic card prices based on rarity
- Quest rewards: gold, cards, special items
- Gem trading for rare cards [page:1]
- Risk/reward: wagering cards in duels [page:1]

---

## Card Duel System

### Duel Triggers
- Random enemy encounters on map
- Boss battles in dungeons/strongholds
- Story-mandated duels
- Optional challenge duels in cities

### Combat Interface
- Turn-based card game system
- Two-zone display: player area (bottom) and opponent area (top) [page:1]
- Life counter tracking for both players
- Mana/resource system for playing cards
- Phase-based gameplay (draw, main, combat, end)

### Card Mechanics (Simplified Magic-like)
- **Card Types**: Creatures, Spells, Enchantments, Artifacts
- **Combat**: Creature-based attacking and blocking
- **Victory Condition**: Reduce opponent life to 0

### Special Duel Rules
- Pre-placed cards for certain enemies [page:1]
- Modified starting life totals
- Global effects in dungeons [page:1]

---

## Progression System

### Character Advancement
- **Abilities**: Unlock special powers (mana etc.)
- **Deck Improvement**: Acquire stronger cards over time

### Deck Building
- Construct custom decks from collected cards
- Minimum/maximum deck size rules
- Pre-built starter decks by difficulty [page:1]
- the cards can be either crafted with dust or traded in the cities

### Difficulty Scaling
- Starting resources and deck power based on difficulty selection [page:1]
- Enemy deck strength increases over time
- Boss enemies have unique advantages [page:1]

---

## Technical Requirements

### Python Framework
- **Game Engine**: Pygame or Pyglet for 2D rendering
- **UI Library**: Pygame GUI or custom implementation
- **Data Management**: JSON/SQLite for card database and save system

### Core Modules

#### 1. Game State Manager
- Main game loop
- Scene transitions (map → duel → city)
- Save/load functionality
- Event system

#### 2. Map & Exploration Engine
- Procedural map generation
- Tile-based rendering with sprite sheets
- Fog-of-war system
- Collision detection
- Enemy AI pathfinding (basic patrol patterns)

#### 3. Card System
- Card class hierarchy (base card → creature/spell/etc.)
- Deck builder interface
- Card database loader
- Mana system implementation

#### 4. Duel Engine
- Turn-based state machine
- Combat phase manager
- Card effect resolver
- AI opponent decision-making (rule-based or simple heuristics)
- Animation system for card plays

#### 5. UI System
- Inventory screen
- Deck editor
- City interaction menus
- Combat interface
- HUD (health, resources, mini-map)

#### 6. Resource & Economy Manager
- Gold tracking
- Card collection database
- Quest system
- Trading logic

#### 7. Audio System (Optional)
- Background music per zone
- Sound effects for card plays and combat
- Ambient exploration sounds

### Data Structures
```python
# Example card data structure
{
  "id": "card_001",
  "name": "Flame Bolt",
  "type": "spell",
  "cost": {"red": 1},
  "effect": {"damage": 3, "target": "creature_or_player"},
  "rarity": "common"
}

# Example save data structure
{
  "player": {
    "position": ,
    "health": 20,
    "gold": 150,
    "inventory": [...],
    "deck": [...],
    "mana_links": 3
  },
  "world_state": {
    "explored_tiles": [...],
    "defeated_enemies": [...],
    "mage_progress": {...}
  }
}




