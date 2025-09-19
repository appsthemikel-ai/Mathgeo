from __future__ import annotations

import base64
import io
from typing import Optional

from PIL import Image

try:
	import pytesseract
	_TESS_AVAILABLE = True
except Exception:
	_TESS_AVAILABLE = False


def ocr_image_base64(image_b64: str, lang: str = "eng") -> str:
	data = base64.b64decode(image_b64)
	img = Image.open(io.BytesIO(data)).convert("L")
	if not _TESS_AVAILABLE:
		return ""  # graceful fallback
	text = pytesseract.image_to_string(img, lang=lang)
	return text.strip()


