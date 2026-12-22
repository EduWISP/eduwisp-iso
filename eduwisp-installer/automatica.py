# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Michele Salerno e i contributori di EduWISP
"""Installazione automatica (ADR-0041): il primo passo dell'installatore è cercare le risposte.

Le risposte stanno su un volume con etichetta CIDATA (come il NoCloud di cloud-init, anche il
disco cloud-init di Proxmox) o EDUWISPAUTO: chiavetta USB, secondo lettore CD, disco virtuale.
Il file è eduwisp.json, oppure user-data se contiene JSON (con cicustom di Proxmox).
"""

import json
import os
import subprocess
import tempfile

ETICHETTE = ("CIDATA", "EDUWISPAUTO")
FILE = ("eduwisp.json", "user-data")


def volumi():
    """Dispositivi con una delle etichette, qualunque sia il maiuscolo (Proxmox usa «cidata»)."""
    try:
        uscita = subprocess.run(["lsblk", "-rpno", "PATH,LABEL"], capture_output=True, text=True,
                                check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return []
    trovati = []
    for riga in uscita.splitlines():
        parti = riga.split(maxsplit=1)
        if len(parti) == 2 and parti[1].strip().replace("\\x20", " ").upper() in ETICHETTE:
            trovati.append(parti[0])
    return trovati


def da_testo(testo):
    """Il contenuto di un file di risposte: JSON, anche dopo una riga «#cloud-config»."""
    righe = [x for x in testo.splitlines() if not x.lstrip().startswith("#")]
    corpo = "\n".join(righe).strip()
    if not corpo.startswith("{"):
        return None
    return json.loads(corpo)


def da_cartella(cartella):
    """(dati, nome del file) dalla cartella montata, oppure (None, "") se non c'è un file di risposte."""
    for nome in FILE:
        percorso = os.path.join(cartella, nome)
        if os.path.isfile(percorso):
            with open(percorso, encoding="utf-8") as f:
                try:
                    dati = da_testo(f.read())
                except ValueError as e:
                    raise ValueError(f"{nome} non è JSON valido ({e.msg}, riga {e.lineno}).") from None
            if dati is not None:
                return dati, nome
    return None, ""


def cerca():
    """(dati, origine, errore). Nessun volume: (None, "", "")."""
    for dev in volumi():
        punto = tempfile.mkdtemp(prefix="eduwisp-risposte-")
        try:
            r = subprocess.run(["mount", "-o", "ro", dev, punto], capture_output=True, text=True)
            if r.returncode:
                continue
            try:
                dati, nome = da_cartella(punto)
            except ValueError as e:
                return None, dev, str(e)
            finally:
                subprocess.run(["umount", punto], capture_output=True)
            if dati is not None:
                return dati, f"{dev} ({nome})", ""
        finally:
            try:
                os.rmdir(punto)
            except OSError:
                pass
    return None, "", ""
