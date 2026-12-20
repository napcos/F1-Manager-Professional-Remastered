set -eu
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
g++ -std=c++17 -O2 -Wall -Wextra main.cpp -o "$tmp/f1man"
"$tmp/f1man" "$1" > "$tmp/index"
iconv -f CP850 -t UTF-8 "$tmp/index" > "$tmp/out"
awk -F '\t' 'NF!=7 {bad++} $1=="STRINFO"{tracks++;if($7!=0)diff++} $1=="3D.RSC"{assets++} END{exit (bad || NR!=789 || tracks!=17 || diff!=7 || assets!=505)}' "$tmp/out"
if "$tmp/f1man" /dev/null 2>/dev/null; then exit 1; fi
echo OK
g++ -std=c++17 -O2 -Wall -Wextra gallery.cpp -o "$tmp/gallery"
"$tmp/gallery" "$1" > "$tmp/page" 2> "$tmp/log" || { cat "$tmp/log"; exit 1; }
grep -Fx 'PCX 107 sprite 13876 esclusi 13 palette 70 ignoti 22' "$tmp/log"
test "$(grep -c "^\['PCX " "$tmp/page")" = 107
grep -q '</html>' "$tmp/page"
echo "Galleria OK"
