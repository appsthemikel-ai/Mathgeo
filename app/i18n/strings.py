from __future__ import annotations

from typing import Dict


STRINGS: Dict[str, Dict[str, str]] = {
	"es": {
		"health_ok": "ok",
		"welcome": "Bienvenido a la API de Matemtica y Fsica",
		"error_generic": "Ocurri un error",
	},
	"en": {
		"health_ok": "ok",
		"welcome": "Welcome to the Math & Physics API",
		"error_generic": "An error occurred",
	},
}


def t(lang: str, key: str) -> str:
	l = lang if lang in STRINGS else "es"
	return STRINGS[l].get(key, key)


