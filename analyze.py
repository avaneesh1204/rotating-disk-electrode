"""Get diffusion coefficients from rotating disk electrode (RDE) data.

Run with:  python analyze.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

folder = Path(__file__).parent
SPEEDS = np.array([100, 400, 900, 1600, 2000])      # rpm
DISK_DIAMETER = 0.7           # cm
AREA = np.pi * DISK_DIAMETER**2 / 4                 # cm2
CONCENTRATION = 10e-6         # mol/cm3: 1 mL of 200 mM stock in 20 mL
VISCOSITY = 0.0101            # cm2/s
FARADAY = 96485               # C/mol, one electron per molecule

# Name, data files, and the potential range (V vs Ag/AgCl) where the current is read.
CASES = [
    ("Ferricyanide reduction", "ferricyanide", (-0.24, -0.20)),
    ("Ferrocyanide oxidation", "ferricyanide", (0.70, 0.75)),
    ("Fe(II) oxidation", "iron", (0.73, 0.75)),
]
COLORS = plt.cm.viridis(np.linspace(0, 0.9, 6))


def load(name, speed):
    """Potential (V) and current (mA) from the second cycle."""
    cycle, potential, current = np.loadtxt(
        folder / "data" / f"{name}_{speed}rpm.csv", delimiter=",", skiprows=1).T
    return potential[cycle == 2], current[cycle == 2]


def current_in_range(name, speed, low, high):
    potential, current = load(name, speed)
    return abs(current[(potential >= low) & (potential <= high)].mean())


# Koutecky-Levich: 1/i is a straight line against 1/sqrt(rotation rate).
# The slope gives the diffusion coefficient.
x = (2 * np.pi * SPEEDS / 60) ** -0.5               # (rad/s)^-1/2
fits = {}
rows = ["reaction,diffusion_coefficient_cm2_s,fit_error_cm2_s,r_squared"]
print(f"{'Reaction':24s} {'D (cm2/s)':>10s} {'fit error':>10s} {'R2':>8s}")
for title, name, (low, high) in CASES:
    current = np.array([current_in_range(name, speed, low, high) for speed in SPEEDS])
    y = 1000 / current                              # 1/A
    (slope, intercept), covariance = np.polyfit(x, y, 1, cov=True)
    levich = 0.62 * FARADAY * AREA * CONCENTRATION * VISCOSITY ** (-1 / 6)
    diffusion = (1 / (slope * levich)) ** 1.5
    error = 1.5 * diffusion * np.sqrt(covariance[0, 0]) / slope
    r_squared = np.corrcoef(x, y)[0, 1] ** 2
    fits[title] = (y, slope, intercept)
    print(f"{title:24s} {diffusion:10.2e} {error:10.1e} {r_squared:8.4f}")
    rows.append(f"{title},{diffusion:.3e},{error:.1e},{r_squared:.5f}")
(folder / "results").mkdir(exist_ok=True)
(folder / "results" / "diffusion_coefficients.csv").write_text("\n".join(rows) + "\n")

# Figures
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False,
                     "legend.frameon": False, "savefig.dpi": 200})
(folder / "figures").mkdir(exist_ok=True)
fig, axes = plt.subplots(1, 2, figsize=(10, 4.3), layout="constrained")
for ax, name, title in zip(axes, ("ferricyanide", "iron"),
                           ("Ferri/ferrocyanide in KCl", "Fe(II) in 1 M H₂SO₄")):
    for speed, color in zip([0, *SPEEDS], COLORS):
        potential, current = load(name, speed)
        ax.plot(potential, current, color=color, lw=1.3, label=f"{speed:,} rpm")
    ax.set(xlabel="Potential (V vs Ag/AgCl)", ylabel="Current (mA)", title=title)
handles, labels = axes[0].get_legend_handles_labels()
axes[0].legend(handles[::-1], labels[::-1], loc="upper left")
fig.savefig(folder / "figures" / "voltammograms.png")

fig, ax = plt.subplots(figsize=(6, 4.5), layout="constrained")
for (title, (y, slope, intercept)), color, marker in zip(
        fits.items(), ("#0072B2", "#E69F00", "#009E73"), "os^"):
    line = np.array([0, 0.33])
    ax.plot(x, y, marker, color=color, label=title)
    ax.plot(line, slope * line + intercept, color=color, lw=1)
ax.set(xlabel="1/√rotation rate (s$^{1/2}$ rad$^{-1/2}$)", ylabel="1/current (1/A)",
       title="Koutecký-Levich plot", xlim=(0, 0.33), ylim=(0, None))
ax.legend(loc="upper left")
fig.savefig(folder / "figures" / "koutecky_levich.png")
