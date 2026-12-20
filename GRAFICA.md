# F1man 0.3 • Laboratorio grafico HD

Visualizzatore locale per la ISO italiana F1_PRO. La logica di gioco e la navigazione dei menu originali restano da implementare. I file del CD e i modelli IA restano fuori dal pacchetto.

## Arch Linux e CachyOS

    sudo pacman -S --needed gcc make python python-pillow python-numpy ttf-dejavu sdl3
    make
    make viewer ISO="/percorso/F1_PRO.iso"

Se la ISO è nella cartella estratta basta make viewer. I file temporanei e il pacchetto di risorse decodificate (circa 62 MiB) risiedono in $XDG_CACHE_HOME/f1man o ~/.cache/f1man, separati per SHA-256 della ISO. Il gioco DOS non viene avviato. La prima lettura genera anche lettura.log con i 13 frame anomali e i 22 blocchi non identificati.

## Comandi

| Tasto | Azione |
|---|---|
| 1–5 | Sfondi, sprite, caratteri, USER_I, ORIGIN_I |
| Frecce destra e sinistra | Risorsa o campione di testo successivo e precedente |
| Pagina su / giù | Salto di 50 elementi |
| M | Cambia modalità grafica |
| P / O | Palette successiva o precedente degli sprite |
| Spazio | Nasconde o mostra i controlli |
| F oppure F11 | Schermo intero |
| + / − (tasti fisici accanto allo zero) | Scala i caratteri dei controlli, nei limiti dello spazio disponibile |
| Esc | Esce |

Le due barre rispondono al mouse. In modalità senza barre un clic ripristina i controlli. I pulsanti disegnati nei fondali sono parte delle immagini. I numeri del gruppo e del frame partono da 0. --index indica la posizione nella lista filtrata.

## Profili

0. Originale usa il vicino più vicino.
1. HD Classic mantiene le proporzioni con bande scure e Lanczos per i fondali.
2. HD Wide (predefinito) riempie le bande laterali con una copia sfocata separata. Il campo visibile e le proporzioni della scena rimangono invariati.
3. Remastered usa il PNG 4× se esiste nella cache. Altrimenti applica Lanczos e maschera di contrasto, come indicato nella barra.

Nei profili HD gli sprite fino a 512 pixel sul lato maggiore passano due volte per Scale2x prima del ridimensionamento finale. Le 70 palette sono selezionabili manualmente e la trasparenza resta sperimentale. In Caratteri il gruppo 54 è confrontato con Scale4x e DejaVu Sans Bold tramite FreeType. F1MAN_FONT permette di specificare il percorso di un TTF. Le scritte incorporate nelle immagini restano raster.

## Esempi

    python hd.py F1_PRO.iso --size 1280x800 --mode 2
    python hd.py F1_PRO.iso --size 3840x2160 --mode 3 --clean --png prova.png
    python hd.py F1_PRO.iso --section 2 --png font.png

Per l'IA serve un'installazione esterna funzionante di realesrgan-ncnn-vulkan con modello realesrgan-x4plus. Prima provare un solo PCX. L'eseguibile viene invocato localmente e il risultato viene controllato per dimensione. L'opzione --all elabora tutti i 107 sfondi, può richiedere molto tempo e diversi GiB. La cache salta i PNG già presenti. Un'immagine generata può alterare scritte e dettagli.

    python hd.py F1_PRO.iso --index 0 --ai /percorso/realesrgan-ncnn-vulkan
    python hd.py F1_PRO.iso --ai /percorso/realesrgan-ncnn-vulkan --all

## Verifica e limiti

    make check ISO="/percorso/F1_PRO.iso"

Il lettore C++17 è condiviso con la galleria 0.2 (vedi LETTORE.md). Il prototipo HD usa Python, NumPy e Pillow per il rendering CPU su richiesta. SDL presenta l'immagine a video. Se disponibile viene preferita SDL3. F1MAN_SDL=2 seleziona la libreria compatibile SDL2. Con SDL3 si può richiedere un renderer specifico con F1MAN_RENDERER=vulkan. Rimuovere la variabile se il backend non è disponibile. Questo non sposta i filtri CPU sulla GPU.

Test eseguiti con SDL2 software fuori schermo, su ISO italiana, confrontando i pixel dell'area centrale tra Classic e Wide. Da verificare SDL3, Vulkan, modalità interattiva su Wayland e Gamescope, IA e input touch. Nessun emulatore necessario.
