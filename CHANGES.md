# Changelog — eduwisp-iso

## Non rilasciato / Unreleased

- In inglese anche gli esiti di certificato e proxy nel pannello (i worker passano il testo da tradurre e i valori a parte) e il comando `eduwisp-management` da terminale, nella lingua di `LANG`. / *Certificate and proxy results and the terminal command in English too.*
## v1.3.4 — 2026-12-31

- Piattaforma 1.0.31 (lingue, registrazione dei genitori, comuni ufficiali); ruoli del proxy e del backup con l'irrobustimento Lynis e il collegamento dalla dashboard. / *Platform 1.0.31; proxy and backup roles updated.*
- Pannello di gestione (porta 9443) in italiano e inglese: lingua del browser o scelta in fondo alla pagina (cookie `eduwisp-lingua`), una per richiesta. Tolte le conferme `onsubmit`, che la CSP del pannello bloccava comunque. / *Management panel in Italian and English.*
- Installatore in italiano e inglese (ADR-0049): menu «Lingua / Language» nella prima pagina; i testi stanno nel catalogo `eduwisp-iso` di eduwisp-locales, alla versione scritta nel file `LOCALES`. / *Installer in Italian and English.*

## v1.3.3 — 2026-12-29

- «In prova» al posto di «beta» nell'installatore, nel menu di avvio e nei messaggi del primo avvio. / *“Testing” instead of “beta” in the installer and boot menu.*

## v1.3.2 — 2026-12-29

- **La console diventa la «Dashboard dei server»**, anche nei nomi tecnici: componente `dashboard` nell'installatore e nelle risposte, piattaforma 1.0.24. La v1.3.1 non è stata provata né firmata: usare questa. / *The console becomes the “Server dashboard”; platform 1.0.24. v1.3.1 unsigned, use this one.*

## v1.3.1 — 2026-12-29

- Console dei server: l'installazione dalla ISO non si ferma più al servizio web (la v1.3.0 non è firmata e non va usata). / *Server console: install from ISO fixed (v1.3.0 unsigned, do not use).*
- Console: tolte dai server tutte le sue chiavi vecchie, anche dopo una reinstallazione allo stesso indirizzo. / *Old console keys always removed.*

## v1.3.0 — 2026-12-29

- Nuovo componente «Console dei server» (ADR-0044): da solo su una macchina dedicata, raggiungibile solo dalla rete locale, con certificato HTTPS come scuola e famiglia. Piattaforma 1.0.23. / *New «Server console» component, local network only.*
- Ruoli di proxy e backup: tolgono le chiavi di una console che ha cambiato indirizzo; il backup riceve i log anche dalla console. / *Proxy and backup roles: old console keys removed; console logs received.*
- «In prova» al posto di «beta» negli avvisi. / *“Testing” instead of “beta”.*

## v1.2.9 — 2026-12-29

- Ruolo con la piattaforma **1.0.22**: scuola ad albero al posto del portale classico (istituto, plessi, classi, famiglie), pannello del genitore ad albero, firma delle azioni dal telefono, registro a catena. / *Platform 1.0.22: school tree interface.*
- Console dei server (ADR-0044): agenti di stato, azioni con conferma, reinstallazione e ripristino da un backup scelto, su tutti i ruoli (scuola, famiglia, proxy, backup). `eduwisp-backup ripristina` con ritorno automatico allo stato di prima. / *Console agents: actions, reinstall, restore.*
- Collezioni Ansible dei ruoli da git, senza Galaxy. / *Collections from git.*
- Installatore: con `eduwisp.reinstalla` all'avvio legge le risposte da `/eduwisp-reinstalla` sul disco del server (reinstallazione chiesta dalla console, ADR-0044) e non applica la protezione dal giro infinito, perché l'avvio è uno solo. / *Installer: answers from disk for console reinstall.*
## v1.2.8 — 2026-12-28

- Ruolo con la piattaforma **1.0.11**: segnalazioni di bullismo e sui docenti, tasto SOS a scuola con planimetrie e beacon, pannello web del genitore ad albero, blocco della pubblicità, gli APK delle app ricopiati a ogni aggiornamento. / *Platform 1.0.11: reports, school SOS with floor plans and beacons, tree-style parent web panel, ad blocking, APKs copied on every upgrade.*

## v1.2.7 — 2026-12-28

- `/var` (5 GB) e `/home` (1 GB) in partizioni separate dal sistema (8 GB), con `nodev,nosuid` (e `noexec` per `/home`): se si riempiono, il sistema resta in piedi. Stessi 14 GB di prima, disco minimo invariato. / *Separate /var and /home partitions.*
- Ruolo con la piattaforma **1.0.5**: verifica in due passaggi anche dal browser e nell'amministrazione `/school/` e `/family/`, rafforzamento oltre Lynis 85, log di sicurezza remoti con TLS verificato (facoltativi). / *Platform 1.0.5: web two-step verification, more hardening, optional verified remote security logs.*
- Ruolo di backup che può ricevere i log di sicurezza dei server, accettando solo le impronte dei certificati conosciuti. / *Backup role can receive the servers' security logs.*

## v1.2.6 — 2026-12-27

- Ruolo con la piattaforma **1.0.4**: categoria silenziosa «pubblicità e tracciamento» del filtro web (ADR-0042) e liste rigenerate dopo ogni aggiornamento. / *Role with platform 1.0.4: silent «ads and tracking» web filter category.*
- La ISO include l'app del figlio **1.2.0** (`APP_FIGLIO`). / *Ships the child app 1.2.0.*

## v1.2.5 — 2026-12-24

- La ISO include l'app del figlio 1.1.0 (file `APP_FIGLIO`, scaricata in build e controllata con l'impronta SHA-256). Il server famiglia installato dalla ISO la pubblica in `/app/eduwisp-controllo-familiare.apk` e offre il QR della prima accensione (ADR-0039). / *The ISO bundles the child app 1.1.0 (`APP_FIGLIO`, downloaded at build time and checked against its SHA-256). A family server installed from the ISO publishes it and offers the first-boot QR (ADR-0039).*

## v1.2.4 — 2026-12-23

- Ruolo `ansible-eduwisp` aggiornato (`5e93dff`): piattaforma **1.0.3**. Il server famiglia offre l'app del figlio 1.0.0 e i dati per il QR della prima accensione (app del figlio come gestore del dispositivo, ADR-0039), e non blocca mai i siti di aiuto (Telefono Azzurro, 114, 1522, Polizia postale). / *Role updated: platform 1.0.3 with the child app 1.0.0, first-boot QR provisioning data and always-allowed help sites.*

## v1.2.3 — 2026-12-22

- Ruolo `ansible-eduwisp` aggiornato (`d18bd85`): piattaforma **1.0.2** con i filtri web per età (ADR-0042). Le installazioni con il controllo familiare scaricano le liste UT1 al primo avvio (serve internet; senza, il primo avvio non si ferma) e poi ogni settimana. / *Role updated: platform 1.0.2 with age-based web filters; UT1 lists downloaded at first boot and weekly.*

## v1.2.2 — 2026-12-22

- Ruolo `ansible-eduwisp` aggiornato (`e44eeba`): la chiave di deposito dei certificati (ADR-0030) era scritta in `authorized_keys` con le barre nelle virgolette e SSH la scartava, quindi il certificato non arrivava dopo l'installazione. / *Role updated: the certificate deploy key is no longer ignored by SSH.*
- Installatore, siti del proxy: il **nome del sito** segue la stessa regola del ruolo del proxy (lettere minuscole, numeri e `_`, niente trattini). Prima l'installatore accettava `demo-school` e il primo avvio del proxy falliva. / *Installer: proxy site names follow the proxy role's rule (no hyphens); before, the proxy first boot failed.*

- `eduwisp-risposte.py` è **multipiattaforma** (Linux, Windows, Mac): impronta `$6$` e ISO delle risposte calcolate in Python, senza `openssl` né `xorriso`. `chiavetta` copia le risposte su una chiavetta già montata e le dà l'etichetta `EDUWISPDATA`. / *`eduwisp-risposte.py` now runs on Linux, Windows and Mac: pure-Python crypt hash and ISO; `chiavetta` copies the answers onto a mounted stick and labels it.*

## v1.2.1 — 2026-12-22

- **Correzione:** nella v1.2.0 il nuovo modulo `automatica.py` non era copiato nella ISO, così l'installatore si chiudeva subito all'avvio, anche quello guidato. **Non usare la v1.2.0.** Un test controlla ora che ogni modulo dell'installatore finisca nella ISO. / *Fix: v1.2.0 did not ship `automatica.py`, so the installer quit at start-up. Do not use v1.2.0; a test now checks that every installer module is copied.*

## v1.2.0 — 2026-12-22

- **Installazione automatica** (ADR-0041). Il primo passo dell'installatore è cercare una chiavetta delle risposte: un volume `EDUWISPDATA` o `CIDATA` con `eduwisp.json`, cioè una chiavetta USB o una piccola ISO nel secondo lettore della VM. Se le risposte sono valide mostra il riepilogo per 30 secondi, con Esc per annullare, poi installa e riavvia da solo. Se non sono valide si apre l'installatore guidato, con l'errore e i campi già compilati. / *Unattended install (ADR-0041): the installer first looks for an answers volume (USB stick or small ISO); valid answers install with no questions after a 30-second summary.*
- **Una sola chiavetta per tutte le macchine:** ognuna trova le sue risposte dal MAC di una sua scheda di rete, sia sulle macchine fisiche sia nelle VM. / *One answers stick for all machines, each picked by MAC address.*
- Le risposte non contengono password in chiaro: solo impronte, oppure password generate. Contengono le chiavi SSH, quindi si entra subito con la chiave, senza il primo accesso con password. Codice dei dati e password generate sono cifrati con `age` per quelle chiavi in `/root/EDUWISP-CREDENZIALI.age`. / *No cleartext passwords in the answers; key-only SSH from the start; data code encrypted with age for the SSH keys.*
- `eduwisp-risposte crea` fa le domande da terminale, password comprese (le stesse per tutte le macchine, salvate solo come impronta), poi crea la ISO da scrivere sulla chiavetta o da caricare su Proxmox. Ruolo `ansible-eduwisp` aggiornato (`fc7b801`): l'amministratore EduWISP si crea anche dall'impronta. / *`eduwisp-risposte crea` asks the questions, passwords included (hashes only), and builds the ISO; role updated to accept the admin password hash.*
- Nuovo strumento `risposte/eduwisp-risposte.py` per preparare la chiavetta o la ISO delle risposte, con tre esempi. / *New `eduwisp-risposte` tool and examples.*
- Il file delle credenziali prende il nome dal tipo di installazione (`EDUWISP-CREDENZIALI-backup.txt`, `-scuola-famiglia`…). Nell'installazione automatica la copia cifrata finisce anche sulla chiavetta delle risposte, se è scrivibile. / *The credentials file is named after the install type; in unattended mode its encrypted copy is also saved on the answers stick when writable.*
- La chiavetta delle risposte non compare mai tra i dischi da cancellare. / *The answers stick is never offered as a target disk.*
- Proxy e backup invariati rispetto alla v1.1.8. / *Proxy and backup roles unchanged from v1.1.8.*

## v1.1.8 — 2026-12-22

- Ruolo `ansible-eduwisp` aggiornato (`6665846`): i server installano la **piattaforma 1.0.1**, con il **blocco dell'account dopo 5 password sbagliate** (ADR-0040): l'account si sblocca scegliendo una nuova password dal link ricevuto per email, e i telefoni già collegati continuano a funzionare finché la password non cambia. Si accende da solo dove c'è il controllo familiare e la posta in uscita è configurata. / *Role updated: platform 1.0.1, with account lock after 5 wrong passwords (ADR-0040), unlocked from an emailed link; on where family control and outgoing mail are configured.*
- Lo stesso ruolo **aggiorna i server installati dalla ISO** (prima l'aggiornamento cercava servizi dai nomi fissi, che qui non esistono) e ne corregge il **backup**, che falliva ogni notte per percorsi inesistenti; i dump del database passano dalla parte cifrata del disco. / *The role now upgrades ISO-installed servers and fixes their nightly backup; database dumps stay on the encrypted volume.*
- VM con Scuola e Famiglia: il backup (uno per macchina, configurato dalla scuola) comprende ora anche il database e le cartelle della famiglia, che prima restavano fuori. Richiede il ruolo con la correzione collegata (`ansible-eduwisp`, incluso qui). / *School+Family VM: the backup now includes the family database and folders.*

## v1.1.7 — 2026-12-22

- Ruolo `ansible-eduwisp` aggiornato (`0285335`): i server Scuola e Famiglia installano la **piattaforma 1.0.0** (prima `1.0.0-beta.1`), che contiene la **registrazione dei genitori** dal sito (ADR-0038). Resta spenta finché non la si attiva con `eduwisp_family_signup`. Proxy e backup invariati. / *Role updated: Scuola and Famiglia servers install platform 1.0.0, which includes parent self-registration (ADR-0038, off by default). Proxy and backup unchanged.*

## v1.1.6 — 2026-12-22

- Installer, pagina Rete: i due campi **IPv6 affiancati**. Uno sotto l'altro, su uno schermo 1280×800 (la console di Proxmox) il «Gateway IPv6» restava fuori dalla finestra finché non ci si arrivava col Tab. Emerso reinstallando il proxy da ISO v1.1.5. / *Installer, Network page: the two IPv6 fields side by side; the IPv6 gateway was off-screen at 1280×800.*
- Installer, componente Proxy: il riquadro dei siti è **alto sei righe**, con la barra di scorrimento (prima una riga sola), e **Tab passa al campo successivo** invece di scrivere un carattere di tabulazione. / *Installer, Proxy: the site list box is six lines tall and scrolls; Tab moves to the next field.*
- Ruoli invariati rispetto alla v1.1.5. / *Roles unchanged from v1.1.5.*

## v1.1.5 — 2026-12-21

- Ruoli aggiornati: proxy con IPv6 statico facoltativo (`eduwisp_rp_ipv6`); app server con le sole impostazioni per la registrazione dei genitori (ADR-0038), spente: la funzione arriverà con il prossimo rilascio della piattaforma (qui resta `1.0.0-beta.1`). / *Roles updated: optional static IPv6 on the proxy; settings only for parent self-registration, off: the feature itself will come with the next platform release.*
- Installer, pagina Rete: **IPv6 statico** facoltativo (indirizzo e gateway). Sta sulla scheda della rotta di default; sul proxy l'altra scheda non prende più indirizzi automatici. Prima l'IPv6 era solo automatico e cambiava con la scheda: se il DNS pubblica un indirizzo IPv6, dopo una reinstallazione i siti non rispondevano. Con i campi vuoti non cambia nulla. / *Installer: optional static IPv6 address and gateway.*
- Installer, componente Proxy: l'elenco dei siti pubblicati **parte vuoto** (l'esempio sta nel testo di aiuto) e i domini riservati agli esempi e alle prove (`example.org/.com/.net`, `.example`, `.test`, `.invalid`, `localhost`) vengono rifiutati. Prima l'esempio era già scritto nel campo e, se non lo si cambiava, finiva installato: è successo sul proxy di prova, con i siti reali sostituiti da `scuola.example.org` al riavvio del 20 dicembre. / *Installer, Proxy: the site list starts empty and reserved example domains are rejected.*

## v1.1.4 — 2026-12-20

- CrowdSec, blocco al bordo con più LAPI (**ADR-0037**): ruoli aggiornati. Sul proxy, un bouncer per ogni LAPI degli app server (`eduwisp_rp_crowdsec_lapis`); sugli app server, LAPI locale apribile al solo proxy (`eduwisp_crowdsec_lapi_edge`). Dalla ISO il bouncer di bordo resta spento finché non gli si collegano le LAPI, come prima. / *CrowdSec edge blocking with multiple LAPIs (ADR-0037).*
- Firewall di proxy e app server: le ricariche non cancellano più le tabelle di fail2ban e di CrowdSec (niente `flush ruleset`, reload invece di restart). / *Firewall reloads no longer wipe fail2ban and CrowdSec tables.*
- Avvio: i servizi che usano i dati cifrati (app, worker, PostgreSQL, Valkey, nginx…) partono **dopo** `eduwisp-data.service`. Prima la condizione «`/srv/dati` montato» veniva valutata subito: i servizi partivano prima che lo sblocco (TPM) finisse e restavano spenti e i siti davano 502. Emerso dal riavvio di tutte le VM del 20 dicembre. / *Services using encrypted data now start after eduwisp-data.service; previously they could stay down if unlocking was slow.*

## v1.1.3 — 2026-12-17

- Ruolo proxy aggiornato: al primo avvio il riavvio del **bouncer CrowdSec di bordo non blocca più l'installazione** (analogo al fix v1.1.1, ma nel ruolo `ansible-eduwisp-proxy`). Senza questo, il first-boot del proxy falliva finché il bouncer non era collegato a una LAPI; emerso installando il proxy da ISO v1.1.2. / *Proxy role updated: at first boot the edge CrowdSec bouncer restart no longer aborts the install (same as v1.1.1, in the proxy role).*

## v1.1.2 — 2026-12-16

- Installer: **nessun vincolo di sottorete sul gateway**. Il passo Rete imponeva che il gateway del proxy fosse nella rete pubblica (WAN); ma in molte topologie il gateway di default sta altrove — tipicamente è l'host/router della LAN a instradare anche il blocco pubblico /29 (es. host Proxmox). Ora il gateway è accettato come qualsiasi indirizzo IP valido e in `/etc/network/interfaces` viene dichiarato sull'interfaccia dalla cui sottorete è raggiungibile (LAN se locale, WAN se è l'ISP). Emerso dal reset del proxy. / *Installer: no subnet constraint on the gateway. The Network step required the proxy gateway to be on the public (WAN) network; now any valid IP is accepted and the default route is declared on the interface whose subnet can reach it.*

## v1.1.1 — 2026-12-16

- CrowdSec: al primo avvio il riavvio del bouncer **non blocca più l'installazione**. Sui server applicativi con esposizione **non dietro proxy** (bouncer locale), il flush delle regole nftables scattava prima dell'installazione di CrowdSec e il riavvio di un servizio ancora assente faceva fallire tutto il first-boot (niente nginx né pannello). Reso non fatale nel ruolo `ansible-eduwisp` (`handlers/main.yml`). Emerso dal reset della demo da ISO v1.1.0. / *CrowdSec: at first boot the bouncer restart no longer aborts the install. On app servers not behind a proxy (local bouncer), the nftables flush fired before CrowdSec was installed and restarting a missing service failed the whole first-boot; made non-fatal.*

## v1.1.0 — 2026-12-16

- Installer: scegliendo **Proxy** o **Backup**, Scuola e Famiglia ora si **deselezionano** (prima restavano attive ma disabilitate, lasciando la scelta non valida e bloccando il passo Componenti). / *Installer: choosing Proxy or Backup now deselects School and Family (before they stayed active but disabled, blocking the step).*
- Installer: prima del riavvio, la schermata finale e il file `/root/EDUWISP-CREDENZIALI.txt` elencano **dove accedere** (URL dei componenti installati + pannello di gestione) con **utente e password** scelti. / *Installer: before reboot, the final screen and credentials file list where to sign in (installed components' URLs + management panel) with the chosen username and password.*
- Installer: **tastiera** scelta all'avvio (predefinita Italiana, modificabile); si applica subito all'ambiente d'installazione e viene scritta nel sistema installato. / *Installer: keyboard layout chosen at start (Italian by default, changeable); applied immediately and written to the installed system.*
- Installer: al termine, il riavvio **espelle il supporto di installazione** (come fa Debian), così la macchina riparte dal disco e non di nuovo dalla ISO. Tolti `noeject` dai parametri di avvio e `--force` dal riavvio, perché l'espulsione avviene nell'initramfs di shutdown di live-boot. / *Installer: on finish, reboot now ejects the install media (like Debian) so the machine boots from disk, not the ISO again.*
- Installer: il **Proxy** si installa con due schede di rete — l'indirizzo pubblico (WAN) con il gateway di default e la LAN per la rete locale — invece di una sola. Prima l'installer configurava una sola scheda e il proxy restava senza connettività pubblica. Emerso dal reset da ISO v1.0.10. / *Installer: the Proxy is set up with two NICs (public WAN with the default gateway + local LAN) instead of one; before, only one NIC was configured and the proxy had no public connectivity.*
- Installer: il passo Server del proxy accetta più domini per sito, separati da spazio o virgola; prima prendeva solo il primo e gli altri sparivano da `sites.json`. Emerso dal reset da ISO v1.0.10. / *Installer: the proxy Server step accepts multiple domains per site (space- or comma-separated); only the first was kept before.*
- Proxy: il firewall apre la porta del pannello (9443) alle sole reti di amministrazione e l'installazione del componente proxy crea la cartella del generatore. Due difetti emersi dal collaudo in QEMU della scheda Proxy: senza queste correzioni il pannello restava irraggiungibile sul proxy e l'installazione del proxy non arrivava in fondo. / *Proxy: firewall now opens the panel port (9443) to admin networks and the proxy install creates the generator directory; both found by QEMU testing of the Proxy tab.*
- Pannello di gestione: scheda **Proxy** sui server proxy (stile Proxmox) per pubblicare i siti (nome, domini, destinazione) con aggiunta e rimozione guidate. Stessa architettura della scheda Certificato: pannello senza privilegi + worker root; fonte unica `/etc/eduwisp-proxy/sites.json` e un solo generatore condiviso con Ansible, nessun dato personale (ADR-0033). / *Management panel: Proxy tab to publish sites on proxy servers; unprivileged panel + root worker; single source of truth shared with Ansible.*
- Pannello di gestione: scheda **Certificato** scrivibile (stile Proxmox) per i server applicativi: mostra emittente/scadenza e permette di **caricare un certificato** o emettere/rinnovare **Let's Encrypt** (HTTP-01 / DNS-01). Il pannello resta senza privilegi; un piccolo **worker root** (path-unit) applica la richiesta e ricarica nginx. Solo certificati, mai dati personali (ADR-0033). / *Management panel: writable Certificate tab (upload or Let's Encrypt HTTP-01/DNS-01); unprivileged panel + small root worker; certificates only, never personal data.*
- Certificato HTTPS scelto all'installazione per i server applicativi: **autofirmato** (prove), **carica un certificato** proprio, **Let's Encrypt** con verifica **HTTP-01** (porta 80) o **DNS-01** (anche dietro proxy/NAT e per i wildcard; provider rfc2136/BIND, Cloudflare, Route 53, Google, deSEC, Infomaniak). Chiavi e certificati sul disco cifrato (`/etc/letsencrypt`); rinnovo automatico con certbot. / *HTTPS certificate chosen at install time: self-signed, upload your own, or Let's Encrypt via HTTP-01 or DNS-01; keys on the encrypted disk, automatic renewal.*
- ISO unica: scelta dei componenti all'installazione (Scuola e/o Famiglia insieme; Proxy o Backup su macchina dedicata); rinomina da «EduWISP Family» a «EduWISP» (menu, installatore, file, volume). Pacchetto dei ruoli `ansible-eduwisp`, `ansible-eduwisp-proxy`, `ansible-eduwisp-backup`. / *Unified ISO with component selection (School and/or Family together; Proxy or Backup dedicated); renamed to EduWISP.*
- Passaggio a **beta** (1.0.0-beta.1), allineata ad app e piattaforma; restano gli avvisi «non per la produzione» e «solo dati di esempio». / *Moved to beta (1.0.0-beta.1), aligned with apps and platform; non-production and example-data warnings remain.*

- Nomi tecnici in inglese: file, cartelle, moduli, comandi, servizi e percorsi ora in inglese (`build.sh`, `first-boot/`, `management/`, `administration/`, `eduwisp-installer/`, `branding/`, comandi `eduwisp-data`/`eduwisp-management`); la prosa e i messaggi restano in italiano. / *Technical names (files, dirs, modules, commands, services, paths) are now in English; Italian prose and messages unchanged.*
- Versione alpha: installatore grafico guidato, disco cifrato con codice generato, rete manuale, reverse proxy facoltativo, installazione automatica al primo avvio. / *Alpha: guided graphical installer, encrypted disk with generated code, automatic first boot.*
- Primo accesso SSH obbligatorio: nuova password, chiave provata, poi solo chiave; scade dopo 24 ore. / *Mandatory first SSH login: new password, tested key, then keys only; expires after 24 hours.*
- La ISO si avvia anche con Secure Boot attivo, con shim, GRUB e kernel firmati da Debian. / *The ISO boots with Secure Boot enabled.*
- Nome: EduWISP Family (al posto di «famiglia») in menu, installatore, file e volume. / *Renamed to EduWISP Family.*
- «Mostra le password» nella pagina dell'amministratore. / *Show passwords toggle.*
- Sblocco del disco dalla rete (Tang), facoltativo, con il codice come riserva. La porta SSH scelta vale anche per il servizio, non solo per il firewall. / *Optional network-bound disk unlock (Tang); SSH port fix.*
- Sistema in chiaro che si avvia da solo; dati in una partizione cifrata aperta dallo sblocco dalla rete o con `eduwisp-data`; swap cifrato con chiave casuale. / *Unencrypted system that always boots; encrypted data partition unlocked via Tang or eduwisp-data.*
- Apertura dei dati con il TPM 2.0 (con UEFI legata a Secure Boot, PCR 7), predefinita quando c'è un TPM; in alternativa Tang o a mano. `eduwisp-data collega tpm` e `eduwisp-data scollega`. / *TPM 2.0 data unlock (PCR 7 with UEFI), default when a TPM is present; Tang or manual as alternatives.*
- Per chi amministra: accesso con logo EduWISP e riepilogo (nome, IP, dischi, stato dei dati), prompt colorato (root in rosso), cronologia lunga con data, vim, screen, htop e strumenti di rete, comando `up2date`. Nessun compilatore. / *Admin comforts: branded login summary, coloured prompt, history, vim, screen, network tools, up2date.*
- Con i dati chiusi le cartelle sotto i punti di montaggio sono immutabili: nessun servizio può scriverci in chiaro. Il server family non pubblica il DPC né l'app Studente della scuola. / *Mount points are immutable while data is locked; no school DPC on the family server.*
- Pannello web di gestione in sola lettura (ADR-0033) su `https://IP:9443`, solo dalla rete di amministrazione: stato di dati cifrati, sistema, dischi, backup, certificato, aggiornamenti e servizi. Utente `admin` con la password di root dell'installatore (nessun cambio forzato); verifica in due passaggi (TOTP) **facoltativa**, attivabile dalla scheda Sicurezza. Solo libreria standard di Python, servizio senza privilegi e con le protezioni di systemd. / *Web management panel (ADR-0033), admin network only, no forced password change, optional TOTP two-step from the Security tab.*
