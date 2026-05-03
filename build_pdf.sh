#!/bin/bash
# Build PDF report from the Obsidian markdown.
set -e

SRC="/home/alan/Documents/multi_2/Null_Hypothesis/Speed_of_Light/Romer_Method_Null.md"
TMP=$(mktemp --suffix=.md)
OUT="/home/alan/claude/romer_c/Romer_Method_Null.pdf"

ATT="/home/alan/Documents/multi_2/Attachments"

# 1. Convert Obsidian image embeds ![[Foo.png]] -> ![](abs/path/Foo.png)
# 2. Convert remaining wikilinks [[Foo]] -> Foo, [[Foo|Bar]] -> Bar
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
