# F1man 0.2 | Lettore per la versione italiana su CD

Su Arch Linux servono g++ e iconv (gcc e glibc). Dalla cartella estratta, con la ISO nella stessa directory, eseguire

    g++ -std=c++17 -O2 -Wall -Wextra main.cpp -o f1man
    ./f1man F1_PRO.iso > indice-dos.tsv && iconv -f CP850 -t UTF-8 indice-dos.tsv > indice.tsv

Aprire indice.tsv in Calc con separatore tabulazione. I messaggi di verifica appaiono sul terminale. Il programma legge la ISO in sola lettura. Il codice di uscita 1 indica un errore e l'indice potrebbe essere parziale. Nessun asset incluso.

## Risultati sulla ISO fornita

789 righe con intestazione, 283 record e 505 nomi di risorse. Gli ID sono ordinali da zero per tabella. CP850 è una scelta per visualizzare il testo DOS. I nomi si fermano al primo zero perché alcuni campi conservano residui di nomi precedenti.

Gli interi sono little endian. In STRINFO gli offset 56, 64 e 68 sono interpretati come giri, metri per giro e metri gara. Dieci prodotti coincidono esattamente. Sette differiscono. Lo scarto è distanza registrata meno prodotto. L'uso effettivo nella simulazione resta da verificare. Le dimensioni dei record sono specifiche di questa edizione.

3D.RSC ha 505 voci di 24 byte da offset 8. Posizione e lunghezza occupano quattro byte ciascuna, seguite da due byte e dal nome. I dati iniziano a 13888 e coprono il file senza interruzioni.

Negli altri tre RSC dopo 64 byte ogni gruppo inizia con tipo, larghezza, altezza e numero di frame (4 byte ciascuno). Ogni frame ha un prefisso di lunghezza. Per il tipo 1 la dimensione coincide con l'area. Il tipo 0 richiede ulteriore analisi. USER_I e ORIGIN_I arrivano a fine file con 483 gruppi ciascuno. F1_I contiene 575 gruppi seguiti da 55 blocchi compatibili con PCX. Il lettore TSV si ferma qui. Il modulo gallery prosegue fino alla fine.

## Verifica riproducibile

    bash test.sh /percorso/F1_PRO.iso

Questa versione è un lettore da terminale. Restano da ricostruire gli attributi numerici e le logiche del motore DOS.

## Galleria 0.2

    g++ -std=c++17 -O2 gallery.cpp -o gallery
    ./gallery F1_PRO.iso > galleria.html 2> verifica.log && xdg-open galleria.html

La pagina offline contiene le risorse estratte dalla tua copia (circa 82 MiB). Conservala separata dai sorgenti. Il menu seleziona PCX o uno dei tre archivi di sprite. Le frecce scorrono i frame, Salva PNG esporta quello corrente a dimensioni originali. Il campo numerico indica la posizione nella lista filtrata.

I 107 PCX usano la palette interna. Per gli sprite sono disponibili la scala di grigi e 70 blocchi da 768 byte interpretati come palette VGA a 6 bit. Associazioni e trasparenza restano sperimentali. Tipo 0 usa 00 seguito dalla lunghezza di una sequenza trasparente. Il programma salta 13 frame di dimensione incoerente. Nel log registra anche 22 blocchi di tipo ignoto con posizione relativa a F1_I.RSC. La scansione dei tre archivi raggiunge la fine, senza garanzia che tutti i formati siano interpretati correttamente.

Per eseguire anche i test grafici con circa 100 MiB temporanei disponibili

    bash test.sh F1_PRO.iso
