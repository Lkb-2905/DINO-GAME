import pygame

from .config import SCREEN_HEIGHT, SCREEN_WIDTH


class Scanlines:
    def __init__(self, alpha: int = 25, spacing: int = 3) -> None:
        self.surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        self.surface.fill((0, 0, 0, 0))
        for y in range(0, SCREEN_HEIGHT, spacing):
            pygame.draw.line(self.surface, (0, 0, 0, alpha), (0, y), (SCREEN_WIDTH, y))

    def draw(self, target: pygame.Surface) -> None:
        target.blit(self.surface, (0, 0))
