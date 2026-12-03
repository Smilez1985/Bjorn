#!/usr/bin/env python3
"""Prüfstufen für dieses Repo — jede Stufe eigenständig, jede selbstheilend.

Warum so: Fehlt auf einem Gerät ein Werkzeug, ist „rot, aber benannt" nicht
genug. Die Stufe installiert das Fehlende und wiederholt sich einmal. Erst wenn
die Installation scheitert, ist die Stufe rot — und dann mit Grund.

Aufruf:
    python3 tools/checks.py              # alle Stufen
    python3 tools/checks.py ty ruff      # nur diese
    python3 tools/checks.py --list       # Stufen anzeigen
    python3 tools/checks.py --no-install # nichts nachinstallieren (CI-Prüfmodus)

Rückgabe: 0 wenn alle Stufen grün, 1 sonst.
"""

import os
import shutil
import subprocess
import sys
import time

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = sys.executable
INSTALL = "--no-install" not in sys.argv


def lauf(befehl, timeout=600, cwd=REPO):
    """Befehl ausführen, Ausgabe und Rückgabewert zurückgeben."""
    try:
        p = subprocess.run(befehl, cwd=cwd, capture_output=True, text=True, timeout=timeout)
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except FileNotFoundError:
        return 127, f"nicht gefunden: {befehl[0]}"
    except subprocess.TimeoutExpired:
        return 124, f"Zeitüberschreitung nach {timeout}s: {' '.join(befehl)}"


# -- Installation ------------------------------------------------------
def installiere_pip(paket, version=None):
    ziel = f"{paket}=={version}" if version else paket
    rc, aus = lauf([PY, "-m", "pip", "install", "-q", "--disable-pip-version-check", ziel], timeout=900)
    return rc == 0, (f"pip install {ziel}" if rc == 0 else aus[-400:])


def installiere_apt(paket):
    if shutil.which("apt-get"):
        rc, aus = lauf(["sudo", "-n", "apt-get", "install", "-y", "-qq", paket], timeout=900)
        if rc == 0:
            return True, f"apt install {paket}"
        return False, aus[-400:]
    if shutil.which("apk"):
        rc, aus = lauf(["apk", "add", "--no-cache", paket], timeout=900)
        return rc == 0, (f"apk add {paket}" if rc == 0 else aus[-400:])
    return False, "weder apt-get noch apk vorhanden"


def installiere_binary(name, url):
    """Für Werkzeuge, die es nicht als Paket gibt (actionlint)."""
    ziel = os.path.join("/usr/local/bin", name)
    if not os.access("/usr/local/bin", os.W_OK):
        ziel = os.path.expanduser(f"~/.local/bin/{name}")
        os.makedirs(os.path.dirname(ziel), exist_ok=True)
    rc, aus = lauf(["sh", "-c", f"curl -fsSL {url} | tar -xz -C /tmp && install -m755 /tmp/{name} {ziel}"],
                   timeout=300)
    return rc == 0, (f"{name} nach {ziel}" if rc == 0 else aus[-400:])


# -- Die Stufen --------------------------------------------------------
def stufe_ty():
    """Typprüfung (astral). Konfiguration in pyproject.toml, Altlast in der Baseline."""
    befehl = ["ty", "check", ".", "--baseline", "ty-baseline.json"]
    return befehl, "1.1.0", lambda: installiere_pip("ty", "1.1.0")


def stufe_ruff():
    """Lint (astral). Konfiguration in pyproject.toml, kein Autofix im Prüflauf."""
    befehl = ["ruff", "check", "--no-fix", "."]
    return befehl, None, lambda: installiere_pip("ruff")


def stufe_shellcheck():
    """Shell-Skripte."""
    skripte = []
    for wurzel, _, dateien in os.walk(REPO):
        if "/.git" in wurzel:
            continue
        for d in dateien:
            if d.endswith(".sh"):
                skripte.append(os.path.join(wurzel, d))
    befehl = ["shellcheck", "--severity=error"] + sorted(skripte) if skripte else ["true"]
    return befehl, None, lambda: installiere_apt("shellcheck")


def stufe_actionlint():
    """GitHub-Workflows."""
    befehl = ["actionlint"]
    url = ("https://github.com/rhysd/actionlint/releases/download/"
           "v1.7.7/actionlint_1.7.7_linux_arm64.tar.gz")
    if os.uname().machine in ("x86_64", "AMD64"):
        url = url.replace("arm64", "amd64")
    return befehl, None, lambda: installiere_binary("actionlint", url)


STUFEN = {
    "ty": stufe_ty,
    "ruff": stufe_ruff,
    "shellcheck": stufe_shellcheck,
    "actionlint": stufe_actionlint,
}


def ausfuehren(name):
    """Eine Stufe laufen lassen; fehlt das Werkzeug, installieren und wiederholen."""
    befehl, version, installieren = STUFEN[name]()
    start = time.time()
    rc, aus = lauf(befehl)

    if rc == 127 and INSTALL:
        print(f"[{name}] Werkzeug fehlt — wird installiert …", flush=True)
        ok, meldung = installieren()
        if not ok:
            return name, False, f"Installation fehlgeschlagen: {meldung}", time.time() - start
        rc, aus = lauf(befehl)          # Wiederholung nach der Installation
        if rc == 127:
            return name, False, "nach der Installation weiterhin nicht auffindbar", time.time() - start

    dauer = time.time() - start
    if rc == 0:
        return name, True, "ok", dauer
    if rc == 124:
        return name, False, aus, dauer
    zeilen = [z for z in aus.strip().splitlines() if z.strip()][-12:]
    return name, False, "\n".join(zeilen), dauer


def haupt():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--list" in sys.argv:
        for name in STUFEN:
            print(name, "—", (STUFEN[name].__doc__ or "").strip().splitlines()[0])
        return 0

    namen = args or list(STUFEN)
    unbekannt = [n for n in namen if n not in STUFEN]
    if unbekannt:
        print(f"unbekannte Stufe(n): {', '.join(unbekannt)}", file=sys.stderr)
        return 2

    ergebnisse = []
    for name in namen:
        print(f"\n=== {name}", flush=True)
        ergebnis = ausfuehren(name)
        ergebnisse.append(ergebnis)
        status = "OK" if ergebnis[1] else "FEHLER"
        print(f"[{name}] {status} ({ergebnis[3]:.1f}s)")
        if not ergebnis[1]:
            print(ergebnis[2], flush=True)

    print("\n=== Zusammenfassung")
    for name, ok, _, dauer in ergebnisse:
        print(f"  {'OK   ' if ok else 'ROT  '} {name:12} {dauer:5.1f}s")
    return 0 if all(e[1] for e in ergebnisse) else 1


if __name__ == "__main__":
    sys.exit(haupt())
