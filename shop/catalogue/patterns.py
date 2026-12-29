"""The patterns on sale, with their prices and opening stock."""

from __future__ import annotations

from shop.catalogue.pattern import Pattern

KITCHEN, BATHROOM, FLOOR, HALL = ROOMS = ("Kitchen", "Bathroom", "Floor", "Hall")
GLAZED_CERAMIC, STONE, CLAY, PORCELAIN, CEMENT = MATERIALS = (
    "Glazed ceramic", "Stone", "Clay", "Porcelain", "Cement")
FULL_SHELF = 200  # sheets

PATTERNS = (
    Pattern(
        id=1, name="Lapis Hexagon", price=1450, picture="lapis.jpg",
        description="Deep blue glazed hexagons in three tones, laid in rosettes. Frost-proof, for walls and floors.",
        rooms=(KITCHEN, BATHROOM), material=GLAZED_CERAMIC, opening_stock=FULL_SHELF,
    ),
    Pattern(
        id=2, name="Terracotta Square", price=980, picture="terracotta.jpg",
        description="Fired red clay squares with a thin pale joint. Warm, matte and forgiving of wear.",
        rooms=(FLOOR,), material=CLAY, opening_stock=FULL_SHELF,
    ),
    Pattern(
        id=3, name="Verdigris Fish Scale", price=1620, picture="verdigris.jpg",
        description="Sea-green fish-scale tiles with a crackle glaze. Made for splashbacks and showers.",
        rooms=(BATHROOM,), material=GLAZED_CERAMIC, opening_stock=FULL_SHELF,
    ),
    Pattern(
        id=4, name="Marble Arabesque", price=2490, picture="marble.jpg",
        description="Honed marble with a carved arabesque, sold in sheets of twelve. Seal once a year.",
        rooms=(BATHROOM, HALL), material=STONE, opening_stock=FULL_SHELF,
    ),
    Pattern(
        id=5, name="Saffron Penny Round", price=1190, picture="saffron.jpg",
        description="Golden penny rounds on a mesh back. Curves round corners without cutting.",
        rooms=(KITCHEN,), material=GLAZED_CERAMIC, opening_stock=FULL_SHELF,
    ),
    Pattern(
        id=6, name="Obsidian Chevron", price=1880, picture="obsidian.jpg",
        description="Black porcelain chevrons that read as one long zigzag. Hard enough for hallways.",
        rooms=(HALL, FLOOR), material=PORCELAIN, opening_stock=FULL_SHELF,
    ),
    Pattern(
        id=7, name="Sage Subway", price=1040, picture="sage.jpg",
        description="Soft green bricks with a hand-dipped edge. Lay them straight, stacked or in a herringbone.",
        rooms=(KITCHEN, BATHROOM), material=GLAZED_CERAMIC, opening_stock=FULL_SHELF,
    ),
    Pattern(
        id=8, name="Ivory Zellige", price=2150, picture="ivory.jpg",
        description="Hand-cut ivory squares, no two quite alike. The uneven glaze catches the light.",
        rooms=(KITCHEN, BATHROOM), material=GLAZED_CERAMIC, opening_stock=FULL_SHELF,
    ),
    Pattern(
        id=9, name="Midnight Star and Cross", price=2760, picture="star.jpg",
        description="Navy stars locked between ochre crosses. A classic pattern for an entrance.",
        rooms=(HALL, FLOOR), material=GLAZED_CERAMIC, opening_stock=3,
    ),
    Pattern(
        id=10, name="Blush Picket", price=1730, picture="blush.jpg",
        description="Long pink pickets with a glossy finish. Hang them upright to make a low wall look taller.",
        rooms=(BATHROOM,), material=GLAZED_CERAMIC, opening_stock=FULL_SHELF,
    ),
    Pattern(
        id=11, name="Confetti Terrazzo", price=1990, picture="terrazzo.jpg",
        description="Pale cement with chips of coloured stone. Sealed at the factory and kind to bare feet.",
        rooms=(FLOOR, BATHROOM), material=CEMENT, opening_stock=0,
    ),
    Pattern(
        id=12, name="Cobalt Encaustic", price=2240, picture="encaustic.jpg",
        description="Blue and ochre rings pressed into cement. Four sheets complete one motif.",
        rooms=(FLOOR, KITCHEN), material=CEMENT, opening_stock=FULL_SHELF,
    ),
)
