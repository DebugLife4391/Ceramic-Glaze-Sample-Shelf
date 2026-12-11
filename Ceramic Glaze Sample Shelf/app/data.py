"""
Glaze swatch preset data.
Each swatch is a plain dict with the following keys:
  id         – unique int
  name       – display name
  finish     – one of: Matte, Glossy, Crackle, Raku
  color_family – one of: Red, Orange, Yellow, Green, Blue, Purple, White, Black, Brown, Grey
  hex        – base fill colour (hex string)
  description – short flavour text
"""

SWATCHES = [
    # ── Matte ──────────────────────────────────────────────────────────────
    dict(id=1,  name="Ash White",        finish="Matte",   color_family="White",
         hex="#EDE8DF", description="Soft wood-ash white, fine satin surface"),
    dict(id=2,  name="Iron Sand",        finish="Matte",   color_family="Grey",
         hex="#7A7672", description="Dense iron-grey with subtle coarse grain"),
    dict(id=3,  name="Celadon Fog",      finish="Matte",   color_family="Green",
         hex="#A8BFB0", description="Misty sage-green, stoneware clay body"),
    dict(id=4,  name="Terracotta Dust",  finish="Matte",   color_family="Brown",
         hex="#C4845A", description="Warm earthen terracotta, unpolished finish"),
    dict(id=5,  name="Midnight Lava",    finish="Matte",   color_family="Black",
         hex="#2E2B2B", description="Deep near-black with faint volcanic texture"),
    dict(id=6,  name="Dusk Mauve",       finish="Matte",   color_family="Purple",
         hex="#9E8FA0", description="Dusty lavender-mauve, dry matt surface"),
    dict(id=7,  name="Desert Ochre",     finish="Matte",   color_family="Yellow",
         hex="#D4A853", description="Rich ochre-yellow, oxide wash"),

    # ── Glossy ─────────────────────────────────────────────────────────────
    dict(id=8,  name="Cobalt Sapphire",  finish="Glossy",  color_family="Blue",
         hex="#1E5CA8", description="Deep royal-blue high-gloss glaze"),
    dict(id=9,  name="Ember Red",        finish="Glossy",  color_family="Red",
         hex="#C0392B", description="Vivid kiln-fired red, glassy surface"),
    dict(id=10, name="Jade River",       finish="Glossy",  color_family="Green",
         hex="#3A7D5E", description="Rich translucent jade green"),
    dict(id=11, name="Citrus Zest",      finish="Glossy",  color_family="Orange",
         hex="#E8822A", description="Bright tangerine-orange, liquid shine"),
    dict(id=12, name="Pearl Milk",       finish="Glossy",  color_family="White",
         hex="#F5F0E8", description="Creamy milk-white, ultra-smooth gloss"),
    dict(id=13, name="Eggplant Noir",    finish="Glossy",  color_family="Purple",
         hex="#4A2456", description="Dark plum-purple with deep gloss"),
    dict(id=14, name="Lemon Verbena",    finish="Glossy",  color_family="Yellow",
         hex="#D4CF4A", description="Zesty lemon-yellow, bright and clear"),
    dict(id=15, name="Carbon Black",     finish="Glossy",  color_family="Black",
         hex="#1A1A1A", description="Mirror-like jet black high-fire glaze"),

    # ── Crackle ────────────────────────────────────────────────────────────
    dict(id=16, name="Ice Vein",         finish="Crackle", color_family="White",
         hex="#E8EAE6", description="Fine crackle network over pale celadon"),
    dict(id=17, name="Rust Crackle",     finish="Crackle", color_family="Brown",
         hex="#9E5533", description="Oxidised iron-red with craze lines"),
    dict(id=18, name="Sea Foam",         finish="Crackle", color_family="Blue",
         hex="#7BB8C4", description="Coastal blue with wide crackle pattern"),
    dict(id=19, name="Pine Sap",         finish="Crackle", color_family="Green",
         hex="#587A52", description="Forest green, fine stress-crackle"),
    dict(id=20, name="Bone China",       finish="Crackle", color_family="White",
         hex="#F0EBD8", description="Classic antique-white with fine crazing"),
    dict(id=21, name="Plum Fissure",     finish="Crackle", color_family="Purple",
         hex="#7B4F72", description="Deep plum with bold crackle veins"),

    # ── Raku ───────────────────────────────────────────────────────────────
    dict(id=22, name="Copper Flash",     finish="Raku",    color_family="Orange",
         hex="#B56A2E", description="Metallic copper reduction lustre"),
    dict(id=23, name="Smoke Drift",      finish="Raku",    color_family="Grey",
         hex="#5A5652", description="Post-fire smoke-blackened surface"),
    dict(id=24, name="Peacock Lustre",   finish="Raku",    color_family="Blue",
         hex="#2E6B7A", description="Iridescent teal-blue metallic raku"),
    dict(id=25, name="Gold Slip",        finish="Raku",    color_family="Yellow",
         hex="#C9A84C", description="Warm gold shimmer from reduction firing"),
    dict(id=26, name="Cherry Ember",     finish="Raku",    color_family="Red",
         hex="#A02828", description="Deep cherry-red raku with carbon trails"),
    dict(id=27, name="Onyx Flash",       finish="Raku",    color_family="Black",
         hex="#252020", description="Jet black with subtle iridescent sheen"),
]

ALL_FINISHES = ["Matte", "Glossy", "Crackle", "Raku"]
ALL_COLOR_FAMILIES = sorted({s["color_family"] for s in SWATCHES})


def filter_swatches(swatches, active_finishes, color_family):
    """Return swatches matching the current filter state."""
    result = []
    for s in swatches:
        if s["finish"] not in active_finishes:
            continue
        if color_family != "All" and s["color_family"] != color_family:
            continue
        result.append(s)
    return result
