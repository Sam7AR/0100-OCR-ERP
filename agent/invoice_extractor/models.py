"""Configuracion de modelos Gemini y variables de entorno."""

from __future__ import annotations

import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

# Modelo unico para la extraccion
MODEL_FLASH = os.getenv("GEMINI_MODEL_FLASH", "gemini-3.7-flash")

# Concurrencia maxima para procesamiento batch de facturas
MAX_EXTRACTION_CONCURRENCY = int(os.getenv("MAX_EXTRACTION_CONCURRENCY", "8"))

# Comprador conocido (para excluirlo del proveedor)
BUYER_NAMES = [
    n.strip().upper()
    for n in os.getenv("BUYER_NAMES", "CERO CIEN,FREDDY TIRADO,FREDDY ACUÑA").split(",")
    if n.strip()
]
BUYER_RIF = os.getenv("BUYER_RIF", "")


def flash_llm() -> ChatGoogleGenerativeAI:
    return ChatGoogleGenerativeAI(
        model=MODEL_FLASH,
        google_api_key=os.getenv("GEMINI_API_KEY"),
        temperature=0,
    )
