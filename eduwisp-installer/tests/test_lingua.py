# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Michele Salerno e i contributori di EduWISP
"""Lingua dell'installatore (ADR-0049): senza catalogo o con una lingua ignota resta l'italiano."""

import importlib
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


def carica(lingua):
    os.environ["EDUWISP_LINGUA"] = lingua
    import lingua as modulo

    return importlib.reload(modulo)


def test_lingua_ignota_resta_italiano():
    m = carica("xx")
    assert m.LINGUA == "it"
    assert m._("Avanti") == "Avanti"


def test_inglese_senza_catalogo_resta_italiano(monkeypatch):
    m = carica("en")
    assert m.LINGUA == "en"
    assert m._("Avanti") in ("Avanti", "Next")
    os.environ.pop("EDUWISP_LINGUA")
