from __future__ import annotations

import json
import os
from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Any, Dict, List, Optional

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
import base64
import io


HISTORY_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
HISTORY_FILE = os.path.join(HISTORY_DIR, "history.jsonl")


os.makedirs(HISTORY_DIR, exist_ok=True)


@dataclass
class HistoryItem:
	uid: str
	created_at: str
	category: str  # e.g., 'math', 'physics', 'ocr'
	input: Dict[str, Any]
	output: Dict[str, Any]
	language: str = "es"


def add_history(item: HistoryItem) -> None:
	with open(HISTORY_FILE, "a", encoding="utf-8") as f:
		f.write(json.dumps(asdict(item), ensure_ascii=False) + "\n")


def list_history(limit: int = 100) -> List[Dict[str, Any]]:
	if not os.path.exists(HISTORY_FILE):
		return []
	items: List[Dict[str, Any]] = []
	with open(HISTORY_FILE, "r", encoding="utf-8") as f:
		for line in f:
			if not line.strip():
				continue
			try:
				items.append(json.loads(line))
			except Exception:
				continue
	return items[-limit:]


def export_history_pdf(target_path: str, items: Optional[List[Dict[str, Any]]] = None) -> str:
	if items is None:
		items = list_history(limit=1000)
	c = canvas.Canvas(target_path, pagesize=letter)
	width, height = letter
	y = height - 50
	c.setFont("Helvetica", 10)
	for rec in items:
		line = f"[{rec.get('created_at','')}] {rec.get('category','')} | input={rec.get('input',{})} | output={rec.get('output',{})}"
		for chunk in _wrap_text(line, max_chars=100):
			c.drawString(40, y, chunk)
			y -= 14
			if y < 50:
				c.showPage()
				c.setFont("Helvetica", 10)
				y = height - 50
	c.save()
	return target_path


def export_single_pdf(target_path: str, record: Dict[str, Any]) -> str:
	c = canvas.Canvas(target_path, pagesize=letter)
	width, height = letter
	y = height - 50
	c.setFont("Helvetica-Bold", 12)
	c.drawString(40, y, f"Mat Toolkit - Resultado")
	y -= 20
	c.setFont("Helvetica", 10)
	lines = [
		f"Fecha: {record.get('created_at','')}",
		f"Categoría: {record.get('category','')}",
		f"Idioma: {record.get('language','')}",
		"Entrada:",
		str(record.get('input', {})),
		"Salida:",
		str(record.get('output', {})),
	]
	# Include steps list if given
	steps_list = None
	output = record.get('output', {}) or {}
	if isinstance(output, dict) and isinstance(output.get('steps'), list):
		lines.append("Pasos:")
		for s in output['steps']:
			lines.append(f"- {s}")
	for line in lines:
		for chunk in _wrap_text(line, max_chars=100):
			c.drawString(40, y, chunk)
			y -= 14
			if y < 50:
				c.showPage(); c.setFont("Helvetica", 10); y = height - 50
	# Optional embedded preview image (base64 under output.preview or output.preview_base64)
	preview_b64 = None
	output = record.get('output', {}) or {}
	if isinstance(output, dict):
		preview_b64 = output.get('preview') or output.get('preview_base64')
	if isinstance(preview_b64, str) and preview_b64.startswith('data:image'):
		preview_b64 = preview_b64.split(',',1)[1]
	if isinstance(preview_b64, str):
		try:
			img_data = base64.b64decode(preview_b64)
			img = ImageReader(io.BytesIO(img_data))
			c.showPage()
			c.drawImage(img, 40, 200, width=520, preserveAspectRatio=True, mask='auto')
		except Exception:
			pass
	c.save()
	return target_path


def _wrap_text(text: str, max_chars: int):
	words = text.split()
	line = []
	count = 0
	for w in words:
		if count + len(w) + (1 if line else 0) > max_chars:
			yield " ".join(line)
			line = [w]
			count = len(w)
		else:
			line.append(w)
			count += len(w) + (1 if line else 0)
	if line:
		yield " ".join(line)


