#!/usr/bin/env bash
set -euo pipefail
if [[ $# == 0 ]]; then echo 'Usa make windows ISO="..."' >&2; exit 1; fi
compiler=${WIN_CXX:-x86_64-w64-mingw32-g++}
case "$("$compiler" -dumpmachine)" in
    x86_64-w64-mingw32*) ;;
    *) echo 'Serve MinGW-w64 per Windows x64.' >&2; exit 1 ;;
esac
cache=build/windows-cache
mkdir -p "$cache" dist
stage=$(mktemp -d dist/.windows.XXXXXX)
trap 'rm -rf "$stage"' EXIT
out=$stage/F1man
mkdir -p "$out"
fetch(){
    local url=$1 digest=$2 dest="$cache/${1##*/}"
    if [[ ! -f $dest ]]; then
        curl --fail --location --retry 3 --proto '=https' --proto-redir '=https' "$url" -o "$stage/download"
        echo "$digest  $stage/download" | sha256sum -c -
        mv "$stage/download" "$dest"
    fi
    echo "$digest  $dest" | sha256sum -c -
    case "$dest" in
        *.zst) tar --zstd -xf "$dest" -C "$stage" ucrt64 ;;
        *) unzip -q -o "$dest" -d "$out" ;;
    esac
}
while read -r sha url; do
    fetch "$url" "$sha"
done < windows-deps.txt
sdk=$stage/ucrt64
flags=(-std=c++17 -O2 -static -s)
"$compiler" "${flags[@]}" -municode windows.cpp -o "$out/F1man.exe"
"$compiler" "${flags[@]}" -DUSE_SDL2 -shared -Wl,--export-all-symbols \
    storage.cpp costs.cpp personnel.cpp motore/ponte.cpp input.cpp core.cpp \
    "$sdk/lib/libSDL2.dll.a" "$sdk/lib/libjson-c.dll.a" -o "$out/core.dll"
cp "$sdk"/bin/{SDL2,libjson-c-5}.dll "$out/"
cp "$sdk"/share/fonts/TTF/{DejaVuSans-Bold,DejaVuSansCondensed-BoldOblique}.ttf "$out/"
cp -r "$sdk/share/licenses" build/data ambienti VERSION "$out/"
for module in "$@"; do cp "$module.py" "$out/"; done
touch "$out/.f1man-build"
if [[ -e dist/windows ]]; then
    if [[ ! -f dist/windows/.f1man-build ]]; then echo 'Sposta prima dist/windows in un’altra cartella.' >&2; exit 1; fi
    mv dist/windows "$stage/previous"
fi
if ! mv "$out" dist/windows; then
    if [[ -d $stage/previous ]]; then mv "$stage/previous" dist/windows; fi
    exit 1
fi
echo 'Windows x64: dist/windows/F1man.exe'
