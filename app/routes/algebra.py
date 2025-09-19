from typing import List

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from sympy import Eq, Matrix, Symbol, linsolve, sympify


router = APIRouter(prefix="/algebra", tags=["algebra"])


class LinearSystemRequest(BaseModel):
	variables: List[str] = Field(..., description="Variables order, e.g. ['x','y']")
	equations: List[str] = Field(..., description="Equations like '2*x + 3*y = 5'")


@router.post("/linear_system")
def solve_linear_system(req: LinearSystemRequest):
	try:
		syms = [Symbol(v) for v in req.variables]
		eqs = []
		for e in req.equations:
			left, right = e.split("=")
			eqs.append(Eq(sympify(left, locals={v: s for v, s in zip(req.variables, syms)}), sympify(right, locals={v: s for v, s in zip(req.variables, syms)})))
		res = linsolve(eqs, syms)
		# linsolve returns FiniteSet of tuples
		sol = list(res)
		if not sol:
			raise ValueError("No solution found")
		vals = list(sol[0])
		return {v: float(val) for v, val in zip(req.variables, vals)}
	except Exception as e:
		raise HTTPException(status_code=400, detail=str(e))


