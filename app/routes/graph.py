from typing import List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

import os
from app.utils.graph import render_functions_png, png_bytes_to_base64


router = APIRouter(prefix="/graph", tags=["graph"])


class GraphRequest(BaseModel):
	functions: List[str] = Field(..., description="List of function strings of x, e.g., ['sin(x)', 'x**2']")
	var: str = "x"
	xmin: float = -10
	xmax: float = 10
	n_points: int = 1000
	labels: Optional[List[str]] = None


@router.post("/functions")
def graph_functions(req: GraphRequest):
	try:
		png = render_functions_png(req.functions, req.var, req.xmin, req.xmax, req.n_points, req.labels)
		return {"image_base64": png_bytes_to_base64(png)}
	except Exception as e:
		raise HTTPException(status_code=400, detail=str(e))


class GraphSaveRequest(GraphRequest):
	filename: str = "graph.png"


@router.post("/save")
def save_graph(req: GraphSaveRequest):
	try:
		png = render_functions_png(req.functions, req.var, req.xmin, req.xmax, req.n_points, req.labels)
		path = os.path.abspath(req.filename)
		with open(path, "wb") as f:
			f.write(png)
		return {"path": path}
	except Exception as e:
		raise HTTPException(status_code=400, detail=str(e))


