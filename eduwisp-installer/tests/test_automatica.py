# SPDX-License-Identifier: AGPL-3.0-or-later
"""Installazione automatica (ADR-0041): lettura, controllo e preparazione delle risposte."""
import base64
import hashlib
import importlib.machinery
import importlib.util
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import answers as R  # noqa: E402
import automatica as A  # noqa: E402

QUI = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHIAVE = "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIEsempioEsempioEsempioEsempioEsempio0000 admin@example"
BASE = dict(eduwisp=1, cancella_disco=True, componenti="backup", ip="192.168.1.29/24", gateway="192.168.1.1",
            sito="backup.example.org", porta="2400", email="admin@example.org", chiavi_ssh=[CHIAVE])


def strumento():
    percorso = os.path.join(QUI, "risposte", "eduwisp-risposte.py")
    loader = importlib.machinery.SourceFileLoader("eduwisp_risposte", percorso)
    spec = importlib.util.spec_from_loader("eduwisp_risposte", loader)
    m = importlib.util.module_from_spec(spec)
    loader.exec_module(m)
    return m


def test_risposte_valide_generano_le_password():
    r, errore = R.automatiche(BASE, ["/dev/sda"])
    assert errore == ""
    assert r["disco"] == "/dev/sda" and r["automatica"] == "sì"
    assert r["amministrazione"] == "192.168.1.0/24"
    assert len(r["password"]) == 24 and len(r["root"]) == 24 and r["password"] != r["root"]
    assert r["chiavi_ssh"] == [CHIAVE]


def test_senza_conferma_il_disco_non_si_cancella():
    _, errore = R.automatiche({k: v for k, v in BASE.items() if k != "cancella_disco"}, ["/dev/sda"])
    assert "cancella_disco" in errore
    _, errore = R.automatiche(dict(BASE, cancella_disco="sì"), ["/dev/sda"])
    assert "cancella_disco" in errore


def test_versione_e_campi_sconosciuti():
    assert "versione" in R.automatiche(dict(BASE, eduwisp=2), ["/dev/sda"])[1]
    assert "password" in R.automatiche(dict(BASE, password="in-chiaro-no-123"), ["/dev/sda"])[1]


def test_chiavi_ssh_obbligatorie_e_valide():
    assert "chiavi_ssh" in R.automatiche(dict(BASE, chiavi_ssh=[]), ["/dev/sda"])[1]
    assert "chiavi_ssh" in R.automatiche(dict(BASE, chiavi_ssh=["no-chiave"]), ["/dev/sda"])[1]
    # Opzioni davanti alla chiave (command=…) non sono ammesse.
    assert "chiavi_ssh" in R.automatiche(dict(BASE, chiavi_ssh=['command="x" ' + CHIAVE]), ["/dev/sda"])[1]


def test_disco_automatico_solo_se_unico():
    assert "dischi" in R.automatiche(BASE, [])[1]
    assert "dischi" in R.automatiche(BASE, ["/dev/sda", "/dev/sdb"])[1]
    r, errore = R.automatiche(dict(BASE, disco="/dev/sdb"), ["/dev/sda", "/dev/sdb"])
    assert errore == "" and r["disco"] == "/dev/sdb"


def test_impronte_al_posto_della_password_di_root():
    s = strumento()
    root = s.impronta_root("una-password-lunga")
    pannello = s.impronta_pannello("una-password-lunga")
    r, errore = R.automatiche(dict(BASE, root_hash=root, pannello_hash=pannello), ["/dev/sda"])
    assert errore == "" and r["root"] == "" and r["root_hash"] == root
    assert "pannello" in R.automatiche(dict(BASE, root_hash=root), ["/dev/sda"])[1]
    assert "crypt" in R.automatiche(dict(BASE, root_hash="in-chiaro", pannello_hash=pannello), ["/dev/sda"])[1]


def test_impronta_del_pannello_uguale_a_quella_del_pannello():
    sys.path.insert(0, os.path.join(QUI, "management"))
    import eduwisp_management as M
    impronta = strumento().impronta_pannello("una-password-lunga")
    assert M.password_giusta("una-password-lunga", impronta)
    assert not M.password_giusta("un-altra-password", impronta)
    assert M.IMPRONTA.fullmatch(impronta) and R.IMPRONTA_PANNELLO.fullmatch(impronta)
    _, n, r, p, sale, h = impronta.split("$")
    assert base64.b64decode(h) == hashlib.scrypt(b"una-password-lunga", salt=base64.b64decode(sale),
                                                n=int(n), r=int(r), p=int(p), maxmem=64 * 1024 * 1024, dklen=32)


def test_strumento_rifiuta_password_in_chiaro(tmp_path):
    f = tmp_path / "r.json"
    f.write_text(json.dumps(dict(BASE, root="in-chiaro-123456")))
    try:
        strumento().carica(str(f))
    except SystemExit as e:
        assert "in chiaro" in str(e)
    else:
        raise AssertionError("doveva rifiutare")


def test_file_dal_volume(tmp_path):
    assert A.da_cartella(str(tmp_path)) == (None, "")
    (tmp_path / "user-data").write_text("#cloud-config\n" + json.dumps(BASE))
    assert A.da_cartella(str(tmp_path)) == (BASE, "user-data")
    (tmp_path / "eduwisp.json").write_text(json.dumps(dict(BASE, sito="altro.example.org")))
    assert A.da_cartella(str(tmp_path))[0]["sito"] == "altro.example.org"
    (tmp_path / "eduwisp.json").write_text("{ rotto")
    try:
        A.da_cartella(str(tmp_path))
    except ValueError as e:
        assert "JSON" in str(e)
    else:
        raise AssertionError("doveva segnalare il JSON rotto")


def test_user_data_non_json_si_ignora(tmp_path):
    (tmp_path / "user-data").write_text("#cloud-config\nusers:\n  - name: x\n")
    assert A.da_cartella(str(tmp_path)) == (None, "")


def test_volumi_per_etichetta(monkeypatch):
    class Uscita:
        stdout = "/dev/sr0 EDUWISP\n/dev/sr1 cidata\n/dev/sdb1 EDUWISPDATA\n/dev/sda1\n"
    monkeypatch.setattr(A.subprocess, "run", lambda *a, **k: Uscita())
    assert A.volumi() == ["/dev/sr1", "/dev/sdb1"]


def test_riassunto_dice_della_chiave():
    r, _ = R.automatiche(BASE, ["/dev/sda"])
    t = R.riassunto(r)
    assert "Backup" in t and "/dev/sda" in t and "chiave" in t


def test_credenziali_cifrate_per_le_chiavi_ssh(tmp_path, monkeypatch):
    import shutil
    import subprocess

    import pytest
    if not shutil.which("age") or not shutil.which("ssh-keygen"):
        pytest.skip("servono age e ssh-keygen")
    import engine as E
    subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(tmp_path / "k")], check=True)
    pubblica = (tmp_path / "k.pub").read_text().strip()
    (tmp_path / "root").mkdir()
    monkeypatch.setattr(E, "T", str(tmp_path))
    r, _ = R.automatiche(dict(BASE, chiavi_ssh=[pubblica]), ["/dev/sda"])
    testo = E.credenziali(r, "abcde-fghjk-mnpqr-stuvw-xyz23")
    assert r["root"] in testo and "abcde-fghjk" in testo
    assert R.nome_credenziali(r) == "EDUWISP-CREDENZIALI-backup"
    assert R.nome_credenziali({"componenti": "school family"}) == "EDUWISP-CREDENZIALI-scuola-famiglia"
    assert E.cifra_per_chiavi(testo, r["chiavi_ssh"], "/root/EDUWISP-CREDENZIALI-backup.age")
    file_age = tmp_path / "root" / "EDUWISP-CREDENZIALI-backup.age"
    cifrato = file_age.read_bytes()
    assert b"abcde" not in cifrato and oct(file_age.stat().st_mode)[-3:] == "600"
    chiaro = subprocess.run(["age", "-d", "-i", str(tmp_path / "k")], input=cifrato, capture_output=True, check=True).stdout
    assert chiaro.decode() == testo
    # Nessuna chiave adatta ad age (solo ECDSA): niente copia, il codice si ricopia a mano.
    assert not E.cifra_per_chiavi(testo, ["ecdsa-sha2-nistp256 " + "A" * 60], "/root/x.age")


TUTTE = {"eduwisp": 1, "comune": {k: v for k, v in BASE.items() if k not in ("eduwisp", "ip", "sito")},
         "macchine": {"uno": {"mac": "BC:24:11:00:00:01", "ip": "192.168.1.29/24", "sito": "uno.example.org"},
                      "due": {"mac": ["bc:24:11:00:00:02", "bc:24:11:00:00:03"], "ip": "192.168.1.30/24",
                              "sito": "due.example.org"}}}


def test_una_chiavetta_per_piu_macchine_per_mac():
    d, nome, errore = A.scegli(TUTTE, {"bc:24:11:00:00:01", "52:54:00:aa:bb:cc"})
    assert errore == "" and nome == "uno" and d["ip"] == "192.168.1.29/24" and "mac" not in d
    assert R.automatiche(d, ["/dev/sda"])[1] == ""
    d, nome, _ = A.scegli(TUTTE, {"BC:24:11:00:00:03"})
    assert nome == "due" and d["sito"] == "due.example.org" and d["componenti"] == "backup"


def test_nessuna_macchina_o_piu_di_una():
    assert "nessuna macchina" in A.scegli(TUTTE, {"52:54:00:aa:bb:cc"})[2]
    assert "più macchine" in A.scegli(TUTTE, {"bc:24:11:00:00:01", "bc:24:11:00:00:02"})[2]
    # Un file per una sola macchina, senza «macchine», resta com'è.
    assert A.scegli(BASE, set()) == (BASE, "", "")


def test_strumento_controlla_tutte_le_macchine(capsys):
    strumento().controlla(TUTTE)
    assert "=== uno" in capsys.readouterr().out
    doppio = json.loads(json.dumps(TUTTE))
    doppio["macchine"]["due"]["mac"] = "bc:24:11:00:00:01"
    try:
        strumento().controlla(doppio)
    except SystemExit as e:
        assert "sia di" in str(e)
    else:
        raise AssertionError("doveva rifiutare il MAC doppio")


def test_impronta_django_valida():
    s = strumento()
    h = s.impronta_django("una-password-lunga", sale="salesalesalesale12345", iterazioni=10000)
    assert R.IMPRONTA_DJANGO.fullmatch(h)
    _, it, sale, dk = h.split("$")
    assert base64.b64decode(dk) == hashlib.pbkdf2_hmac("sha256", b"una-password-lunga", sale.encode(), int(it), 32)
    r, errore = R.automatiche(dict(BASE, password_hash=h), ["/dev/sda"])
    assert errore == "" and r["password"] == "" and r["password_hash"] == h
    assert "password EduWISP delle risposte" in "\n".join(R.accessi(dict(r, componenti="school", sito_scuola="s.example.org")))
    assert "pbkdf2" in R.automatiche(dict(BASE, password_hash="pbkdf2_sha256$1$x$y"), ["/dev/sda"])[1]


def test_protezione_dal_giro_infinito():
    i = A.impronta(BASE)
    assert i == A.impronta(dict(reversed(list(BASE.items()))))
    assert A.appena_installata(A.segno(i, 1000), i, adesso=1000 + 3600)
    assert not A.appena_installata(A.segno(i, 1000), i, adesso=1000 + 13 * 3600)
    assert not A.appena_installata(A.segno("altra", 1000), i, adesso=1100)
    assert not A.appena_installata("", i) and not A.appena_installata("rotto", i)


def test_impronta_root_in_python_come_glibc():
    sys.path.insert(0, os.path.join(QUI, "risposte"))
    import sha512crypt
    # Esempio della specifica di Drepper, «Unix crypt using SHA-256 and SHA-512».
    assert sha512crypt.impronta("Hello world!", "saltstring") == (
        "$6$saltstring$svn8UoSVapNtMuq1ukKS4tPQd8iKwSMHWjl/O817G3uBnIFNjnQJu"
        "esI68u4OTLiBFdcbYEdFCoEOfaS35inz1")
    assert sha512crypt.impronta("Hello world!", "saltstringsaltstring", 10000) == (
        "$6$rounds=10000$saltstringsaltst$OW1/O6BYHV6BcXZu8QVeXbDWra3Oeqh0sb"
        "HbbMCVNSnCM/UrjmM0Dp8vOuZeHBy/YTBmSK6H9qs/y3RnOaw5v.")
    assert R.IMPRONTA_ROOT.fullmatch(strumento().impronta_root("una-password-lunga"))


def test_iso_delle_risposte_in_python():
    sys.path.insert(0, os.path.join(QUI, "risposte"))
    import iso9660
    contenuto = json.dumps(BASE).encode()
    img = iso9660.crea("EDUWISPDATA", {"eduwisp.json": contenuto})
    assert len(img) % 2048 == 0
    pvd = img[16 * 2048:17 * 2048]
    assert pvd[1:6] == b"CD001" and pvd[40:72].rstrip() == b"EDUWISPDATA"
    assert img[17 * 2048] == 255
    radice = img[20 * 2048:21 * 2048]
    assert b"EDUWISP.JSON;1" in radice
    assert contenuto in img


def test_modo_reinstalla_solo_con_la_parola_intera():
    m = A
    assert m.modo_reinstalla("BOOT_IMAGE=/live/vmlinuz boot=live eduwisp.installer eduwisp.reinstalla toram")
    assert not m.modo_reinstalla("boot=live eduwisp.installer")
    assert not m.modo_reinstalla("boot=live eduwisp.reinstallaX")


def test_risposte_della_reinstallazione_dalla_cartella(tmp_path):
    (tmp_path / A.CARTELLA_REINSTALLA).mkdir()
    (tmp_path / A.CARTELLA_REINSTALLA / "eduwisp.json").write_text(json.dumps(BASE))
    dati, nome = A.da_cartella(str(tmp_path / A.CARTELLA_REINSTALLA))
    assert nome == "eduwisp.json" and dati["sito"] == "backup.example.org"
