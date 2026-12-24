#!/bin/sh
set -eu

tmpdir="$(mktemp -d)"
trap 'rm -f "$tmpdir"/*; rmdir "$tmpdir"' EXIT

render() {
    name="$1"
    expression="$2"
    output="$3"

    {
        printf '%s\n' '\documentclass{standalone}' '\input{/var/www/latex/header}' '\begin{document}'
        printf '$%s$\n' "$expression"
        printf '%s\n' '\end{document}'
    } > "$tmpdir/$name.tex"

    pdflatex -interaction=nonstopmode -halt-on-error -output-directory="$tmpdir" "$tmpdir/$name.tex"
    test -s "$tmpdir/$name.pdf"
    convert -density 300 "$tmpdir/$name.pdf" -trim +repage "$output"
    test -s "$output"
}

mkdir -p /var/www/latex/demo
render example '\int_{a}^b\int_{c}^d f(x,y)dxdy' /var/www/latex/example.png
render fraction '\frac{x+5}{y-3}' /var/www/latex/demo/fraction.png
render greek '\alpha \beta \gamma' /var/www/latex/demo/greek.png
render summ '\sum_{n=1}^{\infty}' /var/www/latex/demo/summ.png
render sqrt '\sqrt[n]{1+x}' /var/www/latex/demo/sqrt.png
