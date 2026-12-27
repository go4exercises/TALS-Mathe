#!/bin/bash
# Vertont, misst, kürzt und baut die Clips des Leitprogramms — der ganze Ablauf aus README.md in einem Zug.
#   bash scripts/lp/vektoren-komponenten/vertonen.sh [clip …]        # ohne Angabe: alle zehn
# Vom Repo-Root aufrufen. Gebaut wird je Clip mit Namen; clips.json und clips.html anderer Clips bleiben unberührt.
set -e
export PATH="$HOME/.local/bin:$PATH" PIPER_MODELL="${PIPER_MODELL:-$HOME/piper-stimmen/de_DE-thorsten-high.onnx}"
D=scripts/lp/vektoren-komponenten
NAMEN="${*:-pfeil-vektor kontrolle-pfeil-vektor addieren kontrolle-addieren betrag kontrolle-betrag polarform kontrolle-polarform zerlegen kontrolle-zerlegen}"
VOR_VERTONUNG=1 python3 $D/clips.py > /dev/null   # vor der Vertonung dürfen Anker geschätzt sein; danach bricht clips.py dabei ab
for n in $NAMEN; do
  echo "── $n"
  python3 scripts/build-clip-ton.py s4-3a-lp-$n | tail -2
  python3 $D/wortzeiten.py $n | tail -1
done
python3 $D/clips.py | grep -v interpoliert        # Anker auf die gemessenen Wortzeiten
for n in $NAMEN; do
  case $n in kontrolle-*) python3 scripts/build-clip-fragen-ton.py s4-3a-lp-$n | tail -1;; esac
  python3 $D/kuerzen.py $n | tail -1
  python3 scripts/build-clips.py s4-3a-lp-$n | tail -1
done
python3 $D/clips.py > /dev/null                   # rettet die gekürzten Dauern ins Drehbuch
python3 $D/seite.py
