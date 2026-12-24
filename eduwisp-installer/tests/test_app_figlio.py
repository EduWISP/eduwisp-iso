# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Michele Salerno e i contributori di EduWISP
"""APP_FIGLIO: il pin dell'app del figlio inclusa nella ISO deve essere completo e coerente."""
import pathlib
import re

QUI = pathlib.Path(__file__).resolve().parents[2]


def valori():
    d = {}
    for riga in (QUI / "APP_FIGLIO").read_text().splitlines():
        if riga and not riga.startswith("#"):
            k, v = riga.split("=", 1)
            d[k] = v
    return d


def test_pin_completo():
    d = valori()
    assert re.fullmatch(r"\d+\.\d+\.\d+", d["VERSIONE"])
    assert d["URL"].startswith("https://github.com/EduWISP/eduwisp-family-android/releases/download/v" + d["VERSIONE"] + "/")
    assert re.fullmatch(r"[0-9a-f]{64}", d["SHA256"])
    assert re.fullmatch(r"[A-Za-z0-9_-]{43}", d["FIRMA"])


def test_build_e_installazione_lo_usano():
    assert "APP_FIGLIO" in (QUI / "build.sh").read_text()
    yml = (QUI / "first-boot" / "install.yml").read_text()
    assert "eduwisp_android_family_app_apk" in yml and "app_figlio_firma" in yml
