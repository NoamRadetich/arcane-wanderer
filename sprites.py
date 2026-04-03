from utilities import pygame
import math


class TimeUpdate:
    """used to have sprites living for a limited amount of time"""

    def update(self, last_time):
        current_time = pygame.time.get_ticks()
        self.lasting_time = last_time
        if current_time - self.spawn_time >= self.lasting_time:
            self.kill()


class GroundSprite(pygame.sprite.Sprite):
    """used to create ground sprite imported from the tiled maps"""

    def __init__(
        self,
        pos,
        surf,
        groups,
    ):
        super().__init__(groups)

        self.image = surf
        self.rect = self.image.get_rect(topleft=pos)


class StaticObjectSprite(pygame.sprite.Sprite):
    """static object sprite that do not move in the game"""

    COLLISION_SHRINK = 10

    def __init__(self, pos, surf, groups, name: str = None, type: str = None):
        super().__init__(groups)

        self.name = name
        self.type_ = type

        self.image = surf
        self.first_rect = self.image.get_rect(topleft=pos)

        shrink_mask = (
            -self.COLLISION_SHRINK,
            -self.COLLISION_SHRINK,
        )

        self.rect = self.first_rect.inflate(shrink_mask)


class Animation(pygame.sprite.Sprite, TimeUpdate):
    """used to cast player spells"""

    def __init__(
        self,
        pos,
        frames,
        groups,
        speed,
        animation_speed,
        state: str,
        lasting_time,
    ):
        super().__init__(groups)
        self.frames, self.frames_index = frames, 0
        self.image = self.frames[self.frames_index]
        self.animation_speed = animation_speed
        self.rect = self.image.get_rect(center=pos)
        self.pos = pygame.Vector2(pos)
        self.spawn_time = pygame.time.get_ticks()
        self.speed = speed
        self.state = state
        self.lasting_time = lasting_time

        self.direction = pygame.Vector2()
        if self.state == "up":
            self.direction = pygame.Vector2(0, -5)
        elif self.state == "down":
            self.direction = pygame.Vector2(0, 5)
        elif self.state == "left":
            self.direction = pygame.Vector2(-5, 0)
        elif self.state == "right":
            self.direction = pygame.Vector2(5, 0)
        elif self.state == "circular":
            self.direction = pygame.Vector2(
                0, 0
            )  # direction unused, handled separately
            self.angle = 0  # current angle in radians
            self.radius = 80  # radius of the circle in pixels
            self.origin = pygame.Vector2(pos)  # center of the circle
        else:
            self.direction = pygame.Vector2(0, 0)

    def animate(self, dt):
        self.frames_index += self.animation_speed * dt
        self.image = self.frames[int(self.frames_index) % len(self.frames)]

    def move_circular(self, dt):
        self.angle += self.speed * dt  # speed controls how fast it orbits
        self.pos.x = self.origin.x + math.cos(self.angle) * self.radius
        self.pos.y = self.origin.y + math.sin(self.angle) * self.radius
        self.rect.centerx = round(self.pos.x)
        self.rect.centery = round(self.pos.y)

    def move(self, dt):
        if self.state == "circular":
            self.move_circular(dt)
            return

        # Move and check X axis
        self.pos.x += self.direction.x * self.speed * dt
        self.rect.centerx = round(self.pos.x)

        # Move and check Y axis
        self.pos.y += self.direction.y * self.speed * dt
        self.rect.centery = round(self.pos.y)

    def update(self, dt):
        self.animate(dt)
        self.move(dt)
        TimeUpdate.update(self, self.lasting_time)
