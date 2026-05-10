# Arcane Wanderer - Portfolio Project

A top-down 2D adventure RPG built with Python and Pygame that demonstrates professional game development practices, software architecture, and technical problem-solving.

## 🎯 Project Overview

Arcane Wanderer is a fully playable game showcasing clean architecture, performance optimization, and advanced game mechanics. The player explores a tile-based world, collects resources, crafts spells, and battles enemies using a dynamic spell system.

---

## 🛠️ Technical Skills Demonstrated

### Game Architecture & Design Patterns

- **Sprite Management**: Custom `allSpritesOffset` class with layered rendering (ground, objects, flying creatures) for proper depth sorting
- **State Management**: Location-based state system tracking player context (shrine, node, exploration)
- **Event System**: Dynamic spawning events using Pygame's timer system for autonomous object creation
- **Component-Based Design**: Reusable sprite classes (`TimeUpdate` mixin, `Animation`, `Spell`, `GroundEnemy`, `FlyingEnemy`)

### Performance Optimization

- **Distance-Based Culling**: Spatial optimization to reduce collision checks only for nearby sprites
- **Sprite Layering**: Efficient rendering through separate layer groups (ground, object, flying) 
- **Smooth Fade System**: Radius-based alpha blending for seamless entity visibility transitions
- **Delta Time**: Frame-independent movement and animations using `dt` calculations

### Python & OOP

- **Inheritance & Mixins**: `TimeUpdate` mixin for sprite lifecycle management; multiple inheritance for specialized sprites
- **Resource Management**: Dynamic resource loading with fallback paths for both script and PyInstaller executables
- **Dictionary-Driven Configuration**: Centralized config dictionaries for spawning, crafting, UI, and location rules
- **Pathfinding & Direction Logic**: Vector-based movement with deadzone calculations for smooth AI behavior

### Game Systems

**Spell Crafting System**
- Multi-tier spell progression (Tier 1-4)
- Resource collection and conversion
- Node-based enhanced casting mechanics
- Circular and directional spell patterns

**Collision Detection**
- Axis-separated collision checking for smooth movement
- Separate collision rect for fine-grained interaction
- Dynamic enemy AI with player-following behavior

**Camera & Rendering**
- Custom camera offset system for smooth scrolling
- Dynamic day/night cycle using sine wave oscillation
- Ground layer switching based on lighting conditions
- Depth-sorted rendering for correct visual layering

**UI & HUD**
- Dynamic info window displaying player stats and inventory
- Crafting menu system with visual feedback
- Location-based status messages
- Configurable menu layouts

### Data Management

- **Tiled Map Integration**: PyTMX for loading complex tile-based maps with multiple layers
- **Sprite Sheet Loading**: Automated loading and sorting of animation frames
- **Inventory System**: Persistent inventory with item tracking and crafting recipes
- **Type Safety**: Type hints throughout codebase for clarity and IDE support

### Code Organization

```
arcane-wanderer/
├── main.py              # Game loop and core logic
├── player.py            # Player sprite and controls
├── camera.py            # Custom camera/rendering system
├── spell_sprites.py     # Spell mechanics and rendering
├── flying_enemies.py    # Flying entity AI
├── ground_enemies.py    # Ground entity AI
├── sprites.py           # Base sprite classes and mixins
├── inventory_and_spells.py  # Game balance and progression data
└── utilities.py         # Resource loading and constants
```

---

## 🎮 Gameplay Features

### Core Mechanics
- **Real-time Movement**: Smooth, normalized diagonal movement
- **Spell System**: Multiple spell types with different behaviors (linear, circular, homing)
- **Enemy AI**: Follow-player, directional, and specialized dragon behaviors
- **Resource Collection**: Dust gathering and spell crafting
- **Location Interactions**: Shrine and node mechanics with enhanced abilities

### Visual Systems
- **Animation System**: Frame-based animations with variable speeds
- **Parallax Camera**: Smooth camera offset with target tracking
- **Dynamic Lighting**: Day/night cycle affecting rendered layers
- **Radius-Based Fade**: Smooth visibility transitions based on distance

---

## 🔧 Technologies & Libraries

- **Pygame Community Edition (2.5.6+)**: 2D rendering and game loop
- **PyTMX (3.32+)**: Tiled map file parsing and integration
- **Pymunk (7.2.0+)**: Physics engine integration
- **PyInstaller (6.18.0+)**: Cross-platform executable packaging
- **Python 3.13+**: Modern Python with type hints

---

## 📊 Code Quality Highlights

- **Clean Code**: Descriptive naming, modular functions, single responsibility principle
- **Documentation**: Inline comments explaining complex logic (collision detection, animations, UI)
- **Performance**: Optimized collision detection with spatial culling
- **Maintainability**: Configuration-driven systems reduce hard-coded values
- **Extensibility**: Easy to add new spells, enemies, and game mechanics

---

## 🚀 Build & Run

### Development
```bash
python -m pip install -e .
python main.py
```

### Production
```bash
pyinstaller --onefile --windowed main.py
```

---

## 📝 Key Code Patterns

### Custom Sprite Group with Camera
```python
class allSpritesOffset(pygame.sprite.Group):
    """Manages sprite rendering with camera offset and distance-based culling"""
```

### Component Mixin for Lifecycle Management
```python
class TimeUpdate:
    """Mixin for sprites with limited lifespan"""
    def update(self, last_time):
        if pygame.time.get_ticks() - self.spawn_time >= self.lasting_time:
            self.kill()
```

### Configuration-Driven Systems
```python
self.spawn_events_config = {
    "leaf": {"interval": 4000},
    "dragon": {"interval": 5000},
    # ...
}
```

---

## 🎓 What This Demonstrates

✅ Full game loop implementation  
✅ Real-time physics and collision detection  
✅ AI behavior systems  
✅ Camera and rendering optimization  
✅ Resource management and asset loading  
✅ UI/UX implementation  
✅ Performance optimization techniques  
✅ Clean architecture and design patterns  
✅ Python best practices and OOP principles  
✅ Game balance and progression systems  

---

## 📌 Future Enhancements

- Save/load persistent game state (JSON)
- Main menu with saved game selection
- Additional spell tiers and mechanics
- Boss enemy encounters
- Procedural map generation
- Sound and music systems
