import pygame

from .config import PALETTE


def draw_shadow_text(surface: pygame.Surface, text: str, font: pygame.font.Font, pos: tuple[int, int]) -> None:
    shadow = font.render(text, True, PALETTE["shadow"])
    surface.blit(shadow, (pos[0] + 2, pos[1] + 2))
    rendered = font.render(text, True, PALETTE["fg"])
    surface.blit(rendered, pos)


def draw_panel(surface: pygame.Surface, rect: pygame.Rect) -> None:
    pygame.draw.rect(surface, PALETTE["panel"], rect, border_radius=6)
    pygame.draw.rect(surface, PALETTE["panel_border"], rect, width=2, border_radius=6)
