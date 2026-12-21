#!/usr/bin/env bash
set -euo pipefail
if [[ $# == 0 ]]; then echo 'Usa make windows ISO="..."' >&2; exit 1; fi
if [[ ${MSYSTEM:-} == UCRT64 ]]; then
    compiler=${WIN_CXX:-g++}
else
    compiler=${WIN_CXX:-x86_64-w64-mingw32-g++}
fi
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
msys=https://repo.msys2.org/mingw/ucrt64/mingw-w64-ucrt-x86_64
fetch "$msys-SDL2-2.32.10-1-any.pkg.tar.zst" 9e77124b14bedaafbfb44ac26e5fb43890184db23292cebf2251b2178fad6693
fetch "$msys-json-c-0.18-5-any.pkg.tar.zst" a5ca64cb03b455295facc86b09bb25519c54db9509f33883501fae5d924185d5
fetch "$msys-ttf-dejavu-2.37-4-any.pkg.tar.zst" dd9fd7bb48ceb0f0f004a4b34d6ac0d9cb4fd2d15273d88780b3cda6cab0beea
fetch https://www.python.org/ftp/python/3.13.12/python-3.13.12-embed-amd64.zip 76f238f606250c87c6beac75dccd35ee99070a13490555936abb6cb64ecce3d0
fetch https://files.pythonhosted.org/packages/0c/88/e2eaa6cffb115b85ed7c7c87775cb8bcf0816816bc98ca8dbfa2ee33fe6e/numpy-2.3.5-cp313-cp313-win_amd64.whl 00dc4e846108a382c5869e77c6ed514394bdeb3403461d25a829711041217d5b
fetch https://files.pythonhosted.org/packages/3f/82/8a3739a5e470b3c6cbb1d21d315800d8e16bff503d1f16b03a4ec3212786/pillow-12.2.0-cp313-cp313-win_amd64.whl 390ede346628ccc626e5730107cde16c42d3836b89662a115a921f28440e6a3b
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
if [[ ${MSYSTEM:-} == UCRT64 ]]; then "$out/F1man.exe" --test; fi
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
