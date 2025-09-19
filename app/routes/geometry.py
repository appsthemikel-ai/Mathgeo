from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
import math


router = APIRouter(prefix="/geometry", tags=["geometry"])


class AreaRequest(BaseModel):
	shape: str = Field(..., description="circle|rectangle|triangle")
	params: dict


@router.post("/area")
def area(req: AreaRequest):
	try:
		shape = req.shape.lower()
		p = req.params
		if shape == "circle":
			return {"area": math.pi * float(p["r"]) ** 2}
		if shape == "rectangle":
			return {"area": float(p["w"]) * float(p["h"])}
		if shape == "triangle":
			return {"area": 0.5 * float(p["b"]) * float(p["h"]) }
		raise ValueError("Unknown shape")
	except Exception as e:
		raise HTTPException(status_code=400, detail=str(e))


class VolumeRequest(BaseModel):
	shape: str = Field(..., description="sphere|cylinder|cube")
	params: dict


@router.post("/volume")
def volume(req: VolumeRequest):
	try:
		shape = req.shape.lower()
		p = req.params
		if shape == "sphere":
			return {"volume": 4.0/3.0 * math.pi * float(p["r"]) ** 3}
		if shape == "cylinder":
			return {"volume": math.pi * float(p["r"]) ** 2 * float(p["h"]) }
		if shape == "cube":
			return {"volume": float(p["a"]) ** 3}
		raise ValueError("Unknown shape")
	except Exception as e:
		raise HTTPException(status_code=400, detail=str(e))


