# Roadmap

Nur Vorhaben, thematische Abschnitte in Prioritätsreihenfolge. Keine
Prioritätsstufen — ein Abschnitt sagt, *warum* etwas dort steht, ein „P1" sagt
das nicht.

Hier wird nichts abgehakt. Erledigtes gehört ins `changelog.md`; eine Roadmap
voller `[x]` behauptet nach einem Jahr „nichts offen" und liegt falsch.

## Blockierend — vorher gilt nichts als fertig

- [ ] **Patchserie auf dem Gerät einspielen und messen**
      Der Code ist noch nie auf Hardware gelaufen. Bis dahin: Dienst auf einer
      frisch geflashten Karte starten, vollständiges Bild auf dem Panel
      bestätigen, keinen `imagegen`-Fehler in `data/logs/` finden.
      Nächster Schritt: flashen, `install/install-bjorn.sh` laufen lassen,
      `data/logs/service.log` lesen.

- [ ] **Web-Anmeldung setzen und prüfen**
      Die Anmeldung fällt im Zweifel zu — ein unkonfiguriertes Gerät schweigt,
      statt offen zu sein. Der Installer erzeugt ein Passwort in
      `bjorn-web-passwort.txt`.
      Nächster Schritt: unangemeldete Anfrage muss 401 liefern, angemeldete die
      Seiten.

- [ ] **Eigene Altlasten aus der NetKB entfernen**
      Die alte Installation hat sich unter zwei Adressen selbst eingetragen und
      beide als Ziel behandelt. Die IP-Sperre verhindert das künftig, räumt aber
      nicht auf, was schon in `netkb.csv` steht.
      Nächster Schritt: entscheiden zwischen Datenverzeichnis leeren und
      gezielter Bereinigung.

## Kern — offen

- [ ] **Update-Prüfung im Betriebsrepo**
      Das Gerät soll melden, ob es hinter `upstream/main` liegt, und die
      Oberfläche soll es zeigen. Das Einspielen bleibt ein ausdrücklicher
      Schritt.

- [ ] **Selbstschutz für alle Steal-Aktionen**
      Die Rekursionssperre gibt es nur für SSH. SMB, FTP, RDP und Telnet
      treffen weiterhin jede Datei, deren Name in `steal_file_names` steht.

- [ ] **Anmeldung aus der Web-Oberfläche ändern**
      Heute wird das Passwort auf dem Gerät gesetzt. Es sollte dort änderbar
      sein, wo es benutzt wird — ohne zweite Wahrheit über die Konfiguration.

## Später

- [ ] **Fernzugriff über Tailscale**
      Erst nachdem die Anmeldung geprüft ist. Ein ungeschütztes `/reboot` hinter
      einem Tailnet ist schlimmer als eines im lokalen Netz.

- [ ] **Moderne Schwachstellenerkennung**
      Der Schwachstellenzähler hängt an offenen Ports und stand in jedem Lauf auf
      `0`. Gewünscht: echte Prüfungen (NSE, Versions- und CVE-Abgleich).

- [ ] **Zombie-Mechanismus bei Upstream anregen**
      Entweder eine Aktion, die nach `data/output/zombies/` schreibt, oder das
      Feld verschwindet aus der Anzeige.

## Bekannte Einschränkungen

- **Der Zombie-Zähler kann nie steigen.** Keine Aktion schreibt in dieses
  Verzeichnis; das ist Upstream-Verhalten, kein Schaden auf diesem Gerät.
- **Die Uhr kommt aus dem Netz.** Der Zero 2 W hat keine RTC. Ohne NTP läuft das
  Gerät auf dem Datum, das es zuletzt gesehen hat.
- **Ein Panel-Typ ist geprüft:** `epd2in13b_V4`. Andere Treiber behalten den
  alten Ein-Ebenen-Weg, der hier nicht getestet wurde.
- **Jedes Bild ist ein Voll-Refresh.** Ein 3-Farb-Panel kann nicht partiell
  aktualisieren, die Anzeige zeichnet sichtbar neu.

## Offene Enden, benannt

- **Noch nichts gepusht.** Die Patchserie existiert nur als lokale Commits; der
  Installer klont von GitHub und kann deshalb nicht laufen, bis sie draußen ist.
- **Der Installer ist nie gelaufen.** Nur syntaktisch geprüft. Der erste Lauf
  passiert auf der frisch geflashten Karte und braucht wahrscheinlich eine
  Korrektur.
- **`logrotate` deckt nur `service.log` ab.** Die Modullogs rotieren selbst
  (`RotatingFileHandler`, 5 MB × 2).
