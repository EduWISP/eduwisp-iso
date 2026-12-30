# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Michele Salerno e i contributori di EduWISP
"""Installazione automatica (ADR-0041): il primo passo dell'installatore è cercare le risposte.

Le risposte stanno su un volume con etichetta CIDATA (come il NoCloud di cloud-init, anche il
disco cloud-init di Proxmox) o EDUWISPDATA: chiavetta USB, secondo lettore CD, disco virtuale.
Il file è eduwisp.json, oppure user-data se contiene JSON (con cicustom di Proxmox).

Una sola chiavetta può servire più macchine: in «macchine» ognuna ha le sue risposte e il MAC di
una sua scheda di rete; «comune» vale per tutte. L'installatore sceglie quella con un suo MAC.
"""

import hashlib
import json
import os
import time
import subprocess
import tempfile
from lingua import _  # noqa: E402

ETICHETTE = ("CIDATA", "EDUWISPDATA")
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
                    raise ValueError(_("{nome} non è JSON valido ({msg}, riga {lineno}).").format(nome=nome, msg=e.msg, lineno=e.lineno)) from None
            if dati is not None:
                return dati, nome
    return None, ""


DISPOSITIVO = ""
REINSTALLA = False
# Reinstallazione chiesta dalla dashboard (ADR-0044): il server ha messo ISO e risposte in questa
# cartella della sua partizione di sistema e ha impostato un solo avvio con «eduwisp.reinstalla».
CARTELLA_REINSTALLA = "eduwisp-reinstalla"


def modo_reinstalla(cmdline):
    return "eduwisp.reinstalla" in cmdline.split()


def partizioni_ext4():
    try:
        uscita = subprocess.run(["lsblk", "-rpno", "PATH,FSTYPE"], capture_output=True, text=True,
                                check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return []
    return [r.split()[0] for r in uscita.splitlines() if len(r.split()) == 2 and r.split()[1] == "ext4"]


def _cerca_in(dispositivi, sottocartella=""):
    """(dati, dispositivo, nome del file, errore) dal primo dispositivo con un file di risposte."""
    for dev in dispositivi:
        punto = tempfile.mkdtemp(prefix="eduwisp-risposte-")
        try:
            r = subprocess.run(["mount", "-o", "ro", dev, punto], capture_output=True, text=True)
            if r.returncode:
                continue
            try:
                dati, nome = da_cartella(os.path.join(punto, sottocartella))
            except ValueError as e:
                return None, dev, "", str(e)
            finally:
                subprocess.run(["umount", punto], capture_output=True)
            if dati is not None:
                return dati, dev, nome, ""
        finally:
            try:
                os.rmdir(punto)
            except OSError:
                pass
    return None, "", "", ""


def cerca():
    """(dati, origine, errore). Nessun volume: (None, "", ""). Il volume trovato resta in DISPOSITIVO."""
    global DISPOSITIVO, REINSTALLA
    try:
        with open("/proc/cmdline") as f:
            cmdline = f.read()
    except OSError:
        cmdline = ""
    if modo_reinstalla(cmdline):
        dati, dev, nome, errore = _cerca_in(partizioni_ext4(), CARTELLA_REINSTALLA)
        if errore:
            return None, dev, errore
        if dati is not None:
            # Il disco sta per essere cancellato: niente credenziali salvate lì, e la partizione da
            # cui live-boot ha preso la ISO (già copiata in memoria con «toram») va liberata.
            REINSTALLA, DISPOSITIVO = True, ""
            subprocess.run(["umount", "-l", "/run/live/findiso"], capture_output=True)
            return dati, _("{dev} ({nome}, reinstallazione chiesta dalla dashboard)").format(dev=dev, nome=nome), ""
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
                DISPOSITIVO = dev
                return dati, f"{dev} ({nome})", ""
        finally:
            try:
                os.rmdir(punto)
            except OSError:
                pass
    return None, "", ""


def mac_locali():
    """MAC delle schede di rete di questa macchina, in minuscolo."""
    trovati = set()
    try:
        nomi = os.listdir("/sys/class/net")
    except OSError:
        return trovati
    for nome in nomi:
        if nome == "lo":
            continue
        try:
            with open(f"/sys/class/net/{nome}/address") as f:
                trovati.add(f.read().strip().lower())
        except OSError:
            pass
    return trovati


def scegli(dati, mac):
    """(risposte di questa macchina, nome, errore) da un file con una o più macchine."""
    if not isinstance(dati, dict) or "macchine" not in dati:
        return dati, "", ""
    macchine = dati.get("macchine")
    comune = dati.get("comune") or {}
    if not isinstance(macchine, dict) or not isinstance(comune, dict):
        return None, "", _("«macchine» e «comune» devono essere oggetti JSON.")
    mac = {m.lower() for m in mac}
    trovate = []
    for nome, m in macchine.items():
        suoi = m.get("mac", []) if isinstance(m, dict) else []
        suoi = [suoi] if isinstance(suoi, str) else suoi
        if {x.lower() for x in suoi} & mac:
            trovate.append(nome)
    if len(trovate) != 1:
        quanti = _("nessuna macchina") if not trovate else _("più macchine ({elenco})").format(elenco=", ".join(trovate))
        return None, "", _("{quanti} con un MAC di questa macchina ({schede}).").format(quanti=quanti, schede=', '.join(sorted(mac)) or 'nessuna scheda')
    nome = trovate[0]
    unite = {"eduwisp": dati.get("eduwisp"), **comune, **{k: v for k, v in macchine[nome].items() if k != "mac"}}
    return unite, nome, ""


# --- protezione dal giro infinito -------------------------------------------------------------
# Se la macchina riparte dalla ISO dopo un'installazione automatica, la chiavetta c'è ancora e le
# risposte sono le stesse: senza questo controllo cancellerebbe il sistema appena installato.
SEGNO = "etc/eduwisp/installazione-automatica"
FINESTRA = 12 * 3600


def impronta(dati):
    """Impronta delle risposte di questa macchina, prima delle password generate."""
    return hashlib.sha256(json.dumps(dati, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def segno(impronta_risposte, quando=None):
    return json.dumps({"risposte": impronta_risposte, "quando": int(quando or time.time())}) + "\n"


def appena_installata(testo_segno, impronta_risposte, adesso=None):
    """True se il segno dice: stesse risposte, installata da meno di FINESTRA secondi."""
    try:
        d = json.loads(testo_segno)
        eta = (adesso or time.time()) - int(d["quando"])
    except (ValueError, KeyError, TypeError):
        return False
    return d.get("risposte") == impronta_risposte and 0 <= eta < FINESTRA


def segno_sul_disco(disco):
    """Il segno sulla partizione «sistema» del disco, se c'è (montata in sola lettura)."""
    try:
        uscita = subprocess.run(["lsblk", "-rpno", "PATH,LABEL", disco], capture_output=True, text=True,
                                check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return ""
    parti = [r.split()[0] for r in uscita.splitlines() if len(r.split()) == 2 and r.split()[1] == "sistema"]
    for dev in parti:
        punto = tempfile.mkdtemp(prefix="eduwisp-sistema-")
        try:
            if subprocess.run(["mount", "-o", "ro", dev, punto], capture_output=True).returncode:
                continue
            try:
                with open(os.path.join(punto, SEGNO)) as f:
                    return f.read()
            except OSError:
                return ""
            finally:
                subprocess.run(["umount", punto], capture_output=True)
        finally:
            try:
                os.rmdir(punto)
            except OSError:
                pass
    return ""

