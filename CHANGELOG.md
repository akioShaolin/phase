# Changelog

Future releases follow [Semantic Versioning](https://semver.org/).

## 3.0.0

Consolidates the existing v3.0 development directory as the active project.

### Added

- Direct signed P–Q input, including purely reactive devices.
- Voltage presets, equipment duplication, and per-conductor equipment details.
- Polar/Cartesian diagrams with normalized phase-voltage references and a Matplotlib navigation toolbar.
- Headless electrical regression tests, a GitHub Actions job, technical and user documentation, and an MIT license.

### Changed

- Separated the standard-library calculation engine from the Brazilian Portuguese Tkinter interface.
- Replaced conductor checkboxes with valid connection choices and displayed net complex power metrics explicitly.
- Consolidated source, tests, documentation, and reproducible Windows build inputs at the repository root.

### Fixed

- Equipment edits preserve the original until validated and confirmed.
- Invalid supply voltage clears dependent results. Valid voltage changes recalculate all currents.
- Generation retains non-negative current magnitudes and independently signed reactive power.
- Zero net power has undefined signed net power ratio. Effectively zero current has no displayed angle.

### Removed

- Version directories, executables, and intermediate packaging artifacts from the active tree.
- Direct NumPy dependency and duplicated GUI calculation logic.

## Historical development

- **2.0** introduced power factor and a revised Tkinter interface, approved branding, tooltips, and Windows packaging. The original 3.0 development directory contained the same Python source plus planning notes.
- **1.0** calculated resistive phase and neutral currents and displayed a Cartesian phasor diagram.
