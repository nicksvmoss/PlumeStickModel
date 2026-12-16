"""
Stick predictor.

You have several observations (the longitude facing you each time).
In ONE of them you saw the stick poking out on the LEFT or RIGHT side.
That pins the stick to a range of possible longitudes. For every OTHER
observation, this script works out whether the stick would be visible,
and on which side, for each possible stick position.

Edit SETTINGS and run:  python stick_predict.py
"""

import math
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Wedge

# ---------------- SETTINGS ----------------
BALL_DIAMETER_KM = 3100
STICK_LENGTH_KM  = 200
PSI              = 60                   # stick latitude, degrees
PIXEL_KM = 120
OBSERVATIONS     = [265, 116, 216, 315]  # longitude facing you, each observation
REFERENCE_THETA  = 265                  # the observation where you SAW the stick
REFERENCE_SIDE   = "left"              # "left" or "right"
STEP_DEG         = 0.1                  # precision of the search
SAVE_PLOT_AS     = "stick_predict.png"  # None to skip saving
# ------------------------------------------

COLORS = {"right": "#da44ff", "left": "#4ec1f7",
          "front": "#9ab7d3", "hidden": "#b0b0b0"}
LABELS = {"right": "VISIBLE, right side", "left": "VISIBLE, left side",
          "front": "not past edge (in front of ball)",
          "hidden": "not visible (behind ball)"}


def cutoff_angle():
    """Degrees the stick must be turned from facing you to poke at least
    one pixel past the edge."""
    R = BALL_DIAMETER_KM / 2
    r = R + STICK_LENGTH_KM
    latitude = math.radians(PSI)
    need = (((R + PIXEL_KM) / r) ** 2 - math.sin(latitude) ** 2) / math.cos(latitude) ** 2
    if need <= 0:
        return 0.0
    if need >= 1:
        return 90.0   # never pokes out a full pixel, from any angle
    return math.degrees(math.asin(math.sqrt(need)))


def classify(stick_lon, longitude, c):
    """What the observer facing `longitude` sees of a stick at `stick_lon`."""
    d = (stick_lon - longitude) % 360
    if c < d < 180 - c:
        return "right"
    if 180 + c < d < 360 - c:
        return "left"
    return "front" if (d < 90 or d > 270) else "hidden"


def possible_arc(c):
    """Stick longitudes (unwrapped start, end) consistent with the reference sighting."""
    side = REFERENCE_SIDE.lower()
    if c == 0:
        return (0, 360)
    if side == "right":
        return (REFERENCE_THETA + c, REFERENCE_THETA + 180 - c)
    if side == "left":
        return (REFERENCE_THETA + 180 + c, REFERENCE_THETA + 360 - c)
    raise ValueError('REFERENCE_SIDE must be "left" or "right"')


def runs_for(longitude, arc, c):
    """Split the possible arc into stretches with the same outcome."""
    start, end = arc
    n = max(1, round((end - start) / STEP_DEG))
    runs = []
    for i in range(n + 1):
        lon = start + (end - start) * i / n
        cat = classify(lon % 360, longitude, c)
        if runs and runs[-1][0] == cat:
            runs[-1][2] = lon
        else:
            runs.append([cat, lon, lon])
    return runs


def summary(runs):
    cats = {r[0] for r in runs}
    visible = cats & {"left", "right"}
    if cats <= {"left", "right"} and len(cats) == 1:
        return f"DEFINITELY VISIBLE, {cats.pop()} side"
    if not visible:
        return "DEFINITELY NOT VISIBLE past edge"
    return "MAYBE: depends on where the stick is"


def draw(ax, longitude, arc, runs, c, is_ref):
    ax.add_patch(Circle((0, 0), 1, facecolor="#eef2f6", edgecolor="#333", lw=1.2))

    def pa(lon):  # plot angle: facing you = bottom, your right = right
        return lon - longitude - 90

    # Faint outer ring: where ANY stick would poke out for this observation
    if c == 0:
        ax.add_patch(Wedge((0, 0), 1.32, 0, 360, width=0.06, color="#f2b8b8"))
    else:
        for a, b in [(c, 180 - c), (180 + c, 360 - c)]:
            ax.add_patch(Wedge((0, 0), 1.32, a - 90, b - 90, width=0.06, color="#f2b8b8"))

    # Inner ring: the possible stick positions, colored by outcome
    for cat, a, b in runs:
        if b - a < 1e-9:
            b = a + STEP_DEG
        ax.add_patch(Wedge((0, 0), 1.2, pa(a), pa(b), width=0.14, color=COLORS[cat]))

    for lon in range(0, 360, 30):
        t = math.radians(pa(lon))
        ax.text(1.5 * math.cos(t), 1.5 * math.sin(t), f"{lon}°",
                ha="center", va="center", fontsize=7, color="#555")

    ax.annotate("", xy=(0, -2.1), xytext=(0, -1.68),
                arrowprops=dict(arrowstyle="->", lw=1.4))
    ax.text(0, -2.18, "Earth", ha="center", va="top", fontsize=8)
    ax.text(-1.95, 0, "left", ha="center", va="center", fontsize=8, rotation=90)
    ax.text(1.95, 0, "right", ha="center", va="center", fontsize=8, rotation=-90)
    ax.set_xlim(-2.1, 2.1); ax.set_ylim(-2.45, 1.75)
    ax.set_aspect("equal"); ax.axis("off")

    title = f"Longitude facing Earth = {longitude}°"
    if is_ref:
        title += f"\nREFERENCE | Latitude {PSI}°" 
    ax.set_title(title, fontsize=9)


def main():
    c = cutoff_angle()
    arc = possible_arc(c)

    print(f"Ball {BALL_DIAMETER_KM} km, stick {STICK_LENGTH_KM} km, ψ = {PSI}°")
    print(f"Seen on the {REFERENCE_SIDE} at θ = {REFERENCE_THETA}°  →  "
          f"stick longitude is between {arc[0] % 360:.1f}° and {arc[1] % 360:.1f}°"
          f"{'  (wraps past 360°)' if arc[1] % 360 < arc[0] % 360 else ''}\n")

    others = [t for t in OBSERVATIONS if t != REFERENCE_THETA]
    all_runs = {}
    for longitude in OBSERVATIONS:
        all_runs[longitude] = runs_for(longitude, arc, c)

    for longitude in others:
        runs = all_runs[longitude]
        print(f"Observation θ = {longitude}°:  {summary(runs)}")
        if len(runs) > 1:
            for cat, a, b in runs:
                print(f"   stick at {a % 360:6.1f}° to {b % 360:6.1f}°  →  {LABELS[cat]}")
        print()

    n = len(OBSERVATIONS)
    cols = min(n, 4)
    rows = math.ceil(n / cols)
    fig, axes = plt.subplots(rows, cols, figsize=(3.6 * cols, 4.1 * rows + 0.7))
    axes = [axes] if n == 1 else list(getattr(axes, "flat", axes))
    for ax, longitude in zip(axes, OBSERVATIONS):
        draw(ax, longitude, arc, all_runs[longitude], c, longitude == REFERENCE_THETA)
    for ax in axes[n:]:
        ax.axis("off")

    fig.suptitle("Inner ring = where the stick could be:  red = visible right,  "
                 "purple = visible left,  blue = in front,  gray = behind\n"
                 "Faint outer ring = where any stick would poke out for that view",
                 fontsize=9)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    if SAVE_PLOT_AS:
        fig.savefig(SAVE_PLOT_AS, dpi=150)
        print(f"Plot saved to {SAVE_PLOT_AS}")
    plt.show()


if __name__ == "__main__":
    main()
