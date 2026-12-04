# Roadmap

Nur Vorhaben, thematische Abschnitte in Prioritätsreihenfolge. Keine
Prioritätsstufen — ein Abschnitt sagt, *warum* etwas dort steht, ein „P1" sagt
das nicht.

Hier wird nichts abgehakt. Erledigtes gehört ins `changelog.md`; eine Roadmap
voller `[x]` behauptet nach einem Jahr „nichts offen" und liegt falsch.

## Blockierend — vorher gilt nichts als fertig

- [ ] **Zweite Installation ohne Handarbeit**
      Der erste Lauf brauchte vier Handgriffe (GPIO-Pakete, PATH,
      Wireless-Tools, die Python-3.13-Module). Alle stecken jetzt im Installer,
      aber dass eine frische Karte ohne Eingriff durchläuft, hat noch niemand
      belegt.
      Nächster Schritt: zweite Karte flashen, Installer laufen lassen, vergleichen.

## Kern — offen

- [ ] **Bewerten, was nmap nur auflistet**
      Zwölf Hosts antworten auf :80, fünf auf :443, zwei auf :445, vier auf :53 —
      und keiner wird bewertet. Der Scanner kennt Versionen, keine Einstellungen.
      Reihenfolge nach dem, was in diesem Netz tatsächlich steht:
      1. **Web und TLS** (12 + 5 Hosts): ausgehandeltes Protokoll, Zertifikat
         (Ablauf, selbstsigniert, SAN), Sicherheits-Header, ob eine Verwaltungs-
         oberfläche ohne Anmeldung antwortet. Größer als alles andere zusammen.
      2. **SMB** (2 Hosts): Signierung Pflicht?, SMB1 erlaubt?, Gastzugriff. Seit
         Windows 11 24H2 ist „nicht signierend" ein Befund, kein Graubereich — und
         NTLM-Relay ist der realistische Angriff im Heimnetz.
      3. **DNS** (4 Resolver): offene Rekursion, DNSSEC-Validierung, Rebinding.
         Wer DNS besitzt, besitzt das Netz — ohne eine einzige CVE.
      4. **Erkennung jenseits von nmap**: mDNS/SSDP (Matter 5540, Home Assistant,
         MQTT, Ollama 11434, Docker 2375) — Dienste, die nmap ohne Portliste nie sieht.
      5. **SSH-Härtung** (5 Hosts): KEX-/MAC-Algorithmen und strict-kex, getrennt
         von der Version. Terrapin und regreSSHion haben beides gezeigt.
      Jede Prüfung bleibt nicht-invasiv: Handshake, Header, Aushandlung. Kein Login,
      kein Exploit, kein Schreibzugriff.

- [ ] **Ein gefundenes Ollama als Befund auf der Befunde-Seite**
      Die Suche läuft und meldet in eigenem JSON, aber ein offenes Ollama steht
      noch nicht neben den anderen Befunden — dorthin gehört es.

- [ ] **Das AI-Fenster gegen ein echtes Modell**
      Gebaut und gegen einen lokalen Stellvertreter geprüft: Anfrageform, beide
      Dialekte und die Weigerung zu entscheiden sind gedeckt. Es fehlt ein Lauf
      gegen einen echten Endpunkt (Ollama oder eine gehostete API), um zu
      beurteilen, ob der Satz etwas taugt.
      Nächster Schritt: `ai_basis` auf ein Ollama im Netz zeigen und zehn
      Erklärungen lesen.
- [ ] **Update-Prüfung im Betriebsrepo**
      Das Gerät soll melden, ob es hinter `upstream/main` liegt, und die
      Oberfläche soll es zeigen. Das Einspielen bleibt ein ausdrücklicher
      Schritt.

- [ ] **Anmeldung aus der Web-Oberfläche ändern**
      Heute wird das Passwort auf dem Gerät gesetzt. Es sollte dort änderbar
      sein, wo es benutzt wird — ohne zweite Wahrheit über die Konfiguration.

- [ ] **Fernzugriff über Tailscale**
      Erst nachdem die Anmeldung geprüft ist. Ein ungeschütztes `/reboot` hinter
      einem Tailnet ist schlimmer als eines im lokalen Netz.

## Bekannte Einschränkungen

- **Eine Sperre lässt weiterhin alle Fäden dieses Ziels warten.** Andere Hosts
  arbeiten jetzt weiter, das gesperrte Ziel steht bis zum Ablauf still.
- **Die Uhr kommt aus dem Netz.** Der Zero 2 W hat keine RTC. Ohne NTP läuft das
  Gerät auf dem Datum, das es zuletzt gesehen hat.
- **Ein Panel-Typ ist geprüft:** `epd2in13b_V4`. Andere Treiber behalten den
  alten Ein-Ebenen-Weg, der hier nicht getestet wurde.
- **Jedes Bild ist ein Voll-Refresh.** Ein 3-Farb-Panel kann nicht partiell
  aktualisieren, die Anzeige zeichnet sichtbar neu; der Abstand ist einstellbar.
- **Telnet und FTP sind Museumsstücke.** Beide funktionieren, beide sind im
  Heimnetz fast nie erreichbar — die Aktionen melden überwiegend Fehlschläge.
- **Der erste Durchlauf zählt alles als neu.** Ohne Vorgänger gibt es keinen
  Vergleich; die Zahl der Änderungen im ersten Lauf ist die Summe aller Funde.
- **Der Scanner schaut nur auf Ports, die er gesehen hat.** Ein Dienst, der
  später aufgeht, fehlt bis zum nächsten vollen Scan.

## Offene Enden, benannt

- **Die meisten Aktionen haben keine Tests.** Ein Filter (Selbstschutz) ist
  abgedeckt; Orchestrator, Verbinder und Anzeige-Rechnung werden weiterhin von
  Hand gegen ein laufendes Gerät geprüft.
- **Der Installer ist einmal gelaufen.** Er brauchte während dieses Laufs vier
  Korrekturen.
- **`logrotate` deckt nur `service.log` ab.** Die Modullogs rotieren selbst
  (`RotatingFileHandler`, 5 MB × 2).
