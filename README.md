# Arcane Wanderer - Game Design Document

## Game Overview

**Genre**: Adventure RPG with Collectible Card Game mechanics  
**Platform**: Desktop (Python)  
**Target Audience**: RPG enthusiasts  

Arcane Wanderer combines overworld exploration, resource management. Players traverse a procedurally generated world map, collecting cards and resources wh[...]

---

## Game Type & Core Mechanics

### Game Type
- **Primary**: Adventure RPG with card battle system
- **Perspective**: Top-down 2D tile-based map
- **Progression**: Non-linear exploration with story gates

### Core Gameplay Loop
1. Explore the overworld map to discover locations
2. Collect resources 
5. Complete objectives to progress story
6. use different types of dust to craft spells
7. Player can either shoot at simple enemies (2d platform style)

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

---

## Resource Management

### Primary Resources
- **Gold**: Currency for purchasing cards, food, and items
- **Health Points**: Persistent across exploration; restored in cities
- **Food/Supplies**: Prevents movement penalties [page:1]

### Inventory System
- Consumable items (healing, teleportation scrolls)
- Quest items and artifacts
- Equipped abilities/enhancements

---

## Technical Requirements

### Python Framework
- **Game Engine**: Pygame or Pyglet for 2D rendering
- **UI Library**: Pygame GUI or custom implementation
