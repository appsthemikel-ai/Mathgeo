from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services.explain import (
	explain_simplify,
	explain_derivative,
	explain_integral,
	explain_algebra_equation,
	explain_algebra_system,
	explain_probability_basic,
)


router = APIRouter(prefix="/explain", tags=["explain"])


class ExplainRequest(BaseModel):
	op: str  # simplify|derivative|integral|algebra_equation|algebra_system|probability
	expr: str | None = None
	var: str = "x"
	order: int = 1
	equations: list[str] | None = None
	variables: list[str] | None = None


@router.post("")
def explain(req: ExplainRequest):
	try:
		if req.op == "simplify":
			return {"steps": explain_simplify(req.expr, req.var)}
		if req.op == "derivative":
			return {"steps": explain_derivative(req.expr, req.var, req.order)}
		if req.op == "integral":
			return {"steps": explain_integral(req.expr, req.var)}
		if req.op == "algebra_equation":
			assert req.expr is not None
			return {"steps": explain_algebra_equation(req.expr, req.var)}
		if req.op == "algebra_system":
			assert req.equations and req.variables
			return {"steps": explain_algebra_system(req.equations, req.variables)}
		if req.op == "probability":
			assert req.expr is not None
			return {"steps": explain_probability_basic(req.expr)}
		raise ValueError("Unknown op")
	except Exception as e:
		raise HTTPException(status_code=400, detail=str(e))


