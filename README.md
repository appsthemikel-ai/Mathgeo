## Mat Toolkit API

Backend MVP for a math/physics tool with graphing, OCR, history, and i18n.

### Quick start

1. Create and activate a virtual environment (recommended)

```
python -m venv .venv
.venv\Scripts\activate
```

2. Install dependencies

```
pip install -r requirements.txt
```

3. Run the server

```
uvicorn app.main:app --reload
```

4. Open docs / UI

- Web UI: http://127.0.0.1:8000/
- Swagger: http://127.0.0.1:8000/docs
- Health: http://127.0.0.1:8000/health?lang=es

### Key endpoints

- Math: `POST /math/evaluate`, `/math/derivative`, `/math/integral`, `/math/roots`, `/math/intersections`
- Graph: `POST /graph/functions` → returns PNG as base64
- Physics: `GET /physics/formulas`, `POST /physics/solve`
- OCR: `POST /ocr/extract` (requires Tesseract installed to return text)
- History: `GET /history`, `POST /history`, `GET /history/export`

### Notes

- OCR requires Tesseract installed on your system to work beyond the stub.
- This MVP exposes only the health endpoint until features are implemented.

