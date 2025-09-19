from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional

from sympy import Eq, Symbol, solve, sympify


@dataclass
class SolveResult:
	variable: str
	value: float
	unit: Optional[str] = None


class PhysicsSolver:
	"""Generic symbolic physics solver.

	Provides a library of common formulas and a method to solve for a requested variable
	given assignments for others. Extend by adding formulas to the registry.
	"""

	def __init__(self):
		self.registry = {}
		self._register_defaults()

	def _register(self, key: str, expr_str: str, variables: Dict[str, str]):
		# variables: mapping var_name -> unit (optional description)
		self.registry[key] = {
			"expr": sympify(expr_str, locals={k: Symbol(k) for k in variables.keys()}),
			"variables": variables,
		}

	def _register_defaults(self):
		# Mechanics
		self._register("newton_second_law", "F - m*a", {"F": "N", "m": "kg", "a": "m/s^2"})
		self._register("kinetic_energy", "K - 1/2*m*v**2", {"K": "J", "m": "kg", "v": "m/s"})
		self._register("projectile_range", "R - v0**2*sin(2*theta)/g", {"R": "m", "v0": "m/s", "theta": "rad", "g": "m/s^2"})
		# E&M
		self._register("ohm_law", "V - I*R", {"V": "V", "I": "A", "R": "Ohm"})
		# Thermodynamics
		self._register("ideal_gas", "P*V - n*R*T", {"P": "Pa", "V": "m^3", "n": "mol", "R": "J/(mol*K)", "T": "K"})
		# Optics
		self._register("thin_lens", "1/f - 1/do - 1/di", {"f": "m", "do": "m", "di": "m"})
		self._register("snell", "n1*sin(theta1) - n2*sin(theta2)", {"n1": "", "theta1": "rad", "n2": "", "theta2": "rad"})
		# Relativity (basic)
		self._register("time_dilation", "t - t0/sqrt(1 - (v/c)**2)", {"t": "s", "t0": "s", "v": "m/s", "c": "m/s"})

	def list_formulas(self):
		return {k: list(v["variables"].keys()) for k, v in self.registry.items()}

	def solve_for(self, key: str, target: str, assignments: Dict[str, float]) -> SolveResult:
		if key not in self.registry:
			raise ValueError(f"Unknown formula '{key}'")
		entry = self.registry[key]
		expr = entry["expr"]
		vars_map = {name: Symbol(name) for name in entry["variables"].keys()}
		if target not in vars_map:
			raise ValueError(f"Target '{target}' not in formula variables")
		# Build equation expr == 0 form, substitute knowns
		eq = Eq(expr, 0)
		subs = {vars_map[k]: v for k, v in assignments.items() if k in vars_map}
		eq_sub = eq.subs(subs)
		sol = solve(eq_sub, vars_map[target], dict=True)
		if not sol:
			raise ValueError("No solution found; check inputs")
		value = sol[0][vars_map[target]]
		return SolveResult(variable=target, value=float(value), unit=entry["variables"].get(target))


physics_solver = PhysicsSolver()


