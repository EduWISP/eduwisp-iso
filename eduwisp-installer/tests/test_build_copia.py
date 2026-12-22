# SPDX-License-Identifier: AGPL-3.0-or-later
"""Regressione v1.2.0: build.sh copia un elenco fisso di file e automatica.py ne era fuori, così
l'installatore si chiudeva all'avvio. Ogni modulo locale importato dall'installatore va copiato."""
import pathlib
import re

QUI = pathlib.Path(__file__).resolve().parents[1]
BUILD = (QUI.parent / "build.sh").read_text()


def test_build_copia_tutti_i_moduli_importati():
    locali = {p.stem for p in QUI.glob("*.py")}
    importati = set()
    for nome in ("interface.py", "engine.py"):
        testo = (QUI / nome).read_text()
        importati |= {m for m in re.findall(r"^\s*import (\w+)", testo, re.M) if m in locali}
        importati |= {m for m in re.findall(r"^\s*from (\w+) import", testo, re.M) if m in locali}
    riga = next(r for r in BUILD.splitlines() if "eduwisp-installer/{interface.py" in r)
    copiati = set(re.search(r"\{([^}]*)\}", riga).group(1).split(","))
    mancanti = {f"{m}.py" for m in importati} - copiati
    assert not mancanti, f"build.sh non copia nella ISO: {sorted(mancanti)}"
