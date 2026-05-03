#!/bin/bash
# Build PDF report for Synodic-Period Eclipse Residual.
set -e

SRC="/home/alan/Documents/multi_2/Null_Hypothesis/Earth_Anchored_Signals/Synodic_Period_Eclipse_Residual.md"
TMP=$(mktemp --suffix=.md)
OUT="/home/alan/claude/romer_c/Synodic_Period_Eclipse_Residual.pdf"

ATT="/home/alan/Documents/multi_2/Attachments"

sed -E "s#!\[\[([^]]+\.(png|jpg|jpeg|gif|svg))\]\]#![](${ATT}/\1)#g" "$SRC" \
  | sed -E 's/\[\[([^]|]+)\|([^]]+)\]\]/\2/g; s/\[\[([^]]+)\]\]/\1/g' \
  > "$TMP"

pandoc "$TMP" \
  -o "$OUT" \
  --pdf-engine=xelatex \
  -V geometry:margin=1in \
  -V mainfont="DejaVu Sans" \
  -V monofont="DejaVu Sans Mono" \
  -V fontsize=11pt \
  -V colorlinks=true \
  -V linkcolor=blue \
  -V urlcolor=blue \
  -V documentclass=article \
  --toc \
  --toc-depth=2

rm "$TMP"
echo "Wrote: $OUT"
ls -la "$OUT"
