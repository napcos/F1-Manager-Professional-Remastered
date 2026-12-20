# F1man 0.5 • Uffici interattivi

## Arch Linux e CachyOS

    sudo pacman -S --needed gcc make python python-pillow python-numpy ttf-dejavu sdl3
    make run ISO="/percorso/F1_PRO.iso"

Se F1_PRO.iso si trova accanto al Makefile, basta make run. I due PNG generati dalle anteprime sono nella cartella ambienti, separati dal codice. La ISO serve per dati, texture dell'agenda e nomi. Al primo avvio viene creata una cache. Nessun eseguibile DOS viene avviato.

## Navigazione

- Clicca sulla barra oppure premi 1, 2 o 3. Le frecce alternano gli uffici o cambiano circuito.
- H oppure ? evidenzia gli oggetti attivi. Il tasto Tab apre le note generali.
- Organizzazione. Agenda per le note generali, telefono per le pagine piloti, monitor per gli appunti sui circuiti, porta per il centro sviluppo.
- Sviluppo. Telaio verde per le note vettura, disegni per l'assetto, raccoglitore per le note generali, telefono per i piloti, monitor per i circuiti.
- Alla gara apre 17 schede informative. Seleziona un tracciato e apri le sue note. La distanza è quella registrata nella ISO.
- F11 cambia modalità schermo. Esc torna indietro e dalla sede chiude il programma. In caso di modifiche pendenti scegli Salva note oppure conferma l'uscita con Esc. Il pulsante Indietro conserva le modifiche in memoria.

Le associazioni degli oggetti sono provvisorie. La simulazione di gara, le animazioni dei personaggi e le trattative non sono ancora implementate. Le immagini da 1672×941 vengono mostrate con proporzioni preservate e barra interattiva ridisegnata. Su formati diversi dal 16:9 lo spazio extra è riempito da uno sfondo sfocato.

## Altri comandi

    make notes
    make viewer
    make check
    python offices.py F1_PRO.iso --size 1920x1080 --hints

I comandi make accettano ISO come sopra. Consulta AGENDA.md e GRAFICA.md per dettagli. Test eseguiti con SDL2 software fuori schermo. SDL3 viene preferita automaticamente se installata. F1MAN_SDL=2 make run seleziona SDL2 se disponibile. SDL3, Vulkan e Gamescope restano da verificare su hardware reale.
