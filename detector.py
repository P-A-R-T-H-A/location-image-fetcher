"""Cheap nature landscape detector using Pexels metadata (no AI, no extra API calls).

Uses two free signals already returned by the Pexels API:
  - alt text  : keyword matching against nature / urban word lists
  - avg_color : dominant color analysis (greens/blues lean nature, grays/reds lean urban)
"""

import re

_ALT_WEIGHT = 0.65
_COLOR_WEIGHT = 0.35
_ALT_NORMALIZER = 3        # divide raw hit count by this to reach [-1, 1]
_HIGH_CONFIDENCE = 0.5
_MED_CONFIDENCE = 0.2

# Words that strongly suggest a nature landscape
NATURE_KEYWORDS = {
    "mountain", "mountains", "valley", "hill", "hills", "peak", "summit", "ridge",
    "forest", "woods", "tree", "trees", "jungle", "rainforest", "woodland",
    "river", "lake", "ocean", "sea", "beach", "coast", "shore", "waterfall",
    "stream", "pond", "lagoon", "bay", "fjord", "glacier",
    "field", "meadow", "prairie", "savanna", "grassland", "plain",
    "desert", "dune", "canyon", "cliff", "cave", "rock", "boulder",
    "sky", "clouds", "sunrise", "sunset", "horizon", "landscape",
    "nature", "wilderness", "outdoor", "scenery", "scenic",
    "flower", "wildflower", "moss", "fern", "vegetation",
}

# Words that strongly suggest NOT a nature landscape
URBAN_KEYWORDS = {
    "portrait", "person", "people", "man", "woman", "boy", "girl", "child",
    "face", "smile", "selfie",
    "city", "street", "road", "building", "architecture", "skyscraper",
    "car", "vehicle", "train", "airplane",
    "office", "room", "interior", "indoor", "studio",
    "food", "drink", "coffee", "restaurant", "meal",
    "phone", "computer", "technology", "screen",
    "sport", "gym", "fitness", "athlete",
    "market", "shop", "store",
}


def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    hex_color = hex_color.lstrip("#")
    r = int(hex_color[0:2], 16)
    g = int(hex_color[2:4], 16)
    b = int(hex_color[4:6], 16)
    return r, g, b


def _color_score(hex_color: str | None) -> float:
    """Return a score in [-1, 1]: positive = nature-leaning, negative = urban-leaning.

    Nature bias: greens (foliage), blues (sky/water), cyan-blues.
    Urban bias:  grays (concrete), warm reds/oranges, very dark or near-white.
    """
    if not hex_color:
        return 0.0

    r, g, b = _hex_to_rgb(hex_color)

    # Normalize to [0, 1]
    rf, gf, bf = r / 255, g / 255, b / 255

    # Saturation — very low saturation means gray/concrete
    max_c = max(rf, gf, bf)
    min_c = min(rf, gf, bf)
    saturation = (max_c - min_c) / max_c if max_c > 0 else 0

    score = 0.0

    if gf > rf and gf > bf:
        score += 0.6                          # green dominant → foliage
    elif bf > 0.4 and gf > 0.3 and rf < 0.4:
        score += 0.6                          # cyan-blue → water/sky blend
    elif bf > rf and bf > gf:
        score += 0.4                          # blue dominant → sky/water

    if saturation < 0.15:
        score -= 0.5                          # desaturated gray → concrete
    if rf > gf and rf > bf and rf > 0.5:
        score -= 0.3                          # warm red/orange → skin/brick/interior

    return max(-1.0, min(1.0, score))


def detect(photo: dict) -> dict:
    """Classify a single Pexels photo dict (as returned by extract_photos).

    Returns:
        {
            "is_nature_landscape": bool,
            "confidence": "high" | "medium" | "low",
            "signals": {
                "alt_score": float,      # keyword match score
                "color_score": float,    # color analysis score
                "combined": float,       # weighted combined score
            }
        }
    """
    alt = photo.get("alt", "").lower()
    words = set(re.findall(r"[a-z]+", alt))

    nature_hits = words & NATURE_KEYWORDS
    urban_hits  = words & URBAN_KEYWORDS

    raw_alt = len(nature_hits) - len(urban_hits)
    alt_score = max(-1.0, min(1.0, raw_alt / _ALT_NORMALIZER))

    color_score = _color_score(photo.get("avg_color"))

    combined = _ALT_WEIGHT * alt_score + _COLOR_WEIGHT * color_score

    is_nature = combined > 0

    abs_score = abs(combined)
    if abs_score >= _HIGH_CONFIDENCE:
        confidence = "high"
    elif abs_score >= _MED_CONFIDENCE:
        confidence = "medium"
    else:
        confidence = "low"

    return {
        "is_nature_landscape": is_nature,
        "confidence": confidence,
        "signals": {
            "alt_score": round(alt_score, 2),
            "color_score": round(color_score, 2),
            "combined": round(combined, 2),
            "nature_keywords": sorted(nature_hits),
            "urban_keywords": sorted(urban_hits),
        },
    }


def detect_batch(photos: list[dict]) -> list[dict]:
    return [detect(p) for p in photos]
