# Roadmap

Nur Vorhaben — was als Nächstes kommt, nach Priorität, kurz mit Ziel.
Offene Vorhaben stehen hier und **nicht** im Changelog.

## P1 — muss, bevor das Gerät als „fertig" gilt

- **Patchserie auf dem Gerät einspielen und messen.** Ziel: Dienst startet mit
  der unveränderten `shared.py`-Logik, das Panel zeigt ein vollständiges Bild,
  in den Logs steht kein `imagegen`-Fehler mehr.
- **Passwort setzen und Anmeldung im Alltag prüfen.** Ziel: ohne Anmeldung
  keine Antwort, mit Anmeldung alle Seiten wie bisher.
- **Eigene Altlasten aus der NetKB entfernen.** Ziel: die Einträge des Geräts
  unter seinen früheren Adressen verschwinden aus `netkb.csv`, damit die
  Anzeige keine Geisterziele mehr zählt.

## P2 — als Nächstes

- **Update-Prüfung im Betriebsrepo.** Ziel: das Gerät erkennt, ob es hinter
  `upstream/main` liegt, und zeigt es in der Oberfläche an; das Einspielen
  bleibt ein ausdrücklicher Schritt.
- **Selbstschutz für alle Steal-Aktionen.** Ziel: die Rekursionssperre gilt
  auch für SMB, FTP, RDP und Telnet, nicht nur für SSH.
- **Anmeldung im Web-UI änderbar.** Ziel: Benutzer und Passwort lassen sich
  setzen, ohne die Konfigurationsdatei auf dem Gerät zu bearbeiten.

## P3 — danach

- **Fernzugriff über Tailscale.** Ziel: Zugriff von außen, nachdem die
  Anmeldung steht und geprüft ist.
- **Moderne Schwachstellenerkennung.** Ziel: der Schwachstellenzähler beruht
  auf echten Prüfungen (NSE, Versions- und CVE-Abgleich) statt auf offenen
  Ports; heute steht er dauerhaft auf `0`.
- **Zombie-Mechanismus bei Upstream anregen.** Ziel: entweder ein echter
  Aktionscode für `zombies/` oder das Feld verschwindet aus der Anzeige. Ein
  Zähler, der nie steigen kann, ist eine Lüge auf dem Display.

## Ideen, nicht beschlossen

- Anzeige der Uhrzeit aus dem Netz auf dem Panel (zeigt sofort, ob die Zeit
  stimmt).
- Zweites Panel-Farbschema für die drei roten Werte getrennt abschaltbar.
