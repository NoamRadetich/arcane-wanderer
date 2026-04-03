####################################################################
# implement a persistent file to save information using JSON
# think about starting with a menu screen that show the saved games or new game
####################################################################
import pygame
import sys
import random
import math
import time
from player import Player
from camera import allSpritesOffset
from utilities import (
    display_surface,
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    TILE_SIZE,
    maps,
    font,
    scroll,
    images_dictionary,
)
from sprites import GroundSprite, StaticObjectSprite, Animation
from inventory_and_spells import inventory, dust_and_magic, tier_two_spells
from spell_sprites import Spell
from ground_enemies import GroundEnemy
from flying_enemies import FlyingEnemy


class Game:
    def __init__(self):
        pygame.init()

        pygame.display.set_caption("Arcane Wanderer")
        self.clock = pygame.time.Clock()  # Manages frame timing and FPS
        self.elapsed_time = 0  # Accumulates delta time for frame-independent logic
        self.FPS = 60  # Target frames per second
        self.INTERACTION_RADIUS = 100  # pixels
        self.running = True
        self.maps = maps  # Dictionary of loaded tilemap data
        self.current_map_location = None
        self.message = ""  # Status message displayed in window caption
        self.screen = display_surface
        self.current_ground_layer = None  # Track which layer is currently rendered

        self.all_sprites = allSpritesOffset()  # Custom sprite group with camera offset
        # These sprites are ALSO in all_sprites, but we track them separately for fast collision detection
        self.static_objects = (
            pygame.sprite.Group()
        )  # Shrines, nodes (fast interact checks)
        self.dynamic_objects = pygame.sprite.Group()  # Leaves, clouds, skeletons, etc.
        self.basic_enemy = pygame.sprite.Group()
        self.spells = pygame.sprite.Group()  # Active spell animations
        self.flying_creatures_obj = pygame.sprite.Group()  # Active flying creatures
        self.enemies_attack_obj = pygame.sprite.Group()
        self.dragons = list(pygame.sprite.Group())
        self.nodes = []  # Will hold references to all node sprites

        self.player = None
        self.crafting_menu_active = False  # Toggles visibility of crafting menu
        self.node = (
            False  # Indicates if player is in a node area (enables enhanced casting)
        )
        self.node_type = None  # Type of node player is in (Fire, River, Storm, etc.)
        self.revealed_nodes = set()
        self.inventory = (
            inventory  # Player's item inventory (from inventory_and_spells)
        )
        self.scroll = scroll  # Background texture for UI panels
        self.dust_and_magic = dust_and_magic  # Dictionary containing spell dust data
        self.tier_two_spells = tier_two_spells
        self.images_dictionary = (
            images_dictionary  # Dictionary of sprite sheets and animation frames
        )

        # Configuration for spawning events - defines spawn interval (ms) for each object type
        self.spawn_events_config = {
            "leaf": {"interval": 4000},
            "cloud": {"interval": 5000},
            "magic fire": {"interval": 4000},
            "Dragon Flame": {"interval": 5000},
            "skeleton": {"interval": 5000},
            "dragon": {"interval": 5000},
            "bat": {"interval": 20000},
        }

        # Location-specific messages displayed in window caption when player enters area
        self.location_messages = {
            "shrine": "Press C to craft spells!",
            "node": "around the node your casting is enhanced",
        }

        # Rules that govern UI behavior and abilities based on location
        # keeps_menu: whether crafting menu stays open when leaving location
        # enables_node: whether player gets node ability enhancement at this location
        self.location_rules = {
            "shrine": {"keeps_menu": True},
            "node": {"enables_node": True},
        }

        # Configuration for the info window (bottom-right corner) - displays player/inventory stats
        # Each item has: icon (emoji), source (where to get value), key (which stat/item)
        self.info_window_config = {
            "left": [
                {"icon": "\u2665", "source": "player", "key": "life"},  # Player health
                {"icon": "\U0001f9ea", "source": "inventory", "key": "Healing Potion"},
                {"icon": "\U0001f52e", "source": "inventory", "key": "Mana Potion"},
                {"icon": "\U0001f4b0", "source": "inventory", "key": "Coin"},
                {"icon": "\U0001f5dd", "source": "inventory", "key": "Keys"},
            ],
            "right": [
                {
                    "icon": "\U0001f525",
                    "source": "dust",  # Pulls from dust_and_magic dict
                    "key": "Fire Dust",
                    "index": 0,  # Which index in dust_and_magic[key] to display
                },
                {
                    "icon": "\u2744\ufe0f",
                    "source": "dust",
                    "key": "River Dust",
                    "index": 0,
                },
                {
                    "icon": "\U000026a1",
                    "source": "dust",
                    "key": "Magic Dust",
                    "index": 0,
                },
                {
                    "icon": "\U0001f480",
                    "source": "dust",
                    "key": "bonepile",
                    "index": 0,
                },
                {
                    "icon": "\U0001fa78",
                    "source": "dust",
                    "key": "Blood Dust",
                    "index": 0,
                },
            ],
        }

        # Crafting menu configuration - defines spell types available for crafting
        # icon: display emoji, label: spell name, dust_key: which dust type needed
        self.craft_menu_config = [
            {"icon": "\U0001f525", "label": "Fire Spells", "dust_key": "Fire Dust"},
            {"icon": "\U0001f30a", "label": "River Spells", "dust_key": "River Dust"},
            {"icon": "\U0001f329", "label": "Storm Spells", "dust_key": "Magic Dust"},
            {
                "icon": "\U0001faa8",
                "label": "Necromancer Spells",
                "dust_key": "bonepile",
            },
            {
                "icon": "\U0001f4a5",
                "label": "Blood Spells",
                "dust_key": "Blood Dust",
            },
        ]

        # Create pygame event IDs and timers for dynamic object spawning
        # Maps custom event IDs to object types and sets up repeating timers
        self.spawn_events = {}  # Maps event_id -> object_type for dynamic spawning
        event_id = pygame.USEREVENT + 1
        for object_type, config in self.spawn_events_config.items():
            self.spawn_events[event_id] = object_type
            pygame.time.set_timer(event_id, config["interval"])
            event_id += 1

    def key_down(self, event, key: str):
        """Check if a specific key was pressed in the current event.

        Args:
            event: pygame event object
            key: key name as string (e.g. 'm' for K_m)

        Returns:
            bool: True if the key was pressed, False otherwise
        """
        if event.type == pygame.KEYDOWN:
            self.key_event = pygame.key.name(event.key)  # Store current key name
        return event.type == pygame.KEYDOWN and event.key == getattr(pygame, f"K_{key}")

    def craft_spells_menu(self):
        """Render the crafting menu panel when active.

        Displays available spells with their dust costs in a left-side panel.
        Only renders if self.crafting_menu_active is True.
        """
        if self.crafting_menu_active:
            panel_size = 250  # Width and height of menu panel
            panel_x = 10  # Left edge position
            panel_y = (SCREEN_HEIGHT - panel_size) // 2  # Vertical centering

            # Scale and display background texture
            background_image = pygame.transform.scale(
                self.scroll, (panel_size, panel_size)
            )
            display_surface.blit(background_image, (panel_x, panel_y))

            # Build menu lines from craft config
            lines = []
            for item in self.craft_menu_config:
                if item["dust_key"] and item["dust_key"] in self.dust_and_magic:
                    count = self.dust_and_magic[item["dust_key"]][
                        3
                    ]  # Index 3: available spells
                    lines.append(f"{item['icon']} {item['label']} {count}")
                else:
                    lines.append(f"{item['icon']} {item['label']}")

            # Render menu text on top of background
            self.render_menu_section(
                lines,
                x_position=panel_x + 20,
                y_start=panel_y + 25,
                line_height=font.get_height() + 5,
                color=(101, 67, 33),
            )

    def crafting_spells_logic(self, key: str):
        """Convert dust into spells when crafting menu is open.

        Matches pressed key to dust_data[1] (shortcut key) and converts available dust
        (dust_data[0]) into spells (dust_data[3]).

        Args:
            key: The pressed key name from pygame.key.name(event.key)
        """
        if self.crafting_menu_active:
            # dust_data indices: [0]=dust count, [1]=craft key, [2]=spell type, [3]=spell count, [4]=cast key
            for dust_name, dust_data in self.dust_and_magic.items():
                if (
                    # Check if the pressed key matches the assigned shortcut key for this dust (index 1)
                    key == dust_data[1]
                    # Also check that there is at least 1 dust available (index 0)
                    and dust_data[0] > 0
                ):
                    # Consume 1 unit of dust (decrease dust count at index 0)
                    self.dust_and_magic[dust_name][0] -= 1
                    # Craft 1 spell (increase spell count at index 3)
                    self.dust_and_magic[dust_name][3] += 1

    def cast_spells(self, event):
        """Cast spell animations when cast key is pressed.

        dust_data indices: [0]=dust count, [1]=craft key, [2]=spell type, [3]=spell count, [4]=cast key
        If player is in a node with matching type, casts in all 4 directions.
        Otherwise casts in player's current direction only.
        """
        for dust_name, dust_data in self.dust_and_magic.items():
            # Check: cast key pressed, spells available, spell type exists, menu not open
            if (
                self.key_down(event, dust_data[4])  # Cast key (index 4)
                and dust_data[3] > 0  # Spell count (index 3) > 0
                and dust_data[2]
                in self.images_dictionary  # Spell type (index 2) exists
                and not self.crafting_menu_active
            ):
                if self.node and self.node_type == dust_data[2]:
                    spell_settings = [
                        "circular",
                        images_dictionary[dust_data[2]]["lasting_time"][0],
                    ]

                else:
                    state = (
                        self.player.state if dust_data[2] != "Blood Spell" else "down"
                    )

                    spell_settings = [
                        state,
                        images_dictionary[dust_data[2]]["lasting_time"][1],
                    ]

                    # Cast in player's current direction only
                meteor = random.randint(-100, 100)
                position = (
                    self.player.rect.center
                    if dust_data[2] != "Blood Spell"
                    else (
                        self.player.rect.centerx + meteor,
                        self.player.rect.centery - meteor,
                    )
                )

                spell = Spell(
                    position,
                    self.images_dictionary[dust_data[2]]["frames"],
                    self.all_sprites,
                    50,
                    20,
                    spell_settings[0],
                    spell_settings[1],
                    1,
                    dust_data[2],
                )

                self.spells.add(spell)
                self.all_sprites.object_layer.add(spell)
                # Consume 1 spell regardless of node or not
                dust_data[3] -= 1

    def caption_message(self):
        """Update window caption message based on current location.

        Retrieves message from location_messages dict and stores in self.message.
        """
        self.message = self.location_messages.get(self.current_map_location, "")

    def set_window_caption(self):
        """Update the window title to display game status and location information."""
        pygame.display.set_caption(
            f"Arcane Wanderer - {self.current_map_location or 'exploring'} - press M to access the Main Menu - {self.message}"
        )

    def render_menu_section(
        self, lines, x_position, y_start, line_height, color="yellow"
    ):
        """Render multiple text lines at specified position on screen.

        Args:
            lines: list of text strings to render
            x_position: left edge x coordinate
            y_start: top edge y coordinate for first line
            line_height: vertical spacing between lines
            color: text color (default "yellow")
        """
        for i, line in enumerate(lines):
            text_surface = font.render(line, True, color)
            text_rect = text_surface.get_rect()
            text_rect.left = x_position
            text_rect.top = y_start + i * line_height
            self.screen.blit(text_surface, text_rect)

    def main_menu(self):
        """Display main menu UI showing inventory and spells.

        Loop runs until ESC is pressed or Q is pressed to quit.
        Shows two sections: left displays inventory items, right displays spells in boxes.
        """
        menu_running = True

        while menu_running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    return
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        menu_running = False
                    elif event.key == pygame.K_q:
                        self.running = False
                        return

            self.screen.fill((80, 0, 50))

            caption_y_start = 10

            # Build inventory display lines from inventory dictionary
            inventory_lines = [
                f"{key}: {value}" for key, value in self.inventory.items()
            ]

            # Build spells display lines from dust_and_magic dictionary (index 0 = dust count)
            spells_lines = [
                f"{key}: {value[0]}" for key, value in self.dust_and_magic.items()
            ]

            lines_to_render = [inventory_lines, spells_lines]
            num_sections = len(lines_to_render)
            section_width = SCREEN_WIDTH // num_sections

            line_height = font.get_linesize()

            for i, lines in enumerate(lines_to_render):
                x_pos = i * section_width + section_width // 8  # Offset from left edge
                # Draw boxes only for spells (section index 1)
                if i == 1:  # spells section
                    padding = 2
                    for j, line in enumerate(lines):
                        text_surface = font.render(line, True, "yellow")
                        text_rect = text_surface.get_rect()
                        text_rect.left = x_pos
                        text_rect.top = caption_y_start + j * line_height * num_sections

                        # Draw box around text
                        box_rect = text_rect.inflate(padding * 5, padding * 2)
                        pygame.draw.rect(self.screen, "yellow", box_rect, 1)

                        self.screen.blit(text_surface, text_rect)
                else:
                    self.render_menu_section(
                        lines, x_pos, caption_y_start, line_height * num_sections
                    )

            pygame.display.update()

    def info_window(self):
        """Render bottom-right info panel displaying player stats and spell counts.

        Draws a 160x160 box with two columns:
        - Left: player health, potions, coins, keys
        - Right: dust counts for each spell type
        """
        size = 160  # Panel dimensions
        panel_x = SCREEN_WIDTH - size  # Bottom-right corner positioning
        panel_y = SCREEN_HEIGHT - size

        # Draw light gray background panel
        pygame.draw.rect(
            display_surface, (150, 150, 160), pygame.Rect(panel_x, panel_y, size, size)
        )

        padding = 10
        line_height = font.get_height() + 5
        column_width = (size - padding * 3) // 2  # Width of each column

        # Render both left and right columns of info
        for side, x_offset in [
            ("left", padding),
            ("right", padding * 2 + column_width),
        ]:
            lines = self._build_info_lines(self.info_window_config[side])
            self.render_menu_section(
                lines, panel_x + x_offset, panel_y + padding, line_height, color="black"
            )

    def _build_info_lines(self, config):
        """Dynamically build info lines from config"""
        lines = []
        for item in config:
            icon = item["icon"]
            if "value" in item:
                lines.append(f"{icon} {item['value']}")
            elif item["source"] == "player":
                value = int(getattr(self.player, item["key"]))
                lines.append(f"{icon} {value}")
            elif item["source"] == "inventory":
                value = self.inventory[item["key"]]
                lines.append(f"{icon} {value}")
            elif item["source"] == "dust":
                value = self.dust_and_magic[item["key"]][item["index"]]
                lines.append(f"{icon} {value}")
        return lines

    def update_ground_layer(self):
        """Update ground layer when day_light cycle crosses the 400 threshold."""
        day_light_value = self.day_light()
        new_layer = "day ground" if day_light_value <= 400 else "night ground"

        # Only rebuild if layer changed
        if self.current_ground_layer != new_layer:
            self.current_ground_layer = new_layer

            # Clear existing ground sprites
            self.all_sprites.ground_layer.empty()

            # Rebuild with new layer
            for x, y, image in self.maps["map"].get_layer_by_name(new_layer).tiles():
                ground_sprite = GroundSprite(
                    (x * TILE_SIZE, y * TILE_SIZE), image, self.all_sprites
                )
                self.all_sprites.ground_layer.add(ground_sprite)

    def mapping(self):
        """Initialize map from tilemap data and spawn game objects.
        - ground: tile sprites for walkable terrain
        """
        self.current_ground_layer = None  # Initialize tracking
        self.update_ground_layer()

    def player_handler(self):
        """Initialize map from tilemap data and spawn game objects.
        - player: player spawn point (creates/repositions player)
        """
        # Find player spawn point and create player
        for obj in self.maps["map"].get_layer_by_name("player"):
            if obj.name == "player_spawn":
                if self.player is None:
                    self.player = Player((obj.x, obj.y), self.all_sprites)
                    self.all_sprites.object_layer.add(self.player)
                else:
                    self.player.collision_rect.center = (obj.x, obj.y)
                    self.all_sprites.add(self.player)

    def static_objects_handler(self):
        """Initialize map from tilemap data and spawn game objects.
        - objects: static objects (shrines, decorations, etc.)
        """
        # Create static objects (shrines, nodes, etc.)
        for obj in self.maps["map"].get_layer_by_name("objects"):
            static_obj = StaticObjectSprite(
                (obj.x, obj.y), obj.image, self.all_sprites, obj.name, obj.type
            )
            self.static_objects.add(static_obj)
            self.all_sprites.object_layer.add(static_obj)

            if obj.name == "node":
                self.nodes.append(static_obj)

    def node_reveal_handler(self, sprite, player):
        if sprite in self.revealed_nodes:
            return
        self.revealed_nodes.add(sprite)

        node_cx, node_cy = sprite.rect.centerx, sprite.rect.centery
        proximity_threshold = 200
        for obj in self.maps["map"].get_layer_by_name("nodes_reveal"):
            dx = obj.x - node_cx
            dy = obj.y - node_cy
            if (dx * dx + dy * dy) ** 0.5 < proximity_threshold:
                node_reveal = StaticObjectSprite(
                    (obj.x, obj.y), obj.image, self.all_sprites, obj.name, obj.type
                )
                self.static_objects.add(node_reveal)
                self.all_sprites.object_layer.add(node_reveal)

    def dynamic_objects_handler(self, object_type):
        state = ["up", "down", "left", "right"]
        speed = {}

        for obj in self.maps["map"].get_layer_by_name("moving objects"):
            if obj.type != "basic enemy" and obj.name == object_type:
                if obj.name == "leaf":
                    speed[obj.name] = random.randint(2, 7)
                else:
                    speed[obj.name] = 7

                dynamic_obj = Animation(
                    (obj.x, obj.y),
                    self.images_dictionary[obj.name]["frames"],
                    self.all_sprites,
                    speed[obj.name],
                    10,
                    random.choice(state),
                    self.images_dictionary[obj.name]["lasting_time"],
                )
                self.dynamic_objects.add(dynamic_obj)
                self.all_sprites.flying_creatures_layer.add(dynamic_obj)

    def ground_enemy_handler(self, object_type):
        state = ["up", "down", "left", "right"]  # Possible movement directions
        speed = {"skeleton": 7}

        for obj in self.maps["map"].get_layer_by_name("moving objects"):
            if obj.type == "basic enemy" and obj.name == object_type:
                ground_enemy_obj = GroundEnemy(
                    (obj.x, obj.y),
                    self.images_dictionary[obj.name]["frames"],
                    self.all_sprites,
                    speed[obj.name],
                    10,
                    self.player,
                    random.choice(state),  # Random direction
                    self.images_dictionary[obj.name]["lasting_time"],
                    obj.name,
                    False,
                    1,
                )
                self.dynamic_objects.add(ground_enemy_obj)
                self.all_sprites.object_layer.add(ground_enemy_obj)
                self.basic_enemy.add(ground_enemy_obj)

    def flying_creatures_handled(self, object_type):
        follow_player_dict = {"bat": True, "dragon": False}

        state = ["up", "down", "left", "right"]
        for obj in self.maps["map"].get_layer_by_name("flying creatures"):
            if obj.name == object_type:
                flying_obj = FlyingEnemy(
                    (obj.x, obj.y),
                    self.images_dictionary[obj.name]["frames"],
                    self.all_sprites,
                    60,
                    15,
                    self.player,
                    random.choice(state),
                    self.images_dictionary[obj.name]["lasting_time"],
                    obj.name,
                    follow_player_dict[obj.name],
                    1,
                )

                if obj.name == "dragon":
                    self.dragons.append(flying_obj)
                else:
                    self.flying_creatures_obj.add(flying_obj)
                    self.all_sprites.flying_creatures_layer.add(flying_obj)

                self.dragons = self.dragons[:1]

                self.flying_creatures_obj.add(self.dragons[0])
                self.all_sprites.flying_creatures_layer.add(self.dragons[0])

                if obj.type == "flying enemy":
                    self.basic_enemy.add(self.dragons[0])

            if len(self.dragons) >= 1:
                self.enemy_shoots_fire(
                    self.dragons[0], "Dragon Flame", 80, 12, "right", False, 100
                )

    def enemy_shoots_fire(
        self,
        enemy_attacking,
        attack_type,
        speed,
        animation_speed,
        state,
        follow_player,
        life,
    ):
        attack = FlyingEnemy(
            enemy_attacking.rect.midright,
            self.images_dictionary[attack_type]["frames"],
            self.all_sprites,
            speed,
            animation_speed,
            self.player,
            state,
            self.images_dictionary[attack_type]["lasting_time"],
            "attack",
            follow_player,
            life,
        )
        self.flying_creatures_obj.add(attack)
        self.all_sprites.flying_creatures_layer.add(attack)

    def map_location_player_interact(self):
        self.current_map_location = None  # Reset at the start
        self.node_type = None

        # ===== Only check static objects (shrines, nodes) =====
        for sprite in self.static_objects:
            # ===== Distance-based culling =====
            distance = self.player.rect.center[0] - sprite.rect.center[0]
            distance += abs(self.player.rect.center[1] - sprite.rect.center[1])

            if distance < self.INTERACTION_RADIUS:
                # Only do expensive collision check if within range
                if self.player.rect.colliderect(sprite.rect) and hasattr(
                    sprite, "name"
                ):
                    self.current_map_location = sprite.name
                    if sprite.name == "node":
                        self.node_type = sprite.type_  # Store node element type
                        self.node_reveal_handler(sprite, self.player)
                        break  # Stop after finding first
                    if sprite.type_ == "reward":
                        ####if the sprite is reward type check the name and add the respective dust to the total inventory amount
                        self.dust_and_magic[sprite.name][0] += 1
                        sprite.kill()

    def basic_enemies_collision_detection(self):
        enemies = [sprite for sprite in self.basic_enemy]
        flying_enemies = [sprite for sprite in self.flying_creatures_obj]

        complete_enemies = [*enemies, *flying_enemies]

        # ===== Only check basic enemeies=====
        for sprite in complete_enemies:
            # ===== Distance-based culling =====
            distance = self.player.rect.center[0] - sprite.rect.center[0]
            distance += abs(self.player.rect.center[1] - sprite.rect.center[1])

            if distance < self.INTERACTION_RADIUS:
                # Only do expensive collision check if within range
                if self.player.rect.colliderect(sprite.rect):
                    self.player.life = max(0, self.player.life - 1)
                    if self.player.life == 0:
                        self.end_game()

    def end_game(self):
        self.player.kill()
        time.sleep(7)
        pygame.quit()
        sys.exit()

    def spells_basic_enemies_collision(self):
        enemies = [sprite for sprite in self.basic_enemy]
        flying_enemies = [sprite for sprite in self.flying_creatures_obj]

        complete_enemies = [*enemies, *flying_enemies]

        for spell in self.spells:
            for enemy in complete_enemies:
                # ===== Distance-based culling =====
                distance = spell.rect.center[0] - enemy.rect.center[0]
                distance += abs(spell.rect.center[1] - enemy.rect.center[1])

                if distance < self.INTERACTION_RADIUS:
                    if spell.rect.colliderect(enemy.rect):
                        spell.kill()  # Remove spell on hit
                        enemy.life -= spell.level
                        if enemy.life == 0:
                            enemy.kill()
                            self.reward_after_kill(enemy)

    def reward_after_kill(self, enemy):
        mapping = {"skeleton": "bonepile"}

        if enemy.type == "skeleton":
            static_obj = StaticObjectSprite(
                enemy.rect.center,
                self.images_dictionary[mapping[enemy.type]]["frames"][0],
                self.all_sprites,
                "bonepile",
                "reward",
            )
            self.static_objects.add(static_obj)
            self.all_sprites.object_layer.add(static_obj)

    def location_activate_action(self):
        """Apply location rules to update game state based on player position.

        Updates self.crafting_menu_active and self.node based on location_rules:
        - keeps_menu: crafting menu persists when in/leaving shrine
        - enables_node: player gets enhanced casting abilities in nodes
        """
        # Only close the menu when leaving shrine, don't auto-toggle
        is_shrine = self.location_rules.get(self.current_map_location, {}).get(
            "keeps_menu", False
        )
        self.crafting_menu_active = self.crafting_menu_active and is_shrine

        # Enable node abilities if current location supports them
        enables_node = self.location_rules.get(self.current_map_location, {}).get(
            "enables_node", False
        )
        self.node = enables_node

    def preventing_repetition(self):
        """Prevent duplicate actions
        by checking if current time is even and different from last action time."""
        return int(self.elapsed_time) % 5

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            if self.key_down(event, "m"):
                self.main_menu()
            if self.key_down(event, "c"):
                if self.current_map_location == "shrine":
                    self.crafting_menu_active = not self.crafting_menu_active
            # Force enable node if in special locations
            if self.current_map_location == "node":
                self.node = True
            if event.type == pygame.KEYDOWN:
                self.crafting_spells_logic(key=pygame.key.name(event.key))
            self.cast_spells(event)

            # Handle all dynamic spawning events dynamically
            if event.type in self.spawn_events:
                self.dynamic_objects_handler(self.spawn_events[event.type])
                self.flying_creatures_handled(self.spawn_events[event.type])

    def day_light(self):
        cycle_duration = 160  # Full cycle in seconds (20 up, 20 down)

        # Sine wave oscillation: -1 to 1
        sine_wave = math.sin(2 * math.pi * self.elapsed_time / cycle_duration)

        # Map from -1 to 1 range, to 200 to 500 range
        # Midpoint: 350, Range: ±150
        return int(350 + sine_wave * 150)  # Oscillates smoothly between 200 and 500

    def run(self):
        # initiate the game from tiled information
        self.mapping()
        self.player_handler()
        self.static_objects_handler()

        while self.running:
            # Calculate delta time in seconds for frame-independent movement
            dt = self.clock.tick(self.FPS) / 1000
            self.elapsed_time += dt

            self.handle_events()

            # Update game state
            self.map_location_player_interact()  # Check what player is touching
            self.set_window_caption()  # Update title with location info
            self.location_activate_action()  # Apply location rules
            self.caption_message()  # Update status message
            self.basic_enemies_collision_detection()  # check collision with basic enemies
            self.spells_basic_enemies_collision()  # check collision between spells and basic enemies
            self.update_ground_layer()  # Check and update ground layer if needed

            # Render frame
            self.screen.fill((0, 0, 0))  # Clear screen with black

            self.all_sprites.draw(
                self.player.rect.center, self.day_light()
            )  # Draw all sprites with camera offset
            self.all_sprites.update(dt)  # Update sprite animations
            self.info_window()  # Render stats panel
            self.craft_spells_menu()  # Render crafting menu if active

            pygame.display.flip()  # Update display

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = Game()
    game.run()
