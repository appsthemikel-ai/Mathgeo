from __future__ import annotations

import base64
import io
from typing import Iterable, List, Optional, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sympy import Symbol, lambdify, sympify


def _color_cycle() -> Iterable[str]:
	colors = [
		"#3366CC",
		"#DC3912",
		"#FF9900",
		"#109618",
		"#990099",
		"#0099C6",
		"#DD4477",
		"#66AA00",
		"#B82E2E",
		"#316395",
	]
	while True:
		for c in colors:
			yield c


def render_functions_png(
	functions: List[str],
	var: str = "x",
	xmin: float = -10,
	xmax: float = 10,
	n_points: int = 1000,
	labels: Optional[List[str]] = None,
) -> bytes:
	if xmin >= xmax:
		raise ValueError("xmin must be < xmax")
	if n_points < 2:
		raise ValueError("n_points must be >= 2")

	x = Symbol(var)
	x_values = np.linspace(xmin, xmax, n_points)
	plt.figure(figsize=(6, 4), dpi=150)

	color_gen = _color_cycle()
	for i, fstr in enumerate(functions):
		try:
			expr = sympify(fstr, locals={var: x})
			fn = lambdify(x, expr, modules=["numpy"])
			y = fn(x_values)
			# Mask invalid values to avoid breaks
			y = np.array(y, dtype=float)
			mask = np.isfinite(y)
			plt.plot(x_values[mask], y[mask], label=(labels[i] if labels and i < len(labels) else fstr), color=next(color_gen), linewidth=2)
		except Exception:
			continue

	plt.axhline(0, color="#888888", linewidth=0.8)
	plt.axvline(0, color="#888888", linewidth=0.8)
	plt.grid(True, linestyle=":", alpha=0.4)
	plt.legend(frameon=False, fontsize=8)
	plt.tight_layout()

	buf = io.BytesIO()
	plt.savefig(buf, format="png")
	plt.close()
	buf.seek(0)
	return buf.read()


def png_bytes_to_base64(data: bytes) -> str:
	return base64.b64encode(data).decode("ascii")


