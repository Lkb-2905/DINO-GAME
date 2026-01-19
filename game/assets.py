from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Optional, Tuple

import pygame

from .config import ASSETS_DIR, RETRO_DIR, PALETTE


@dataclass
class AssetLoader:
    _image_cache: Dict[Tuple[str, float], pygame.Surface] = field(default_factory=dict)
    _sound_cache: Dict[str, Optional[pygame.mixer.Sound]] = field(default_factory=dict)
    _font_cache: Dict[Tuple[int, str], pygame.font.Font] = field(default_factory=dict)

    def image(self, name: str, scale: float = 1.0) -> pygame.Surface:
        key = (name, scale)
        if key in self._image_cache:
            return self._image_cache[key]

        path = self._resolve_image_path(name)
        try:
            image = pygame.image.load(path).convert_alpha()
            if scale != 1.0:
                size = (int(image.get_width() * scale), int(image.get_height() * scale))
                image = pygame.transform.scale(image, size)
        except Exception:
            image = self._missing_image_placeholder()

        self._image_cache[key] = image
        return image

    def sound(self, name: str) -> Optional[pygame.mixer.Sound]:
        if name in self._sound_cache:
            return self._sound_cache[name]

        path = ASSETS_DIR / f"{name}.wav"
        sound = None
        if path.exists():
            try:
                sound = pygame.mixer.Sound(str(path))
            except Exception:
                sound = None
        self._sound_cache[name] = sound
        return sound

    def font(self, size: int, fallback_name: str = "PressStart2P-Regular.ttf") -> pygame.font.Font:
        key = (size, fallback_name)
        if key in self._font_cache:
            return self._font_cache[key]

        font_path = RETRO_DIR / fallback_name
        if font_path.exists():
            font = pygame.font.Font(str(font_path), size)
        else:
            font = pygame.font.SysFont("Consolas", size)
        self._font_cache[key] = font
        return font

    def _resolve_image_path(self, name: str) -> Path:
        retro = RETRO_DIR / f"{name}.png"
        if retro.exists():
            return retro
        return ASSETS_DIR / f"{name}.png"

    def has_image(self, name: str) -> bool:
        return (RETRO_DIR / f"{name}.png").exists() or (ASSETS_DIR / f"{name}.png").exists()

    @staticmethod
    def _missing_image_placeholder() -> pygame.Surface:
        surface = pygame.Surface((40, 40), pygame.SRCALPHA)
        surface.fill(PALETTE["danger"])
        pygame.draw.rect(surface, PALETTE["shadow"], surface.get_rect(), 2)
        return surface


assets = AssetLoader()
