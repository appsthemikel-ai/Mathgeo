import math
import re
from typing import Dict

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.physics_solver import physics_solver
from app.services import math_engine as me
from app.utils.graph import render_functions_png, png_bytes_to_base64


router = APIRouter(prefix="/nl", tags=["natural-language"])


class NLRequest(BaseModel):
	query: str = Field(..., description="Natural language request (es/en)")
	language: str = "es"


@router.post("/solve")
def solve_nl(req: NLRequest):
	q = req.query.lower()
	try:
		# Newton's second law
		m = _extract_value(q, ["m=", "masa="])
		a = _extract_value(q, ["a=", "aceleracion=", "aceleración="])
		if any(k in q for k in ["newton", "segunda ley", "second law"]) or (m is not None and a is not None and any(k in q for k in ["f=", "fuerza", "force"])):
			val = physics_solver.solve_for("newton_second_law", "F", {"m": m, "a": a}) if m is not None and a is not None else None
			if val:
				return {"task": "newton_second_law", "result": {"F": val.value, "unit": "N"}, "steps": ["F = m·a", f"F = {m} * {a}", f"F = {val.value}"]}

		# Projectile motion at angle: range
		if any(k in q for k in ["tiro parabólico", "tiro parabolico", "projectile", "parabolic"]):
			v0 = _extract_value(q, ["v0=", "v=", "velocidad=", "vi="])
			theta_deg = _extract_value(q, ["angulo=", "ángulo=", "theta=", "ang="])
			g = _extract_value(q, ["g="])
			if g is None:
				g = 9.81
			if v0 is not None and theta_deg is not None:
				theta = math.radians(theta_deg)
				R = (v0 ** 2) * math.sin(2 * theta) / g
				return {
					"task": "projectile_range",
					"result": {"R": R, "unit": "m"},
					"steps": [
						"R = v0^2 * sin(2θ) / g",
						f"θ = {theta_deg}° → {round(theta, 4)} rad",
						f"R = {v0}^2 * sin(2*{round(theta,4)}) / {g}",
						f"R = {R}",
					],
				}

		# Simple math expressions: derivative/integral/roots
        if any(k in q for k in ["derivada", "derivative"]):
			expr = _extract_expr(q)
			if expr:
				res = me.derivative(expr, "x")
                out = {"task": "derivative", "input": expr, "result": res}
                # auto-graph preview when expression is a function of x
                try:
                    png = render_functions_png([expr])
                    out["preview_base64"] = png_bytes_to_base64(png)
                except Exception:
                    pass
                return out
        if any(k in q for k in ["integral", "antiderivada", "antiderivative"]):
			expr = _extract_expr(q)
			if expr:
				res = me.integral(expr, "x")
                out = {"task": "integral", "input": expr, "result": res}
                try:
                    png = render_functions_png([expr])
                    out["preview_base64"] = png_bytes_to_base64(png)
                except Exception:
                    pass
                return out
        if any(k in q for k in ["raices", "raíces", "roots"]):
			expr = _extract_expr(q)
			if expr:
				res = me.roots(expr, "x", True)
                out = {"task": "roots", "input": expr, "result": res}
                try:
                    png = render_functions_png([expr])
                    out["preview_base64"] = png_bytes_to_base64(png)
                except Exception:
                    pass
                return out

		raise ValueError("No pude interpretar la solicitud / Could not parse request")
	except Exception as e:
		raise HTTPException(status_code=400, detail=str(e))


def _extract_value(text: str, keys):
	for k in keys:
		if k in text:
			m = re.search(re.escape(k) + r"\s*([-+]?\d+(?:\.\d+)?)", text)
			if m:
				return float(m.group(1))
	return None


def _extract_expr(text: str) -> str | None:
	# naive: expression between backticks or after ':'
	m = re.search(r"`([^`]+)`", text)
	if m:
		return m.group(1).strip()
	m = re.search(r":\s*([a-z0-9_\+\-\*/\^\(\)\s\.]+)$", text)
	if m:
		return m.group(1).strip().replace("^", "**")
	return None


