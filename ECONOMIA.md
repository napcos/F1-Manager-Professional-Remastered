# Analisi della versione italiana • 0.6.2

Lettura statica di F1.EXE dalla ISO caricata. SHA-256 dell'eseguibile analizzato

    7fa367e78a3ed20ddbb4aecf52e1b88bfa7422e178b7274ea076e1039507be25

Gli indirizzi di codice indicano offset esadecimali nel primo oggetto LE, con origine zero. Per questa edizione il codice inizia al byte 620032 del file, il terzo oggetto al byte 2024960 (0x1ee600). I riferimenti ai dati sono stati risolti tramite i fixup LE. Il motore legge la ISO in sola lettura. Non avvia l'eseguibile originale.

## Verifiche e limiti

FAHRER.DAT contiene 59 record da 568 byte. La schermata dei piloti legge i valori nell'area 0x10D300–0x10DC20. Le etichette italiane sono referenziate nell'area 0x10DE54–0x10E1EA. Le associazioni sono state ricostruite collegando posizioni, stringhe e accessi ai campi. Gli importi sono corroborati anche dai calcoli.

| Offset decimale | Campo |
|---|---|
| 148 | Stipendio base |
| 156 | Premio per punto |
| 160 | Premio titolo mondiale |
| 164 | Intelligenza |
| 168 | Talento |
| 176 | Esperienza |
| 184 | Forma |
| 188 | Concentrazione |
| 192 | Motivazione |
| 196 | Aggressività |

Il comando ./f1man F1_PRO.iso --economy stampa prima il capitale e i punti. Seguono ID a base zero, stipendio, bonus per punto, bonus mondiale, esperienza, intelligenza, talento, concentrazione, motivazione, forma, aggressività. Gli attributi sono valori grezzi. Resta da determinare come influiscano sulla simulazione.

- 0x2AEF e 0x4BBBC scrivono 15.000.000 nel campo della cassa. Il prospetto lo usa come riferimento. Il saldo effettivo dopo tutte le operazioni iniziali resta da verificare.
- 0x337D2–0x3384D visita fino a cinque posti, salta i riferimenti nulli e sottrae la divisione intera di ogni stipendio per 12. Il prototipo usa solo i due titolari. La parte successiva considera altre categorie di personale ancora escluse dal calcolo.
- 0x8BE0F–0x8BEFD moltiplica il premio per i punti e addebita il risultato. La tabella a +0xC8E0 nel terzo oggetto contiene 10, 6, 4, 3, 2, 1. Nel prospetto si scelgono solo piazzamenti validi o nessun punto. L'originale verifica anche un flag di gara.
- 0x49680–0x496FE usa il campo 160 quando il pilota corrisponde al riferimento del campione. Il prospetto permette un solo campione.
- La proiezione copre da 1 a 12 quote e una gara ipotetica con eventuale titolo. Non è un bilancio stagionale. Il residuo può essere negativo. Non vengono creati debiti né modificati i file della carriera.

## Routine ricostruite, non attive in carriera

Nel ramo 0x32153–0x32224 il codice attribuisce uno stipendio in base alla media intera pesata di talento (40), esperienza (20), forma (25) e concentrazione (15). Il punteggio viene moltiplicato per 4.000. Gli incrementi cumulativi sono 500.000 per talento oltre 80, 2.000.000 oltre 95, altri 2.000.000 a 100. Questa formula non sostituisce i valori iniziali della ISO.

A 0x32760 il controllo 0xC1B5C confronta un riferimento con quattro slot associati ai giocatori. Se il controllo fallisce, 0x32832 divide lo stipendio per 100, tronca e moltiplica per una percentuale intera da 80 a 120. Il generatore a 0x11987B e la conversione a 0x12B4B sono riprodotti in DosRandom. Il test usa un seme esplicito. Non sono ancora verificati il seme iniziale, l'ordine delle estrazioni e la frequenza delle chiamate. Il nome rival_salary è interpretativo. Questo ramo non descrive tutta l'IA delle scuderie.

## Verifica riproducibile

Con make check vengono verificati i 59 piloti e i sette possibili esiti in punti, i limiti delle formule, la selezione del campione, il caricamento di un salvataggio 0.6.1 di prova e il layout a cinque risoluzioni. Non è stato eseguito un confronto dinamico con una partita DOS.

## 0.6.5 • Sponsor e personale

Il comando ./f1man F1_PRO.iso --finance restituisce costo di contatto, matrice economica, marchi con indici colore esadecimali e reparti. Dati letti in sola lettura.

- SPONSOR.DAT contiene 85 record di 432 byte. Il valore a +40 rappresenta la forza finanziaria (1–5). A +192 si trova il puntatore al gruppo 50×50 nel file F1_I.RSC. Sono state verificate tutte le intestazioni. Il visualizzatore usa la palette del PCX 84.
- L'inizializzazione a 0x4808C–0x48161 usa una soglia di stelle + 2, correggendo 3 in 2. Il livello squadra è a +208 di TEAMS.DAT. L'indice di interesse è la soglia meno il livello più 2, limitato a 1–5. Le etichette sono una traduzione qualitativa. A 0x96DA0 il valore 5 esclude l'accesso a un ramo della trattativa. Altri controlli di ammissibilità restano da ricostruire.
- Nel ramo a 0x9A41E–0x9A44E l'importo base viene letto nel terzo oggetto LE a +0xD981 + 16 × stelle + 4 × indice. Sono usate le colonne 1–4. Altri rami modificano o sostituiscono il valore. La proiezione ipotizza un solo introito di questo importo senza dedurne periodicità o condizioni.
- A 0x3CF31–0x3CF56 la routine sottrae 1.500 dalla cassa e li accumula nei costi. Per il preventivo si assume una chiamata per giorno di ricerca. Non vengono simulati gli eventi che ne regolano l'attivazione.
- A 0x9090B il gioco cerca il primo ingegnere corrispondente a squadra e funzione. In INGS.DAT il record è di 148 byte, funzione +60, squadra +68 e stipendio +88. A 0x33866–0x338AA viene sottratta la quota intera per singolo ingegnere. Una funzione senza assegnazione genera costo zero.
- A 0xC7B43–0xC7BB8 il codice legge cinque fasce a partire da +840 nel record squadra, con passi di 72 byte per reparto e 12 per fascia. Moltiplica organico per stipendio e somma i prodotti. A 0x338C9–0x338E9 divide il totale di ciascun reparto per 12 con troncamento. Le denominazioni seguono l'ordine delle cinque etichette italiane dell'eseguibile.

La verifica è statica e tramite test del prototipo. Il confronto con una sessione DOS resta da effettuare.

## Ingegneri 0.3.4

INGS.DAT contiene 76 record da 148 byte. Offset in byte dal principio del record. Nome 0, ruolo 60, squadra 68, età 80, durata iniziale 84, stipendio annuo 88, qualifica 112, esperienza professionale 116 e in F1 120. Ruoli, esperienza e durata sono interpretazioni provvisorie. Il valore 24 per i 46 tecnici sotto contratto è interpretato come mesi, contro 0 per i 30 liberi. Per i liberi lo stipendio è indicativo. Il preventivo somma le quote mensili intere di ogni tecnico della scuderia, anche senza incarico. Gli scambi interni sono una regola del prototipo.

## Cassa di carriera 0.3.13

Regole del prototipo. A fine mese si addebitano le quote annuali divise per dodici e troncate per ciascun pilota e ingegnere e per ciascun reparto meccanici. Conta la formazione presente alla chiusura. Il calcolo include i tecnici senza reparto.

L’importo della tabella sponsor è interpretato come valore annuo. Il mese m paga la differenza tra le quote cumulative troncate di m e m−1 mesi. Si percepiscono solo le quote dalla prima chiusura successiva alla firma. I mesi già chiusi sono immutabili. Un solo contratto per stagione. Non è prevista una procedura di insolvenza e il saldo può diventare negativo. Premi gara, ricerca sponsor e prestiti del preventivo non generano movimenti.

## Promesse ai fornitori 0.3.58

Nell’edizione italiana, 0xC30D9 e 0xC5498–0xC558F limitano i punti promessi tra il numero di GP moltiplicato per il massimo fra 1 e le stelle meno una, e 16 punti per GP. A 0xC4D7C la media intera dei punti promessi determina la fascia.

| Punti per GP | Fascia |
|---|---:|
| 1 | 1 |
| 2 | 2 |
| 3–6 | 3 |
| 7–10 | 4 |
| 11–16 | 5 |

Con una fascia uguale alle stelle del fornitore, l’interesse migliora di un livello. Con una fascia superiore, migliora di due. Restano da identificare i casi speciali 4 e 8 del campo 0x1CB3C che nell’eseguibile escludono il miglioramento.

Il ciclo 0x4A0AC–0x4A1D8 somma i punti costruttori fino al GP concordato. Sotto la soglia attiva un messaggio e la risoluzione del contratto a 0x3CC3A. In F1man il ritiro dei motori rimuove le scorte di quel modello e ripristina il profilo base della scuderia. Se una stagione termina senza disputare tutti i GP promessi, il conteggio prosegue solo per i contratti ancora validi. Questi ultimi due comportamenti richiedono un confronto in partita.

## 0.3.59 · Collaudi privati

Il comando «Simula 3 giri» resta gratuito. «Collaudo • 1 giorno» usa il prezzo del treno selezionato, registra il carburante e aggiorna l'usura del motore della sola vettura provata. Il confronto con i pezzi di serie è virtuale. L'eventuale riparazione resta a carico del giocatore e può beneficiare del contratto motori.

Il preventivo mostra le spese nette. Il registro conserva lordo e netto, con codice −2 meno l'indice della pista (da −2 a −18). Ogni giornata completata richiede una coppia di movimenti gomme e carburante. Le prove e i GP utilizzano lo stesso plafond stagionale.

Il manuale italiano nelle sezioni sulle sessioni di prova e sulle gomme descrive la prenotazione della pista e la scelta dei treni. Restano da riprodurre prenotazioni e carico libero per le prove. La versione attuale stima un treno per uscita, anche se si imposta una condizione iniziale inferiore al 100%. I 200 per giro derivano dal fattore osservato a 0x79893 e 0x8BFD0. La sua applicazione ai soli tre giri simulati e la durata convenzionale del motore di 600 km sono ipotesi da verificare in una partita originale.
