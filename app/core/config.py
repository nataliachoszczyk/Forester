"""Application configuration."""

import os

APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

TILE_SIZE = 1024
TILE_OVERLAP = 0.1
IOU_THRESHOLD = 0.5
