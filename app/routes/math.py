from typing import List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services import math_engine as me
from app.utils.graph import render_functions_png, png_bytes_to_base64


router = APIRouter(prefix="/math", tags=["math"])


class EvalRequest(BaseModel):
	expr: str = Field(..., description="Expression to evaluate")
	assignments: Optional[dict] = None
	variables: Optional[List[str]] = None
	include_steps: bool = False
	include_preview: bool = False


class DerivativeRequest(BaseModel):
	expr: str
	var: str = "x"
	order: int = 1
	variables: Optional[List[str]] = None
	include_steps: bool = False
	include_preview: bool = False


class IntegralRequest(BaseModel):
	expr: str
	var: str = "x"
	lower: Optional[float] = None
	upper: Optional[float] = None
	variables: Optional[List[str]] = None
	include_steps: bool = False
	include_preview: bool = False


class RootsRequest(BaseModel):
	expr: str
	var: str = "x"
	real: bool = True
	variables: Optional[List[str]] = None
	include_steps: bool = False
	include_preview: bool = False


class IntersectionsRequest(BaseModel):
	expr1: str
	expr2: str
	var: str = "x"
	real: bool = True
	variables: Optional[List[str]] = None
	include_steps: bool = False
	include_preview: bool = False


@router.post("/evaluate")
def evaluate(req: EvalRequest):
	try:
		res = me.evaluate_expression(req.expr, req.assignments, req.variables)
		if req.include_steps:
			res["steps"] = [
				"Parse expression",
				"Substitute assignments (if any)",
				"Evaluate numeric value if fully bound",
			]
		if req.include_preview:
			png = render_functions_png([req.expr])
			res["preview_base64"] = png_bytes_to_base64(png)
		return res
	except Exception as e:
		raise HTTPException(status_code=400, detail=str(e))


@router.post("/derivative")
def derivative(req: DerivativeRequest):
	try:
		res = me.derivative(req.expr, req.var, req.order, req.variables)
		if req.include_steps:
			res["steps"] = [f"Differentiate {req.expr} w.r.t {req.var} of order {req.order}"]
		if req.include_preview:
			png = render_functions_png([req.expr])
			res["preview_base64"] = png_bytes_to_base64(png)
		return res
	except Exception as e:
		raise HTTPException(status_code=400, detail=str(e))


@router.post("/integral")
def integral(req: IntegralRequest):
	try:
		res = me.integral(req.expr, req.var, req.lower, req.upper, req.variables)
		if req.include_steps:
			if req.lower is not None and req.upper is not None:
				res["steps"] = [f"Compute ∫[{req.lower},{req.upper}] {req.expr} d{req.var}"]
			else:
				res["steps"] = [f"Compute ∫ {req.expr} d{req.var}"]
		if req.include_preview:
			png = render_functions_png([req.expr], req.var)
			res["preview_base64"] = png_bytes_to_base64(png)
		return res
	except Exception as e:
		raise HTTPException(status_code=400, detail=str(e))


@router.post("/roots")
def roots(req: RootsRequest):
	try:
		res = me.roots(req.expr, req.var, req.real, req.variables)
		if req.include_steps:
			res["steps"] = [f"Solve {req.expr} = 0 for {req.var}"]
		if req.include_preview:
			png = render_functions_png([req.expr], req.var)
			res["preview_base64"] = png_bytes_to_base64(png)
		return res
	except Exception as e:
		raise HTTPException(status_code=400, detail=str(e))


@router.post("/intersections")
def intersections(req: IntersectionsRequest):
	try:
		res = me.intersections(req.expr1, req.expr2, req.var, req.real, req.variables)
		if req.include_steps:
			res["steps"] = [f"Solve {req.expr1} = {req.expr2} for {req.var}"]
		if req.include_preview:
			png = render_functions_png([req.expr1, req.expr2], req.var)
			res["preview_base64"] = png_bytes_to_base64(png)
		return res
	except Exception as e:
		raise HTTPException(status_code=400, detail=str(e))


