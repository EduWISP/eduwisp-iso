# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Michele Salerno e i contributori di EduWISP
"""ISO 9660 minima, in Python puro (Linux, Windows, Mac): un volume con etichetta e pochi file
piccoli nella radice. Basta per la chiavetta delle risposte; Linux la monta e mostra i nomi in
minuscolo (eduwisp.json)."""

import struct
import time

SETTORE = 2048


def _ambo16(n):
    return struct.pack("<H", n) + struct.pack(">H", n)


def _ambo32(n):
    return struct.pack("<I", n) + struct.pack(">I", n)


def _data_record(t):
    return bytes([t.tm_year - 1900, t.tm_mon, t.tm_mday, t.tm_hour, t.tm_min, t.tm_sec, 0])


def _data_volume(t):
    return time.strftime("%Y%m%d%H%M%S", t).encode() + b"00" + b"\x00"


def _record(nome, settore, lunghezza, cartella, t):
    corpo = (_ambo32(settore) + _ambo32(lunghezza) + _data_record(t) + bytes([2 if cartella else 0, 0, 0])
             + _ambo16(1) + bytes([len(nome)]) + nome)
    if len(nome) % 2 == 0:
        corpo += b"\x00"
    lung = 2 + len(corpo)
    return bytes([lung, 0]) + corpo


def _testo(s, n):
    return s.encode("ascii").ljust(n, b" ")[:n]


def crea(etichetta, file):
    """Immagine ISO 9660 (bytes). file: {nome: contenuto bytes}; nomi corti, lettere e numeri."""
    t = time.gmtime()
    nomi = sorted(file)
    # Settori: 0-15 sistema, 16 descrittore primario, 17 terminatore, 18 tabella L, 19 tabella M,
    # 20 radice, poi i file.
    radice = 20
    posizioni, prossimo = {}, 21
    for n in nomi:
        posizioni[n] = prossimo
        prossimo += max(1, -(-len(file[n]) // SETTORE))
    totale = prossimo
    voci = _record(b"\x00", radice, SETTORE, True, t) + _record(b"\x01", radice, SETTORE, True, t)
    for n in nomi:
        voci += _record((n.upper() + ";1").encode("ascii"), posizioni[n], len(file[n]), False, t)
    assert len(voci) <= SETTORE, "troppi file per una sola cartella radice"
    tabella_l = bytes([1, 0]) + struct.pack("<I", radice) + struct.pack("<H", 1) + b"\x00\x00"
    tabella_m = bytes([1, 0]) + struct.pack(">I", radice) + struct.pack(">H", 1) + b"\x00\x00"
    pvd = (bytes([1]) + b"CD001" + bytes([1, 0]) + _testo("", 32) + _testo(etichetta.upper(), 32) + bytes(8)
           + _ambo32(totale) + bytes(32) + _ambo16(1) + _ambo16(1) + _ambo16(SETTORE)
           + _ambo32(len(tabella_l)) + struct.pack("<I", 18) + struct.pack("<I", 0)
           + struct.pack(">I", 19) + struct.pack(">I", 0)
           + _record(b"\x00", radice, SETTORE, True, t)
           + _testo("", 128) + _testo("EDUWISP", 128) + _testo("EDUWISP-RISPOSTE", 128) + _testo("", 128)
           + _testo("", 37) + _testo("", 37) + _testo("", 37)
           + _data_volume(t) * 2 + (b"0" * 16 + b"\x00") * 2 + bytes([1, 0]))
    pvd = pvd.ljust(SETTORE, b"\x00")
    fine = (bytes([255]) + b"CD001" + bytes([1])).ljust(SETTORE, b"\x00")
    immagine = bytearray(SETTORE * totale)
    immagine[16 * SETTORE:17 * SETTORE] = pvd
    immagine[17 * SETTORE:18 * SETTORE] = fine
    immagine[18 * SETTORE:18 * SETTORE + len(tabella_l)] = tabella_l
    immagine[19 * SETTORE:19 * SETTORE + len(tabella_m)] = tabella_m
    immagine[radice * SETTORE:radice * SETTORE + len(voci)] = voci
    for n in nomi:
        immagine[posizioni[n] * SETTORE:posizioni[n] * SETTORE + len(file[n])] = file[n]
    return bytes(immagine)
