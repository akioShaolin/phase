import cmath
import math
import unittest

from phasor_calculator.calculations import (
    CONNECTIONS, Equipment, angle_deg, calculate, from_power_factor, number,
    power_factor_magnitude,
)


def solve(*devices, voltage=380):
    return calculate(voltage, {str(i): Equipment(str(i), *device)
                               for i, device in enumerate(devices)})


class CalculationsTest(unittest.TestCase):
    def assert_bus_balance(self, result, expected_power):
        self.assertAlmostEqual(sum(result.currents.values()), 0j, delta=1e-10)
        actual = sum(result.voltages[p] * result.currents[p].conjugate() for p in "ABC")
        self.assertAlmostEqual(actual, expected_power, delta=1e-9)
        self.assertEqual(result.power, expected_power)

    def test_empty_and_zero_devices(self):
        for result in (solve(), solve(("A-N", 0j))):
            self.assertTrue(all(z == 0 for z in result.currents.values()))
            self.assertTrue(all(angle_deg(z) is None for z in result.currents.values()))
            self.assertIsNone(result.signed_net_power_factor)

    def test_abc_supply_and_line_voltages(self):
        voltage = solve().voltages
        for p, angle in {"A": 0, "B": -120, "C": 120}.items():
            self.assertAlmostEqual(abs(voltage[p]), 380 / math.sqrt(3))
            self.assertAlmostEqual(angle_deg(voltage[p]), angle)
        for pair, angle in {"AB": 30, "BC": -90, "CA": 150}.items():
            self.assertAlmostEqual(abs(voltage[pair]), 380)
            self.assertAlmostEqual(angle_deg(voltage[pair]), angle)

    def test_single_resistive(self):
        result = solve(("A-N", 2200))
        expected = 2200 * math.sqrt(3) / 380
        self.assertAlmostEqual(result.currents["A"], expected)
        self.assertAlmostEqual(result.currents["N"], -expected)
        self.assertEqual(result.currents["B"], 0)
        self.assert_bus_balance(result, 2200)

    def test_balanced_resistive(self):
        for result in (solve(("A-B-C", 6600)),
                       solve(*((f"{phase}-N", 2200) for phase in "ABC"))):
            for p in "ABC":
                self.assertAlmostEqual(abs(result.currents[p]), 10.0276625701)
            self.assertIsNone(angle_deg(result.currents["N"]))
            self.assert_bus_balance(result, 6600)

    def test_phase_to_phase(self):
        for pair, angle in (("A-B", 30), ("B-C", -90), ("C-A", 150)):
            with self.subTest(pair=pair):
                result = solve((pair, 3800))
                self.assertAlmostEqual(result.currents[pair[0]], cmath.rect(10, math.radians(angle)))
                self.assertEqual(result.currents[pair[2]], -result.currents[pair[0]])
                self.assertEqual(result.currents["N"], 0j)
                self.assert_bus_balance(result, 3800)

    def test_reactive_sign_and_displacement(self):
        for direction in (-1, 1):
            power = from_power_factor(3000, 0.8, direction == 1)
            self.assertAlmostEqual(power.imag, direction * 2250)
            result = solve(("A-N", power))
            self.assertAlmostEqual(angle_deg(result.currents["A"]), -direction * 36.8698976458)
            self.assertAlmostEqual(from_power_factor(-3000, 0.8, direction == 1).imag,
                                   direction * 2250)

    def test_pure_reactive_three_phase(self):
        for sign in (-1, 1):
            result = solve(("A-B-C", sign * 2556j), voltage=220)
            for p in "ABC":
                self.assertAlmostEqual(abs(result.currents[p]), 2556 / (math.sqrt(3) * 220))
                relative = result.currents[p] / result.voltages[p]
                self.assertAlmostEqual(angle_deg(relative), -sign * 90)
            self.assertIsNone(angle_deg(result.currents["N"]))
            self.assert_bus_balance(result, sign * 2556j)

    def test_complete_compensation_same_terminals(self):
        for connection in CONNECTIONS:
            power = 3000 + 1453j
            result = solve((connection, power), (connection, -power))
            self.assertTrue(all(angle_deg(z) is None for z in result.currents.values()))
            self.assertTrue(all(abs(z) > 0 for z in result.equipment_currents["0"].values()))
            self.assertTrue(all(abs(z) > 0 for z in result.equipment_currents["1"].values()))
            self.assertIsNone(result.signed_net_power_factor)
            self.assert_bus_balance(result, 0j)

    def test_active_only_compensation(self):
        result = solve(("A-B-C", 3000 + 1453j), ("A-B-C", -3000 + 1453j), voltage=220)
        self.assert_bus_balance(result, 2906j)
        self.assertEqual(result.signed_net_power_factor, 0)
        for p in "ABC":
            self.assertAlmostEqual(abs(result.currents[p]), 2906 / (math.sqrt(3) * 220))
        self.assertIsNone(angle_deg(result.currents["N"]))

    def test_compensation_across_phases(self):
        result = solve(("A-N", 1000), ("B-N", -1000), voltage=220)
        self.assert_bus_balance(result, 0j)
        self.assertAlmostEqual(abs(result.currents["A"]), 1000 * math.sqrt(3) / 220)
        self.assertAlmostEqual(abs(result.currents["B"]), abs(result.currents["A"]))
        self.assertEqual(result.currents["C"], 0j)
        self.assertAlmostEqual(abs(result.currents["N"]), 3000 / 220)

    def test_four_quadrants(self):
        for p, q in ((3, 4), (-3, 4), (3, -4), (-3, -4)):
            for connection, reference, denominator in (
                ("A-N", 0, 380 / math.sqrt(3)), ("A-B", 30, 380),
                ("A-B-C", 0, 380 * math.sqrt(3)),
            ):
                with self.subTest(p=p, q=q, connection=connection):
                    power = complex(p, q)
                    result = solve((connection, power))
                    expected_angle = math.radians(reference) + math.atan2(-q, p)
                    expected = cmath.rect(5 / denominator, expected_angle)
                    self.assertAlmostEqual(result.currents["A"], expected)
                    self.assertAlmostEqual(angle_deg(result.currents["A"]), angle_deg(expected))
                    self.assertAlmostEqual(abs(result.currents["A"]), 5 / denominator)
                    self.assertAlmostEqual(result.signed_net_power_factor, p / 5)
                    self.assertAlmostEqual(power_factor_magnitude(power), abs(p) / 5)
                    self.assert_bus_balance(result, power)

    def test_mixed_connections_voltage_change_and_kcl(self):
        devices = (("A-N", 2200), ("A-B", 3800), ("A-B-C", -6600), ("C-N", -750j))
        baseline = solve(*devices)
        doubled = solve(*devices, voltage=760)
        self.assertAlmostEqual(baseline.currents["A"], cmath.rect(10, math.pi / 6))
        for phase in "ABCN":
            self.assertAlmostEqual(doubled.currents[phase] * 2, baseline.currents[phase])
        for result in (baseline, doubled):
            self.assert_bus_balance(result, -600 - 750j)

    def test_invalid_values(self):
        for voltage in (0, -1, math.nan, math.inf, -math.inf):
            with self.assertRaises(ValueError):
                solve(voltage=voltage)
        for pf in (0, -0.1, 1.01, math.nan, math.inf):
            with self.assertRaises(ValueError):
                from_power_factor(1, pf, True)
        with self.assertRaises(ValueError):
            from_power_factor(0, 0.8, True)
        for power in (complex(math.nan), complex(0, math.inf)):
            with self.assertRaises(ValueError):
                solve(("A-N", power))
        for connection in ("", "A", "A-B-N", "A-A", "A-B-C-N"):
            with self.assertRaises(ValueError):
                solve((connection, 1))
        with self.assertRaises(ValueError):
            Equipment("  ", "A-N", 1)
        for invalid in ("", "NaN", "-inf", "1,234.56", "1e999"):
            with self.assertRaises(ValueError):
                number(invalid, "P")
        self.assertEqual(number(" -12,5 ", "P"), -12.5)
        self.assertEqual(number("1.5", "P"), 1.5)


if __name__ == "__main__":
    unittest.main()
