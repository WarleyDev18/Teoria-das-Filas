"""
Testes das funções de entrada (safe) e formatação (fmt, fmtp).
"""
import pytest
from modelos.utils import safe, fmt, fmtp


@pytest.mark.parametrize("entrada, esperado", [
    ("0.25", 0.25),
    ("0,25", 0.25),
    (" 4 ", 4.0),
    ("1/30", 1 / 30),
    ("4/3", 4 / 3),
    ("1 / 200", 1 / 200),
    ("0,5/2", 0.25),
])
def test_safe_valores_validos(entrada, esperado):
    assert safe(entrada) == pytest.approx(esperado)


@pytest.mark.parametrize("entrada", [None, "", "   "])
def test_safe_vazio(entrada):
    assert safe(entrada) is None


@pytest.mark.parametrize("entrada", ["abc", "1/0", "1/2/3", "nan", "inf"])
def test_safe_invalido(entrada):
    assert safe(entrada) is None


def test_fmt_virgula():
    assert fmt(0.20970) == "0,2097"
    assert fmt(3.0) == "3"
    assert fmt(None) == "—"


def test_fmtp_virgula():
    assert fmtp(0.7378) == "73,7800%"
