from __future__ import annotations

from typing import List
from sympy import Symbol, sympify, simplify, factor, expand, Derivative, Integral, Eq, linsolve


def explain_simplify(expr_str: str, var: str = "x") -> List[str]:
	steps: List[str] = []
	x = Symbol(var)
	expr = sympify(expr_str, locals={var: x})
	steps.append(f"Inicio: {expr}")
	s1 = expand(expr)
	if s1 != expr:
		steps.append(f"Expandir: {s1}")
	s2 = simplify(s1)
	if s2 != s1:
		steps.append(f"Simplificar: {s2}")
	s3 = factor(s2)
	if s3 != s2:
		steps.append(f"Factorizar: {s3}")
	return steps or ["Sin cambios"]


def explain_derivative(expr_str: str, var: str = "x", order: int = 1) -> List[str]:
	steps: List[str] = [f"Derivar {order} vez(veces) respecto de {var}"]
	x = Symbol(var)
	expr = sympify(expr_str, locals={var: x})
	current = expr
	for i in range(order):
		d = Derivative(current, x).doit()
		steps.append(f"Paso {i+1}: d/d{var}({current}) = {d}")
		current = d
	return steps


def explain_integral(expr_str: str, var: str = "x") -> List[str]:
	steps: List[str] = [f"Integrar respecto de {var}"]
	x = Symbol(var)
	expr = sympify(expr_str, locals={var: x})
	I = Integral(expr, x)
	steps.append(f"Planteo: ∫ {expr} d{var}")
	res = I.doit()
	steps.append(f"Resultado: {res} + C")
	return steps


def explain_algebra_equation(eq_str: str, var: str = "x") -> List[str]:
	# solve simple linear ax+b=c form into steps
	steps: List[str] = []
	x = Symbol(var)
	left, right = eq_str.split("=")
	L = sympify(left, locals={var: x})
	R = sympify(right, locals={var: x})
	steps.append(f"Planteo: {L} = {R}")
	from sympy import solve
	res = solve(Eq(L, R), x)
	steps.append(f"Despeje: {var} = {res[0] if res else '?'}")
	return steps


def explain_algebra_system(eqs: List[str], variables: List[str]) -> List[str]:
	steps: List[str] = ["Sistemas 2x2 por sustitución/eliminación (resumen)"]
	syms = [Symbol(v) for v in variables]
	E = []
	for e in eqs:
		l, r = e.split("=")
		E.append(Eq(sympify(l, locals=dict(zip(variables, syms))), sympify(r, locals=dict(zip(variables, syms)))))
	res = linsolve(E, syms)
	steps.append(f"Solución simbólica: {list(res)}")
	return steps


def explain_probability_basic(topic: str) -> List[str]:
	# basic curated steps
	t = topic.lower()
	if "regla" in t and "suma" in t:
		return ["Regla de la suma:", "Si A y B son mutuamente excluyentes, P(A ∪ B) = P(A) + P(B)."]
	if "regla" in t and "producto" in t:
		return ["Regla del producto:", "Si A y B son independientes, P(A ∩ B) = P(A)·P(B)."]
	return ["Tema no reconocido. Ejemplos: 'regla de la suma', 'regla del producto'."]


