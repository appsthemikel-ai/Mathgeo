from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field


router = APIRouter(prefix="/qa", tags=["qa"])


FACTS_ES = {
	"que es un numero primo": "Un número primo es un número natural mayor que 1 que solo tiene dos divisores positivos: 1 y él mismo.",
	"que es un número primo": "Un número primo es un número natural mayor que 1 que solo tiene dos divisores positivos: 1 y él mismo.",
	"definicion de fuerza": "La fuerza es una magnitud vectorial que describe la interacción capaz de cambiar el estado de movimiento de un cuerpo (F = m·a).",
    "que es un numero irracional": "Un número irracional no puede expresarse como fracción de enteros y tiene expansión decimal infinita no periódica (ej.: √2, π, e).",
    "teorema de pitagoras": "En un triángulo rectángulo, el cuadrado de la hipotenusa es igual a la suma de los cuadrados de los catetos: a^2 + b^2 = c^2.",
    "leyes de maxwell": "Las ecuaciones de Maxwell describen el electromagnetismo clásico: (1) Gauss (E), (2) Gauss (B), (3) Faraday, (4) Ampère-Maxwell.",
}

FACTS_EN = {
	"what is a prime number": "A prime number is a natural number greater than 1 that has no positive divisors other than 1 and itself.",
	"define force": "Force is a vector quantity that describes the interaction capable of changing a body's motion (F = m·a).",
    "what is an irrational number": "An irrational number cannot be expressed as a ratio of integers and has a non-terminating, non-repeating decimal expansion (e.g., √2, π, e).",
    "pythagorean theorem": "In a right triangle, the square of the hypotenuse equals the sum of the squares of the legs: a^2 + b^2 = c^2.",
    "maxwell equations": "Maxwell's equations govern classical electromagnetism: (1) Gauss's law (E), (2) Gauss's law (B), (3) Faraday's law, (4) Ampère–Maxwell law.",
}


class QARequest(BaseModel):
	question: str = Field(..., description="Question in Spanish or English")
	language: str = "es"


@router.post("")
def answer(req: QARequest):
	q = req.question.strip().lower()
	if req.language == "en":
		for k, v in FACTS_EN.items():
			if k in q:
				return {"answer": v, "source": "curated"}
	else:
		for k, v in FACTS_ES.items():
			if k in q:
				return {"answer": v, "source": "curated"}
	# fallback generic
	return {"answer": "No tengo una respuesta directa. Intenta reformular o especificar el tema.", "source": "fallback"}


