# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Michele Salerno e i contributori di EduWISP
"""Lingua dell'installatore (ADR-0049): testi in italiano, traduzioni da eduwisp-locales.

La lingua si sceglie nella prima pagina; l'installatore si riavvia con EDUWISP_LINGUA. Senza
traduzione resta l'italiano. I file .mo stanno in locale/<lingua>/LC_MESSAGES/eduwisp-iso.mo,
copiati dalla versione di eduwisp-locales scritta nel file LOCALES della ISO.
"""

import gettext
import os

CARTELLA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "locale")
DOMINIO = "eduwisp-iso"
LINGUE = [("it", "Italiano"), ("en", "English")]
LINGUA = os.environ.get("EDUWISP_LINGUA", "it")
if LINGUA not in dict(LINGUE):
    LINGUA = "it"

_ = gettext.translation(DOMINIO, CARTELLA, languages=[LINGUA], fallback=True).gettext
