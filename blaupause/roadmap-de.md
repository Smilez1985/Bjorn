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

- [ ] **Befunde einordnen statt zählen**
      Heute sehen ein Datenbank-Treffer und eine echte, erreichbare Lücke gleich
      aus. Drei Stufen nach Design Abschnitt 9: ungeprüft (nur Familie im
      Fingerabdruck), bedingt (bekannte Option nötig), bestätigt (exakte Version
      im betroffenen Bereich).
      Nächster Schritt: die Stufe aus der Versionszeichenkette ableiten, die nmap
      meldet.

- [ ] **Empfehlungskatalog (`advice.json`)**
      Produkt und — wo nötig — CVE bilden auf eine konkrete Handlung ab.
      Deterministisch, offline, im Diff prüfbar, und sie kann keinen Schritt
      erfinden.
      Nächster Schritt: mit den Produkten anfangen, die in diesem Netz wirklich
      stehen (Samba, OpenSSH, Dropbear, Pi-hole FTL, Drucker, FRITZ!Box).

- [ ] **Kurztipp in der Sprechblase**
      Die Blase rendert bereits einen umbrochenen Satz; liegen Befunde vor, soll
      sie den obersten Kurztipp tragen statt eines Filmzitats.
      Nächster Schritt: die Empfehlung je Bild an `bjornsay` geben.

- [ ] **Befunde mit Empfehlung in der Web-Oberfläche**
      Je Host: Stufe, CVE, Score und die Handlung — nicht nur eine Zahl.
      Nächster Schritt: `/history` um die Empfehlung erweitern und darstellen.

- [ ] **Optionales AI-Fenster: zwei Endpunkte, kein dritter**
      `advice.json` entscheidet; ein Modell darf einen erklärenden Satz
      ergänzen. Zwei Codewege decken alles ab: OpenAI-kompatibel
      (`/chat/completions`) für OpenAI, DeepSeek, OpenRouter, LM Studio und jedes
      Ollama im Netz, sowie Anthropic-kompatibel (`/v1/messages`).
      Nächster Schritt: ein `advisor.py` mit `recommend()` aus der Tabelle und
      `explain()` über das Modell, standardmäßig aus, Schlüssel aus der
      Umgebung.

## Später

- [ ] **Update-Prüfung im Betriebsrepo**
      Das Gerät soll melden, ob es hinter `upstream/main` liegt, und die
      Oberfläche soll es zeigen. Das Einspielen bleibt ein ausdrücklicher
      Schritt.

- [ ] **Selbstschutz für alle Steal-Aktionen**
      Die Rekursionssperre gibt es nur für SSH. SMB, FTP, RDP und Telnet
      treffen weiterhin jede Datei, deren Name in `steal_file_names` steht.

- [ ] **Taktung und Ratenbegrenzung**
      Bjorn hämmert: 40 Threads, keine Pause, kein Zurückweichen. Gegen echte
      Hardware heißt das Kontosperren. Eine einstellbare Pause je Host und
      Dienst würde ihn in Netzen benutzbar machen, die kein Labor sind.

- [ ] **Anmeldung aus der Web-Oberfläche ändern**
      Heute wird das Passwort auf dem Gerät gesetzt. Es sollte dort änderbar
      sein, wo es benutzt wird — ohne zweite Wahrheit über die Konfiguration.

- [ ] **Fernzugriff über Tailscale**
      Erst nachdem die Anmeldung geprüft ist. Ein ungeschütztes `/reboot` hinter
      einem Tailnet ist schlimmer als eines im lokalen Netz.

## Bekannte Einschränkungen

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

- **Keine Tests für die Aktionen.** Orchestrator, Verbinder und Anzeige-Rechnung
  haben keine automatische Prüfung; jede Kontrolle bisher war Handarbeit gegen
  ein laufendes Gerät.
- **Der Installer ist einmal gelaufen.** Er brauchte während dieses Laufs vier
  Korrekturen.
- **`logrotate` deckt nur `service.log` ab.** Die Modullogs rotieren selbst
  (`RotatingFileHandler`, 5 MB × 2).
