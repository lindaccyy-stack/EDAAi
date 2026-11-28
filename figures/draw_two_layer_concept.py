"""Draw the idealised 100 m × 100 m grassland / woodland air-box schematic."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, Polygon, Rectangle
import numpy as np


OUT = Path(__file__).parent
plt.rcParams.update({"font.family": "DejaVu Sans", "svg.fonttype": "none"})
fig, ax = plt.subplots(figsize=(16, 8.8), dpi=180)
fig.patch.set_facecolor("white")
ax.set_facecolor("white")
ax.set_xlim(0, 1600)
ax.set_ylim(880, 0)
ax.axis("off")

grass = np.array([(60, 515), (350, 435), (600, 635), (310, 715)], dtype=float)
wood = np.array([(790, 515), (1080, 435), (1330, 635), (1040, 715)], dtype=float)


def add_ground(base):
    ax.add_patch(Polygon(base, closed=True, facecolor="#e7efda", edgecolor="#78985d",
                         linewidth=2.5, zorder=1))


def add_air_segment(base, bottom, top, color, line_color, z=2, top_outline=True):
    low = base + np.array([0, -bottom])
    high = base + np.array([0, -top])
    ax.add_patch(Polygon([low[0], low[3], high[3], high[0]], closed=True,
                         facecolor=color, alpha=0.33, edgecolor="none", zorder=z))
    ax.add_patch(Polygon([low[3], low[2], high[2], high[3]], closed=True,
                         facecolor=color, alpha=0.25, edgecolor="none", zorder=z))
    ax.add_patch(Polygon(high, closed=True, facecolor=color, alpha=0.36,
                         edgecolor="none", zorder=z))
    outlines = [[high[0], low[0]], [high[3], low[3]], [high[2], low[2]]]
    if top_outline:
        outlines.insert(0, [high[0], high[1], high[2], high[3], high[0]])
    for corners in outlines:
        p = np.array(corners)
        ax.plot(p[:, 0], p[:, 1], color=line_color, linewidth=1.9, zorder=9)


def position(base, u, v):
    return base[0] + u * (base[1] - base[0]) + v * (base[3] - base[0])


def dimension_lines(base):
    a, b, c, d = base
    ax.plot([a[0] - 20, d[0] - 20], [a[1] + 29, d[1] + 29],
            color="#68706e", linewidth=1.9, zorder=12)
    ax.plot([d[0] + 8, c[0] + 8], [d[1] + 30, c[1] + 30],
            color="#68706e", linewidth=1.9, zorder=12)
    ax.text((a[0] + d[0]) / 2 - 30, (a[1] + d[1]) / 2 + 55,
            "100 m", rotation=-39, ha="center", va="center", fontsize=16)
    ax.text((d[0] + c[0]) / 2 + 8, (d[1] + c[1]) / 2 + 54,
            "100 m", rotation=15, ha="center", va="center", fontsize=16)


add_ground(grass)
add_ground(wood)
add_air_segment(grass, 0, 330, "#a9dce8", "#528ba4")
add_air_segment(wood, 0, 140, "#a9dce8", "#528ba4", top_outline=False)
add_air_segment(wood, 140, 330, "#d4dff3", "#677fab")

# Grass follows the simple line-art style of the supplied sketch.
grass_locations = [(position(grass, u, v), u, v)
                   for v in np.linspace(0.10, 0.89, 6)
                   for u in np.linspace(0.08, 0.91, 8)]
for (x, y), u, v in sorted(grass_locations, key=lambda item: item[0][1]):
    size = 17 + 5 * v
    ax.plot([x, x], [y, y - size], color="#659a48", lw=2.5, zorder=10)
    ax.plot([x, x - 10], [y - 3, y - size * 0.72], color="#659a48", lw=2.5, zorder=10)
    ax.plot([x, x + 10], [y - 4, y - size * 0.78], color="#659a48", lw=2.5, zorder=10)

# Tree crowns sit above the lower/upper-air boundary; their trunks cross it.
tree_sites = [(position(wood, u, v), u, v)
              for v in (0.13, 0.36, 0.59, 0.82)
              for u in (0.12, 0.34, 0.56, 0.78)]
greens = ("#7fa96a", "#769e65", "#84a972", "#6f9960")
for index, ((x, y), u, v) in enumerate(sorted(tree_sites, key=lambda item: item[0][1])):
    trunk_w = 10
    ax.add_patch(Rectangle((x - trunk_w / 2, y - 148), trunk_w, 148,
                           facecolor="#816a50", edgecolor="none", zorder=5 + index * 0.01))
    ax.add_patch(Ellipse((x, y - 179), 60, 78,
                         facecolor=greens[index % len(greens)], edgecolor="#53764e",
                         linewidth=1.7, zorder=6 + index * 0.01))

# The shared boundary is dashed; each segment has a distinct air volume.
boundary = wood + np.array([0, -140])
for i, j in ((0, 1), (1, 2), (2, 3), (3, 0)):
    ax.plot([boundary[i, 0], boundary[j, 0]], [boundary[i, 1], boundary[j, 1]],
            color="#2f6e98", linewidth=2.5, linestyle=(0, (12, 9)), zorder=12)

# A small sensor below the crowns, in the lower air compartment.
sensor_x, sensor_y = 1050, 614
ax.add_patch(Rectangle((sensor_x - 7, sensor_y - 9), 14, 18,
                       facecolor="#d65e49", edgecolor="#843a35", linewidth=1.2, zorder=20))
ax.add_patch(Circle((sensor_x, sensor_y - 3), 2.5, facecolor="white", edgecolor="none", zorder=21))
ax.annotate("CO₂ sensor", xy=(sensor_x, sensor_y), xytext=(835, 600),
            fontsize=15, color="#622e29", fontweight="normal",
            bbox={"boxstyle": "round,pad=0.2", "facecolor": "white", "edgecolor": "none", "alpha": 0.9},
            arrowprops={"arrowstyle": "-", "color": "#843a35", "lw": 1.6}, zorder=22)


def label(x, y, text, color):
    ax.text(x, y, text, fontsize=17, fontweight="normal", color=color,
            ha="left", va="center", zorder=25,
            bbox={"boxstyle": "round,pad=0.3", "facecolor": "white",
                  "edgecolor": "none", "alpha": 0.88})


ax.text(62, 68, "Grassland", fontsize=25, fontweight="normal", color="#3d6d3d")
ax.text(792, 68, "Woodland", fontsize=25, fontweight="normal", color="#3d6d3d")
ax.text(62, 102, "one well-mixed air box", fontsize=17, color="#4d5c61")
ax.text(792, 102, "two coupled air layers", fontsize=17, color="#4d5c61")

label(88, 278, r"Grassland air  $C_g$", "#2d6786")
label(812, 251, r"Upper canopy air  $C_U$", "#4b6091")
label(812, 458, r"Lower sensor air  $C_L$", "#2d6786")

# Exchange arrows remain outside the vegetation, so their role is unambiguous.
ax.add_patch(FancyArrowPatch((610, 307), (710, 307), arrowstyle="<->",
                             mutation_scale=17, color="#327d9e", linewidth=2.4, zorder=15))
ax.text(657, 284, r"$\tau_g$", ha="center", fontsize=17, color="#2d6786")
ax.add_patch(FancyArrowPatch((1340, 266), (1460, 266), arrowstyle="<->",
                             mutation_scale=17, color="#536ba3", linewidth=2.4, zorder=15))
ax.text(1401, 244, r"$\tau_U$", ha="center", fontsize=17, color="#4b6091")
ax.text(1474, 258, r"Background $C_{\rm bg}$", fontsize=15, color="#4d5c61", va="center")
ax.add_patch(FancyArrowPatch((1380, 347), (1380, 532), arrowstyle="<->",
                             mutation_scale=20, color="#327d9e", linewidth=2.7, zorder=15))
ax.text(1401, 439, "vertical\nexchange", fontsize=15, color="#2d6786", va="center")
ax.text(1401, 493, r"$\tau_v(t)$", fontsize=16, color="#2d6786", va="center")

dimension_lines(grass)
dimension_lines(wood)

ax.text(65, 845, "Air depths represent effective mixing volumes, not tree or sensor heights; vertical dimensions are not to scale.",
        fontsize=14, color="#596367")

fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
for extension in ("svg", "png"):
    fig.savefig(OUT / f"grassland_woodland_two_layer.{extension}", dpi=180,
                facecolor="white", bbox_inches="tight", pad_inches=0.12)
plt.close(fig)
