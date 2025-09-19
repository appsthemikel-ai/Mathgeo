from __future__ import annotations

from typing import Dict, List, Optional, Tuple

from sympy import (
	Symbol,
	sympify,
	latex,
	Integral,
	Derivative,
	Eq,
	solveset,
	S,
	nroots,
	Abs,
)


class MathEngineError(Exception):
	pass


def _make_symbol(name: str) -> Symbol:
	return Symbol(name)


def parse_expression(expr: str, variables: Optional[List[str]] = None):
	local_dict = {}
	if variables:
		for v in variables:
			local_dict[v] = _make_symbol(v)
	return sympify(expr, locals=local_dict)


def evaluate_expression(expr: str, assignments: Optional[Dict[str, float]] = None, variables: Optional[List[str]] = None):
	expr_sym = parse_expression(expr, variables)
	if assignments:
		subs_dict = {Symbol(k): v for k, v in assignments.items()}
		expr_sym = expr_sym.subs(subs_dict)
	return {
		"expression": str(expr_sym),
		"latex": latex(expr_sym),
		"value": float(expr_sym.evalf()) if expr_sym.free_symbols == set() else None,
	}


def derivative(expr: str, var: str, order: int = 1, variables: Optional[List[str]] = None):
	x = _make_symbol(var)
	expr_sym = parse_expression(expr, variables or [var])
	d = Derivative(expr_sym, (x, order)).doit()
	return {"derivative": str(d), "latex": latex(d)}


def integral(expr: str, var: str, lower: Optional[float] = None, upper: Optional[float] = None, variables: Optional[List[str]] = None):
	x = _make_symbol(var)
	expr_sym = parse_expression(expr, variables or [var])
	if lower is not None and upper is not None:
		I = Integral(expr_sym, (x, lower, upper)).doit()
		return {"integral_definite": str(I), "latex": latex(I), "value": float(I.evalf())}
	I = Integral(expr_sym, x).doit()
	return {"integral_indefinite": str(I), "latex": latex(I)}


def roots(expr: str, var: str = "x", domain_real_only: bool = True, variables: Optional[List[str]] = None):
	x = _make_symbol(var)
	expr_sym = parse_expression(expr, variables or [var])
	try:
		# Attempt exact solveset on reals
		sol = solveset(Eq(expr_sym, 0), x, domain=S.Reals if domain_real_only else S.Complexes)
		solutions = sorted([s.evalf() for s in sol])
		return {"roots": [float(s) for s in solutions if s.is_real] if domain_real_only else [complex(s) for s in solutions]}
	except Exception:
		# Fall back to numerical roots from a bracket
		try:
			num_roots = [complex(r) for r in nroots(expr_sym)]
			if domain_real_only:
				num_roots = [float(r.real) for r in num_roots if abs(r.imag) < 1e-10]
			return {"roots": num_roots}
		except Exception as e:
			raise MathEngineError(str(e))


def intersections(expr1: str, expr2: str, var: str = "x", domain_real_only: bool = True, variables: Optional[List[str]] = None):
	x = _make_symbol(var)
	f1 = parse_expression(expr1, variables or [var])
	f2 = parse_expression(expr2, variables or [var])
	diff = f1 - f2
	try:
		sol = solveset(Eq(diff, 0), x, domain=S.Reals if domain_real_only else S.Complexes)
		solutions = sorted([s.evalf() for s in sol])
		points: List[Tuple[float, float]] = []
		for sx in solutions:
			if domain_real_only and not sx.is_real:
				continue
			y = f1.subs({x: sx}).evalf()
			if domain_real_only and not y.is_real:
				continue
			points.append((float(sx), float(y)))
		return {"points": points}
	except Exception as e:
		raise MathEngineError(str(e))


