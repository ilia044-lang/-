"""Market Mind Short (1080x1920): Friday Weekly Brief, Nvidia -50% from its record.
Usage: python3 nv.py report | voice | preview <t> out.png | render | audio | cover
Data: Yahoo Finance daily OHLC (hist_nv.json). Filing quotes: Nvidia Form 10-Q filed Dec 9, 2026 (SEC EDGAR)."""
import os, sys, json, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); AI = os.path.join(HERE, "..", "ai"); sys.path.insert(0, AI)
from engine import font, text_size, head3d_img, pill_img, _cap_chunk_img, parse_cap, scaled, paste_with_shadow, alpha_paste, \
    rrect, back, prog, eo, eio, clamp, lerp, mix, HONEY, INK, RED, GREEN, BLUE, FPS

VW, VH = 1080, 1920
NAVY = (10, 14, 26); PANEL = (17, 23, 38); GRID = (40, 50, 72); MUTED = (150, 160, 182); WHITE = (245, 246, 250)
