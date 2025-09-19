from typing import List

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
import math


router = APIRouter(prefix="/stats", tags=["statistics"])


class StatsRequest(BaseModel):
	data: List[float] = Field(...)


@router.post("/summary")
def summary(req: StatsRequest):
	try:
		n = len(req.data)
		if n == 0:
			raise ValueError("Empty data")
		mean = sum(req.data) / n
		var = sum((x - mean) ** 2 for x in req.data) / (n - 1 if n > 1 else 1)
		std = math.sqrt(var)
		return {"n": n, "mean": mean, "variance": var, "stddev": std}
	except Exception as e:
		raise HTTPException(status_code=400, detail=str(e))


class LinRegRequest(BaseModel):
	x: List[float]
	y: List[float]


@router.post("/linreg")
def linreg(req: LinRegRequest):
	try:
		if len(req.x) != len(req.y) or len(req.x) == 0:
			raise ValueError("Invalid data")
		n = len(req.x)
		xm = sum(req.x) / n
		ym = sum(req.y) / n
		Sxy = sum((xi - xm) * (yi - ym) for xi, yi in zip(req.x, req.y))
		Sxx = sum((xi - xm) ** 2 for xi in req.x)
		b1 = Sxy / Sxx if Sxx else 0.0
		b0 = ym - b1 * xm
		return {"slope": b1, "intercept": b0}
	except Exception as e:
		raise HTTPException(status_code=400, detail=str(e))


