"""RMS phasors at an ideal common bus, using the passive sign convention."""
import cmath
import math
from dataclasses import dataclass
from itertools import chain

PHASES = ("A", "B", "C")
CONDUCTORS = (*PHASES, "N")
CONNECTIONS = ("A-N", "B-N", "C-N", "A-B", "B-C", "C-A", "A-B-C")


def finite(value: float, label: str) -> float:
    if not math.isfinite(value):
        raise ValueError(f"{label}: informe um número finito.")
    return value


def number(text: str, label: str) -> float:
    try:
        value = float(text.strip().replace(",", "."))
    except ValueError:
        raise ValueError(f"{label}: informe um número válido.") from None
    return finite(value, label)


def from_power_factor(p: float, pf: float, absorbs_q: bool) -> complex:
    finite(p, "P")
    if not 0 < pf <= 1:
        raise ValueError("O módulo do FP deve ser maior que zero e até 1. Para FP zero, use P–Q.")
    if p == 0 and pf != 1:
        raise ValueError("Para P = 0, use P–Q ou FP = 1 para equipamento sem potência.")
    q = abs(p) * math.sqrt((1 - pf) * (1 + pf)) / pf
    return complex(p, finite(q if absorbs_q else -q, "Q"))


def power_factor_magnitude(power: complex) -> float | None:
    return abs(power.real) / abs(power) if power else None


def angle_deg(value: complex, tolerance: float = 1e-12) -> float | None:
    return math.degrees(cmath.phase(value)) if abs(value) > tolerance else None


@dataclass(frozen=True)
class Equipment:
    name: str
    connection: str
    power: complex

    def __post_init__(self):
        if not self.name.strip():
            raise ValueError("Informe o nome do equipamento.")
        if self.connection not in CONNECTIONS:
            raise ValueError("Selecione uma ligação válida.")
        finite(self.power.real, "P")
        finite(self.power.imag, "Q")
        try:
            finite(abs(self.power), "|S|")
        except OverflowError:
            raise ValueError("|S| fora do intervalo numérico.") from None


@dataclass(frozen=True)
class Result:
    voltages: dict[str, complex]
    currents: dict[str, complex]
    equipment_currents: dict[str, dict[str, complex]]
    power: complex

    @property
    def signed_net_power_factor(self) -> float | None:
        return self.power.real / abs(self.power) if self.power else None


def complex_sum(values) -> complex:
    values = tuple(values)
    return complex(math.fsum(z.real for z in values), math.fsum(z.imag for z in values))


def supply_voltages(line_voltage: float) -> dict[str, complex]:
    phase = finite(line_voltage, "Tensão de linha") / math.sqrt(3)
    if phase <= 0:
        raise ValueError("A tensão de linha deve ser positiva.")
    voltages = {
        "A": complex(phase),
        "B": phase * complex(-0.5, -math.sqrt(3) / 2),
        "C": phase * complex(-0.5, math.sqrt(3) / 2),
        "N": 0j,
    }
    for first, second in ("AB", "BC", "CA"):
        voltages[first + second] = voltages[first] - voltages[second]
    return voltages


def _equipment_currents(equipment: Equipment, voltages: dict[str, complex]):
    if equipment.connection == "A-B-C":
        return {phase: (equipment.power / 3 / voltages[phase]).conjugate()
                for phase in PHASES}
    first, second = equipment.connection.split("-")
    voltage = voltages[first] - voltages[second]
    current = (equipment.power / voltage).conjugate()
    return {first: current, second: -current}


def calculate(line_voltage: float, equipment: dict[str, Equipment]) -> Result:
    voltages = supply_voltages(line_voltage)
    try:
        contributions = {key: _equipment_currents(device, voltages)
                         for key, device in equipment.items()}
        for current in chain.from_iterable(row.values() for row in contributions.values()):
            finite(abs(current), "Corrente")
        currents = {phase: complex_sum(row.get(phase, 0j) for row in contributions.values())
                    for phase in PHASES}
        currents["N"] = -complex_sum(currents.values())
        for current in currents.values():
            finite(abs(current), "Corrente resultante")
        power = complex_sum(device.power for device in equipment.values())
        finite(abs(power), "|S líquido|")
    except (OverflowError, ZeroDivisionError):
        raise ValueError("Valores fora do intervalo numérico do cálculo.") from None
    return Result(voltages, currents, contributions, power)
