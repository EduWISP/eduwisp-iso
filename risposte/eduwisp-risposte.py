#!/usr/bin/python3
# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Michele Salerno e i contributori di EduWISP
r"""Prepara la chiavetta delle risposte per l'installazione automatica (ADR-0041).

Funziona uguale su Linux, Windows e Mac: serve solo Python 3 (su Windows: py eduwisp-risposte.py …).

  eduwisp-risposte.py crea RISPOSTE.json USCITA.iso    fa le domande (password comprese) e crea la ISO;
                                                       se RISPOSTE.json c'è già, ne ripropone i valori
  eduwisp-risposte.py iso RISPOSTE.json USCITA.iso     solo la ISO, da un file già pronto
  eduwisp-risposte.py chiavetta RISPOSTE.json CARTELLA copia le risposte su una chiavetta già montata
                                                       (E:\, /Volumes/…, /media/…) e prova a darle
                                                       l'etichetta EDUWISPDATA
  eduwisp-risposte.py controlla RISPOSTE.json          controlla il file senza scrivere nulla

La ISO si carica sull'hypervisor (secondo lettore CD) oppure si scrive su una chiavetta con
balenaEtcher, Rufus o dd: così però la chiavetta è in sola lettura. Una chiavetta preparata con
«chiavetta» resta scrivibile e riceve anche le copie cifrate delle credenziali.

Le password non stanno mai nel file. Se nel file c'è "root_password": "chiedi", lo strumento chiede
la password di root da terminale (senza mostrarla) e scrive solo le impronte: crypt per root,
scrypt per il pannello di gestione. Senza, le password le genera l'installatore e finiscono,
cifrate per le chiavi SSH del file, in /root/EDUWISP-CREDENZIALI-<tipo>.age (e sulla chiavetta, se è
scrivibile: solo la copia cifrata).

Una sola chiavetta per più macchine: {"eduwisp": 1, "comune": {...}, "macchine": {"nome": {"mac": "…", ...}}}.
Ogni macchina prende le sue risposte dal MAC di una sua scheda di rete.
"""

import base64
import getpass
import hashlib
import json
import os
import platform
import secrets
import subprocess
import sys

QUI = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, QUI)
import iso9660  # noqa: E402
import sha512crypt  # noqa: E402

ETICHETTA = "EDUWISPDATA"
NOME = "eduwisp.json"


def impronta_pannello(password, sale=None, n=2 ** 15, r=8, p=1):
    """Stessa impronta del pannello di gestione (management/eduwisp_management.py)."""
    sale = sale or secrets.token_bytes(16)
    h = hashlib.scrypt(password.encode(), salt=sale, n=n, r=r, p=p, maxmem=64 * 1024 * 1024, dklen=32)
    return f"scrypt${n}${r}${p}${base64.b64encode(sale).decode()}${base64.b64encode(h).decode()}"


def impronta_django(password, sale=None, iterazioni=1_000_000):
    """Impronta della password EduWISP nel formato di Django (pbkdf2_sha256), senza Django."""
    sale = sale or "".join(secrets.choice("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789")
                           for _ in range(22))
    h = hashlib.pbkdf2_hmac("sha256", password.encode(), sale.encode(), iterazioni, dklen=32)
    return f"pbkdf2_sha256${iterazioni}${sale}${base64.b64encode(h).decode()}"


def impronta_root(password):
    """crypt SHA-512 ($6$), calcolata in Python: niente openssl, va bene anche su Windows e Mac."""
    return sha512crypt.impronta(password)


def chiedi_password(nome="root"):
    while True:
        a = getpass.getpass(f"Password di {nome} (almeno 12 caratteri, non si vede): ")
        b = getpass.getpass("Ripetila: ")
        if len(a) < 12:
            print("Troppo corta.")
        elif a != b:
            print("Le due password sono diverse.")
        else:
            return a


def carica(percorso):
    with open(percorso, encoding="utf-8") as f:
        dati = json.load(f)
    if not isinstance(dati, dict):
        sys.exit("Il file deve contenere un oggetto JSON.")
    for parte in parti(dati):
        for vietato in ("password", "password2", "root", "root2"):
            if vietato in parte:
                sys.exit(f"Il file contiene «{vietato}»: le password in chiaro non si mettono nel file.")
    return dati


def parti(dati):
    """Gli oggetti del file dove possono stare le risposte: tutto, oppure comune e ogni macchina."""
    if "macchine" not in dati:
        return [dati]
    return [dati.get("comune") or {}, *[m for m in (dati.get("macchine") or {}).values() if isinstance(m, dict)]]


def prepara(dati):
    """Risposte finali: chiede la password dove serve, poi controlla tutto con l'installatore."""
    dati = json.loads(json.dumps(dati))
    for parte in parti(dati):
        if parte.pop("root_password", None) == "chiedi":
            nome = parte.get("sito") or "tutte le macchine"
            print(f"Password di root per {nome}.")
            password = chiedi_password()
            parte["root_hash"] = impronta_root(password)
            parte["pannello_hash"] = impronta_pannello(password)
            del password
    controlla(dati)
    return dati


def moduli():
    sys.path.insert(0, os.path.join(os.path.dirname(QUI), "eduwisp-installer"))
    sys.path.insert(0, "/opt/installer")
    import answers
    import automatica
    return answers, automatica


def controlla(dati):
    answers, automatica = moduli()
    if "macchine" not in dati:
        insiemi = [("", dati)]
    else:
        insiemi = []
        visti = {}
        tutti = {}
        for nome, m in (dati.get("macchine") or {}).items():
            mac = m.get("mac") if isinstance(m, dict) else None
            mac = [mac] if isinstance(mac, str) else (mac or [])
            if not mac:
                sys.exit(f"Macchina «{nome}»: manca «mac», il MAC di una sua scheda di rete.")
            for x in mac:
                if x.lower() in visti:
                    sys.exit(f"Il MAC {x} è sia di «{visti[x.lower()]}» sia di «{nome}».")
                visti[x.lower()] = nome
            tutti[nome] = mac
        for nome, mac in tutti.items():
            unite, _, errore = automatica.scegli(dati, mac)
            if errore:
                sys.exit(f"Macchina «{nome}»: {errore}")
            insiemi.append((nome, unite))
    for nome, d in insiemi:
        r, errore = answers.automatiche(d, ["/dev/disco-automatico"])
        if errore:
            sys.exit((f"Macchina «{nome}»: " if nome else "") + errore)
        if nome:
            print(f"=== {nome}")
        testo = answers.riassunto(r).replace("/dev/disco-automatico", "l'unico disco adatto della macchina")
        print(testo + "\n")


def testo_risposte(dati):
    return (json.dumps(dati, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def iso(dati, uscita):
    with open(uscita, "wb") as f:
        f.write(iso9660.crea(ETICHETTA, {NOME: testo_risposte(dati)}))
    print(f"Pronta: {uscita} (etichetta {ETICHETTA}). Caricala sull'hypervisor come secondo lettore CD, "
          "oppure scrivila su una chiavetta.")


def etichetta_chiavetta(cartella):
    """Prova a dare l'etichetta EDUWISPDATA alla chiavetta montata in «cartella»; False se non riesce."""
    sistema = platform.system()
    try:
        if sistema == "Windows":
            unita = os.path.splitdrive(os.path.abspath(cartella))[0]
            comando = ["label", unita, ETICHETTA]
            return subprocess.run(comando, capture_output=True, shell=True).returncode == 0
        if sistema == "Darwin":
            return subprocess.run(["diskutil", "rename", cartella, ETICHETTA], capture_output=True).returncode == 0
        dev = subprocess.run(["findmnt", "-no", "SOURCE", "--target", cartella], capture_output=True, text=True).stdout.strip()
        tipo = subprocess.run(["lsblk", "-no", "FSTYPE", dev], capture_output=True, text=True).stdout.strip()
        comando = {"vfat": ["fatlabel", dev, ETICHETTA], "exfat": ["exfatlabel", dev, ETICHETTA]}.get(tipo)
        if comando and os.geteuid() != 0:
            comando = ["sudo", *comando]
        return bool(comando) and subprocess.run(comando, capture_output=True).returncode == 0
    except OSError:
        return False


def chiavetta(dati, cartella):
    """Copia le risposte su una chiavetta già montata (FAT o exFAT, come escono dal negozio)."""
    if not os.path.isdir(cartella):
        sys.exit(f"{cartella} non è una cartella: indica dove è montata la chiavetta (E:\\, /Volumes/…, /media/…).")
    with open(os.path.join(cartella, NOME), "wb") as f:
        f.write(testo_risposte(dati))
    if etichetta_chiavetta(cartella):
        print(f"Pronta: risposte copiate in {cartella}, etichetta {ETICHETTA}.")
    else:
        print(f"Risposte copiate in {cartella}. Ora rinomina la chiavetta in {ETICHETTA}: su Windows tasto destro "
              "→ Rinomina; sul Mac nel Finder; su Linux: fatlabel /dev/sdX1 " + ETICHETTA + ".")


# --- domande (crea) -------------------------------------------------------------------------
def domanda(testo, predefinito="", obbligatoria=True):
    while True:
        v = input(f"{testo}" + (f" [{predefinito}]" if predefinito else "") + ": ").strip()
        v = v or str(predefinito)
        if v or not obbligatoria:
            return v
        print("  Serve una risposta.")


def si_no(testo, predefinito=False):
    v = input(f"{testo} [{'S/n' if predefinito else 's/N'}]: ").strip().lower()
    return predefinito if not v else v in ("s", "si", "sì", "y", "yes")


def testo_lista(v):
    return " ".join(v) if isinstance(v, list) else str(v or "")


def chiavi_locali():
    cartella = os.path.expanduser("~/.ssh")
    trovate = []
    for nome in sorted(os.listdir(cartella)) if os.path.isdir(cartella) else []:
        if nome.endswith(".pub"):
            with open(os.path.join(cartella, nome)) as f:
                trovate.append(f.read().strip())
    return trovate


def domande_comuni(c):
    print("\n== Valori comuni a tutte le macchine")
    c["email"] = domanda("Email dell'amministratore", c.get("email", ""))
    c["utente"] = domanda("Nome utente EduWISP", c.get("utente", "admin"))
    c["gateway"] = domanda("Gateway", c.get("gateway", ""))
    c["dns"] = domanda("Server DNS", c.get("dns", "9.9.9.9 1.1.1.1"))
    c["amministrazione"] = domanda("Rete di amministrazione (solo da qui SSH e pannello)", c.get("amministrazione", ""))
    c["porta"] = domanda("Porta SSH", c.get("porta", "22"))
    c["apertura"] = domanda("Apertura dei dati cifrati: tpm, tang o mano", c.get("apertura", "tpm"))
    if c["apertura"] == "tang":
        c["tang"] = domanda("Indirizzo del servizio Tang", c.get("tang", ""))
    chiavi = c.get("chiavi_ssh") or chiavi_locali()
    print("Chiavi SSH pubbliche per entrare:")
    for k in chiavi:
        print("  " + " ".join(k.split()[::2]))
    if not si_no("Usare queste chiavi?", bool(chiavi)):
        chiavi = [x.strip() for x in domanda("Chiavi SSH (righe .pub separate da |)").split("|") if x.strip()]
    c["chiavi_ssh"] = chiavi
    c.setdefault("disco", "auto")
    return c


def domande_password(c):
    print("\n== Password, le stesse per tutte le macchine (non si vedono e non finiscono nel file)")
    if c.get("password_hash") and c.get("root_hash") and si_no("Tenere le password già scelte?", True):
        return c
    while True:
        eduwisp = chiedi_password("EduWISP")
        root = chiedi_password("root (anche per il pannello di gestione)")
        if eduwisp != root:
            break
        print("Usa due password diverse per EduWISP e per root.")
    c["password_hash"] = impronta_django(eduwisp)
    c["root_hash"] = impronta_root(root)
    c["pannello_hash"] = impronta_pannello(root)
    del eduwisp, root
    return c


def domande_macchina(nome, m):
    print(f"\n== Macchina «{nome}»")
    m["mac"] = domanda("MAC della scheda di rete (più di uno separati da spazio)", testo_lista(m.get("mac"))).split()
    m["componenti"] = domanda("Componenti: school, family, proxy, backup o dashboard", m.get("componenti", "school family"))
    comp = m["componenti"].split()
    m["ip"] = domanda("Indirizzo IP con la maschera", m.get("ip", ""))
    if "proxy" in comp:
        m["ip_wan"] = domanda("Indirizzo pubblico (WAN) con la maschera", m.get("ip_wan", ""))
    m["ip6"] = domanda("Indirizzo IPv6 con il prefisso (Invio per nessuno)", m.get("ip6", ""), False)
    if m["ip6"]:
        m["gateway6"] = domanda("Gateway IPv6", m.get("gateway6", ""))
    else:
        m.pop("ip6")
        m.pop("gateway6", None)
    m["sito"] = domanda("Nome del server (FQDN)", m.get("sito", ""))
    if "school" in comp:
        m["sito_scuola"] = domanda("Dominio della Scuola", m.get("sito_scuola", ""))
        m["demo"] = si_no("Dati di esempio (istituto dimostrativo)?", bool(m.get("demo")))
    if "family" in comp:
        m["sito_famiglia"] = domanda("Dominio della Famiglia", m.get("sito_famiglia", ""))
    if "school" in comp or "family" in comp:
        m["esposizione"] = domanda("Esposizione: interna, proxy o pubblico", m.get("esposizione", "proxy"))
        if m["esposizione"] == "proxy":
            m["proxy"] = domanda("Indirizzo IP del reverse proxy", m.get("proxy", ""))
    if "proxy" in comp:
        print("Siti pubblicati, uno per riga: nome indirizzo porta domini. Riga vuota per finire.")
        vecchi = m.get("rp_sites") or []
        if vecchi:
            for x in vecchi:
                print(f"  {x['name']} {x['address']} {x.get('port', 8443)} {' '.join(x['domains'])}")
        if not vecchi or not si_no("Tenere questi siti?", True):
            righe = []
            while True:
                riga = input("  > ").strip()
                if not riga:
                    break
                righe.append(riga)
            m["rp_sites"] = moduli()[0].parse_siti("\n".join(righe))
    return m


def crea(percorso, uscita):
    dati = carica(percorso) if os.path.exists(percorso) else {"eduwisp": 1}
    if "macchine" not in dati:
        dati = {"eduwisp": 1, "comune": {}, "macchine": {}}
    answers, automatica = moduli()
    comune = domande_comuni(dict(dati.get("comune") or {}))
    comune = domande_password(comune)
    macchine = {}
    for nome, m in (dati.get("macchine") or {}).items():
        if si_no(f"\nTenere la macchina «{nome}»?", True):
            macchine[nome] = dict(m)
    if macchine and si_no("Rivedere le macchine una per una?", False):
        macchine = {n: domande_macchina(n, m) for n, m in macchine.items()}
    while not macchine or si_no("\nAggiungere un'altra macchina?", False):
        nome = domanda("Nome breve della macchina (per esempio demo)")
        macchine[nome] = domande_macchina(nome, {})
    print("\nOgni macchina che trova questa chiavetta cancella il suo disco e si installa SENZA domande.")
    if domanda("Scrivi «sì» per confermare") != "sì":
        sys.exit("Annullato: niente scritto.")
    comune["cancella_disco"] = True
    finale = {"eduwisp": 1, "comune": comune, "macchine": macchine}
    print()
    controlla(finale)
    with open(percorso, "wb") as f:
        f.write(testo_risposte(finale))
    iso(finale, uscita)
    print(f"Risposte salvate in {percorso} (senza password: solo le impronte).")


def main(args):
    if len(args) == 3 and args[0] == "crea":
        crea(args[1], args[2])
    elif len(args) == 2 and args[0] == "controlla":
        controlla(carica(args[1]))
    elif len(args) == 3 and args[0] == "iso":
        iso(prepara(carica(args[1])), args[2])
    elif len(args) == 3 and args[0] == "chiavetta":
        chiavetta(prepara(carica(args[1])), args[2])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
