import os
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.history import HistoryItem, add_history, list_history, export_history_pdf, export_single_pdf


router = APIRouter(prefix="/history", tags=["history"])


class HistoryCreate(BaseModel):
	category: str
	input: Dict[str, Any]
	output: Dict[str, Any]
	language: str = "es"


@router.get("")
def list_items(limit: int = 100):
	return list_history(limit=limit)


@router.post("")
def create_item(item: HistoryCreate):
	rec = HistoryItem(
		uid=str(uuid.uuid4()),
		created_at=datetime.utcnow().isoformat(),
		category=item.category,
		input=item.input,
		output=item.output,
		language=item.language,
	)
	add_history(rec)
	return {"status": "ok", "uid": rec.uid}


class HistoryEdit(BaseModel):
	tags: Optional[list] = None
	notes: Optional[str] = None


@router.patch("/{uid}")
def edit_item(uid: str, body: HistoryEdit):
	# naive implementation: rewrite file entries
	items = list_history(limit=10**9)
	changed = False
	for it in items:
		if it.get("uid") == uid:
			if body.tags is not None:
				it["tags"] = body.tags
			if body.notes is not None:
				it["notes"] = body.notes
			changed = True
			break
	if not changed:
		raise HTTPException(status_code=404, detail="Not found")
	# write back
	import os, json
	from app.services.history import HISTORY_FILE
	with open(HISTORY_FILE, "w", encoding="utf-8") as f:
		for rec in items:
			f.write(json.dumps(rec, ensure_ascii=False) + "\n")
	return {"status": "ok"}


@router.get("/export")
def export_pdf(path: Optional[str] = None):
	try:
		if path is None:
			path = os.path.abspath("history_export.pdf")
		return {"path": export_history_pdf(path)}
	except Exception as e:
		raise HTTPException(status_code=400, detail=str(e))


class ExportSingle(BaseModel):
	record: Dict[str, Any]
	path: Optional[str] = None


@router.post("/export_single")
def export_single(body: ExportSingle):
	try:
		path = body.path or os.path.abspath("result.pdf")
		return {"path": export_single_pdf(path, body.record)}
	except Exception as e:
		raise HTTPException(status_code=400, detail=str(e))


