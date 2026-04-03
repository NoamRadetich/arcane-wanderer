from utilities import pygame, get_resource_path, walk, join


class Player(pygame.sprite.Sprite):
    ANIMATION_SPEED = 10

    def __init__(self, pos, groups):
        super().__init__(groups)
        self.groups_ref = groups
        self.speed = 125
        self.frame_index = 0
        self.state = "down"
        self.direction = pygame.Vector2()
        self._load_images()
        self._setup_rects(pos)
        self.life = 100

    def _setup_rects(self, pos):
        """Initialize player rectangles for rendering and collision"""
        self.image = self.frames[self.state][0]
        self.rect = self.image.get_rect(center=pos)
        self.collision_rect = pygame.Rect(
            0, 0, self.rect.width // 2, self.rect.height // 2
        )
        self.collision_rect.center = self.rect.center

    def _load_images(self):
        """Load all animation frames for each direction"""
        self.frames = {direction: [] for direction in ["left", "right", "up", "down"]}

        for state in self.frames.keys():
            folder_path = get_resource_path("player", state)
            for folder, _, file_names in walk(folder_path):
                if file_names:
                    # Sort files numerically and load them
                    sorted_files = sorted(
                        file_names, key=lambda name: int(name.split(".")[0])
                    )  # split on .png so it gets only the number as string and then convert into int to sort
                    for file_name in sorted_files:
                        full_path = join(folder, file_name)
                        surf = pygame.image.load(full_path).convert_alpha()
                        self.frames[state].append(surf)

    def _get_input(self):
        """Handle player input and update direction vector"""
        keys = pygame.key.get_pressed()

        # Reset direction vector
        self.direction.x = 0
        self.direction.y = 0

        # Calculate direction using boolean arithmetic
        self.direction.x = int(keys[pygame.K_RIGHT]) - int(keys[pygame.K_LEFT])
        self.direction.y = int(keys[pygame.K_DOWN]) - int(keys[pygame.K_UP])

        # Normalize diagonal movement
        if self.direction.length() > 0:
            self.direction = self.direction.normalize()

    def _animate(self, dt):
        """Update animation state and frame"""
        # Determine animation state based on movement
        if self.direction.x != 0:
            self.state = "right" if self.direction.x > 0 else "left"
        elif self.direction.y != 0:
            self.state = "down" if self.direction.y > 0 else "up"

        # Update animation frame
        if self.direction.length() > 0:
            self.frame_index += self.ANIMATION_SPEED * dt
        else:
            self.frame_index = 0

        # Set current image
        frames = self.frames[self.state]
        self.image = frames[int(self.frame_index) % len(frames)]

    def _get_collidable_sprites(self):
        """Return all sprites that should block the player"""
        return [
            s
            for s in self.groups_ref.sprites()
            if s is not self and hasattr(s, "name") and s.name != "node_reveal"
        ]

    def _check_collision(self, axis):
        """Push player out of colliding sprites on the given axis"""
        for sprite in self._get_collidable_sprites():
            if self.collision_rect.colliderect(sprite.rect):
                if axis == "x":
                    if self.direction.x > 0:
                        self.collision_rect.right = sprite.rect.left
                    elif self.direction.x < 0:
                        self.collision_rect.left = sprite.rect.right
                elif axis == "y":
                    if self.direction.y > 0:
                        self.collision_rect.bottom = sprite.rect.top
                    elif self.direction.y < 0:
                        self.collision_rect.top = sprite.rect.bottom
        # Keep render rect synced
        self.rect.center = self.collision_rect.center

    def _move(self, dt):
        """Update player position based on direction and speed, with collision"""
        # Move and check x axis
        self.collision_rect.centerx += self.direction.x * self.speed * dt
        self._check_collision("x")
        # Move and check y axis
        self.collision_rect.centery += self.direction.y * self.speed * dt
        self._check_collision("y")

    def update(self, dt):
        self._get_input()
        self._animate(dt)
        self._move(dt)
