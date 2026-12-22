# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Michele Salerno e i contributori di EduWISP
"""Impronta crypt SHA-512 ($6$…, quella di /etc/shadow) in Python puro: serve su Windows e Mac,
dove openssl o mkpasswd non ci sono. Algoritmo di Ulrich Drepper, «Unix crypt using SHA-256 and
SHA-512»."""

import hashlib
import secrets

ALFABETO = "./0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
ORDINE = [(0, 21, 42), (22, 43, 1), (44, 2, 23), (3, 24, 45), (25, 46, 4), (47, 5, 26), (6, 27, 48),
          (28, 49, 7), (50, 8, 29), (9, 30, 51), (31, 52, 10), (53, 11, 32), (12, 33, 54), (34, 55, 13),
          (56, 14, 35), (15, 36, 57), (37, 58, 16), (59, 17, 38), (18, 39, 60), (40, 61, 19), (62, 20, 41)]


def _b64(b2, b1, b0, n):
    w = (b2 << 16) | (b1 << 8) | b0
    out = ""
    for _ in range(n):
        out += ALFABETO[w & 0x3F]
        w >>= 6
    return out


def impronta(password, sale=None, giri=5000):
    p = password.encode()
    sale = (sale or "".join(secrets.choice(ALFABETO) for _ in range(16)))[:16]
    s = sale.encode()
    b = hashlib.sha512(p + s + p).digest()
    a = hashlib.sha512()
    a.update(p + s)
    n = len(p)
    while n > 64:
        a.update(b)
        n -= 64
    a.update(b[:n])
    n = len(p)
    while n:
        a.update(b if n & 1 else p)
        n >>= 1
    a = a.digest()
    dp = hashlib.sha512(p * len(p)).digest()
    pp = (dp * (len(p) // 64 + 1))[:len(p)]
    ds = hashlib.sha512(s * (16 + a[0])).digest()
    ss = (ds * (len(s) // 64 + 1))[:len(s)]
    c = a
    for i in range(giri):
        h = hashlib.sha512()
        h.update(pp if i & 1 else c)
        if i % 3:
            h.update(ss)
        if i % 7:
            h.update(pp)
        h.update(c if i & 1 else pp)
        c = h.digest()
    codice = "".join(_b64(c[x], c[y], c[z], 4) for x, y, z in ORDINE) + _b64(0, 0, c[63], 2)
    prefisso = "$6$" if giri == 5000 else f"$6$rounds={giri}$"
    return f"{prefisso}{sale}${codice}"
