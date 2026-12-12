"""Testes da aplicação matemática.

A expectativa destes testes descreve o comportamento correto.
Ela não deve ser alterada para esconder uma falha.
"""

import pytest

from app import dividir, multiplicar, percentual, somar, subtrair


def test_somar_positivos():
    assert somar(2, 3) == 5


def test_somar_negativos():
    assert somar(-2, -3) == -5


def test_somar_com_zero():
    assert somar(0, 4) == 4
    assert somar(-4, 0) == -4


def test_subtrair_positivos():
    assert subtrair(10, 4) == 6


def test_subtrair_negativos():
    assert subtrair(-2, -5) == 3


def test_subtrair_com_zero():
    assert subtrair(0, 0) == 0
    assert subtrair(7, 0) == 7


def test_multiplicar_positivos():
    assert multiplicar(3, 4) == 12


def test_multiplicar_negativos():
    assert multiplicar(-3, 4) == -12


def test_multiplicar_por_zero():
    assert multiplicar(8, 0) == 0


def test_multiplicar_zero_por_zero():
    assert multiplicar(0, 0) == 0


def test_dividir_positivos():
    assert dividir(10, 4) == 2.5


def test_dividir_negativos():
    assert dividir(-9, 3) == -3


def test_dividir_numerador_zero():
    assert dividir(0, 5) == 0


def test_dividir_por_zero():
    with pytest.raises(ZeroDivisionError, match="Divisão por zero não é permitida"):
        dividir(1, 0)


def test_percentual_positivo():
    assert percentual(100, 25) == 25


def test_percentual_zero():
    assert percentual(80, 0) == 0


def test_percentual_negativo():
    assert percentual(200, -10) == -20
