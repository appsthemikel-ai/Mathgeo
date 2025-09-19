from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import os
from app.routes.math import router as math_router
from app.routes.graph import router as graph_router
from app.routes.physics import router as physics_router
from app.routes.ocr import router as ocr_router
from app.routes.history import router as history_router
from app.i18n.strings import t
from app.routes.nlp import router as nl_router
from app.routes.algebra import router as algebra_router
from app.routes.geometry import router as geometry_router
from app.routes.stats import router as stats_router
from app.routes.explain import router as explain_router
from app.routes.qa import router as qa_router


def create_app() -> FastAPI:
	app = FastAPI(
		title="Mat Toolkit API",
		description="Backend API for math/physics solver, graphing, OCR, and history",
		version="0.1.0",
	)

	# CORS (adjust origins as needed)
	app.add_middleware(
		CORSMiddleware,
		allow_origins=["*"],
		allow_credentials=True,
		allow_methods=["*"],
		allow_headers=["*"],
	)

	# Routers
	app.include_router(math_router)
	app.include_router(graph_router)
	app.include_router(physics_router)
	app.include_router(ocr_router)
	app.include_router(history_router)
	app.include_router(nl_router)
	app.include_router(algebra_router)
	app.include_router(geometry_router)
	app.include_router(stats_router)
	app.include_router(explain_router)
	app.include_router(qa_router)

	# Static frontend
	frontend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend"))
	static_dir = frontend_dir
	if os.path.isdir(frontend_dir):
		app.mount("/static", StaticFiles(directory=static_dir), name="static")

		@app.get("/")
		def frontend_index():
			return FileResponse(os.path.join(frontend_dir, "index.html"))

	@app.get("/health")
	def health_check(lang: str = "es") -> dict:
		return {"status": t(lang, "health_ok")}

	return app


app = create_app()


