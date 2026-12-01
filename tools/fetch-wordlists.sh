#!/bin/bash
# Holt öffentliche Passwort- und Benutzernamenlisten (SecLists) als Testdaten.
#
# Aufruf:  bash tools/fetch-wordlists.sh [anzahl]
#
# Warum begrenzt: der Bruteforce rechnet users x passwords in 40 Threads, ohne
# Deckel. Mit einer vollen Liste sind das Hunderttausende Versuche je Host -
# auf einem Pi Zero 2 W tagelang, und jeder halbwegs vernuenftige Dienst sperrt
# die Quelle vorher aus. Deshalb wird die Arbeitsdatei beschnitten; die
# vollstaendige Liste bleibt als .full daneben liegen.
set -euo pipefail

LIMIT="${1:-1000}"
BJORN_DIR="${BJORN_DIR:-/home/bjorn/Bjorn}"
DICT="${BJORN_DIR}/data/input/dictionary"
PASS_URL="https://raw.githubusercontent.com/danielmiessler/SecLists/master/Passwords/Common-Credentials/Pwdb_top-10000.txt"
USER_URL="https://raw.githubusercontent.com/danielmiessler/SecLists/master/Usernames/top-usernames-shortlist.txt"
STAMP="$(date +%Y%m%d-%H%M)"

mkdir -p "$DICT"

holen() {  # url ziel
    curl -fsSL --max-time 90 "$1" -o "$2" || { echo "Download fehlgeschlagen: $1" >&2; return 1; }
    [ -s "$2" ] || { echo "Leere Datei: $2" >&2; return 1; }
}

echo "== Passwortliste"
TMP="$(mktemp)"
holen "$PASS_URL" "$TMP"
echo "   vollstaendig: $(wc -l < "$TMP") Zeilen"
[ -f "$DICT/passwords.txt" ] && cp "$DICT/passwords.txt" "$DICT/passwords.txt.$STAMP.bak"
cp "$TMP" "$DICT/passwords.full.txt"
head -n "$LIMIT" "$TMP" > "$DICT/passwords.txt"
rm -f "$TMP"
echo "   Arbeitsdatei: $(wc -l < "$DICT/passwords.txt") Zeilen"

echo "== Benutzernamenliste"
TMP="$(mktemp)"
holen "$USER_URL" "$TMP"
echo "   vollstaendig: $(wc -l < "$TMP") Zeilen"
[ -f "$DICT/users.txt" ] && cp "$DICT/users.txt" "$DICT/users.txt.$STAMP.bak"
grep -v '^[[:space:]]*$' "$TMP" > "$DICT/users.txt"
rm -f "$TMP"
echo "   Arbeitsdatei: $(wc -l < "$DICT/users.txt") Zeilen"

U=$(wc -l < "$DICT/users.txt")
P=$(wc -l < "$DICT/passwords.txt")
echo
echo "Kombinationen je Host und Dienst: $((U * P))"
echo "Dateien: $DICT"
echo "Zum Wirksamwerden:  sudo systemctl restart bjorn"
