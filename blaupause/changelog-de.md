# Changelog

Alle nennenswerten Änderungen. Englisch führt (das Original-Repo ist englisch),
das hier ist die deutsche Fassung `changelog-de.md`.

**Format:** [Keep a Changelog](https://keepachangelog.com/de/1.1.0/) —
je Fassung die Abschnitte *Hinzugefügt*, *Geändert*, *Veraltet*, *Entfernt*,
*Behoben*, *Sicherheit*, **eine Zeile je Änderung**: was sich für den Nutzer
ändert. Kein Warum, keine Messwerte, keine Testnummern.

**Bewusste Abweichung:** Es gibt **keinen `Unreleased`-Block.** Was noch nicht
fertig ist, steht in `roadmap.md`. Ein Changelog, der Vorhaben führt, wird zur
zweiten Roadmap und driftet von ihr weg.

**Versionierung:** eigene Zählung dieses Forks, unabhängig von
`version.txt` aus Upstream. Pre-Alpha bleibt ungetaggt.

## [0.1.1] — 2026-12-01

Erster Lauf auf echter Hardware (DietPi, Debian 13). Was dabei herauskam.

- Der Installer holt `freerdp2-x11`: die RDP-Aktionen rufen `xfreerdp` auf, das
  nie installiert war — jeder RDP-Versuch endete mit „failed", ohne zu sagen warum.

- Der Schwachstellen-Lauf wartet nicht mehr auf einen Leerlauf: er hat einen
  eigenen Abstand, lange Bruteforce-Läufe können ihn nicht mehr aushungern.

- Die Verbinder drehen nicht mehr, während ihre Fäden laufen. Eine Schleife
  fragte `queue.empty()` ohne Pause ab und hielt einen Kern während des ganzen
  Laufs bei 100 % — gemessen 101 % vorher, 7 % nachher auf dem Pi. Jetzt wird
  alle 250 ms nach den Fäden gesehen.

- Der Orchestrator-Faden stirbt nicht mehr alle paar Minuten. Der Hauptfaden lief
  direkt nach dem Start der anderen aus; Python begann dann mit dem Herunterfahren
  des Interpreters, während die Fäden weiterarbeiteten, und `concurrent.futures`
  nahm jede neue Arbeit ab („cannot schedule new futures after interpreter
  shutdown"). Der Hauptfaden wartet jetzt auf den Bjorn-Faden.
- Mit der Gleichzeitigkeit bekommt jeder Host-Job eine eigene Aktionsinstanz (die
  Aktionen tragen Warteschlange und Sperrzähler); die Kopie übernimmt
  `action_name`, `port` und `b_parent_action` von der geladenen Instanz, weil die
  aus der Aktionsliste kommen und nicht aus der Klasse.

- Die Ollama-Suche findet Server, die der letzte Scan nicht gesehen hat: der
  Port-Test läuft über das ganze /24 (schneller TCP-Test, dann `/api/tags` bei den
  Antwortenden). Drei Fehler ließen den ersten Lauf „kein Server" melden, während
  einer auf `192.168.178.100` lauschte: die Grenze galt für den *Prüfbereich*
  statt für die Funde (nur die ersten acht Adressen wurden getestet), der Katalog
  kannte keines der neueren Modelle, und die Größengrenze stand fest auf 12 statt
  in der Konfiguration. Mit allen drei Korrekturen wählt er aus achtzehn
  angebotenen Modellen `qwen3.6:27b` (Rang 96); ein `:cloud`-Eintrag bleibt außen
  vor.

### Behoben

- Der Installer läuft auf Debian 13: Abhängigkeiten werden nach Namen
  installiert, weil das gepinnte `Pillow 9.4.0` für Python 3.13 nicht baubar ist.
- Die Anzeige startet auf einem frischen System: `gpiozero`, `spidev` und
  `lgpio` kommen aus der Distribution, und die virtuelle Umgebung sieht sie.
- `logrotate` und `iproute2` werden als Abhängigkeit installiert; Dienstlog und
  Adresserkennung brauchen sie.
- Die Web-Oberfläche startet unter Python 3.13: `cgi` ist aus der
  Standardbibliothek entfernt, der Upload-Parser nutzt jetzt `email`.
- Die Telnet-Aktionen laufen unter Python 3.13 wieder: `telnetlib` ist
  entfernt, ein kleiner kompatibler Client liegt dem Projekt bei.
- Die Anzeige zeigt den WLAN-Zustand: `iwgetid` liegt in `/usr/sbin`, das in
  der Dienstumgebung nicht im Pfad stand.

- Die Zähler zählen kein `.gitkeep` mehr: ein frisches Gerät meldete einen
  Zombie und eine gestohlene Datei, bevor es überhaupt gescannt hatte.
- Die Anzeige zeichnet nur noch neu, wenn sich das Bild wirklich ändert.
  Vorher lief alle drei Sekunden ein Voll-Refresh — auf einem 3-Farb-Panel
  Sekunden Flackern für dasselbe Bild.

- Rot ist wieder auf dem Panel: das Moduszeichen liegt auf der roten Ebene, und
  die rote Ebene wird als `screen_red.png` ausgeliefert, damit man sie prüfen
  kann.
- Der Dienst startet auf DietPi: ohne `nmcli` stürzte die WLAN-Prüfung ab und
  die Web-Oberfläche kam nie hoch.

### Sicherheit
- Ein eingespieltes Archiv kann nicht mehr aus dem Zielverzeichnis
  heraus schreiben: Upload-Namen werden auf den reinen Dateinamen reduziert,
  Archiveinträge vor dem Entpacken geprüft.

## [0.1.0] — 2026-11-30

Erste Fassung, die auf dem Pi Zero 2 W mit 3-Farb-Panel lauffähig ist.
Nicht getaggt, bis sie auf echter Hardware gelaufen ist.

- Eine Befunde-Seite (`/findings.html`) zeigt je Host Stufe, CVE, Score und die
  Handlung und bietet einen Knopf, um die NVD-Bereiche nachzuladen - kein
  heimlicher Netzverkehr beim Seitenaufbau.
- Produkt und Version stammen jetzt aus der CPE-Zeile, wenn der Dienstname
  lügt: „Werkzeug httpd 3.1.8 (Python 3.13.5)" wird als CPython 3.13.5 beurteilt,
  nicht als 3.1.
- Eine gekürzte Version („4") wird nicht mehr wie 4.0.0 verglichen: liegt die
  Grenze des Bereichs in 4.x, heißt es „ungeprüft" statt „bestätigt".

- Jede Stehl-Aktion überspringt Dateien in einem `data_stolen`-Ordner, nicht nur
  SSH. SMB, FTP, RDP und Telnet nahmen jeden passenden Dateinamen und hätten
  Bjorns eigene Beute erneut kopiert — bei jedem Lauf eine Ebene tiefer.
- Der erste automatische Test: `tests/test_selbstschutz.py` fährt die echten
  Filter gegen einen echten Dateibaum und eine nachgebaute SMB-Verbindung. Eine
  fünfte Prüfstufe (`tests`) lässt ihn lokal und in der CI laufen; ohne den
  Schutz wird er rot — Gegenprobe gemacht.

- Anmeldeversuche werden getaktet: vier Fäden statt vierzig, 250 ms zwischen
  zwei Versuchen und 300 s Pause nach 20 Fehlschlägen — je Ziel. Gegen echte
  Hardware sind vierzig Fäden ohne Pause der Weg in die Kontosperre.
- Zwei Tests sichern das ab: `test_takt.py` prüft das Verhalten (Pausen, Sperre,
  Zurücksetzen bei Treffer, unbrauchbare Werte fallen auf die Vorgabe),
  `test_takt_verdrahtung.py` prüft, dass kein Verbinder auf feste 40 zurückfällt.

- Die Verdrahtung des Orchestrators hat einen Test: `tests/test_orchestrator.py`
  fährt die echten `neue_aktion`, `host_aktion` und `process_alive_ips` mit
  ersetzter Umgebung. Er fängt alle drei Fehler, die beim Bau der
  Gleichzeitigkeit auftraten — fehlende Aktionsattribute, Zeilen-`dicts` als
  Pool-Schlüssel und ein abstürzender Host, der den Lauf mitreißt. Gegenprobe
  gemacht: die ersten beiden machen den Test rot.

- Optionales AI-Fenster, standardmäßig aus: `erklaeren.py` lässt ein Modell einen
  Satz zu einem Befund sagen. Nur zwei Wege — OpenAI-kompatibel
  (`/chat/completions`) und Anthropic-kompatibel (`/messages`) — damit OpenAI,
  DeepSeek, OpenRouter, LM Studio und jedes Ollama im Netz abgedeckt sind. Die
  Handlung kommt weiter aus `advice.json`; das Modell darf sie erklären, nie
  ändern. Der Schlüssel steht nicht in der Konfiguration: `ai_key_env` nennt die
  Umgebungsvariable. Fehlender Schlüssel, fehlendes Modell oder ein gescheiterter
  Aufruf ergeben „keine Begründung" mit Grund, nie einen Fehler. Die Befunde-Seite
  hat je Produkt einen Knopf „Begründung holen".

- Update-Prüfung: `/update` meldet, wie weit das Gerät hinter
  `origin/<Zweig>` liegt und ob der Arbeitsbaum verändert ist — beides, weil ein
  schmutziger Baum jedes Einspielen scheitern lässt. Gemessen, nie eingespielt;
  für `update_check_hours` gehalten.
- Ollama-Suche: `/ollama/suchen` liest `/api/tags` der gesehenen Hosts und wählt
  das beste Modell aus einem geprüften Katalog (`ollama-modelle.json`). Cloud- und
  Fernmodelle fliegen über den Namen und das Feld `remote_host` raus, unbekannte
  nur mit ausdrücklichem Schalter, eine Größenobergrenze hält die Auswahl schnell.
  Ein Fund wird gemeldet; benutzt wird er nur bei `ai_ollama_auto` — ein Satz,
  höchstens 20 Aufrufe je Stunde, jeder Aufruf protokolliert.

- Berichtsgenerator (`report.py`): führt die beiden Quellen zusammen, die es
  schon gab — `history.report()` (was im Netz steht, was sich geändert hat) und
  `findings.hole()` (Stufe und Handlung) — in ein Verzeichnis mit `bericht.md`,
  `befunde.json`, `gegenpole.md` und `LIESMICH.md`, gepackt als tar.gz in
  `data/output/reports/`. Er sagt, was **nicht** geprüft wurde: bei ausgeschaltetem
  Bruteforce heißt eine leere Zugangsdatenliste „nicht geprüft", nicht „keine".
- Prompt Injection ist im Format behandelt: jedes Feld trägt seine `herkunft`
  (`geraet`, `katalog`, `nvd`, `urteil`, `scan`); geräteseitiger Text (Banner,
  Hostname, Zertifikat) wird von Steuerzeichen befreit, in der Länge begrenzt und
  als Datum gekennzeichnet — ein Hostname kann den lesenden Agenten nicht ansprechen.

- SMB-Prüfung (`smbcheck.py`): ein SMB2-NEGOTIATE, keine Sitzung, keine Anmeldung.
  Sie meldet, ob der Server Signierung verlangt, nur erlaubt oder gar nicht kann.
  Wer 3.1.1 ohne Kontextdaten anbietet, bekommt von einem korrekten Server
  STATUS_INVALID_PARAMETER — auf dem Gerät gelernt, behoben durch Dialekte bis
  3.0.2. Erstes Ergebnis: das NAS (192.168.178.86) handelt 3.0.2 aus, Signierung nur
  möglich, damit bleibt NTLM-Relay möglich.

### Hinzugefügt

- Unterstützung für das 3-Farb-Panel `epd2in13b_V4`; Schwachstellen,
  Zugangsdaten und Zombies erscheinen in Rot.
- Eigene IP-Adressen werden beim Start automatisch auf die Sperrliste gesetzt.
- `blaupause/` mit Design, Roadmap und Changelog.

### Hinzugefügt

- Zombies werden verbucht: ein Host mit funktionierenden SSH-Zugangsdaten
  bekommt einen Marker und eine Datensatzdatei, damit der Zähler auf der
  Anzeige etwas Echtes zeigt.

- Der Mindestabstand zwischen zwei Bildern ist in der Web-Oberfläche
  einstellbar: ein Schieberegler von einer Minute bis zu einem Tag, sieben
  Vorgaben (5 min bis 24 h) und eine freie Eingabe in Tagen, Stunden und
  Minuten. Alle drei schreiben denselben Wert.

- `tools/fetch-wordlists.sh` holt öffentliche Listen (SecLists) als Testdaten
  und beschneidet die Arbeitsdatei, weil der Bruteforce selbst keinen Deckel hat.

- Jeder Dienststart zieht einen zufälligen Block aus den Wortlisten (200
  Passwörter, 20 Benutzernamen voreingestellt). Der Rest wartet in einer
  Schlange: über mehrere Läufe kommt jeder Eintrag einmal dran, ohne dass ein
  einzelner Lauf Stunden dauert.

- Der Schwachstellen-Lauf ist standardmäßig an und prüft die Ports unmittelbar
  vorher neu, statt einem Scan zu vertrauen, der Stunden alt sein kann.

- Die Schwachstellen-Ausgabe wird gefiltert: nur echte CVEs, je CVE die höchste
  Bewertung, die fünf schwersten, nichts unter 4.0. vulners lieferte für einen
  Host 64 Zeilen, darunter eine Platzhalter-Kennung und Einträge mit 0.0.

- Das Gerät hat jetzt ein Gedächtnis: jeder Durchlauf landet in
  `data/state/bjorn.db` (SQLite, WAL) und in `data/state/history.md`, und
  `/history` liefert es als JSON. Hosts, Ports, CVEs, Zugangsdaten und Zombies
  tragen ersten und letzten Sichtungspunkt.

- Eine Seite „Verlauf" zeigt, was das Gerät erinnert: letzter Lauf, Hostzahl,
  offene Ports, Schwachstellen und Zugangsdaten, je Host erster und letzter
  Sichtungspunkt, seit dem Lauf davor aufgegangene oder geschlossene Ports und
  die schwersten CVEs.

- Änderungen werden in beide Richtungen gezählt: ein Host, der nicht mehr
  antwortet, und ein Port, der zugeht, sind ebenfalls Änderungen. Verschwundene
  Hosts werden markiert statt gelöscht, und die Seite zeigt sie als „nicht mehr
  gesehen".

- Befunde werden eingeordnet statt gezählt: `advisor.py` und `advice.json`
  sortieren einen Datenbank-Treffer als ungeprüft oder bedingt ein, nennen die
  Voraussetzung und die Handlung. Eine Windows-Lücke auf einem Linux-Dienst wird
  verworfen statt angezeigt.

- Befunde tragen ein Urteil aus der NVD: die betroffenen Versionsbereiche
  werden je CVE einmal geholt und zwischengespeichert; liegt die Version
  außerhalb, fällt der Befund weg. Beim Pi-hole verschwanden so zwei von drei
  Befunden nach dem FTL-Update.

- Die NVD wird einmal je **Produkt** gefragt statt je CVE: eine Anfrage liefert
  alle CVEs dieses Produkts samt Versionsbereichen (dnsmasq: 39 CVEs in 40 kB).
  Der Index bleibt eine Woche liegen, ein zweiter Scan braucht kein Netz.

- Die Sprechblase trägt den obersten Kurztipp statt eines Filmzitats, wenn
  Befunde offen sind; ein neuer Tipp umgeht den Mindestabstand zwischen Bildern
  einmal — eine Meldung ist keine Kosmetik. Auf dem Panel geprüft:
  „SMBv1 aus, smbd 4.6.12+".
- Der Webserver behält Port 8000 über Neustarts. Ohne allow_reuse_address blieb
  der alte Socket in TIME_WAIT und die Oberfläche wich still auf 8001 aus.

- Ein abgeschlossener Schwachstellen-Lauf stößt den NVD-Abgleich selbst an
  (eine Anfrage je Produkt, im Hintergrund, eine Woche haltbar) — „ungeprüft"
  verschwindet damit ohne Zutun.

- Zwei bis drei Hosts werden gleichzeitig bearbeitet (`parallel_hosts`, Vorgabe
  3). Eine Sperre oder Taktpause auf einem Ziel hält den Lauf nicht mehr an.
  Jeder Host-Job bekommt eine eigene Aktionsinstanz, weil die Aktionen
  Warteschlange und Sperrzähler tragen; Dateischreiben läuft über eine Sperre.
  Gemessene Obergrenze (tools/messung_real.py, echte SSH-Handshakes auf dem Pi):
  ein Job 11,4 Versuche/s bei 19 % CPU, vier Jobs 56,8/s bei 94 %, sechs Jobs
  52,9/s bei 92 %. Die Grenze ist die GIL, nicht die Kerne: ein Prozess kommt
  nicht über etwa 57 Versuche/s, vier Jobs belegen also schon einen ganzen Kern.

### Geändert

- Die Web-Oberfläche verlangt Benutzername und Passwort.
- Die Anzeige wird je Bild nur noch einmal gezeichnet statt zweimal.
- `shared.py` erzeugt die Anzeige-Anbindung nicht mehr doppelt.

### Behoben

- Das Gerät greift sich nicht mehr selbst an und stiehlt nicht mehr seine
  eigene Beute.
- Gestohlene Dateien werden nicht mehr in immer neue Beuteordner kopiert.
- Die Anzeige erkennt das 3-Farb-Panel und stürzt beim Start nicht mehr an
  fehlenden Anzeigewerten ab.

### Sicherheit

- Ohne gesetztes Passwort verweigert die Web-Oberfläche jede Anfrage, statt
  jedem zu antworten.
- Über HTTP sind nur noch Dateien unter `web/` erreichbar; Beute, Zugangsdaten,
  Konfiguration und Quelltext nicht mehr.
