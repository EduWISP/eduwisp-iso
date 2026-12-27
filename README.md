<p align="center"><img src="https://raw.githubusercontent.com/EduWISP/.github/main/branding/eduwisp-mark.svg" alt="EduWISP" height="72"></p>

# eduwisp-iso

**ISO unica di installazione di EduWISP** · *Unified server installation ISO*

Immagine avviabile con un installatore grafico guidato: scegli i componenti (Scuola e/o Famiglia, Proxy, Backup), cifra i dati e installa il server EduWISP su Debian 13.

> 🧪 **Versione beta, non per la produzione.** Solo dati di esempio, mai dati veri di minori.

🇬🇧 *Bootable image with a guided graphical installer: pick the components (School and/or Family, Proxy, Backup), encrypt the disk and install an EduWISP server on Debian 13. **Beta, not for production: example data only.** The installer is in Italian for now.*

## Installare / Install

Requisiti: PC o VM a 64 bit, 2 CPU, 4 GB di RAM, **un solo disco** da 40 GB (minimo 20), Internet. In una VM servono backup, per esempio con Proxmox Backup Server; su hardware serve almeno un RAID 1. BIOS o UEFI, anche con **Secure Boot** attivo.

1. Scarica dalle [release](https://github.com/EduWISP/eduwisp-iso/releases) la ISO e il file `.asc`, poi verifica la **firma di EduWISP**:
   ```bash
   gpg --import chiave-rilasci.asc      # da questo repository
   gpg --verify eduwisp-*.iso.asc eduwisp-*.iso
   ```
   Impronta della chiave: `4581 2A28 3534 41A7 D49E  637B E7FE 0850 F550 CB95`. La firma si mette a mano, dopo aver provato la ISO: la CI non ha la chiave.
2. Avvia dalla ISO e rispondi: **componenti** da installare, disco, rete (a mano, con IPv6 statico facoltativo), domini dei server scelti, IP pubblico o reverse proxy, rete di amministrazione, porta SSH, apertura dei dati, amministratore. Scuola e Famiglia stanno insieme sulla stessa macchina; Proxy e Backup vanno ognuno su una macchina dedicata.
3. **Scrivi il codice dei dati e conservalo fuori dal server:** serve quando l'apertura automatica non funziona.
4. Togli la ISO e riavvia. Il primo avvio installa tutto da solo in circa 10 minuti.

**Avvio e dati:** il sistema non è cifrato e si avvia sempre da solo. `/var` e `/home` stanno in partizioni separate, così se si riempiono il sistema resta in piedi. I dati delle famiglie (database, chiavi, certificato, log) stanno in una partizione cifrata (LUKS2). All'avvio si aprono in uno di questi modi, scelto nell'installatore:

| Modo | Come | Limiti |
|---|---|---|
| **TPM** (predefinito se c'è un TPM 2.0) | La chiave è legata al TPM di questo server; con UEFI anche allo stato di Secure Boot (PCR 7) | Protegge il disco portato via o copiato da solo, non il server intero. In una VM lo stato del TPM sta sull'host (su Proxmox: *TPM State* v2.0) |
| **Tang** | Un servizio [Tang](https://github.com/latchset/tang) su un'altra macchina della rete interna, mai su una esposta a Internet | Serve un'altra macchina accesa |
| **A mano** | `eduwisp-data` con il codice, anche via SSH | Un intervento a ogni avvio |

Se l'apertura automatica non riesce, i servizi di EduWISP non partono e i dati restano chiusi finché non scrivi `eduwisp-data` con il codice. Si cambia modo con `eduwisp-data collega tpm`, `eduwisp-data collega http://IP:porta` o `eduwisp-data scollega`. Chi amministra l'host mentre la VM è accesa può comunque arrivare ai dati.

Con i dati chiusi le cartelle dove si montano sono **immutabili** (`chattr +i`): nessun servizio, nemmeno partito per errore, può scriverci dati in chiaro.

**Pannello web di gestione** ([ADR-0033](https://github.com/EduWISP/docs/blob/main/docs/decisioni/0033-pannello-web-di-gestione.md)): `https://IP:9443`, raggiungibile **solo dalla rete di amministrazione** (firewall più controllo nel programma). Per ora è in sola lettura: dati cifrati, sistema, dischi, backup, certificato, aggiornamenti e servizi. Si entra con l'utente `admin` e la password di root scelta nell'installatore: resta quella, nessun cambio forzato. La verifica in due passaggi (app di autenticazione, TOTP) è **facoltativa** e si attiva quando vuoi dalla scheda **Sicurezza**. Altri utenti: `eduwisp-management utente aggiungi NOME`. L'impronta del certificato del pannello compare sulla console.

**Per chi amministra:** all'accesso compaiono il logo, il riepilogo del server (nome, IP, disco di sistema e disco dei dati) e lo stato dei dati. Ci sono prompt colorato (root in rosso), cronologia lunga con data e ora, vim, screen, htop, strumenti di rete e `up2date` per aggiornare tutto. Nessun compilatore o strumento di sviluppo. I file stanno in [`administration/`](administration).

Il certificato iniziale è autofirmato: il browser avvisa e **le app non si collegano** finché non ne metti uno valido in `/etc/ssl/eduwisp/` (`sito.pem` e `sito.key`).

## Primo accesso / First login

Entro **24 ore**, da un PC della rete di amministrazione: `ssh root@IP`, con la password di root scelta nell'installatore. Confronta l'impronta con quella sulla console. Parte `eduwisp-start-config`, che non dà una shell finché non hai:

1. scelto una nuova password di root;
2. aggiunto la tua chiave SSH pubblica (incollata, oppure `github:UTENTE`);
3. **provato la chiave** da una seconda finestra.

Poi SSH accetta solo la chiave. Tempo scaduto? Dalla console, come root: `eduwisp-start-config riapri`. Non esiste una password uguale per tutti i server.

🇬🇧 *Within 24 hours, from the admin network, log in with the root password chosen in the installer. A mandatory script makes you change it, add and test your SSH key, then turns password login off. There is no shared default password.*

## Installazione automatica / Unattended install

La prima cosa che fa l'installatore è cercare una **chiavetta delle risposte**: un volume con etichetta `EDUWISPDATA` (o `CIDATA`) con dentro `eduwisp.json` ([ADR-0041](https://github.com/EduWISP/docs/blob/main/docs/decisioni/0041-installazione-automatica.md)). Se lo trova ed è valido, mostra il riepilogo per 30 secondi (**Esc** per annullare e proseguire a mano) e installa senza domande. Se il file non va bene, si apre l'installatore di sempre con l'errore e i campi già compilati.

- **Multipiattaforma:** lo strumento è in Python puro e funziona uguale su **Linux, Windows e Mac**: serve solo Python 3. Su Windows: `py risposte\eduwisp-risposte.py …`.
- **Le domande:** `risposte/eduwisp-risposte.py crea eduwisp.json risposte.iso` chiede da terminale i valori comuni, le **password** (le stesse per tutte le macchine: non si vedono e nel file finiscono solo le impronte) e le macchine una per una. Alla fine crea la ISO. Se `eduwisp.json` c'è già, ripropone i suoi valori: basta Invio. Di solito c'è un solo amministratore, che usa sempre la stessa chiavetta.
- **Macchina fisica:** una chiavetta USB qualsiasi, FAT o exFAT, montata sul tuo PC: `risposte/eduwisp-risposte.py chiavetta eduwisp.json E:\` (su Mac `/Volumes/…`, su Linux `/media/…`). Lo strumento ci copia le risposte e le dà l'etichetta `EDUWISPDATA`; se non ci riesce, ti dice come rinominarla. Così la chiavetta resta scrivibile e riceve le credenziali cifrate. In alternativa si scrive la ISO sulla chiavetta con balenaEtcher, Rufus o `dd`, ma resta in sola lettura.
- **VM (Proxmox o altro):** una piccola ISO, `risposte/eduwisp-risposte.py iso RISPOSTE.json risposte.iso`, nel secondo lettore CD.

**Una sola chiavetta per tutte le macchine:** in `macchine` ognuna ha le sue risposte e il `mac` di una sua scheda di rete, mentre `comune` vale per tutte (vedi [`esempio-tutte.json`](risposte/esempio-tutte.json)). L'installatore prende le risposte della macchina con un suo MAC. Se nessuna corrisponde, si apre l'installatore guidato.

Il file ha gli stessi campi delle pagine dell'installatore (vedi gli esempi in [`risposte/`](risposte)), più due obbligatori: `"cancella_disco": true` e `chiavi_ssh`, le tue chiavi pubbliche. **Non contiene mai password in chiaro:**

- con `"root_password": "chiedi"`, `eduwisp-risposte` chiede la password di root senza mostrarla e scrive solo le impronte (root e pannello di gestione);
- senza, la password di root la genera l'installatore, come sempre quella dell'amministratore EduWISP.

Si entra subito con la chiave (`ssh -p PORTA root@IP`), senza la procedura del primo accesso. Il file delle credenziali prende il nome dal tipo di installazione: `EDUWISP-CREDENZIALI-backup.txt`, `-proxy`, `-scuola-famiglia`… Codice dei dati e password sono in `/root/EDUWISP-CREDENZIALI-<tipo>.txt`, dentro la parte cifrata. Cifrati per le tue chiavi SSH ed25519 o RSA, sono anche in `/root/EDUWISP-CREDENZIALI-<tipo>.age` e, se la chiavetta è scrivibile (quella fatta con `eduwisp-risposte.py chiavetta`, non una ISO), anche sulla chiavetta come `EDUWISP-CREDENZIALI-<tipo>-<server>.age`. Si leggono con `age -d -i ~/.ssh/CHIAVE FILE.age`. Sulla chiavetta finisce solo la copia cifrata. Se nessuna chiave va bene per `age`, alla fine il codice compare a schermo come nell'installazione guidata.

Nell'esempio del proxy i domini `example.org` vanno sostituiti: il controllo rifiuta di pubblicare domini d'esempio.

🇬🇧 *The installer first looks for an answers volume labelled `EDUWISPDATA` (or `CIDATA`) holding `eduwisp.json`, which may describe several machines, each picked by the MAC address of one of its network cards: a USB stick, or a small ISO in a VM's second CD drive, both made with `risposte/eduwisp-risposte.py`. It shows the summary for 30 seconds (Esc to cancel), then installs unattended. The file never holds cleartext passwords (only hashes, or generated ones); you log in with your SSH key, and the data code is encrypted for your SSH keys in `/root/EDUWISP-CREDENZIALI.age`.*

## Costruire / Build

```bash
sudo apt install mmdebstrap squashfs-tools grub-pc-bin grub-common xorriso mtools dosfstools git
git clone https://github.com/EduWISP/ansible-eduwisp
git clone https://github.com/EduWISP/ansible-eduwisp-proxy
git clone https://github.com/EduWISP/ansible-eduwisp-backup
sudo PROXY_ROLE=ansible-eduwisp-proxy PROXY_COMMIT="$(cat ROLE_PROXY)" \
     BACKUP_ROLE=ansible-eduwisp-backup BACKUP_COMMIT="$(cat ROLE_BACKUP)" \
     ./build.sh ansible-eduwisp "$(cat ROLE)"
```

I pacchetti arrivano da Debian e apt ne verifica le firme. `ROLE`, `ROLE_PROXY` e `ROLE_BACKUP` fissano i commit dei ruoli [`ansible-eduwisp`](https://github.com/EduWISP/ansible-eduwisp), [`ansible-eduwisp-proxy`](https://github.com/EduWISP/ansible-eduwisp-proxy) e [`ansible-eduwisp-backup`](https://github.com/EduWISP/ansible-eduwisp-backup).

## Com'è fatta / Layout

| Percorso | Contenuto |
|---|---|
| `eduwisp-installer/interface.py` | Schermate (GTK 3) |
| `eduwisp-installer/answers.py` | Controllo delle risposte, con test |
| `management/` | Pannello web di gestione (ADR-0033): un solo file Python, senza dipendenze esterne |
| `administration/` | Logo e riepilogo all'accesso, prompt, vim, screen, `up2date` |
| `eduwisp-installer/engine.py` | Partizioni, dati cifrati (LUKS2) con apertura dal TPM o da Tang, copia del sistema, avvio. Si rifiuta di partire fuori dalla ISO |
| `first-boot/install.yml` | Esegue i ruoli dei componenti scelti; `configure.sh` distrugge le risposte e prepara il primo accesso (`eduwisp-start-config`) |

## Licenza / License

**AGPL-3.0-or-later**, con termini aggiuntivi (sezione 7): vedi [LICENSE](LICENSE) e [NOTICE.md](NOTICE.md). I contributi richiedono il DCO (`git commit -s`).
