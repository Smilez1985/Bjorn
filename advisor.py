"""advisor.py - Befunde einordnen und eine Handlung dazu nennen.

Der Zähler auf der Anzeige zählt bisher Datenbank-Treffer. Hier wird daraus eine
Aussage: welches Produkt, wie scharf ist die Version, welche Vorbedingung müsste
erfüllt sein — und was tut man dagegen.

Drei Stufen (Design Abschnitt 9):
    ungeprüft  - der Fingerabdruck trägt keine exakte Version, oder die
                 betroffene Version ist unbekannt
    bedingt    - die CVE braucht eine benannte Vorbedingung
    bestätigt  - exakte Version innerhalb des betroffenen Bereichs

"bestätigt" vergibt dieses Modul heute NICHT: dafür braucht es die betroffenen
Versionsbereiche je CVE (NVD), und die liegen hier noch nicht vor. Ein Befund,
der "bestätigt" behauptet, ohne den Bereich geprüft zu haben, wäre genau die
Panikmache, die wir abstellen wollen.

Aufruf zum Prüfen:
    python3 advisor.py <vuln_scan.txt> [weitere...]
"""

import json
import os
import re
import sys
from dataclasses import dataclass

HIER = os.path.dirname(os.path.abspath(__file__))
KATALOG = os.path.join(HIER, "advice.json")

STUFEN = ("ungeprüft", "bedingt", "bestätigt")


@dataclass
class Befund:
    """Ein CVE, eingeordnet. Getippt, damit weder Leser noch Prüfer raten müssen."""
    cve: str
    score: float | None
    produkt: str | None
    dienst: str
    stufe: str
    grund: str

    def wert(self) -> float:
        return self.score or 0.0


def lade_katalog(pfad=KATALOG):
    with open(pfad, encoding="utf-8") as fh:
        return json.load(fh)


def produkt_aus_dienst(dienst, katalog):
    """Welches Produkt steckt in dieser nmap-Dienstzeile?"""
    klein = (dienst or "").lower()
    for name, eintrag in katalog.get("products", {}).items():
        for muster in eintrag.get("match", []):
            if muster.lower() in klein:
                return name
    return None


def version_scharf(dienst):
    """Trägt der Fingerabdruck eine exakte Version (x.y) oder nur eine Familie?"""
    # Samba smbd 4          -> Familie
    # OpenSSH 10.0p2        -> exakt
    # Dropbear sshd 2025.89 -> exakt
    return bool(re.search(r"\d+\.\d+", dienst or ""))


def stufe(cve, produkt, dienst, katalog):
    """(Stufe, Begründung) für einen Befund."""
    fremd = katalog.get("fremdprodukt", {})
    if cve in fremd.get("windows_only", []) and produkt not in ("fritzbox",):
        return ("verworfen", "Windows-Lücke auf einem Nicht-Windows-Dienst")

    tor = katalog.get("gates", {}).get(cve)
    if tor:
        return ("bedingt", f"Voraussetzung: {tor['needs']}")

    if not version_scharf(dienst):
        return ("ungeprüft", "Fingerabdruck nennt keine exakte Version")
    return ("ungeprüft", "Version bekannt, betroffener Bereich noch nicht geprüft")


def empfehlung(produkt, katalog):
    eintrag = katalog.get("products", {}).get(produkt)
    if not eintrag:
        return None
    return {"action": eintrag.get("action"), "source": eintrag.get("source", "")}


def beurteile(datei, katalog):
    """Eine vuln_scan.txt in Befunde mit Stufe und Handlung übersetzen.

    Die CVEs gehören zum PORT, unter dem nmap sie meldet, nicht zum ersten Dienst
    der Datei. Vorher bekam ein Samba-Host die Empfehlung für seinen Apache auf
    Port 80 - und der Pi-hole die für Dropbear statt für dnsmasq.
    """
    with open(datei, encoding="utf-8", errors="replace") as fh:
        zeilen = fh.read().splitlines()

    aktueller_dienst = ""
    aktuelles_produkt = None
    gesehen = {}

    for zeile in zeilen:
        diensttreffer = re.match(r"^(\d+)/tcp\s+open\s+\S+\s*(.*)$", zeile)
        if diensttreffer:
            aktueller_dienst = diensttreffer.group(2).strip()
            aktuelles_produkt = produkt_aus_dienst(aktueller_dienst, katalog)
            continue
        if "CVE-" not in zeile:
            continue
        treffer = re.search(r"CVE-\d{4}-\d{3,}", zeile)
        if not treffer:
            continue
        wertung = re.search(r"\t(\d+(?:\.\d+)?)\t", zeile)
        cve = treffer.group(0)
        grad, grund = stufe(cve, aktuelles_produkt, aktueller_dienst, katalog)
        if grad == "verworfen":
            continue
        befund = Befund(
            cve=cve,
            score=float(wertung.group(1)) if wertung else None,
            produkt=aktuelles_produkt,
            dienst=aktueller_dienst,
            stufe=grad,
            grund=grund,
        )
        schluessel = (cve, aktuelles_produkt)
        if schluessel not in gesehen or befund.wert() > gesehen[schluessel].wert():
            gesehen[schluessel] = befund

    return sorted(gesehen.values(), key=lambda b: -b.wert())


def haupt():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    katalog = lade_katalog()
    for datei in sys.argv[1:]:
        befunde = beurteile(datei, katalog)
        print(f"\n=== {os.path.basename(datei)}")
        if not befunde:
            print("keine Befunde")
            continue
        nach_produkt = {}
        for b in befunde:
            nach_produkt.setdefault(b.produkt, []).append(b)
        for produkt, liste in nach_produkt.items():
            print(f"\n  Produkt: {produkt or 'unbekannt'}  ({liste[0].dienst})")
            for b in liste[:6]:
                print(f"    {b.stufe:10} {b.cve:20} {b.score}  {b.grund}")
            rat = empfehlung(produkt, katalog)
            if rat:
                print(f"    Handlung: {rat['action']}")
    return 0


if __name__ == "__main__":
    sys.exit(haupt())
