# F1 Manager Professional Remastered

F1man è un progetto in sviluppo per riportare il gestionale **F1 Manager Professional** su Linux e Windows x64, con grafica widescreen e supporto alle risoluzioni moderne. L’obiettivo è conservare le meccaniche dell’edizione originale, dalla gestione economica della scuderia alla progettazione delle monoposto e ai weekend di gara.

Il progetto combina C++17 e Python 3. Durante la compilazione importa i dati e le risorse dalla **ISO dell’edizione italiana originale**, che devi fornire tu. L’immagine del disco non è inclusa nel repository.

## Stato del progetto · 0.3.71

Il completamento complessivo è stimato al **52,5%** rispetto all’obiettivo della versione 1.0. La stima tiene conto delle funzioni giocabili, della loro integrazione nella carriera e della fedeltà all’originale.

| Area | Completamento stimato | Cosa resta da fare |
|---|---:|---|
| Compilazione e importazione dalla ISO | 90% | Verificare la build su Windows e sulle distribuzioni Linux elencate sotto. |
| Carriera, calendario e salvataggi | 80% | Completare l’archivio storico e verificare gli spareggi in campionato. |
| Piloti, ingegneri e meccanici | 70% | Verificare il contributo dei collaudatori allo sviluppo e la progressione dei meccanici. |
| Sviluppo, fabbrica e magazzino | 80% | Verificare i pezzi di serie, le code di produzione e i costi della galleria. |
| Weekend di gara e simulazione in pista | 77% | Verificare gli orari meteo originali e le attese in prova e qualifica, collegare il bilanciamento dei freni e verificare l’usura del motore con miscele estreme, integrare telemetria e ordini in gara e verificare i guasti. |
| Interfaccia widescreen e uffici | 61% | Completare i grafici meteo, la scala della miscela e gli indicatori del setup, il muretto box e i menu restanti. |
| Economia, sponsor e fornitori | 72% | Verificare le tariffe dei collaudi, la banca, le vendite e le forniture sospese. |
| Intelligenza artificiale delle scuderie | 60% | Verificare le penalità su più stagioni e il ruolo della cassa nelle decisioni dei rivali. |
| Migrazione a C++ | 40% | Trasferire le funzioni ancora in Python ed eliminare la dipendenza dall’interprete. |
| Grafica 3D | 0% | Realizzare la visualizzazione di componenti, vetture, circuiti e box. |
| Audio e musica | 0% | Integrare effetti sonori e colonna sonora. |
| Multigiocatore ed editor | 0% | Implementare entrambe le modalità. |

La percentuale complessiva è la media semplice delle 12 stime, con lo stesso peso per ogni area. Le stime vengono riesaminate a ogni commit. I valori sono indicativi e non misurano il tempo di sviluppo residuo o la percentuale di test superati.

Per generare un eseguibile Windows da Windows o da Linux, segui la [guida per Windows x64](#compilazione-per-windows-x64).

## Dipendenze per Linux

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

## Compilazione e avvio su Linux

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

## Compilazione per Windows x64

La prima compilazione richiede Internet e la **ISO italiana originale**. Entrambe le procedure generano `dist/windows/F1man.exe` insieme a Python 3.13, NumPy, Pillow, SDL2, json-c, font DejaVu e risorse di gioco. Gli script verificano gli archivi con SHA-256 e li conservano in `build/windows-cache/` per le compilazioni successive.

### Da Windows con PowerShell

Servono **Windows x64**, Windows PowerShell 5.1 o PowerShell 7 e [7-Zip x64](https://www.7-zip.org/) aggiornato con supporto Zstandard. La compilazione avviene interamente con programmi Windows. Non servono WSL, MSYS2, Bash, Make, Visual Studio o un'installazione di Python.

1. Installa 7-Zip nella cartella predefinita. Con WinGet puoi eseguire `winget install --id 7zip.7zip --exact`.
2. Scarica i sorgenti da GitHub con **Code → Download ZIP** ed estraili in un percorso breve, ad esempio `C:\F1man`. Se hai già clonato il repository, usa la tua copia aggiornata.
3. Apri PowerShell nella cartella che contiene `build-windows.ps1`. Controlla lo script prima di eseguirlo. Se Windows ha contrassegnato lo script scaricato da Internet, dopo averlo verificato puoi sbloccare quel file con `Unblock-File -LiteralPath .\build-windows.ps1`.
4. Esegui il comando seguente con il percorso della tua ISO. L'opzione `-ExecutionPolicy RemoteSigned` vale solo per il processo avviato.

```powershell
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\build-windows.ps1 -Iso "C:\Giochi\F1_PRO.iso"
```

Puoi omettere `-Iso` se `F1_PRO.iso` si trova accanto allo script. Se hai installato 7-Zip altrove, aggiungi ad esempio `-SevenZip "D:\Programmi\7-Zip\7z.exe"`.

Lo script scarica il compilatore portatile WinLibs GCC per Windows x64. Estrae le librerie Windows e i font dagli archivi UCRT64 senza installare MSYS2. Compila i lettori della ISO, importa i dati e genera `F1man.exe` e `core.dll`. Prima di sostituire la build precedente esegue il test di avvio in una cartella temporanea.


### Da Linux con MinGW-w64

Il compilatore Linux crea gli strumenti che leggono la ISO. MinGW-w64 compila il launcher e il motore per Windows. Per questa procedura bastano le dipendenze indicate qui sotto. Wine è facoltativo.

**Arch Linux**

```bash
sudo pacman -S --needed git gcc make mingw-w64-gcc curl coreutils tar zstd unzip
```

**Ubuntu e Debian**

```bash
sudo apt update
sudo apt install git build-essential g++-mingw-w64-x86-64 curl ca-certificates coreutils tar zstd unzip
```

Su altre distribuzioni verifica che siano disponibili `g++`, `x86_64-w64-mingw32-g++`, GNU Make, Bash, curl, sha256sum, GNU tar, zstd e unzip.

Se hai già i sorgenti, esegui solo il comando `make` dalla cartella del progetto. Sostituisci il percorso della ISO con il tuo.

```bash
git clone https://github.com/napcos/F1-Manager-Professional-Remastered.git
cd F1-Manager-Professional-Remastered
make -j3 windows ISO="$HOME/Scaricati/F1_PRO.iso"
```

Se la distribuzione fornisce il compilatore con il suffisso `-posix`, specificalo con `WIN_CXX` e lascia `CXX` al compilatore Linux.

```bash
make -j3 windows WIN_CXX=x86_64-w64-mingw32-g++-posix ISO="$HOME/Scaricati/F1_PRO.iso"
```

Puoi provare l'eseguibile da Linux con `wine dist/windows/F1man.exe --test`. La compilazione incrociata lascia la verifica di avvio a questo passaggio o al PC Windows.

### Verifica e avvio su Windows

Copia **l'intera cartella `dist/windows`** sul PC Windows. L'eseguibile usa le DLL, il runtime Python, i moduli e i dati contenuti nella cartella. Dopo la compilazione puoi rimuovere la ISO. Conserva la cartella per uso personale perché contiene risorse della tua copia del gioco.

Apri PowerShell nella cartella che contiene `F1man.exe`. Il primo comando esegue un test con una carriera temporanea. Il secondo avvia il gioco in Full HD.

```powershell
.\F1man.exe --test --size 1920x1080
.\F1man.exe --size 1920x1080
```

Puoi anche fare doppio clic su `F1man.exe`. I salvataggi si trovano normalmente in `%USERPROFILE%\.local\share\f1man`. Una nuova compilazione sostituisce la cartella generata `dist/windows`, quindi conserva altrove i file personali.

**Stato della verifica** — La compilazione incrociata da Linux ha generato il launcher e la DLL x64. La compilazione nativa con PowerShell e l'avvio su un PC Windows restano da verificare.
