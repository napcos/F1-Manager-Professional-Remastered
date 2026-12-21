# Produzione manuale • 0.3.57

## Riscontro sulla copia italiana

Gli indirizzi di codice sono relativi al primo oggetto LE di F1.EXE (inizio nel file a 620032 byte). Gli offset dati sono relativi al terzo oggetto (file 0x1ee600, base virtuale 0x180000).

La routine 0x8f6d4 ricalcola il preventivo. I comandi a 0x92967 e 0x92983 modificano rispettivamente il cursore e le stelle. Con x da 0 a 75 il costo unitario è stelle × (minimo + parte intera di ((massimo − minimo) × x / 75)), tratto 0x8fa58–0x8fab3. Le tabelle dei giorni e dei costi partono da dati +0xd840 e +0xd888. La corrispondenza usa gli identificativi a +0xcbf8 e i fotogrammi a +0xcc1c.

| Componente | ID | Giorni base | Costo per stella |
|---|---:|---:|---:|
| Musetto |14|3–7|5.000–25.000|
| Ala anteriore |2|2–6|5.000–25.000|
| Monoscocca |11|8–16|5.000–25.000|
| Fiancate |16|4–8|15.000–75.000|
| Cofano |15|2–5|5.000–25.000|
| Fondo piatto |13|2–6|8.000–40.000|
| Carrozzeria posteriore |12|3–11|15.000–75.000|
| Serbatoio |6|5–9|4.000–20.000|
| Ala posteriore |3|2–6|15.000–75.000|

A 0x8f846–0x8f8c6 si correggono gli estremi dei giorni con la media dei fattori di reparto e ingegnere, si troncano e si interpola col cursore. Non compare un moltiplicatore diretto delle stelle del materiale. Riferimenti per il personale e gli edifici a 0xc7c2f, 0xc7f0d, 0xc7f78 e 0xe521e. TEAMS.DAT ha record di 1212 byte e INGS.DAT di 148. Il calcolo della qualità a 0x8f918–0x8fa58 attribuisce il 35% al progetto, il 20% alle risorse, il 10% alla competenza e il 35% a materiale e fornitore. A 0x8f964–0x8f993 il fornitore di materiali contribuisce con le proprie stelle. Senza contratto vale una stella. Restano da verificare gli arrotondamenti e il valore iniziale del progetto.

## Addebiti per lotto

A 0x90604 il controllo del credito confronta il costo di lavorazione dell’intero lotto con la disponibilità, incluso lo scoperto di 1.000.000. Il ciclo a 0x90637–0x90900 addebita per ciascun pezzo la lavorazione, 10.000 di gestione e 10.000 per stella di qualità finale. Il preventivo mostra anche il totale netto. La copertura del fornitore riguarda solo i materiali (tipo 18, funzione 0x66c46). Le prime due offerte hanno un limite di spesa, la terza uno sconto del 20% senza limite e la quarta nessuno sconto.

La conferma registra il consumo con il numero del lotto. Le consegne alimentano il magazzino dei pezzi finiti. I lotti salvati prima della 0.3.57 mantengono gli addebiti già registrati.

## Verifica con la registrazione

Tra 00:23 e 00:31 la carrozzeria posteriore ha cinque stelle di materiale. Le posizioni 2, 73, 74 e 75 riproducono 83.000, 367.000, 371.000 e 375.000. A 371.000 il filmato del 1998 mostra 12 giorni per pezzo e poi 24 per tre. Il test del 1997 con Ross Brown dà 8 e 24. La coincidenza del totale non convalida la sequenza delle consegne. Occorre confrontare lo stesso personale e seguire l’avanzamento della coda originale.

## Origine e revisioni

Nel record di 148 byte creato a 0x5b287 il campo +0x04 controlla la stella «Fatto da noi» (0x9004f), +0x10 il suffisso (0x8ff30) e +0x64 la qualità del progetto. Anche l’inizializzazione scrive origine e suffisso (0x476f9 e 0x47721). Il suffisso da solo non prova che sia una miglioria. ONLINE_I/DESIGN.HLP distingue nuovo progetto e miglioramento.

Nel prototipo i progetti iniziali sono considerati interni. Crea revisione registra la derivazione da un lotto completato e conserva la qualità, senza simulare ancora ricerca, costi e durata della progettazione. Gli ordini vecchi restano di origine ignota. Non si importano salvataggi DOS.

## Limiti della produzione

La quantità manuale va da 1 a 9 (0x92935–0x92957). Lo zero indica una bozza vuota. I controlli originali a 0x92246 includono spazio, fondi e limite complessivo di 30. La versione attuale verifica i fondi e usa una linea singola con addebito anticipato e consegne uniformi. Restano da ricostruire capacità, coda e montaggio.
