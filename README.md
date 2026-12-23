# Rotating disk electrode analysis

This project measures how fast three ions diffuse in water, using a rotating disk electrode. My lab group collected the data in a graduate electrochemistry class at the University of Oregon. The analysis is in Python.

## Results

| Reaction | Diffusion coefficient (cm²/s) | R² of the fit |
|---|---|---|
| Ferricyanide reduction | 9.4 × 10⁻⁶ | 0.99997 |
| Ferrocyanide oxidation | 8.0 × 10⁻⁶ | 0.9999 |
| Fe(II) oxidation | 8.1 × 10⁻⁶ | 0.999 |

![Current against potential at each rotation speed](figures/voltammograms.png)

Spinning the electrode faster brings fresh solution to the surface, so the current goes up. The current levels off when every ion that reaches the surface reacts right away.

![Koutecký-Levich plot](figures/koutecky_levich.png)

- The points fall on straight lines, as the Koutecký-Levich equation predicts. The slope of each line gives the diffusion coefficient.
- My ferricyanide value is about 23% higher than the published one, 7.6 × 10⁻⁶ cm²/s at 25 °C [1]. The fit error is under 1%, so the difference comes from something the fit can't see, such as the solution concentration, the disk area or the temperature.
- The Fe(II) value is less certain. Its current never fully levels off at high speed, and the result moves between 8 and 9 × 10⁻⁶ cm²/s depending on the potential I choose.

## Run it

You need Python 3.9 or newer.

```
pip install -r requirements.txt
python analyze.py
```

The figures go to `figures` and the table goes to `results/diffusion_coefficients.csv`.

## Experiment

- 7 mm glassy carbon disk, Pt wire counter electrode and Ag/AgCl reference
- 10 mM ferricyanide and 10 mM ferrocyanide in KCl, and 10 mM FeSO₄ in 1 M H₂SO₄
- 100, 400, 900, 1,600 and 2,000 rpm, plus one run without rotation, all at 50 mV/s
- A kinematic viscosity of 0.0101 cm²/s was assumed for both solutions. The temperature was not recorded.

Each speed was measured once. The analysis uses the second cycle.

## Reference

[1] B. Roffel and J. J. van de Graaf, J. Chem. Eng. Data 22, 300-302 (1977). The paper reports Dη/T = 2.28 × 10⁻¹⁵ in SI units, which I converted using the viscosity of water at 25 °C.
