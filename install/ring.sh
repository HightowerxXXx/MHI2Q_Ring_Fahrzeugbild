#!/bin/ksh
# MHI2Q Ring-Fahrzeugbild – Installieren / Wiederherstellen / Original holen
# Aufruf auf der Unit (SSH oder von SD):
#   sh ring.sh export  [ordner]          Original-MAINWIZARD der Unit in [ordner] kopieren (Standard: neben dem Skript)
#   sh ring.sh install [datei.kzb]       neue Datei einspielen (Standard: MAINWIZARD_<MODELL>.kzb neben dem Skript)
#   sh ring.sh restore                   Original zurückspielen
#   sh ring.sh status
# Modell per Umgebungsvariable, Standard Q5 FY:  MODELL=AU426 sh ring.sh status

MODELL=${MODELL:-AU426}
NAME=MAINWIZARD_$MODELL.kzb
ZIELDIR=/eso/hmi/lsd/kzbs/HMISystemEvoHigh
ZIEL=$ZIELDIR/$NAME
BACKUP=$ZIEL.bak
DIR=$(dirname "$0")

msg()  { echo "[Ring] $*"; }
fail() { echo "[Ring] FEHLER: $*"; exit 1; }
size_of() { ls -l "$1" 2>/dev/null | awk '{print $5}'; }

check_unit() {
  [ -f "$ZIEL" ] || fail "$ZIEL nicht gefunden – falsches Modell? (MODELL=$MODELL)"
}
check_file() {
  F="$1"
  [ -f "$F" ] || fail "Datei nicht gefunden: $F"
  K=$(od -A n -c -N 4 "$F" | tr -d ' ')
  [ "$K" = ".KZB" ] || fail "keine kzb-Datei ($F)"
  REF="$ZIEL"; [ -f "$BACKUP" ] && REF="$BACKUP"
  [ "$(size_of "$F")" = "$(size_of "$REF")" ] || fail "Größe passt nicht zum Original ($(size_of "$F") statt $(size_of "$REF") Bytes) – mit ring_tool.py aus DEINER Original-Datei gebaut?"
  msg "Datei ok: $F ($(size_of "$F") Bytes)"
}
prepare() { mount -uw /mnt/app || fail "konnte /mnt/app nicht beschreibbar machen"; }

case "$1" in
  export)
    check_unit
    OUT="${2:-$DIR}"
    SRC="$ZIEL"; [ -f "$BACKUP" ] && SRC="$BACKUP"
    cp "$SRC" "$OUT/$NAME" || fail "Kopieren fehlgeschlagen"
    sync; msg "Original kopiert nach $OUT/$NAME"
    ;;
  install)
    check_unit
    SRC="${2:-$DIR/$NAME}"
    check_file "$SRC"
    prepare
    if [ ! -f "$BACKUP" ]; then
      cp "$ZIEL" "$BACKUP" || fail "Backup fehlgeschlagen"; msg "Original gesichert: $BACKUP"
    else
      msg "Backup existiert bereits – wird nicht überschrieben"
    fi
    cp "$SRC" "$ZIEL" || fail "Kopieren fehlgeschlagen"
    cmp "$SRC" "$ZIEL" >/dev/null 2>&1 || fail "Kontrolle fehlgeschlagen – Datei auf der Unit weicht ab"
    sync
    msg "Installiert und geprüft. Unit stromlos neu starten."
    ;;
  restore)
    [ -f "$BACKUP" ] || fail "kein Backup vorhanden ($BACKUP)"
    prepare
    cp "$BACKUP" "$ZIEL" || fail "Wiederherstellen fehlgeschlagen"
    cmp "$BACKUP" "$ZIEL" >/dev/null 2>&1 || fail "Kontrolle fehlgeschlagen"
    sync; msg "Original wiederhergestellt. Unit stromlos neu starten."
    ;;
  status)
    check_unit
    msg "aktiv:  $ZIEL ($(size_of $ZIEL) Bytes)"
    if [ -f "$BACKUP" ]; then
      msg "Backup: $BACKUP"
      if cmp "$ZIEL" "$BACKUP" >/dev/null 2>&1; then msg "-> Original ist aktiv"; else msg "-> eigenes Bild ist aktiv"; fi
    else msg "Backup: keins (-> Original ist aktiv)"; fi
    ;;
  *) echo "Aufruf: sh $0 export [ordner] | install [datei] | restore | status"; exit 1 ;;
esac
