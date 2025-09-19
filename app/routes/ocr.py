from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.ocr import ocr_image_base64
from sympy import sympify, Eq


router = APIRouter(prefix="/ocr", tags=["ocr"])


class OCRRequest(BaseModel):
	image_base64: str = Field(..., description="Base64-encoded image contents")
	lang: str = "eng"
    expect_steps: bool = True


@router.post("/extract")
def extract(req: OCRRequest):
	try:
		text = ocr_image_base64(req.image_base64, req.lang)
		result = {"text": text}
		if req.expect_steps and text:
			# naive: try parse as equation '...=...'
			steps = []
			if "=" in text:
				left, right = text.split("=", 1)
				steps.append("Parse equation")
				try:
					eq = Eq(sympify(left), sympify(right))
					steps.append("Construct symbolic equation")
					result["equation"] = str(eq)
				except Exception:
					steps.append("Failed to parse into symbolic equation")
			result["steps"] = steps
		return result
	except Exception as e:
		raise HTTPException(status_code=400, detail=str(e))


