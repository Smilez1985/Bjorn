# Design — Bjorn auf dem Pi Zero 2 W

Was dieses Projekt ist, warum es so gebaut ist und wo seine Grenzen liegen.
Belege und Messungen stehen in den Commit-Nachrichten, nicht hier.

## 0. Was dieser Fork ist — und was nicht

Das Original Bjorn ist ein **Angriffswerkzeug**. Dieser Fork ist das
administrative Gegenstück: ein Schwachstellen- und Secops-Scanner für **das Netz
seines Besitzers**.

**Entscheidung (04.12.2026):** beides lässt sich nicht in einem Standard mischen.
Ein Werkzeug, das Passwörter rät und sich Scanner nennt, ist ein
Angriffswerkzeug mit freundlichem README. Deshalb sind die geerbten
Angriffsaktionen standardmäßig aus:

- `attack_actions_enabled: false` entfernt dreizehn von achtzehn Aktionen, bevor sie
  geladen werden: die sechs Bruteforces (SMB, FTP, Telnet, SQL, SSH, RDP), die
  fünf Stehl-Aktionen und `ZombifySSH`.
- Der Angriffscode **bleibt im Baum** (Entscheidung 04.12.2026): ihn zu löschen
  hieße, funktionierende Mechanik und den Weg zurück wegzuwerfen. Stattdessen wird
  beim Laden gefiltert — wer ihn will, legt einen Schalter um, und das Protokoll
  nennt, was übersprungen wurde und warum.
- Das Einschalten wird angesagt: eine Warnung beim Start nennt die dreizehn
  Aktionen und sagt, dass das Gerät kein reiner Scanner mehr ist.
- Der Schalter liest `false`, `"false"`, `"nein"` und `0` als aus; nur `true`,
  `"ja"`, `"on"` und `1` gelten als an. Eine handgeschriebene Konfiguration soll das
  Werkzeug nicht versehentlich scharf machen können.
- Was läuft: Inventar, Dienst- und Versionserkennung, Schwachstellen-Scan,
  Einordnung der Befunde, Empfehlung je Produkt.

Alles Weitere in diesem Dokument ist aus dieser Haltung geschrieben. Änderte eine
spätere Entscheidung den Standard wieder auf „erst angreifen, dann berichten",
widerspräche sie diesem Abschnitt — und der Abschnitt gewinnt.

## 1. Verhältnis zu Upstream
Dies ist ein Fork von [infinition/Bjorn](https://github.com/infinition/Bjorn),
Basis `42f1dc3`, Fassung 1.0.0 alpha 2. Der Fork ist absichtlich dünn.

**Zweck:** Bjorn auf einem Pi Zero 2 W mit 3-Farb-Panel betreiben und dabei
die Fernzugriffspunkte schließen, ohne den Anschluss an Upstream zu verlieren.

**Nicht-Ziel:** Bjorn neu zu schreiben. Was upstream gelöst ist, bleibt
upstream.

Der **Installer** (`install/install-bjorn.sh`) gehört hierher: er richtet
Bjorn ein und ist ohne Bjorn nutzlos. Was Bjorn nicht einrichtet —
Update-Prüfung, Tailscale, Betriebsüberwachung — lebt in einem getrennten
Betriebsrepo.

### Branch-Modell

| Branch | Rolle |
|---|---|
| `main` | Abbild von `upstream/main`, wird nur fast-forward gezogen, nie bearbeitet |
| `zero2w-hw` | die upstream-fähige Patchserie: wenige, getrennte Commits, jeder einzeln begründet |
| `entwicklung` | unsere Entwicklungslinie; enthält `zero2w-hw` plus Blaupause und alles, was (noch) nicht upstream-fähig ist |

Upstream nachziehen:

```sh
git fetch upstream
git rebase upstream/main zero2w-hw
```

Greift ein Patch nicht mehr, weil Upstream es gelöst hat: Patch fallen lassen,
nicht auflösen — genau dafür sind sie getrennt.

Regel: Ein Patch, der upstream gehören könnte, wird **zuerst** in
`zero2w-hw` gebaut und später nach `entwicklung` geholt — nicht umgekehrt.
Ein Rebase auf `upstream/main` muss ohne Handarbeit durchlaufen; geht das
nicht, war der Patch zu groß.

## 2. Hardware
Der Pi Zero 2 W braucht **keine** Anpassung: gleiches armhf-Userspace, gleicher
GPIO-Kopf, gleiche 512 MB wie der Zero W. Wer hier einen Unterschied vermutet,
sucht an der falschen Stelle.

Angepasst werden musste das **Panel**: die 3-Farb-Version des 2,13-Zoll-Displays
(`epd2in13b_V4`) fehlt bei Upstream, und ihr Treiber erwartet zwei Puffer.

### Anzeige: Fähigkeit statt Name

Der Treiber meldet seine Bauart über eine Modulkonstante:

```python
DUAL_PLANE = True
```

`epd_helper` liest diese Konstante und reicht bei vorhandenem Flag eine zweite
Ebene an `display(schwarz, rot)` durch. Treiber ohne das Flag behalten den
bisherigen Ein-Ebenen-Weg unverändert. Damit hängt das Verhalten an einer
Eigenschaft des Treibers, nicht an einer Liste von Dateinamen, die jemand
pflegen muss.

Die zweite Ebene wird nur für drei Werte benutzt (Schwachstellen,
Zugangsdaten, Zombies) und nur, wenn sie nicht `0` sind. Alles andere bleibt
schwarz — rote Flächen auf E-Ink kosten Kontrast an anderer Stelle.

**Ein 3-Farb-Panel kennt keinen Teil-Update.** Sein `init` wählt eine schnelle
Wellenform, die das vorherige Bild nur teilweise wegtreibt — ohne `Clear()`
schreibt sich der neue Frame über den alten: Text auf Text, unlesbar. Gemessen
am 05.12.2026: „IDLE" und „NetworkScanner" auf einer Zeile, Meldungszeilen
doppelt. `display_full()` macht deshalb `init` → `Clear` → `display`, und der
erste Frame nach einem Neustart löscht ebenfalls (das letzte Bild bleibt über
einen Stromausfall auf dem Glas). Der Preis sind Sekunden Flackern je Refresh;
Frames sind selten, also wird er gezahlt, ohne zu verhandeln.


### Das Panel wird gemessen, nicht aus der Konfiguration gelesen

`epd_type` in der Konfiguration ist ein **Hinweis, nie die Wahrheit**. Am
05.12.2026 stand dort `epd2in13_V4`, verbaut war die dreifarbige Variante: der
falsche Treiber lud, die rote Ebene wurde nie beschrieben, und jeder Frame
schrieb sich über den vorigen.

Warum nicht einfach die Kennung des Panels lesen: es kann sie nicht liefern.
Auf dem Gerät gemessen liefern alle Lesebefehle (`0x2F`, `0x2E`, `0x2D`, `0x27`,
`0x20`, `0x2B`) `00 00 00 00` — und ohne Befehl getaktete Bytes ebenfalls. Die
MISO-Leitung ist nicht verbunden. Ein Panel, das sich nicht vorstellen kann,
darf nicht per Vermutung „erkannt" werden.

Messbar ist dagegen, **wie lange ein Refresh dauert**. `Clear()` auf dem
dreifarbigen 2,13-Zoll-Panel dauerte 18,03 s, `display()` 18,04 s; ein
einflächiges braucht rund 2 s. Die Dauer gehört zum Glas, nicht zum Treiber —
sie misst das Panel also auch dann, wenn der falsche Treiber geladen ist.

Die Regel daraus: erst die Farbklasse messen, dann nur einen Treiber laden, der
dazu passt. Passen mehrere (V2/V3/V4 sind alle 122x250 und einflächig), darf die
Konfiguration einen davon nur **bestätigen**. Bleibt es mehrdeutig, wird **kein**
Treiber geladen und der Grund protokolliert; `OhnePanel` schluckt dann die
Frames. Lieber kein Bild als ein falsches.

Ein HAT-EEPROM, wo vorhanden, schlägt alles andere — es ist die einzige Quelle,
die das Panel selbst liefert. Das Ergebnis liegt in `data/state/panel.json` und
wird neu gemessen, wenn sich die Treiberdatei ändert oder nach 30 Tagen.

## 3. Scannen
Der Scanner findet Hosts und Ports. Alles andere hängt daran: Bruteforce je
Dienst, Dateidiebstahl nach erfolgreicher Anmeldung, das Zombie-Verbuchen
danach.

**Der Schwachstellen-Lauf ist standardmäßig an.** Er war aus
(`scan_vuln_running: false`), der Zähler auf der Anzeige konnte also nur Null
zeigen, obwohl die Fähigkeit da ist — gegen die eigene SSH gemessen liefert
`vulners.nse` CVEs ohne API-Schlüssel.

**Der Schwachstellen-Lauf hat einen eigenen Zeitplan.** Er hing in dem Zweig,
der nur läuft, wenn ein Durchgang nichts zu tun findet. Mit echten Wortlisten
gibt es immer etwas zu tun: am 01.12.2026 stand der Orchestrator über eine
Stunde in einem SMB-Bruteforce gegen einen einzigen Host, und der Lauf hatte nie
begonnen. Jetzt ist er eine Methode mit eigenem Abstand, am Anfang jedes
Durchgangs aufgerufen.

**Vor der Prüfung werden die Ports neu gelesen.** Der Scanner kennt den Stand,
als der Host zuletzt gesehen wurde; ein Dienst, der danach aufgegangen ist,
bliebe für die Prüfung unsichtbar. Deshalb macht der Schwachstellen-Lauf selbst
einen kurzen Portscan und arbeitet mit dessen Ergebnis.

**Jede Aktion nennt das Programm, das sie braucht.** `smbclient` für SMB,
`xfreerdp` für RDP, `paramiko` für SSH, `ftplib` für FTP, `pymysql` für SQL,
der beigelegte Client für Telnet. Ein fehlendes Programm wird als *nicht
verfügbar* gemeldet, nicht als *fehlgeschlagen*: ein Versuch, der nicht klappte,
und eine Fähigkeit, die es nicht gibt, sind zwei verschiedene Aussagen.

## 4. Sicherheitskonzept
Bjorn ist ein Angriffswerkzeug mit einem Webserver. Beides zusammen heißt:
wer den Server erreicht, kann das Gerät fernsteuern (`/reboot`, `/shutdown`,
`/clear_files`, `/restore`, `/execute_manual_attack`).

**Grundsätze:**

1. **Zugriff nur mit Anmeldung.** HTTP Basic Auth auf jedem GET und POST.
   Vergleich mit `hmac.compare_digest`, damit die Antwortzeit kein Passwort verrät.
2. **Im Zweifel zu.** Ist die Anmeldung aktiviert und kein Passwort gesetzt,
   wird **jede** Anfrage abgelehnt und der Grund protokolliert. Ein
   unkonfiguriertes Gerät ist über das Netz unbrauchbar — nicht offen.
3. **Statische Dateien nur aus `web/`.** Alles andere im Arbeitsverzeichnis
   (`data/` mit Beute und Passwörtern, `config/`, `backup/`, `.git`, die
   Pythonquellen) ist über HTTP nicht erreichbar.
4. **Fernzugriff kommt nach der Anmeldung.** Ein Tailscale-Anschluss an eine
   ungeschützte Oberfläche hängt das Gerät an ein ganzes Netz, nicht an einen
   Rechner. Deshalb ist die Reihenfolge Teil des Konzepts, nicht Geschmack.
5. **Keine Geheimnisse im Repo.** Passwörter, Schlüssel und Adressen des
   Heimnetzes gehören in die Installation auf dem Gerät, nicht in eine Datei,
   die gepusht wird. Prüfung vor jedem Push.

## 5. Selbstschutz
Ein Gerät, das im selben Netz scannt, in dem es steht, muss sich selbst
ausnehmen. Zwei Sperren greifen:

- **MAC-Sperrliste** (bestehend): die eigene WLAN-Adresse.
- **IP-Sperrliste** (neu): alle eigenen IPv4-Adressen, beim Start ermittelt.

Die zweite ist nötig, weil ein Host, der gescannt wurde, bevor das Gerät einen
ARP-Eintrag für sich selbst hatte, in der NetKB **ohne MAC** landet — die
MAC-Sperre greift dort nicht. Genau so hat das Gerät seine eigene SSH gehackt
und seine eigene Beute kopiert.

**Beute-Rekursion:** Beim Suchen nach Dateien werden Pfade übersprungen, die
bereits in einem Beuteordner liegen. Ohne das kopiert jeder Scan die Beute des
vorherigen Scans mit, und die Ordner wachsen bei jedem Durchlauf tiefer.

## 6. Protokollierung
Bjorn schreibt seine Modullogs nach **`data/logs/`** — im Datenverzeichnis des
Projekts, nicht nach `/var/log`. Das bleibt so und ist Absicht: auf Geräten mit
flüchtigem Systemlog (DietPi legt mit `ramlog` ganz `/var/log` in den RAM) wären
die Beweise nach dem nächsten Neustart weg. Genau die Logs, aus denen die
Befunde dieses Projekts stammen, liegen dort.

Der **Ausgang des Dienstes** folgt derselben Regel: die systemd-Unit schreibt
mit `StandardOutput=append:…/data/logs/service.log` dorthin und nicht allein ins
Journal. Damit hängt die Nachvollziehbarkeit an unserer Unit und nicht an der
Log-Politik des Betriebssystems; `journalctl -u bjorn` bleibt zusätzlich nutzbar.

**Deckel:** `logrotate` 5 MB × 2 für `service.log`, dieselbe Grenze wie bei den
Modullogs (`RotatingFileHandler`, 5 MB × 2). Ohne Deckel wächst die Datei
unbegrenzt auf einer Karte, die jahrelang halten soll.

**Regel:** Wer Logs sucht, sucht in `data/logs/`. Wer sie umlegen will, ändert
die Unit — nicht das Betriebssystem. Eine Anpassung, die `/var/log` des
Wirtssystems umbaut, ist keine Bjorn-Anpassung.

## 7. Zombies
Ein Zombie ist ein Host, dessen SSH-Zugangsdaten funktionieren.
`actions/zombify_ssh.py` verbucht ihn: eine Zeitstempelzeile landet in
`~/.bjorn_zombie` auf dem Ziel, und lokal entsteht `data/output/zombies/<ip>.json`,
eine Datei je Host. Der Zähler auf der Anzeige zählt diese Dateien — er sagt
jetzt die Wahrheit.

**Bewusst keine Hintertür:** keine Persistenz, kein Tunnel, keine Fernsteuerung.
Der Marker bezeugt nur, dass der Zugang noch funktioniert, und verschwindet mit
dem Home-Verzeichnis des Nutzers. Das Verbuchen ist idempotent — ein vorhandener
Eintrag bleibt stehen, ein Host bläht den Zähler nicht bei jedem Lauf auf.

## 8. Gedächtnis
Bjorn kennt nur die Gegenwart. Was er lernt, landet in `netkb.csv` und wird mit
dem nächsten Scan überschrieben: kein erster Sichtungspunkt, kein letzter, kein
Vergleich. „Neu" heißt dort „noch nicht in der CSV", nicht „geändert".

Das ist die größte Blindstelle des Werkzeugs — größer als jede fehlende Aktion.

### Ablage: SQLite, mit Markdown-Ausgabe

`data/state/bjorn.db`, eine Datei, nach jedem Lauf geschrieben.

SQLite und nicht Markdown, weil die Anforderung Abfragen sind und keine Prosa:
je Host der letzte Stand, der Unterschied zum Lauf davor, die Geschichte eines
Ports, die Zugangsdaten, die wann auftauchten. Textdateien hieße: bei jedem
Seitenaufbau parsen und Sperren selbst bauen; SQLite gibt Transaktionen,
Indizes und eine Abfragesprache mit der Standardbibliothek.

Stromausfall ist das echte Risiko auf einem Pi ohne USV, deshalb läuft die
Datenbank im WAL-Modus und jede Schreibung ist eine kurze Transaktion.

Daneben entsteht nach jedem Lauf eine Markdown-Ausgabe
(`data/state/history.md`). Sie ist nicht die Wahrheit, sondern das, was ein
Mensch liest, wenn die Datenbank weg ist oder das Werkzeug nicht startet — und
was in eine Sicherung wandert.

**Nicht** in `/var/log`: DietPi legt das ins RAM, und ein Gedächtnis, das beim
Neustart vergisst, ist keins.

### Was festgehalten wird

| Tabelle | Inhalt |
|---|---|
| `runs` | Beginn, Ende, Anzahl Hosts und Ports |
| `hosts` | MAC, IP, Hostname, zuerst gesehen, zuletzt gesehen |
| `host_ports` | je Lauf: welche Ports waren auf welchem Host offen |
| `vulns` | CVE, Bewertung, Port, zuerst gesehen |
| `creds` | Host, Dienst, Benutzer, Passwort, gefunden am |
| `zombies` | Host, Benutzer, Marker, verbucht am |

### Was als Änderung zählt

Ein Lauf wird nur geschrieben, wenn sich etwas bewegt hat. „Bewegt" heißt in
beide Richtungen: ein Host, der auftaucht, ein Port, der aufgeht, eine CVE oder
ein Zugang, der neu ist — **und** ein Host, der nicht mehr antwortet, oder ein
Port, der zugeht. Ein Zähler, der nur Zugänge zählt, liest sich als „ruhig",
wenn etwas verschwunden ist, und das ist die interessantere Hälfte.

Ein Host, der in einem Lauf nicht gesehen wurde, bekommt `alive = 0` und
behält seinen `last_seen`; er wird nicht gelöscht. Löschen würde die Geschichte
dieses Hosts ausradieren — und die Frage „wann war er weg" ist genau der Grund,
warum es diesen Speicher gibt.

### Was die Web-Oberfläche zeigt

Eine Seite „Verlauf": je Host erster und letzter Sichtungspunkt, offene Ports
jetzt gegen den Lauf davor (neu, weg), CVEs neu und offen, gefundene
Zugangsdaten. Dazu der Unterschied der letzten beiden Läufe als eine
Zusammenfassung je Host.

Der Sinn ist nicht das Archiv. Der Sinn ist, dass „neu" eine Aussage über eine
Änderung wird statt eine Aussage über eine Datei.

### Klein halten

Die Datenbank wächst je Lauf um einen Satz Zeilen. Läufe älter als die letzten
N (Vorgabe 500) werden entfernt, die Markdown-Ausgabe wird neu geschrieben,
nie angehängt.

## 9. Befunde und Empfehlungen
### Die Portliste ist ein Stand, keine Sammlung

`Ports` in `netkb.csv` ist, was der **letzte Scan** offen gefunden hat — nicht
alles, was jemals offen war. Ein Port, der offen war und jetzt fehlt, wandert
nach `Ports_weg` mit dem Datum der ersten Messung, die ihn nicht mehr fand
(`445@2026-12-03`), und wird nach `port_gedaechtnis_tage` (Vorgabe 14)
vergessen.

Beide Hälften sind der Zweck. Ohne das Entfernen kann ein zweiter Scan dem
ersten nicht widersprechen: die Datei konnte nur wachsen, ein geschlossener
Port blieb für immer „offen", und auf „hat das Abschalten von SMB auf der Box
etwas geändert?" gab es keine Antwort. Ohne das Gedächtnis verschwände die
Antwort mit ihm: man sähe, dass etwas weg ist, aber nicht, seit wann.

Zwei Regeln halten den Stand ehrlich:

- **Nur eine Antwort darf als „zu" gelten.** Drei Ausgänge, nicht zwei: offen,
  zu (der Gegenüber antwortet mit RST) und **keine Antwort** (Zeitüberschreitung,
  nicht erreichbar). Schweigen über Port 3306 heißt „nicht gefragt", nicht
  „nicht da". Ein Dienst, der langsam antwortet, ist offen und nicht zu —
  gemessen am 05.12.2026: das NAS auf .86 hatte 445 offen, während der
  2-Sekunden-Verbindungsaufbau ins Leere lief. Ports außerhalb des geprüften
  Bereichs behalten ihren Eintrag.
- **Ein Port, der wiederkommt, verlässt das Gedächtnis.** Das korrigiert einen
  Scan, der in eine geschlossene Schale lief, ohne dass jemand die Datei von
  Hand aufräumt.

Das Datum im Bericht kommt aus dem Verlaufsspeicher, nicht aus `netkb.csv`:
der weiß, welcher Lauf den Port zuletzt offen sah. Die beiden Speicher dürfen
nicht verschiedene Geschichten erzählen — der Verlauf ist die Prüfspur, die
CSV ist die Gegenwart.


Die Zahl auf dem Display ist kein Bedrohungsanzeiger. Sie zählt Zeilen, die eine
Schwachstellen-Datenbank gegen einen Versions-Fingerabdruck abgeglichen hat.
Auf diesem Gerät kam dabei „Zerologon" (eine Windows-Netlogon-Lücke) auf einem
Linux-Samba-Server heraus, weil der Fingerabdruck nur `Samba smbd 4` sagte.

### Drei Stufen, und nur die letzte ist rot

| Stufe | Wann | Bedeutung |
|---|---|---|
| **ungeprüft** | der Fingerabdruck trägt keine exakte Version (`Samba smbd 4`) | ein Familien-Treffer, kein Befund |
| **bedingt** | die CVE braucht eine bekannte Option (DNSSEC, DHCP-Split-Relay, SMBv1) und wir kennen die Einstellung | nur erreichbar, wenn sie an ist |
| **bestätigt** | exakte Version, innerhalb des betroffenen Bereichs | hier lohnt Handeln |

Das Werkzeug muss sagen, von welcher Stufe es redet. Eine rote Zahl, die alle
drei mischt, erzieht den Nutzer dazu, Rot zu ignorieren.

### Empfehlungen kommen aus einer Tabelle, nicht aus einem Modell

`advice.json` bildet Produkt und — wo nötig — CVE auf eine konkrete Handlung ab:
„Samba: SMBv1 abschalten, smbd aktualisieren", „Pi-hole FTL ≥ 6.9",
„Dropbear ≥ 2025.89". Deterministisch, offline, im Diff prüfbar, und sie kann
keinen Schritt erfinden, den es nicht gibt. Ein Sprachmodell, das eine Abhilfe
halluziniert, ist schlimmer als gar keine Empfehlung.

### Wo es erscheint

- **Web-Oberfläche:** je Host der Befund mit Stufe und Handlung.
- **Display:** liegen offene Befunde vor, zeigt die Sprechblase den obersten
  Kurztipp statt eines Filmzitats — eine Zeile, umbrochen, einer je Bild.

### Warum keine AI auf dem Gerät

Auf dem Gerät gemessen: 462 MB RAM, 65 MB frei, vier Kerne. Ein 0,5B-Modell in
4-bit braucht mehr als der freie Speicher und antwortet mit einstelligen
Tokens pro Sekunde. Ein Modell gehört nicht auf dieses Gerät.

Über eine API ist es als **Erklärungsschicht** denkbar — einen Befund in einen
Satz übersetzen, den ein technischer Laie versteht —, nie als Instanz für
Schwere oder Abhilfe. Das bleibt bei Tabelle und Versionsvergleich.

### Optional: ein Modell als zweite Stimme, nie als Richter

Die Regeltabelle entscheidet. Ein Modell darf einen Satz ergänzen, den ein
technischer Laie versteht — nichts weiter. Text aus einem Modell wird in der
Oberfläche als solcher gekennzeichnet, weil er nicht prüfbar ist.

**Zwei Wege zu reden, plus einer, der mitläuft:**

| Stil | Endpunkt | Deckt ab |
|---|---|---|
| `openai` | `POST {base}/chat/completions` | OpenAI, DeepSeek, OpenRouter, Groq, LM Studio und jedes Ollama im Netz (`/v1`) |
| `anthropic` | `POST {base}/v1/messages` | Anthropic und kompatible Gateways |

Ollama braucht keinen dritten Weg: Es spricht das OpenAI-Schema unter `/v1`.
Dieselbe Wahl hat das Projekt Chimera getroffen, und es ist ein Codeweg weniger.

**Leitplanken, keine Geschmacksfragen:**

- Standardmäßig aus. Je Gerät einschaltbar, mit Modellname und einem Schlüssel,
  den der Nutzer liefert.
- Der Schlüssel kommt aus einer Umgebungsvariable; er wird nie in die
  Konfiguration geschrieben, die die Web-Oberfläche ausliefert, nie
  protokolliert, nie in der Verlaufsdatenbank abgelegt.
- Nur aufgerufen, wenn Befunde vorliegen, höchstens einmal je Host und Lauf.
- Ein Fehler (Timeout, 401, Kontingent) ist still: der Tipp fällt auf die
  Regeltabelle zurück. Der Scan wartet nie auf ein Modell.
- Das Modell darf Stufe und Handlung nicht ändern und keine Schritte erfinden.
  Seine Ausgabe heißt überall „Erklärung (KI)".

## 9a. Der Bericht

Das Gerät misst; der Bericht ist das, was das Gerät verlässt. Er existiert für
einen Leser in Eile: wer die Löcher stopfen muss — Mensch oder Agent.

### Zwei Quellen, und sie sagen Verschiedenes

| Quelle | Beantwortet | Beantwortet nicht |
|---|---|---|
| `history.report()` | was im Netz steht, welche Ports offen sind, was seit dem letzten Lauf kam oder ging | ob etwas *gefährlich* ist |
| `findings.hole()` | welches Produkt in welcher Version in welchem veröffentlichten Bereich liegt, mit Stufe und Handlung | auf welchem Port es sitzt (bis der Befund einen trägt) |

Der Bericht führt beide je Host zusammen. Keine Quelle allein ist ein Bericht:
eine Portliste ohne Einordnung ist Rauschen, eine CVE-Liste ohne Host ist nicht
handelbar.

### Was der Bericht nicht behaupten darf

- **Ein Exploit sei gelaufen.** Nichts wurde ausgeführt. „Würde funktionieren"
  heißt: die erkannte Version liegt im veröffentlichten Bereich. Wie sicher das
  ist, sagt die Stufe.
- **Es gebe keine schwachen Passwörter.** Bruteforce ist standardmäßig aus, eine
  leere Zugangsdatenliste heißt also *nicht geprüft*, nicht *keine vorhanden*.
  Der Bericht nennt, welche Angriffsaktionen zum Messzeitpunkt aus waren.
- **Das Netz sei sauber.** Nur antwortende Ports wurden angesehen, zu einem
  Zeitpunkt.

### Aufbau

Ein Verzeichnis, gepackt als `tar.gz` in `data/output/reports/`:

```
bericht.md     der Bericht für Menschen, von oben lesbar
befunde.json   dasselbe maschinenlesbar, mit Formatnummer in der Datei
gegenpole.md   je Angriffsfähigkeit die defensive Entsprechung, die gemessen wurde
LIESMICH.md    was im Paket ist und wie man das JSON liest
```

`befunde.json` ist der Vertrag mit einem Agenten: Formatnummer, Zeitstempel,
Zahlen, je Befund (`host`, `port`, `produkt`, `dienst`, `version`, `cve`, `note`,
`stufe`, `grund`, `handlung`, `quelle`) und die Gegenpole.

### Gegenpole

Zu jeder Fähigkeit des ursprünglichen Angriffswerkzeugs gehört eine Frage, die
dieses Gerät *ohne* den Angriff beantwortet: Passwort-Anmeldung offen und
erreichbar (statt Passwörter zu raten), offene Freigaben (statt Dateien zu
kopieren), vorhandene Zombie-Marker (statt welche zu setzen), Version im
veröffentlichten Bereich (statt einen Exploit abzufeuern). Die Liste steht in
`report.py` und wird im Bericht mitgedruckt, damit der Unterschied sichtbar ist.


### Wer die Prüfungen aufruft

Eine Prüfung, die niemand startet, ist ein Kommentar. `smbcheck` und
`webcheck` gab es seit dem 04.12.2026, sie lieferten JSON auf der Konsole und
sonst nichts — kein Lauf über das Netz, keine Zeile auf der Befunde-Seite, keine
im Bericht.

`pruefer.py` ist dieser Lauf: er nimmt die Hosts aus der Wissensdatenbank und
prüft nur dort, wo der Scan den Port offen gesehen hat. Das Ergebnis liegt in
`data/state/pruefer.json`, und Befunde-Seite wie Bericht lesen es von dort. Der
Takt ist eigen (`pruefer_intervall_minuten`, Vorgabe 30) und nicht an den
Leerlauf gebunden — lange Bruteforce-Läufe würden ihn aushungern, derselbe
Fehler, den der Schwachstellen-Lauf schon einmal gemacht hat.

Diese Ergebnisse sind **keine** CVE-Befunde und dürfen nicht mit ihnen vermischt
werden. Ein fehlender Sicherheits-Header ist eine Eigenschaft des Dienstes, kein
Eintrag in einer Datenbank mit Note und Versionsbereich. Sie bekommen deshalb
eine eigene Sektion mit eigenen Stufen: `hoch` (dringend), `hinweis`, `ok`.

`ok` wird ausdrücklich mitgeschrieben. Ein Lauf, der nur Probleme auflistet,
sieht wie ein ruhiges Netz aus, auch wenn gar nichts geprüft wurde.

## 10. Was hier bewusst nicht gelöst wird
- **Uhrzeit.** Der Zero 2 W hat keine RTC. Zeit muss aus dem Netz kommen; das
  ist Installationssache.
- **Update-Prüfung und Tailscale.** Eigenes Betriebsrepo, damit sie den
  Upstream-Merge nicht blockieren.

## 11. Arbeitsregeln
- **Design zuerst.** Wer etwas ändert, das hier beschrieben ist, ändert zuerst
  dieses Dokument.
- **Blaupause:** `design.md` (was und warum), `roadmap.md` (was als Nächstes),
  `changelog.md` (was passiert ist). Keine Datei ist ein Arbeitsprotokoll.
- **Changelog** nach keepachangelog.com, **ohne `Unreleased`-Block** — offene
  Vorhaben stehen in der Roadmap, nicht doppelt.
- **Sprache folgt dem Original-Repo: Englisch führt.** `blaupause/*.md` ist
  englisch, die deutsche Fassung liegt als `*-de.md` daneben — dieselbe Regel
  wie in den anderen Projekten (`README.md` / `README-de.md`).
- **Ein Versionssprung bricht keine Installation.** Ein neues Release ändert
  bestehende Installationen über den Installer, nie über eine Notiz.
- **Release-Schnitte werden getaggt, Zwischenstände nicht.** Interne Reihe
  `v0.1.0-alpha.1`, `-alpha.2`, …; ein Stand wird erst getaggt, wenn er auf
  echter Hardware gelaufen ist. Geräte ziehen das höchste `vX.Y.Z` per
  `sort -V` (sonst gilt `v1.9.0` > `v1.10.0`). Tags sind unveränderlich:
  Fehler → neues Patch-Release, nie ein verschobenes Tag.
