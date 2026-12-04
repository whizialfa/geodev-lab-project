"""House labeling and titling preferences for Week 14 (and reuse).

These are the settings the QGIS plate script reads. Geography maps are
headless QGIS plates, not matplotlib. Keep titles plain-language and
ward labels Helvetica with a white halo.
"""

from __future__ import annotations

# ---------------------------------------------------------------------------
# Titling (A3 title box — two short lines, Arial 15 Bold, centred)
# ---------------------------------------------------------------------------
TITLE = "CLINIC PRESSURE IN AMAC"
SUBTITLE = "People per mapped facility"
LEGEND_TITLE = "People per clinic"
FOOTNOTE = (
    "Colour shows how many people share each mapped GRID3 health facility "
    "inside the ten central Abuja study wards. "
    "Darker red means more people per clinic — higher pressure on care. "
    "Only facilities with coordinates are counted, so this is a floor on pressure."
)
CREDIT = "©Wisdom Akpabio  ·  Basemap © Esri"
TITLE_FONT = "Arial"
TITLE_SIZE_PT = 15
FOOTNOTE_SIZE_PT = 12
LEGEND_TITLE_SIZE_PT = 13
LEGEND_CLASS_SIZE_PT = 12

# ---------------------------------------------------------------------------
# Ward labeling (Helvetica, white halo, one line, pinned names preferred)
# ---------------------------------------------------------------------------
LABEL_FIELD = "ward"
LABEL_FONT = "Helvetica"
LABEL_SIZE_PT = 12
LABEL_BOLD = True
LABEL_COLOR = (20, 20, 20)
HALO_ENABLED = True
HALO_SIZE_PT = 2.0
HALO_COLOR = (255, 255, 255)
# Soft background pill off — halo only (Week 12 house style).
LABEL_BACKGROUND = False
PINNED_WARDS = (
    "Kabusa",
    "Gwarinpa",
    "Garki",
    "Wuse",
    "Karu",
    "Nyanya",
    "City Centre",
    "Dutse",
    "Kubwa",
    "Usuma",
)

# ---------------------------------------------------------------------------
# Line work
# ---------------------------------------------------------------------------
WARD_OUTLINE_MM = 0.28
WARD_OUTLINE_COLOR = (70, 70, 70, 220)
STUDY_OUTLINE_MM = 0.8
STUDY_OUTLINE_COLOR = (0, 0, 0, 255)
CHOROPLETH_OPACITY = 0.82  # ~80% so the base map still reads

# ---------------------------------------------------------------------------
# Choropleth classes for people_per_facility (range-only legend labels)
# ColourBrewer YlOrRd — warm pressure theme
# ---------------------------------------------------------------------------
PRESSURE_FIELD = "people_per_facility"
PRESSURE_CLASSES = [
    # (upper_bound inclusive for discrete ramp item, RGB, label)
    (4000, (255, 255, 178), "≤ 4,000"),
    (7000, (254, 204, 92), "4,000–7,000"),
    (10000, (253, 141, 60), "7,000–10,000"),
    (12000, (240, 59, 32), "10,000–12,000"),
    (999999, (189, 0, 38), "> 12,000"),
]
