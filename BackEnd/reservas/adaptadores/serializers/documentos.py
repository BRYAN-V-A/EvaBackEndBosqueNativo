"""Validacion del documento de un huesped: RUT (chilenos) o pasaporte (extranjeros).
Son validaciones de FORMATO, por eso viven con los serializers."""

import re

_RUT = re.compile(r"^(\d{7,8})-?([\dK])$")
_PASAPORTE = re.compile(r"^[A-Z0-9]{5,20}$")


def _digito_verificador(cuerpo: str) -> str:
    suma, factor = 0, 2
    for digito in reversed(cuerpo):
        suma += int(digito) * factor
        factor = 2 if factor == 7 else factor + 1
    resto = 11 - suma % 11
    return "0" if resto == 11 else "K" if resto == 10 else str(resto)


def normalizar_rut(texto: str):
    """'12.345.678-5' -> '12345678-5'. Devuelve None si no es un RUT valido."""
    limpio = texto.replace(".", "").replace(" ", "").upper()
    m = _RUT.match(limpio)
    if not m or _digito_verificador(m.group(1)) != m.group(2):
        return None
    return f"{m.group(1)}-{m.group(2)}"


def normalizar_pasaporte(texto: str):
    limpio = texto.replace(" ", "").upper()
    return limpio if _PASAPORTE.match(limpio) else None


def parece_rut(texto: str) -> bool:
    return bool(re.match(r"^\d{1,2}\.?\d{3}\.?\d{3}-?[\dkK]$", texto.strip()))
