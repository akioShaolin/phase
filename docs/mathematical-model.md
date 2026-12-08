# Mathematical model

## Common-bus boundary

Devices share an ideal four-wire bus. The resultant currents represent the net fundamental-frequency exchange with the external supply at the common connection point. Current references point from the supply toward the bus for all conductors, including neutral. Equipment-current details show each device's contribution at its own terminals. Feeder segment currents and voltage drops are outside this topology.

The model assumes balanced sinusoidal ABC supply voltages in steady state. All phasors are RMS. With line-to-line magnitude $V_L$, the phase-to-neutral magnitudes equal $V_L / \sqrt{3}$. The phase angles are A = 0°, B = −120°, C = +120°. The line voltages are $V_{AB}=V_A-V_B$, $V_{BC}=V_B-V_C$, and $V_{CA}=V_C-V_A$. Balanced voltages can supply unbalanced currents.

## Power and current

With passive sign convention, $S=P+jQ=V I^*$, hence $I=(S/V)^*$. The star denotes complex conjugation. P is measured in W, Q in var, |S| in VA, voltage in V, and current magnitude in A.

| Sign | Interpretation |
| --- | --- |
| P > 0 | Active power absorbed |
| P < 0 | Active power supplied |
| Q > 0 | Reactive power absorbed |
| Q < 0 | Reactive power supplied |

The P and Q directions are independent. P–Q entry also accepts P = 0 with nonzero Q. P–FP entry uses the magnitude $|P|/|S|$ and a separate choice for the sign of Q. It derives $|Q|=|P|\tan(\arccos(|FP|))$. Use direct P–Q input for zero PF or purely reactive equipment. P = 0 with unity PF represents zero power as an input shortcut.

- **Phase–neutral.** Apply the equation to the phase-to-neutral voltage. The phase and neutral receive opposite device contributions.
- **Phase–phase.** Apply it to the directed line voltage. The first conductor receives $I$ and the second $-I$.
- **Balanced three-phase.** P and Q describe the whole device. Apply $S/3$ independently to each phase voltage. This gives the external line currents without modeling its internal winding or branch currents.

A current phasor angle is measured from phase A. Its angle relative to the terminal voltage is a different quantity. An inductive consuming device has a lagging current relative to its terminal voltage. For generators the complete signed phasor conveys direction across all quadrants.

## Aggregation and display

Sum complex contributions independently by phase. Neutral is $I_N=-(I_A+I_B+I_C)$. The power cross-check is $S_{net}=V_A I_A^*+V_B I_B^*+V_C I_C^*$. Floating-point arithmetic can leave small cancellation residuals. The dashboard and diagram suppress angles for magnitudes at or below 1 pA without rounding the engine results.

The dashboard reports $P_{net}$, $Q_{net}$, $|S_{net}|=\sqrt{P_{net}^2+Q_{net}^2}$, and the signed ratio $P_{net}/|S_{net}|$. The ratio is undefined when the denominator is zero. Net complex power magnitude describes the algebraic power balance. Conductor utilization under unbalanced conditions requires the individual currents. Changing supply voltage holds P and Q constant and changes currents inversely with voltage.

## Worked examples

- At 380 V line-to-line, the phase voltage is 219.393 V. A 2200 W A–N resistor draws 10.028 A. A 3800 W A–B resistor draws 10 A at +30° in A and 10 A at −150° in B. A balanced 6600 W three-phase resistor draws 10.028 A in each phase.
- At 220 V line-to-line, a balanced device absorbing 2556 var draws 6.708 A per phase at 90° lag relative to its phase voltage. Supplying 2556 var gives 90° lead.
- On identical terminals, devices at +3000 W/+1453 var and −3000 W/−1453 var cancel at the supply while device currents remain nonzero. If both absorb +1453 var, net P is zero, Q is +2906 var, and balanced A–B–C devices at 220 V draw 7.626 A per line.
- At 220 V, +1000 W on A–N and −1000 W on B–N give zero net complex power, about 7.873 A on A and B, and 13.636 A in neutral.

The neutral result contains only the fundamental component. Harmonics, transients, feeder impedances, protection, and conductor sizing are outside the model. Nonlinear equipment may contribute significant triplen harmonics in neutral.

For background on RMS quantities and AC power, see [OpenStax University Physics, Power in an AC Circuit](https://openstax.org/books/university-physics-volume-2/pages/15-4-power-in-an-ac-circuit). The local Manus AI theory notes informed the original examples.
