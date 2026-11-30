# Roadmap

Nur Vorhaben, thematische Abschnitte in Prioritätsreihenfolge. Keine
Prioritätsstufen — ein Abschnitt sagt, *warum* etwas dort steht, ein „P1" sagt
das nicht.

Hier wird nichts abgehakt. Erledigtes gehört ins `changelog.md`; eine Roadmap
voller `[x]` behauptet nach einem Jahr „nichts offen" und liegt falsch.

## Blockierend — vorher gilt nichts als fertig

- [ ] **Panel mit eigenen Augen bestätigen**
      Das Bild wird gerendert und ausgeliefert (gemessen: 122×250, vollständiges
      Layout, alle Zähler auf 0, WLAN-Symbol sichtbar), aber ob das Panel es
      wirklich zeigt und wie die rote Ebene wirkt, sieht nur, wer davor steht.

- [ ] **Zweite Installation ohne Handarbeit**
      Der erste Lauf brauchte vier Handgriffe (GPIO-Pakete, PATH, Wireless-Tools,
      die Python-3.13-Module). Alle stecken jetzt im Installer, aber dass eine
      frische Karte ohne Eingriff durchläuft, hat noch niemand belegt.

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
