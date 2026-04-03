from utilities import pygame
from sprites import TimeUpdate


class FlyingEnemy(pygame.sprite.Sprite, TimeUpdate):
    """used to cast player spells"""

    def __init__(
        self,
        pos,
        frames,
        groups,
        speed,
        animation_speed,
        player,
        state: str,
        lasting_time,
        type: str = None,
        follow_player: bool = False,
        life: int = 1,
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
        self.type = type
        self.subtype = "flying enemy"
        self.player = player

        self.direction = pygame.Vector2()
        if self.state == "up":
            self.direction = pygame.Vector2(0, -5)
        elif self.state == "down":
            self.direction = pygame.Vector2(0, 5)
        elif self.state == "left":
            self.direction = pygame.Vector2(-5, 0)
        elif self.state == "right":
            self.direction = pygame.Vector2(5, 0)

        self.life = life

        self.follow_player = follow_player

    def _get_collidable_sprites(self):
        """Return all sprites that should block the spell"""
        return [
            s
            for s in self.groups_ref.sprites()
            if s is not self
            and hasattr(s, "name")
            and (s.name != "node" if self.type == "Spell" else True)
        ]

    def animate(self, dt):
        self.frames_index += self.animation_speed * dt
        self.image = self.frames[int(self.frames_index) % len(self.frames)]

    def move(self, dt):
        # Move and check X axis
        self.pos.x += self.direction.x * self.speed * dt
        self.rect.centerx = round(self.pos.x)

        # Move and check Y axis
        self.pos.y += self.direction.y * self.speed * dt
        self.rect.centery = round(self.pos.y)

    def update(self, dt):
        if self.type == "dragon":
            self.direction.x = 0
            dy = self.player.rect.centery - self.rect.centery
            # small deadzone to avoid jitter
            if abs(dy) > 2:
                self.direction.y = 1 if dy > 0 else -1
            else:
                self.direction.y = 0

        if self.follow_player:
            dx = self.player.rect.centerx - self.rect.centerx
            dy = self.player.rect.centery - self.rect.centery

            # small deadzone to avoid jitter
            self.direction.x = 1 if dx > 2 else -1 if dx < -2 else 0
            self.direction.y = 1 if dy > 2 else -1 if dy < -2 else 0

        self.animate(dt)
        self.move(dt)
        TimeUpdate.update(self, self.lasting_time)
