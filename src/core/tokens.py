"""Design tokens: spacing, radii, type, icons, controls and layout.

The names here are the app's design vocabulary. Screens should use these
values instead of ad-hoc numbers so light/dark, phone/tablet and compact/wide
layouts stay consistent.
"""

from __future__ import annotations

# ── Spacing ─────────────────────────────────────────────────────────────────
SPACE_2XS = 2
SPACE_XXS = 2
SPACE_XS = 4
SPACE_SM = 8
SPACE_MD = 12
SPACE_LG = 16
SPACE_XL = 20
SPACE_2XL = 24
SPACE_3XL = 32
SPACE_4XL = 40
SPACE_5XL = 48

# ── Radii ───────────────────────────────────────────────────────────────────
RADIUS_XS = 6
RADIUS_SM = 10
RADIUS_MD = 14
RADIUS_LG = 18
RADIUS_XL = 24
RADIUS_2XL = 28
RADIUS_PILL = 999

# ── Type scale ──────────────────────────────────────────────────────────────
FONT_XXS = 11
FONT_XS = 12
FONT_SM = 13
FONT_MD = 15
FONT_LG = 17
FONT_XL = 20
FONT_XXL = 24
FONT_3XL = 28
FONT_DISPLAY = 32
FONT_DISPLAY_LG = 36

FONT_WEIGHT_REGULAR = 400
FONT_WEIGHT_MEDIUM = 500
FONT_WEIGHT_SEMIBOLD = 600
FONT_WEIGHT_BOLD = 700

# ── Icons ───────────────────────────────────────────────────────────────────
ICON_XS = 14
ICON_SM = 16
ICON_MD = 20
ICON_LG = 24
ICON_XL = 28
ICON_XXL = 40
ICON_HERO = 56
ICON_EMPTY = 44

# ── Controls ────────────────────────────────────────────────────────────────
BUTTON_PADDING_H = 18
BUTTON_ICON_SIZE = 18
CONTROL_SM = 36
CONTROL_MD = 44
CONTROL_LG = 50
BUTTON_H = 50
FIELD_H = 52
FIELD_RADIUS = RADIUS_MD

# ── Layout ──────────────────────────────────────────────────────────────────
LOG_HEIGHT = 260
DIALOG_HEIGHT = 560
DIALOG_W = 560
CONTENT_MAX_W = 1120
WINDOW_COMPACT_MAX = 599.0
WINDOW_MEDIUM_MAX = 899.0
SIDEBAR_RAIL_WIDTH = 80
SIDEBAR_EXPANDED_WIDTH = 264
NAV_BAR_CLEARANCE = 96
BANNER_HEIGHT = 50
BANNER_SLOT_HEIGHT = 62
HEADER_HEIGHT = 68
SEARCH_HEIGHT = 48
SHEET_MAX_HEIGHT = 640
POSTER_ASPECT = 16 / 9

# ── Chrome ──────────────────────────────────────────────────────────────────
STATUS_DOT = 12
STATUS_DOT_SM = 10
CHIP_PADDING_H = 10
CHIP_PADDING_V = 5
HEADER_RADIUS = 12
HEADER_DOT_SPACING = 6
HAIRLINE = 1
BORDER_WIDTH_EMPHASIS = 1.5
OPACITY_WHISPER = 0.04
OPACITY_SUBTLE = 0.05
OPACITY_TEXT_HINT = 0.06
OPACITY_LIGHT = 0.08
OPACITY_TINT = 0.10
OPACITY_MEDIUM = 0.12
OPACITY_CONTAINER = 0.14
OPACITY_CHIP = 0.15
OPACITY_BORDER = 0.28
OPACITY_DIM = 0.50
ANIM_FAST = 150
ANIM_NORMAL = 250
ANIM_FAST_MS = 150
ANIM_NORMAL_MS = 250
OUTPUT_LINE_HEIGHT = 18
OUTPUT_VERTICAL_PAD = 8
OUTPUT_MIN_HEIGHT = 36
OUTPUT_MAX_HEIGHT = 220
COMMAND_CELL_MAX_LINES = 400
COMMAND_CELL_RENDER_LINES = 200

# Motion
ANIM_SLOW_MS = 400
ANIM_SWITCH_MS = 220

# ── Semantics ───────────────────────────────────────────────────────────────
RADIUS_CARD = RADIUS_LG
RADIUS_SHEET = RADIUS_XL
RADIUS_INPUT = RADIUS_MD
RADIUS_TILE = RADIUS_LG
CARD_PADDING = SPACE_LG
SCREEN_PADDING = SPACE_LG
SCREEN_PADDING_WIDE = SPACE_2XL
SECTION_GAP = SPACE_XL
GRID_GAP = SPACE_MD
POSTER_HEIGHT = 210
POSTER_HEIGHT_SMALL = 92
THUMB_W = 112
THUMB_H = 63
