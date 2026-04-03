from utilities import pygame
import math
from sprites import TimeUpdate


class Spell(pygame.sprite.Sprite, TimeUpdate):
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
        level: int = None,
        subtype: str = None,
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
        self.groups_ref = groups
        self.type = "Spell"
        self.level = level
        self.subtype = subtype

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

    def _get_collidable_sprites(self):
        """Return all sprites that should block the spell"""
        return [
            s
            for s in self.groups_ref.sprites()
            if s is not self
            and hasattr(s, "name")
            and (s.name != "node" if self.type == "Spell" else True)
        ]

    def _check_collision(self, axis):
        """Destroy spell if it hits a collidable sprite on the given axis"""
        for sprite in self._get_collidable_sprites():
            if self.rect.colliderect(sprite.rect):
                self.kill()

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
