import pygame
from utilities import SCREEN_WIDTH, SCREEN_HEIGHT
import pygame.display


class allSpritesOffset(pygame.sprite.Group):
    def __init__(self):
        super().__init__()
        self.display_surface = pygame.display.get_surface()
        self.offset = pygame.Vector2()

        self.ground_layer = pygame.sprite.Group()
        self.object_layer = pygame.sprite.Group()
        self.flying_creatures_layer = pygame.sprite.Group()

    def draw(
        self, target_position, radius=100, fade_distance=50
    ):  # fade_distance creates smooth transition
        target_position = pygame.Vector2(target_position)

        self.offset.x = -(target_position[0] - SCREEN_WIDTH / 2)
        self.offset.y = -(target_position[1] - SCREEN_HEIGHT / 2)

        # Ground layer with smooth radius fade
        for sprite in self.ground_layer:
            distance = pygame.Vector2(sprite.rect.center).distance_to(target_position)
            if distance <= radius + fade_distance:  # Include fade zone
                # Calculate alpha based on distance
                if distance <= radius:
                    alpha = 255
                else:
                    # Fade from 255 to 0 over fade_distance pixels
                    alpha = int(255 * (1 - (distance - radius) / fade_distance))

                if alpha > 0:  # Only draw if visible
                    sprite.image.set_alpha(alpha)
                    self.display_surface.blit(
                        sprite.image, sprite.rect.topleft + self.offset
                    )

        # Object layer with smooth radius fade
        for sprite in sorted(self.object_layer, key=lambda sprite: sprite.rect.centery):
            distance = pygame.Vector2(sprite.rect.center).distance_to(target_position)
            if distance <= radius + fade_distance:
                if distance <= radius:
                    alpha = 255
                else:
                    alpha = int(255 * (1 - (distance - radius) / fade_distance))

                if alpha > 0:
                    sprite.image.set_alpha(alpha)
                    self.display_surface.blit(
                        sprite.image, sprite.rect.topleft + self.offset
                    )

        for sprite in sorted(
            self.flying_creatures_layer, key=lambda sprite: sprite.rect.centery
        ):
            distance = pygame.Vector2(sprite.rect.center).distance_to(target_position)
            if distance <= radius + fade_distance:
                if distance <= radius:
                    alpha = 255
                else:
                    alpha = int(255 * (1 - (distance - radius) / fade_distance))

                if alpha > 0:
                    sprite.image.set_alpha(alpha)
                    self.display_surface.blit(
                        sprite.image, sprite.rect.topleft + self.offset
                    )
