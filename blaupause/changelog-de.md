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

## [0.1.0] — 2026-11-30

Erste Fassung, die auf dem Pi Zero 2 W mit 3-Farb-Panel lauffähig ist.
Nicht getaggt, bis sie auf echter Hardware gelaufen ist.

### Hinzugefügt

- Unterstützung für das 3-Farb-Panel `epd2in13b_V4`; Schwachstellen,
  Zugangsdaten und Zombies erscheinen in Rot.
- Eigene IP-Adressen werden beim Start automatisch auf die Sperrliste gesetzt.
- `blaupause/` mit Design, Roadmap und Changelog.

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
