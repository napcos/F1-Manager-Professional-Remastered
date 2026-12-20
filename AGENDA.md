# F1man 0.4 • Agenda widescreen

Prima schermata interattiva ricostruita dalla ISO italiana. La scrivania usa una texture campionata dal PCX 0 e ripetuta a specchio. Pannelli, caratteri e pulsanti sono ridisegnati in base alla finestra. Ogni pulsante condivide il suo rettangolo con la relativa area cliccabile.

## Arch Linux e CachyOS

    sudo pacman -S --needed gcc make python python-pillow python-numpy ttf-dejavu sdl3
    make notes ISO="/percorso/F1_PRO.iso"

Se la ISO è accanto al Makefile basta make notes. Per aprire direttamente a 1920×1080 dopo la compilazione

    python notes.py F1_PRO.iso --size 1920x1080

Consigliata una finestra di almeno 1024×768. F11 attiva lo schermo intero. Se hai anche SDL2 puoi selezionarla con F1MAN_SDL=2 make notes. Il renderer è stato provato fuori schermo con SDL2 software. SDL3 e input su hardware reale sono da verificare.

## Come funziona

- Scegli la categoria e la pagina. Digita direttamente nel foglio. Per spostare il cursore usa le frecce orizzontali o clicca sul testo. Invio va a capo. Limite di 4000 caratteri per pagina.
- Le frecce accanto al titolo o Pagina su e Pagina giù cambiano pagina e consentono di scorrere tutti i piloti.
- Salva note registra tutte le modifiche in ~/.local/share/f1man/note.json oppure sotto XDG_DATA_HOME. Annulla ripristina la pagina corrente all'ultimo salvataggio. Cancella pagina svuota il testo e si può annullare prima del salvataggio.
- Le coppie di controlli − e + regolano giorno e mese, in quest'ordine. Salva data e Rimuovi data salvano anche tutte le note. Una data per pagina. L'avviso in gioco richiede il futuro calendario della simulazione.
- Esc esce. Con modifiche pendenti premilo due volte per scartarle.

Le quattro categorie seguono il manuale del CD. Circuiti e piloti provengono dai database. Le sottopagine Vettura e Generale sono esempi provvisori. Il formato JSON è indipendente dai salvataggi DOS.

Questa versione ricostruisce solo Note. Per la galleria della 0.3 usa make viewer e consulta GRAFICA.md. Per verificare lettore, galleria e agenda esegui make check ISO="/percorso/F1_PRO.iso".
