"""Operações matemáticas do laboratório.

A aplicação é propositalmente pequena. O objetivo é ter um código
testável cujo comportamento possa ser observado no pipeline de CI.
"""


class ErroDivisaoPorZero(ZeroDivisionError):
    """A divisão por zero não é uma operação válida neste laboratório."""


def somar(a: float, b: float) -> float:
    return a + b


def subtrair(a: float, b: float) -> float:
    return a - b


def multiplicar(a: float, b: float) -> float:
    return a * b


def dividir(a: float, b: float) -> float:
    if b == 0:
        raise ErroDivisaoPorZero("Divisão por zero não é permitida.")
    return a / b


def percentual(valor: float, porcentagem: float) -> float:
    """Retorna `porcentagem` por cento de `valor`."""
    return valor * (porcentagem / 100.0)
