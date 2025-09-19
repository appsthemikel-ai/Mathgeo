from __future__ import annotations

from typing import Dict, Tuple


SI_FACTORS: Dict[str, Tuple[str, float]] = {
	# mass
	"kg": ("kg", 1.0),
	"g": ("kg", 1e-3),
	# length
	"m": ("m", 1.0),
	"cm": ("m", 1e-2),
	"mm": ("m", 1e-3),
	"km": ("m", 1e3),
	# time
	"s": ("s", 1.0),
	"ms": ("s", 1e-3),
	"min": ("s", 60.0),
	"h": ("s", 3600.0),
	# velocity
	"m/s": ("m/s", 1.0),
	"km/h": ("m/s", 1000.0/3600.0),
	# force
	"N": ("N", 1.0),
}


def convert_to_si(value: float, unit: str) -> Tuple[float, str]:
	if unit not in SI_FACTORS:
		raise ValueError(f"Unknown unit '{unit}'")
	base, factor = SI_FACTORS[unit]
	return value * factor, base


def convert_from_si(value_si: float, target_unit: str) -> float:
	if target_unit not in SI_FACTORS:
		raise ValueError(f"Unknown unit '{target_unit}'")
	base, factor = SI_FACTORS[target_unit]
	return value_si / factor



