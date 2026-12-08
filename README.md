# Phasor Calculator

Phasor Calculator models the phase and neutral currents exchanged with a balanced three-phase supply at an ideal common bus. It grew out of a practical question about equal photovoltaic inverters on different phases sharing a neutral. The original desktop application was called PhasorCalcApp.

- Connect equipment A–N, B–N, C–N, A–B, B–C, C–A, or balanced A–B–C.
- Enter signed active and reactive power directly, or use active power and power-factor magnitude with independent reactive direction.
- Add, edit, duplicate, remove, and inspect individual devices. Voltage changes recalculate constant-power equipment.
- Compare RMS conductor currents and signed net power metrics. Switch between polar and Cartesian diagrams, toggle normalized phase-voltage references, zoom and export through the plot toolbar.

The balanced ABC supply uses fundamental-frequency RMS phasors in sinusoidal steady state. Loads and net currents can be unbalanced. Neutral current is the fundamental component. Nonlinear equipment can produce triplen harmonic currents outside the model. Use this application as an analysis aid alongside field measurements and a complete installation design.

![Phasor Calculator showing mixed equipment and the polar diagram](docs/screenshots/application.png)

## Run from source

Use Python 3.13 with Tkinter and install the project from the repository root.

```sh
python -m pip install .
python -m phasor_calculator
```

The Brazilian Portuguese interface uses Tkinter/ttk and Matplotlib. On Linux, install the Tkinter package for your Python distribution if needed. See the [user guide](docs/user-guide.md) for operation and the [mathematical model](docs/mathematical-model.md) for conventions and worked examples.

## Example

Set the line-to-line voltage to 380 V. Add a device with connection A–N, P = 2200 W and Q = 0 var. IA is approximately 10.028 A at 0°, and IN has the same magnitude in the opposite direction. Add identical devices on B–N and C–N to reduce the net neutral current to approximately zero.

## Windows distribution

Open [GitHub Releases](https://github.com/akioShaolin/phase/releases) and select the v3.0.0 Windows x64 executable when available. Verify its SHA-256 digest against the release checksum if provided. For local builds, see [Windows packaging](docs/windows-build.md).

## Development

```sh
python -m pip install --no-deps .
python -m unittest discover -s tests -v
```

The display-free tests exercise the standard-library calculation engine. Application code and approved icon assets are in `src/phasor_calculator/`. Tests are in `tests/`, manuals and screenshots in `docs/`, and the PyInstaller specification in `packaging/`. See the [changelog](CHANGELOG.md) for version history.

Developed by Pedro Akio Sakuma. Copyright © 2025–2026. Distributed under the [MIT License](LICENSE).
