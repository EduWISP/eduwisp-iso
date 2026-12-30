# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Michele Salerno e i contributori di EduWISP
"""Controllo delle risposte, senza grafica: ogni funzione restituisce il messaggio di errore o ""."""

import ipaddress
import json
import re
import secrets
from lingua import _  # noqa: E402

NOME = re.compile(r"([a-z0-9]([a-z0-9-]*[a-z0-9])?\.)+[a-z]{2,}")
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


def accessi(r):
    """Dove accedere e con quali credenziali, a fine installazione: una voce per componente
    installato (anche più d'una), più il pannello di gestione. Usata dalla schermata finale e dal
    file delle credenziali."""
    comp = r.get("componenti", "").split()
    ip = r.get("ip", "").split("/")[0]
    utente, password = r.get("utente", "admin"), r.get("password", "")
    righe = []
    if "school" in comp and r.get("sito_scuola"):
        righe.append(_("Scuola — https://{sito_scuola}").format(sito_scuola=r['sito_scuola']))
    if "family" in comp and r.get("sito_famiglia"):
        righe.append(_("Famiglia — https://{sito_famiglia}").format(sito_famiglia=r['sito_famiglia']))
    if "dashboard" in comp:
        righe.append(_("Dashboard dei server — https://{sito} (solo dalla rete locale)").format(sito=r.get('sito', '')))
    if righe:
        scelta = _("la password EduWISP delle risposte") if r.get("password_hash") else _("password «{password}»").format(password=password)
        righe.append(_("    accesso: utente «{utente}», {scelta}").format(utente=utente, scelta=scelta))
    righe.append(_("Pannello di gestione — https://{ip}:9443").format(ip=ip))
    if r.get("automatica") and not r.get("root_hash"):
        righe.append(_("    accesso: utente «admin», con la password di root qui sopra"))
    else:
        righe.append(_("    accesso: utente «admin», con la password di root scelta qui"))
    return righe

APERTURA = {"tpm": _("TPM di questo server"), "tang": _("servizio Tang {tang}"), "mano": _("a mano, con il codice a ogni avvio")}
NOMI = {"school": _("Scuola"), "family": _("Famiglia"), "proxy": _("Proxy (bordo)"), "backup": _("Backup"),
        "dashboard": _("Dashboard dei server")}
TLS_NOMI = {"autofirmato": _("autofirmato (prove)"), "carica": _("caricato"),
            "http01": _("Let's Encrypt (HTTP-01)"), "dns01": _("Let's Encrypt (DNS-01)")}


TIPI = {"school": "scuola", "family": "famiglia", "proxy": "proxy", "backup": "backup", "dashboard": "dashboard"}


def nome_credenziali(r):
    """Nome del file delle credenziali secondo il tipo di installazione: EDUWISP-CREDENZIALI-backup…"""
    comp = r.get("componenti", "").split()
    tipo = "-".join(TIPI[k] for k in TIPI if k in comp) or "server"
    return f"EDUWISP-CREDENZIALI-{tipo}"


def riassunto(r):
    """Testo del riepilogo prima di cancellare il disco: lo stesso per le pagine e per
    l'installazione automatica."""
    comp = r.get("componenti", "").split()
    nomi = ", ".join(NOMI[k] for k in NOMI if k in comp)
    if "proxy" in comp and r.get("ip_wan"):
        rete = [_("Indirizzo locale (LAN): {ip}").format(ip=r['ip']),
                _("Indirizzo pubblico (WAN): {ip_wan}   Gateway: {gateway}").format(ip_wan=r['ip_wan'], gateway=r['gateway'])]
    else:
        rete = [_("Indirizzo: {ip}   Gateway: {gateway}").format(ip=r['ip'], gateway=r['gateway'])]
    if r.get("ip6"):
        rete.append(_("IPv6: {ip6}   Gateway: {gateway6}").format(ip6=r['ip6'], gateway6=r['gateway6']))
    righe = [_("Componenti: {nomi}").format(nomi=nomi), "", _("Disco da cancellare: {disco}").format(disco=r['disco']), "", *rete, _("DNS: {dns}").format(dns=r['dns']), ""]
    if "school" in comp:
        righe.append(_("Scuola: https://{sito_scuola}").format(sito_scuola=r['sito_scuola']) + (_("   (con dati di esempio)") if r.get("demo") else ""))
    if "family" in comp:
        righe.append(_("Famiglia: https://{sito_famiglia}").format(sito_famiglia=r['sito_famiglia']))
    if "proxy" in comp:
        righe.append(_("Proxy: {n} siti pubblicati").format(n=len(json.loads(r.get('rp_sites') or '[]'))))
    if "backup" in comp:
        righe.append(_("Backup: archivi sul disco principale (cifrati)"))
    if "dashboard" in comp:
        righe.append(_("Dashboard: https://{sito}   (solo dalla rete locale)").format(sito=r['sito']))
        righe.append(_("Certificato: {metodo}").format(metodo=TLS_NOMI.get(r.get('tls_metodo', 'autofirmato'))))
    if "school" in comp or "family" in comp:
        e = {"interna": _("solo rete interna"), "pubblico": _("IP pubblico"),
             "proxy": _("reverse proxy ") + r.get("proxy", "")}[r["esposizione"]]
        righe.append(_("Esposizione: {e}").format(e=e))
        righe.append(_("Certificato: {metodo}").format(metodo=TLS_NOMI.get(r.get('tls_metodo', 'autofirmato'))))
    righe += ["", _("Server: {sito}").format(sito=r['sito']), _("SSH: porta {porta}, da {amministrazione}").format(porta=r['porta'], amministrazione=r['amministrazione']),
              _("Apertura dei dati: {format_r}").format(format_r=APERTURA[r['apertura']].format(**r)), "",
              _("Amministratore: {utente} ({email})").format(utente=r['utente'], email=r['email'])]
    if r.get("chiavi_ssh"):
        righe.append(_("Accesso SSH con {chiavi_ssh} chiave/i: niente password").format(chiavi_ssh=len(r['chiavi_ssh'])))
    return "\n".join(righe)


METODI_TLS = ("autofirmato", "carica", "http01", "dns01")
PROVIDER_DNS = ("rfc2136", "cloudflare", "route53", "google", "desec", "infomaniak")

def _ip(testo):
    try:
        return ipaddress.IPv4Address(testo)
    except ValueError:
        return None


def rete(r):
    try:
        i = ipaddress.IPv4Interface(r["ip"])
    except ValueError:
        i = None
    if i is None or "/" not in r["ip"] or i.network.prefixlen > 30 or i.network.prefixlen < 8:
        return _("Indirizzo IP: scrivilo con la maschera, per esempio 192.168.1.29/24.")
    if i.ip in (i.network.network_address, i.network.broadcast_address):
        return _("Indirizzo IP: questo è l'indirizzo della rete, non di un server.")
    # Il proxy ha una seconda scheda (WAN): là sta l'indirizzo pubblico e il gateway di default;
    # la LAN resta rete locale senza gateway proprio.
    proxy = "proxy" in r.get("componenti", "").split()
    if proxy:
        try:
            w = ipaddress.IPv4Interface(r.get("ip_wan", ""))
        except ValueError:
            w = None
        if w is None or "/" not in r.get("ip_wan", "") or w.network.prefixlen > 30 or w.network.prefixlen < 8:
            return _("Indirizzo IP pubblico (WAN): scrivilo con la maschera, per esempio 203.0.113.10/29.")
        if w.ip in (w.network.network_address, w.network.broadcast_address):
            return _("Indirizzo IP pubblico (WAN): questo è l'indirizzo della rete, non di un server.")
        if w.network.overlaps(i.network):
            return _("Le reti locale (LAN) e pubblica (WAN) non possono sovrapporsi.")
    # Gateway: nessun vincolo sulla sottorete. Topologie diverse (per esempio un host che
    # instrada anche il blocco pubblico) usano un gateway fuori dalle reti della macchina;
    # chiediamo solo che sia un indirizzo valido e diverso dai propri.
    g = _ip(r["gateway"])
    if g is None or g in (i.ip,) or (proxy and g == w.ip):
        return _("Gateway: scrivi un indirizzo IP valido, per esempio 192.168.1.1.")
    dns = r["dns"].split()
    if not dns or any(_ip(d) is None for d in dns):
        return _("DNS: scrivi uno o più indirizzi IP, separati da spazi.")
    return rete_ipv6(r)


def rete_ipv6(r):
    """IPv6 statico, facoltativo: indirizzo e gateway insieme, o nessuno dei due."""
    ip6, gw6 = r.get("ip6", ""), r.get("gateway6", "")
    if not ip6 and not gw6:
        return ""
    if not ip6 or not gw6:
        return _("IPv6: scrivi sia l'indirizzo sia il gateway, oppure lascia vuoti tutti e due.")
    try:
        i = ipaddress.IPv6Interface(ip6)
    except ValueError:
        i = None
    if i is None or "/" not in ip6 or "%" in ip6 or i.network.prefixlen < 8:
        return _("Indirizzo IPv6: scrivilo con il prefisso, per esempio 2001:db8::29/64.")
    if i.ip.is_link_local or i.ip.is_multicast or i.ip.is_loopback or i.ip.is_unspecified:
        return _("Indirizzo IPv6: serve un indirizzo della tua rete, non uno riservato (fe80::, ff00::, ::1).")
    if i.network.prefixlen < 127 and i.ip == i.network.network_address:
        return _("Indirizzo IPv6: questo è l'indirizzo della rete, non di un server.")
    try:
        g = ipaddress.IPv6Address(gw6)
    except ValueError:
        g = None
    if g is None or "%" in gw6 or g == i.ip or not (g.is_link_local or g in i.network):
        return _("Gateway IPv6: un indirizzo della stessa rete o fe80::…, per esempio fe80::1.")
    return ""


COMPONENTI = ("school", "family", "proxy", "backup", "dashboard")


def componenti(r):
    """Cosa installa questa macchina. Scuola e Famiglia stanno insieme (server app, multi-istanza);
    Proxy e Backup vanno su una macchina dedicata, ciascuno da solo (ADR-0024, ADR-0036)."""
    c = r.get("componenti", "").split()
    if not c or any(x not in COMPONENTI for x in c):
        return _("Scegli almeno un componente da installare.")
    s = set(c)
    if "backup" in s and s != {"backup"}:
        return _("Il Backup va su una macchina dedicata: installalo da solo.")
    if "proxy" in s and s & {"school", "family"}:
        return _("Il Proxy va su una macchina dedicata: installalo da solo.")
    if "dashboard" in s and s != {"dashboard"}:
        return _("La Dashboard va su una macchina dedicata: installala da sola.")
    return ""


def _dominio(nome, valore):
    if not NOME.fullmatch(valore) or len(valore) > 253:
        return _("Dominio {nome}: scrivilo completo e in minuscolo, per esempio {nome}.example.org.").format(nome=nome)
    return ""


def sito(r):
    # Nome (FQDN) del server: usato per hostname, rete e certificato.
    if not NOME.fullmatch(r["sito"]) or len(r["sito"]) > 253:
        return _("Nome del server: scrivilo completo e in minuscolo, per esempio eduwisp.example.org.")
    if r["esposizione"] not in ("pubblico", "proxy", "interna"):
        return _("Scegli come si raggiunge il server.")
    if r["esposizione"] == "proxy" and (_ip(r["proxy"]) is None or r["proxy"] == r["ip"].split("/")[0]):
        return _("Reverse proxy: scrivi il suo indirizzo IP, diverso da quello di questo server.")
    c = set(r.get("componenti", "").split())
    if "school" in c and (e := _dominio("scuola", r.get("sito_scuola", ""))):
        return e
    if "family" in c and (e := _dominio("famiglia", r.get("sito_famiglia", ""))):
        return e
    if "school" in c and "family" in c and r.get("sito_scuola") == r.get("sito_famiglia"):
        return _("Scuola e Famiglia devono avere due domini diversi.")
    return ""


def parse_siti(testo):
    """Converte il testo del passo Server in lista di siti, una riga per sito:
    «nome indirizzo porta domini». I domini possono essere separati da spazi o da virgole:
    tutti i campi dopo la porta sono domini."""
    siti = []
    for riga in testo.split("\n"):
        parti = riga.split()
        if len(parti) < 4:
            continue
        nome, indirizzo, porta = parti[0], parti[1], parti[2]
        domini = [d for p in parti[3:] for d in p.split(",") if d]
        siti.append({"name": nome, "address": indirizzo,
                     "port": int(porta) if porta.isdecimal() else porta, "domains": domini})
    return siti


# Domini riservati agli esempi e alle prove (RFC 2606, RFC 6761): non sono mai un sito vero.
# Nel proxy un dominio così vuol dire che l'esempio non è stato sostituito.
RISERVATI = ("example.org", "example.com", "example.net", "example", "test", "invalid", "localhost")


def _riservato(dominio):
    return any(dominio == d or dominio.endswith("." + d) for d in RISERVATI)


def proxy_siti(r):
    """Siti pubblicati dal Proxy: ogni backend con nome, indirizzo, porta e domini (unici)."""
    if "proxy" not in r.get("componenti", "").split():
        return ""
    try:
        siti = json.loads(r.get("rp_sites", "") or "[]")
    except ValueError:
        return _("Siti del proxy: elenco non valido.")
    if not siti:
        return _("Proxy: aggiungi almeno un sito da pubblicare (nome, indirizzo, domini).")
    domini = []
    for s in siti:
        if not s.get("name") or _ip(s.get("address", "")) is None or not s.get("domains"):
            return _("Proxy: ogni sito vuole nome, indirizzo IP e almeno un dominio.")
        # Stessa regola del ruolo del proxy (eduwisp-proxy-gen.py): niente trattini nei nomi.
        if not re.fullmatch(r"[a-z0-9][a-z0-9_]{0,62}", str(s["name"])):
            return (_("Proxy: il nome del sito «{name}» può avere solo lettere minuscole, numeri e _ (per esempio demo_scuola).").format(name=s['name']))
        if not 1 <= int(s.get("port", 8443)) <= 65535:
            return _("Proxy: la porta di un sito non è valida.")
        if any(_riservato(d) for d in s["domains"]):
            return (_("Proxy: un dominio è un esempio (example.org, .test…): scrivi i domini veri "
                    "dei siti da pubblicare."))
        domini += s["domains"]
    if len(domini) != len(set(domini)):
        return _("Proxy: lo stesso dominio è su più siti.")
    return ""


def accesso(r):
    try:
        n = ipaddress.IPv4Network(r["amministrazione"])
    except ValueError:
        n = None
    if n is None or n.prefixlen < 8:
        return _("Rete di amministrazione: per esempio 192.168.1.0/24.")
    if not r["porta"].isdecimal() or not 1 <= int(r["porta"]) <= 65535 or int(r["porta"]) in (80, 443, 8443):
        return _("Porta SSH: un numero da 1 a 65535, diverso da 80, 443 e 8443.")
    return ""


def tang(r):
    """Apertura dei dati all'avvio: TPM di questo server, servizio Tang nella rete interna o a mano."""
    apertura = r.get("apertura", "tang" if r.get("tang", "").strip() else "mano")
    if apertura not in ("tpm", "tang", "mano"):
        return _("Apertura dei dati: scegli TPM, servizio Tang oppure a mano.")
    if apertura != "tang":
        return ""
    t = r.get("tang", "").strip()
    if not t:
        return _("Servizio Tang: scrivi http://IP:porta, per esempio http://192.168.1.28:7500, oppure scegli un altro modo.")
    m = re.fullmatch(r"http://([0-9.]+):([0-9]{1,5})", t)
    if not m or _ip(m[1]) is None or not 1 <= int(m[2]) <= 65535:
        return _("Servizio Tang: scrivi http://IP:porta, per esempio http://192.168.1.28:7500.")
    try:
        rete = ipaddress.IPv4Interface(r["ip"]).network
    except ValueError:
        return ""
    if ipaddress.IPv4Address(m[1]) not in rete:
        return _("Servizio Tang: deve stare nella stessa rete del server, che all'avvio non ha ancora il gateway.")
    return ""


def amministratore(r):
    if not EMAIL.fullmatch(r["email"]):
        return _("Email non valida.")
    if not re.fullmatch(r"[a-z][a-z0-9._-]{2,30}", r["utente"]):
        return _("Nome utente: da 3 a 31 caratteri, lettere minuscole, numeri, punto e trattini.")
    # Installazione automatica con la password di root scelta: ne arrivano solo le impronte.
    campi = [] if r.get("password_hash") else [("password", "EduWISP")]
    if not r.get("root_hash"):
        campi.append(("root", "root"))
    if r.get("password_hash") and not IMPRONTA_DJANGO.fullmatch(r["password_hash"]):
        return _("Impronta della password EduWISP: serve il formato pbkdf2_sha256$… di eduwisp-risposte.")
    for campo, nome in campi:
        if len(r[campo]) < 12:
            return _("Password di {nome}: almeno 12 caratteri.").format(nome=nome)
        if r[campo] != r[campo + "2"]:
            return _("Le due password di {nome} sono diverse.").format(nome=nome)
    if r.get("root_hash"):
        if not IMPRONTA_ROOT.fullmatch(r["root_hash"]):
            return _("Impronta della password di root: serve il formato crypt ($y$… o $6$…).")
        if not IMPRONTA_PANNELLO.fullmatch(r.get("pannello_hash", "")):
            return _("Impronta della password del pannello: serve il formato scrypt$… di eduwisp-risposte.")
        return ""
    if r.get("password_hash"):
        return ""
    if r["password"] == r["root"]:
        return _("Usa due password diverse per EduWISP e per root.")
    return ""


def certificato(r):
    """Come ottenere il certificato HTTPS dei server applicativi (Scuola/Famiglia) e della dashboard."""
    c = set(r.get("componenti", "").split())
    if not (c & {"school", "family", "dashboard"}):
        return ""
    m = r.get("tls_metodo", "autofirmato")
    if m not in METODI_TLS:
        return _("Scegli come ottenere il certificato HTTPS.")
    if m == "autofirmato":
        return ""
    if m == "carica":
        if "BEGIN CERTIFICATE" not in r.get("tls_cert", ""):
            return _("Certificato: incolla il certificato completo (catena, formato PEM).")
        if "PRIVATE KEY" not in r.get("tls_key", ""):
            return _("Chiave privata: incolla la chiave (formato PEM).")
        return ""
    if not EMAIL.fullmatch(r.get("acme_email", "")):
        return _("Let's Encrypt: scrivi un'email valida per gli avvisi di scadenza.")
    if m == "http01":
        if r.get("esposizione") == "proxy":
            return _("HTTP-01 non funziona dietro un reverse proxy: usa DNS-01 o carica un certificato.")
        if r.get("esposizione") == "interna":
            return _("HTTP-01 richiede che il server sia raggiungibile da Internet: usa DNS-01 o carica un certificato.")
        return ""
    # dns01
    if r.get("dns_provider", "") not in PROVIDER_DNS:
        return _("DNS-01: scegli il provider DNS.")
    if not r.get("dns_credenziali", "").strip():
        return _("DNS-01: incolla le credenziali del provider (vedi l'aiuto del campo).")
    return ""


def disco(r):
    return "" if r.get("disco", "").startswith("/dev/") else _("Scegli un disco.")


def rete_di(ip):
    """Rete di amministrazione proposta a partire dall'indirizzo del server."""
    try:
        return str(ipaddress.IPv4Interface(ip).network)
    except ValueError:
        return ""


# --- installazione automatica (ADR-0041) ---------------------------------------------------
IMPRONTA_ROOT = re.compile(r"\$(y|6)\$[A-Za-z0-9./$=_-]{20,200}")
IMPRONTA_DJANGO = re.compile(r"pbkdf2_sha256\$[0-9]{5,8}\$[A-Za-z0-9]{12,64}\$[A-Za-z0-9+/]{43}=")
IMPRONTA_PANNELLO = re.compile(r"scrypt\$[0-9]+\$[0-9]+\$[0-9]+\$[A-Za-z0-9+/=]{16,64}\$[A-Za-z0-9+/=]{40,64}")
TIPI_SSH = ("ssh-ed25519", "ssh-rsa", "ecdsa-sha2-nistp256", "ecdsa-sha2-nistp384", "ecdsa-sha2-nistp521")
VERSIONE_RISPOSTE = 1
# Campi testuali che il file può dare, come i campi delle pagine dell'installatore.
TESTI = ("componenti", "disco", "ip", "gateway", "dns", "ip6", "gateway6", "ip_wan", "sito", "esposizione",
         "proxy", "sito_scuola", "sito_famiglia", "amministrazione", "porta", "apertura", "tang", "email",
         "utente", "tastiera", "tls_metodo", "tls_cert", "tls_key", "acme_email", "dns_provider",
         "dns_credenziali", "root_hash", "pannello_hash", "password_hash")
LISTE = ("rp_sites", "bk_clients")
ALFABETO_PASSWORD = "abcdefghijkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def chiave_ssh(riga):
    """«tipo base64 commento» di una chiave pubblica valida, senza opzioni; None altrimenti."""
    p = str(riga).split()
    if len(p) >= 2 and p[0] in TIPI_SSH and re.fullmatch(r"[A-Za-z0-9+/]{40,}={0,3}", p[1]):
        return " ".join(p[:3])
    return None


def password_generata(lunghezza=24):
    return "".join(secrets.choice(ALFABETO_PASSWORD) for _ in range(lunghezza))


def automatiche(dati, dischi=()):
    """Risposte del file (ADR-0041) → (risposte come le pagine dell'installatore, errore o "").

    Le password che il file non porta (mai in chiaro) si generano qui; con l'impronta di root
    il campo di root resta vuoto e il motore usa l'impronta."""
    if not isinstance(dati, dict) or dati.get("eduwisp") != VERSIONE_RISPOSTE:
        return {}, _('File di risposte: manca «"eduwisp": {VERSIONE_RISPOSTE}» (versione del formato).').format(VERSIONE_RISPOSTE=VERSIONE_RISPOSTE)
    sconosciuti = sorted(set(dati) - set(TESTI) - set(LISTE) - {"eduwisp", "cancella_disco", "chiavi_ssh", "demo"})
    if sconosciuti:
        return {}, _("File di risposte: campi sconosciuti: ") + ", ".join(sconosciuti) + "."
    r = {"tastiera": "it", "dns": "9.9.9.9 1.1.1.1", "esposizione": "interna", "apertura": "tpm",
         "tang": "", "utente": "admin", "tls_metodo": "autofirmato", "porta": "22", "proxy": ""}
    for k in TESTI:
        if k in dati:
            v = dati[k]
            r[k] = " ".join(map(str, v)) if isinstance(v, list) else str(v)
    for k in LISTE:
        if k in dati:
            if not isinstance(dati[k], list):
                return {}, _("File di risposte: «{k}» deve essere un elenco.").format(k=k)
            r[k] = json.dumps(dati[k])
    r["demo"] = "sì" if dati.get("demo") else ""
    for k in ("ip", "gateway", "sito", "email"):
        r.setdefault(k, "")
    if dati.get("cancella_disco") is not True:
        return r, _("File di risposte: manca «\"cancella_disco\": true», la conferma che il disco si può cancellare.")
    chiavi = dati.get("chiavi_ssh") or []
    valide = [c for c in map(chiave_ssh, chiavi if isinstance(chiavi, list) else [chiavi]) if c]
    if not valide or len(valide) != len(chiavi if isinstance(chiavi, list) else [chiavi]):
        return r, _("File di risposte: «chiavi_ssh» vuole una o più chiavi SSH pubbliche valide.")
    r["chiavi_ssh"] = valide
    if r.get("disco", "auto") == "auto":
        if len(dischi) != 1:
            return r, _("File di risposte: ci sono {len_dischi} dischi adatti, scrivi in «disco» quale usare.").format(len_dischi=len(dischi))
        r["disco"] = dischi[0]
    if "amministrazione" not in dati:
        r["amministrazione"] = rete_di(r.get("ip", ""))
    r["password"] = r["password2"] = "" if r.get("password_hash") else password_generata()
    r["root"] = r["root2"] = "" if r.get("root_hash") else password_generata()
    r["automatica"] = "sì"
    for controllo in (componenti, disco, rete, sito, accesso, tang, amministratore, proxy_siti, certificato):
        errore = controllo(r)
        if errore:
            return r, _("File di risposte: ") + errore
    return r, ""

