from pathlib import Path

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 320
FPS = 60
GROUND_HEIGHT = 28

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"
RETRO_DIR = ASSETS_DIR / "retro"
DATA_DIR = Path(__file__).resolve().parent.parent / "data"

PALETTE = {
    "bg": (23, 23, 34),
    "fg": (231, 231, 239),
    "accent": (255, 186, 0),
    "accent_alt": (0, 212, 255),
    "panel": (32, 36, 48),
    "panel_border": (82, 92, 128),
    "danger": (255, 76, 76),
    "shadow": (10, 10, 18),
}

TITLE = "DINO GAME"
