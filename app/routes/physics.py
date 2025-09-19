from typing import Dict, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.physics_solver import physics_solver
from app.utils.units import convert_to_si, convert_from_si


router = APIRouter(prefix="/physics", tags=["physics"])


class SolveRequest(BaseModel):
	formula_key: str = Field(..., description="Formula key, e.g., 'newton_second_law'")
	target: str = Field(..., description="Variable to solve for, e.g., 'F'")
	assignments: Dict[str, float]
    target_unit: Optional[str] = None


class SolveWithUnitsRequest(BaseModel):
    formula_key: str
    target: str
    assignments: Dict[str, Dict[str, float]] = Field(
        ..., description="{ var: {value: number, unit: string} }"
    )
    target_unit: Optional[str] = None


@router.get("/formulas")
def list_formulas():
	return physics_solver.list_formulas()


@router.post("/solve")
def solve(req: SolveRequest):
	try:
		res = physics_solver.solve_for(req.formula_key, req.target, req.assignments)
		return {"variable": res.variable, "value": res.value, "unit": res.unit}
	except Exception as e:
		raise HTTPException(status_code=400, detail=str(e))


@router.post("/solve_with_units")
def solve_with_units(req: SolveWithUnitsRequest):
    try:
        # Convert knowns to SI
        si_assignments: Dict[str, float] = {}
        for k, vu in req.assignments.items():
            v = vu.get("value")
            u = vu.get("unit")
            if v is None or u is None:
                raise ValueError(f"Assignment for {k} must include value and unit")
            vsi, _ = convert_to_si(float(v), str(u))
            si_assignments[k] = vsi
        res = physics_solver.solve_for(req.formula_key, req.target, si_assignments)
        value_si = res.value
        value_out = value_si
        out_unit = res.unit
        if req.target_unit:
            value_out = convert_from_si(value_si, req.target_unit)
            out_unit = req.target_unit
        return {"variable": res.variable, "value": value_out, "unit": out_unit, "si_value": value_si}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


