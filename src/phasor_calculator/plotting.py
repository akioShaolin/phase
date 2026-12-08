"""Matplotlib rendering for the common-bus current phasors."""
import cmath
import math

from .calculations import CONDUCTORS, PHASES, angle_deg

COLORS = dict(zip(CONDUCTORS, ("#1765b0", "#16745c", "#9b5515", "#643fa0")))
STYLES = ("-", "--", "-.", ":")


def draw(ax, result, polar, references, neutral):
    ax.clear()
    ax.set_facecolor("#f8fafc")
    ax.grid(True, color="#ccd8e5", linewidth=0.7)
    conductors = CONDUCTORS if neutral else PHASES
    peak = max((abs(result.currents[p]) for p in conductors), default=0) if result else 0
    limit = peak * 1.27 if peak > 1e-12 else 1
    if not math.isfinite(limit):
        limit = peak

    def coordinates(z):
        return (cmath.phase(z), abs(z)) if polar else (z.real, z.imag)

    if polar:
        ax.set_ylim(0, limit)
        ax.set_xlabel("Magnitude radial (A RMS)")
        ax.set_rlabel_position(70)
    else:
        ax.set(xlim=(-limit, limit), ylim=(-limit, limit),
               xlabel="Real (A RMS)", ylabel="Imaginário (A RMS)")
        ax.set_aspect("equal")
        ax.axhline(0, color="#8293a9", linewidth=0.8)
        ax.axvline(0, color="#8293a9", linewidth=0.8)
    if result is None:
        return

    if references:
        for index, phase in enumerate(PHASES):
            voltage = result.voltages[phase]
            point = coordinates(voltage / abs(voltage) * (limit * 0.84))
            ax.plot((point[0] if polar else 0, point[0]), (0, point[1]),
                    "--", color="#af333f", alpha=0.58,
                    label="Tensões normalizadas" if index == 0 else None)
            ax.annotate(f"V{phase}", point, xytext=(4, -9),
                        textcoords="offset points", color="#8b2831", fontsize=8)

    for index, phase in enumerate(conductors):
        z = result.currents[phase]
        angle = angle_deg(z)
        if angle is None:
            continue
        x, y = coordinates(z)
        origin = (x, 0) if polar else (0, 0)
        color = COLORS[phase]
        label = f"I{phase}  {abs(z):.4g} A ∠ {angle:.1f}°"
        ax.plot((origin[0], x), (0, y), STYLES[index], linewidth=2,
                color=color, label=label)
        if abs(z) / limit >= 0.045:
            ax.annotate("", (x, y), xytext=coordinates(z * 0.87),
                        arrowprops={"arrowstyle": "->", "color": color,
                                    "shrinkA": 0, "shrinkB": 0,
                                    "mutation_scale": min(11, 40 * abs(z) / limit)})
        ax.annotate(f"I{phase}", (x, y), xytext=(5, 5 + 9 * index),
                    textcoords="offset points", fontsize=8, color=color)
    handles, labels = ax.get_legend_handles_labels()
    if handles:
        ax.legend(handles, labels, loc="upper left", bbox_to_anchor=(1.14, 1), fontsize=8, framealpha=0.9)
