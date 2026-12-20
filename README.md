# F1 Manager Professional Remastered

F1man è un progetto in sviluppo per riportare il gestionale **F1 Manager Professional** su Linux, con grafica widescreen e supporto alle risoluzioni moderne. L’obiettivo è conservare le meccaniche dell’edizione originale, dalla gestione economica della scuderia alla progettazione delle monoposto e ai weekend di gara.

Il progetto combina C++17 e Python 3. Durante la compilazione importa i dati e le risorse dalla **ISO dell’edizione italiana originale**, che devi fornire tu. L’immagine del disco non è inclusa nel repository.

## Dipendenze

Servono Git, un compilatore C++17, GNU Make, Zip, json-c, SDL3 o SDL2, i font DejaVu, Python 3 con le intestazioni di sviluppo e `python3-config`, NumPy e Pillow 9.1 o successivo con supporto FreeType. Il Makefile usa SDL3 se trova `/usr/include/SDL3/SDL.h`, altrimenti usa SDL2.

Installa le dipendenze per la tua distribuzione. Su NixOS mantieni aperta la shell indicata anche per la compilazione e l’avvio.

### Arch Linux

```bash
sudo pacman -S --needed git gcc make zip json-c sdl3 python python-numpy python-pillow ttf-dejavu
```

### Ubuntu e Debian

```bash
sudo apt update
sudo apt install git build-essential zip libjson-c-dev libsdl2-dev \
  python3 python3-dev python3-numpy python3-pil fonts-dejavu-core fonts-dejavu-extra
```

### Fedora

```bash
sudo dnf install git gcc-c++ make zip json-c-devel SDL3-devel \
  python3 python3-devel python3-numpy python3-pillow dejavu-sans-fonts
```

### openSUSE Tumbleweed

```bash
sudo zypper install git gcc-c++ make zip json-c-devel SDL3-devel \
  python3 python3-devel python3-numpy python3-Pillow dejavu-fonts
```

### NixOS

Con il canale `nixpkgs` disponibile, apri un ambiente temporaneo con le dipendenze del progetto.

```bash
nix-shell -E '
  let
    pkgs = import <nixpkgs> {};
    py = pkgs.python3.withPackages (p: [ p.numpy p.pillow ]);
  in pkgs.mkShell {
    packages = [ pkgs.git pkgs.gnumake pkgs.zip pkgs.json_c pkgs.sdl3 py ];
    F1_PYTHON = py;
    XDG_DATA_DIRS = "${pkgs.dejavu_fonts}/share";
  }'
```

### Gentoo

Verifica che Pillow sia compilato con il flag USE `truetype` e che NumPy e Pillow siano disponibili per la stessa versione di Python usata da `python3-config`.

```bash
sudo emerge --ask dev-vcs/git sys-devel/gcc dev-build/make \
  app-arch/zip dev-libs/json-c media-libs/libsdl3 media-fonts/dejavu \
  dev-lang/python dev-python/numpy dev-python/pillow
```

## Compilazione e avvio

Clona il repository e apri la cartella del progetto. Se hai già scaricato i sorgenti, apri direttamente la cartella che contiene il Makefile.

```bash
git clone https://github.com/napcos/F1-Manager-Professional-Remastered.git
cd F1-Manager-Professional-Remastered
```

Indica il percorso della tua ISO. Se il file si chiama `F1_PRO.iso` e si trova accanto al Makefile, puoi usare `ISO="$PWD/F1_PRO.iso"`.

```bash
ISO="/percorso/alla/tua/F1_PRO.iso"
```

**Arch, Ubuntu, Debian, Fedora, openSUSE e Gentoo**

```bash
make -j3 release ISO="$ISO"
```

**NixOS**

Nella shell aperta sopra, usa questo comando per indicare il percorso di Python con NumPy e Pillow e selezionare le librerie di Nix. Il Makefile sul disco rimane invariato.

```bash
sed 's/python3-config --prefix/printenv F1_PYTHON/g' Makefile |
  make -f - -j3 release ISO="$ISO" VIDEO=-lSDL3 JSONLIB=-ljson-c
```

**Verifica e avvio**

La compilazione esegue un test automatico e crea `dist/F1man`. Puoi ripetere il test e avviare il gioco in Full HD con questi comandi.

```bash
./dist/F1man --test --size 1920x1080
./dist/F1man --size 1920x1080
```

Dopo la compilazione puoi avviare il gioco senza la ISO. Mantieni installati Python, NumPy, Pillow, SDL, json-c e i font DejaVu. Se cambia la versione principale o secondaria di Python, ricompila il progetto.
