# F1-Manager-Professional-Remastered
A rebuilt HD of a legendary manager F1 game

# F1man 0.3.41 • Mercato dei meccanici

Ricompila con `make -j3 release ISO=/percorso/F1_PRO.iso` per importare anche le fasce di qualifica. Conserva una copia dei salvataggi prima della migrazione.

In Organizzazione apri Meccanici e scegli Gestisci nel reparto desiderato. Seleziona una delle cinque qualifiche e imposta stipendio e premio. Con il pulsante + delle assunzioni aumenti la richiesta, con − sotto lo zero passi ai licenziamenti. OK conferma la variazione. Annulla, un cambio di qualifica o un cambio di reparto scartano la bozza. Per ogni qualifica lo stipendio e il premio risultano dalla media ponderata tra vecchi e nuovi addetti. La sola modifica dell’offerta non cambia le paghe.

I dati iniziali provengono da TEAMS.DAT. F1.EXE fornisce i salari di riferimento a C6726 e i livelli di interesse a CA08 nella sezione dati. L’interesse dipende da reparto, stelle, livello della squadra, stipendio e disponibilità. Il mercato si aggiorna al cambio del mese, anche quando si saltano più mesi. Le routine di riferimento sono 4C030, 34934, C678A, C826A e CA195–CA3D8. La sequenza casuale locale può differire da quella DOS. Il manuale parla di un premio mondiale, mentre la routine 8BF50–8BF8D applica il premio ai punti ottenuti in gara. Il gioco segue questa seconda regola.

Il costo mensile e i premi riguardano tutti e cinque i reparti. La produzione usa il nuovo organico nei preventivi successivi. La squadra di gara aggiorna la penalità ai box sotto i 16 addetti. Restano da integrare la crescita delle qualifiche, le strutture e gli effetti completi su progettazione, aerodinamica e affidabilità.

# F1man 0.3.40 • Mercato degli ingegneri

Compila con `make -j3 release ISO=/percorso/F1_PRO.iso` e avvia `./dist/F1man`. Conserva una copia dei salvataggi prima della migrazione.

In Ingegneri scegli un tecnico e apri Negoziati o Rinnovo. Puoi modificare stipendio, premio per punto, premio costruttori e durata da una a quattro stagioni. Dopo l’accettazione occorre firmare. Un tecnico libero entra subito se il reparto è scoperto e c’è posto in organico. Gli altri accordi decorrono da gennaio. La conferma del licenziamento addebita la penale nelle compensazioni.

INGS.DAT contiene 46 contratti di 24 mesi e 30 tecnici liberi. F1.EXE a 71C69 e 71D4B blocca i negoziati oltre 12 mesi residui. A 71E70–71EB4 la penale è lo stipendio annuo diviso per 26 con divisione intera, moltiplicato per i mesi residui e arrotondato per difetto alle migliaia. Se risulta zero si applicano 150.000. Per la decorrenza si vedano 764FE, 76635, 125A6 e 7675D.

A settembre il motore valuta i ritiri e a ottobre le altre squadre completano gli accordi. I ritirati restano indisponibili alla scadenza. La generazione di sostituti e le quote societarie sono ancora da implementare. L’accettazione delle offerte è provvisoria e richiede di raggiungere tutti e tre gli importi di riferimento. Le scelte casuali delle altre squadre possono differire dal DOS.

# F1man 0.3.39 • Personale tecnico

Compila con `make -j3 release ISO=/percorso/F1_PRO.iso` e avvia `./dist/F1man`. La ISO non è inclusa. Conserva una copia dei salvataggi prima della migrazione.

In Personale trovi la penalità di tempo applicata ai box, calcolata dalla stessa routine usata in gara. Un livello sotto cinque o un meccanico sotto sedici aggiunge un secondo per ciascuna unità mancante. La scheda dell’ingegnere mostra i premi per punto e per il titolo costruttori. Il riepilogo del GP riporta la spesa complessiva dello staff. I movimenti mensili la suddividono fra ingegneri e meccanici.

Il compleanno dei 76 ingegneri è letto da INGS.DAT a +132. A ogni compleanno i tecnici occupati maturano un anno di esperienza e anzianità in F1. La qualifica aumenta fino a 5 quando il tiro da 1 a 100 è inferiore a 10, come in F1.EXE a 31C6A. La sequenza casuale locale può differire dal DOS. Non sono inclusi trasferimenti e ritiri degli ingegneri.

I premi dei responsabili sono letti a +96 e +100. Le routine 8BF50 e C7BB9 usano i punti ottenuti da entrambe le vetture e le cinque fasce di ogni reparto. Nella ISO italiana esaminata tutte le tariffe iniziali a punto dei meccanici sono zero. Il premio mondiale dei responsabili è associato al titolo costruttori (4962F). In caso di parità si conserva la regola provvisoria del modulo campionato, con precedenza all’ultima squadra a pari punti nell’ordine di elaborazione. Le gare già concluse nei salvataggi precedenti non generano addebiti retroattivi.

# F1man 0.3.38 • Risultati, piloti e premi

Compila con `make -j3 release ISO=/percorso/F1_PRO.iso` e avvia `./dist/F1man`. La ISO non è inclusa. Conserva una copia dei salvataggi prima della migrazione.

Alla conclusione del GP il riepilogo mostra gli incassi sportivi, i premi a punto e il premio mondiale piloti. In Bilancio gli incassi confluiscono in Premi e i bonus contrattuali in Piloti. Nei movimenti mensili la colonna Premi GP separa gli incassi di qualifiche e gara dalle rate degli sponsor. Il saldo include una sola registrazione per GP. Le gare concluse con versioni precedenti non generano movimenti retroattivi.

Nel codice italiano a 4A3B5–4A5F8 la motivazione cresce in funzione del piazzamento e diminuisce per i ritiri o per una gara senza punti con una squadra di livello almeno 6. L’esperienza dei partenti sale di due punti, fino a 100. La forma dei piloti della squadra gestita cala di uno o due punti, con minimo 1. I valori passano alla stagione successiva e ai dati di pista. L’effetto diretto sui tempi è già collegato all’esperienza. Non è stato aggiunto un moltiplicatore del tempo per forma e motivazione.

Si applicano le tariffe del modulo campionato del progetto. Gli incassi di qualifica vengono contabilizzati alla chiusura del GP. A parità di punti per il premio mondiale viene scelto il pilota con indice più alto, secondo il modulo C++. La sequenza casuale locale può differire dal DOS. Restano da verificare gli spareggi e da integrare i premi dello staff e gli eventuali recuperi di forma.

# F1man 0.3.37 • Ricambio dei piloti

Compila con `make -j3 release ISO=/percorso/F1_PRO.iso` e avvia `./dist/F1man`. La ISO non è inclusa. Conserva una copia delle carriere prima della migrazione.

A settembre il codice C++ valuta i ritiri dopo i 30 anni. I piloti liberi senza accordi possono essere sostituiti subito. Nel mercato le etichette Nuovo e Ritiro segnalano i cambiamenti. Per i titolari che hanno annunciato il ritiro il rinnovo è bloccato. Se un tuo pilota si ritira, ingaggia un sostituto. In assenza di un sostituto la versione corrente mantiene il titolare in formazione anche oltre dicembre. Per le rivali il pilota uscente non è selezionabile a ottobre. Quando torna libero, può essere sostituito al controllo di settembre successivo.

Nell'edizione italiana i riferimenti per la generazione sono F1.EXE 31D14 e 32153. Le due tabelle C568 e C684 forniscono 71 nomi e 59 cognomi. Il record di FAHRER.DAT contiene età e mese di nascita a 112 e 508 byte dall'inizio. Il controllo dei ritiri a 324AA confronta un tiro da 1 a 100 con dieci volte gli anni oltre i 30. La sequenza casuale locale è riproducibile e può differire dal DOS. I nuovi piloti usano ritratti, peso, caratteristiche e stipendi propri. I dati della ISO rimangono invariati. La concentrazione può calare con l'età. Non sono ancora simulati tutti i cambiamenti di forma e motivazione.

Gli accordi firmati e le offerte in corso sono protetti al controllo di settembre. Le classifiche archiviate salvano i nomi della stagione. La prima migrazione di un salvataggio con mercato di ottobre già concluso rinvia il controllo dei ritiri per non alterare la griglia già assegnata.

# F1man 0.3.36 • Mercato delle scuderie

Compila con `make -j3 release ISO=/percorso/F1_PRO.iso` e avvia `./dist/F1man`. Il pacchetto contiene i sorgenti senza la ISO. Conserva una copia delle vecchie carriere prima della migrazione.

Al primo avanzamento in ottobre il mercato C++ valuta i rinnovi delle rivali, poi copre i sedili vuoti per livello di squadra e merito dei candidati. La posta riporta il numero di ingaggi. In Piloti → Mercato scegli un nome contrassegnato con Firma per leggere la destinazione. Gli accordi delle rivali si applicano dal 1° gennaio e sono salvati insieme alla carriera. Il livello di ogni squadra in gara segue i risultati delle due vetture e passa alla stagione successiva.

Il mercato comprende 19 scuderie del database, di cui 12 in pista. I due titolari del giocatore e i candidati con una trattativa aperta al momento della selezione sono riservati. Se la trattativa fallisce dopo la selezione, il mercato delle rivali non viene ripetuto. Il giocatore conserva i titolari senza sostituto. Nei salvataggi precedenti caricati da ottobre in poi la selezione avviene al caricamento. Restano da verificare rispetto al DOS la sequenza casuale, la priorità a parità di merito e i prezzi delle offerte rivali. Ritiri per età e generazione di esordienti non sono attivi.

# F1man 0.3.35 • Campionati e cambio d’anno

Compila con `make -j3 release ISO=/percorso/F1_PRO.iso` e avvia `./dist/F1man`. La ISO non è inclusa. Prima di aprire una vecchia carriera conserva una copia del salvataggio.

Calendario → Classifiche mostra piloti e costruttori, con 10, 6, 4, 3, 2 e 1 punti ai primi sei non ritirati, inclusi i doppiati. Il 31 dicembre scegli Inizia stagione. Il gioco archivia le classifiche, azzera i punti e apre il 1° gennaio. Le date dei 17 GP ripetono giorno e mese del 1997. Il calendario considera gli anni bisestili.

La cassa iniziale è il saldo di chiusura meno la tassa di iscrizione calcolata in base alla posizione costruttori. Restano reputazione, pezzi, matricole, danni e contratti di fornitura ancora validi. I loghi dei contratti scaduti liberano gli spazi. La proposta tecnica diventa il regolamento vigente. Per i nuovi lotti le dimensioni oltre il limite vengono ridotte al massimo consentito. I lotti esistenti conservano le proprie misure. Una vettura rivale parte da almeno il peso minimo regolamentare.

Limiti della versione. La scheda pilota calcola l’età per anno. I rinnovi firmati si applicano allo stipendio e ai premi contrattuali. In assenza di un sostituto il titolare resta in squadra. Un ingaggio da un’altra scuderia scambia i due piloti. Ritiri per età, mercato autonomo completo, premi di campionato, penalità tecniche e criteri di spareggio DOS non sono ancora integrati. Lo storico conserva i totali annuali e non le singole sessioni. I livelli delle rivali ripartono dai dati iniziali. Le versioni precedenti sono documentate sotto.

# F1man 0.3.34 • Fornitori e reputazione

Compila con `make -j3 release ISO=/percorso/F1_PRO.iso` e avvia `./dist/F1man`. La ISO non è inclusa.

Da Sponsor → Fornitori scegli motori, gomme, carburante o componenti. Prima del primo GP puoi scegliere una durata da una a quattro stagioni, assegnare spazi, presentare fino a cinque offerte per partner e firmare. Il costo di firma di 6.000 entra in Gestione. Il logo con un punto indica uno spazio impegnato. I contratti bloccano categoria e spazi fino al 31 dicembre dell'ultima stagione inclusa. Un biennale del 1997 scade il 1° gennaio 1999. Il manuale italiano richiede quattro accordi prima della prima gara. La partenza ancora non impone questo requisito.

La griglia schematica usa i 56 spazi con tipi, prezzi e pesi di F1.EXE. Gli indirizzi nel codice LE sono relativi alla prima pagina. A 480AF il livello della scuderia e le stelle determinano l'interesse. C3481 e C4FF1 escludono l'indice 5. Per un partner da cinque stelle, a livello 4 il contatto è bloccato, a livello 5 diventa possibile. Le routine 48187 e 49923–49C65 valutano le due vetture dopo la gara. Il coefficiente di aggiornamento è 0,0125. La valutazione continua viene ricostruita dalle gare salvate. Per i ritiri la sequenza casuale locale può differire dal DOS. Non è confermato un bonus separato per la posizione finale nei costruttori.

Il contratto motore aggiorna motore e profilo nella copia in memoria dei dati di pista. Il rimborso delle riparazioni usa il credito residuo. Lo sconto nominale del 20% non assegna credito positivo per le riparazioni. I contratti delle altre categorie impegnano gli spazi e registrano il costo di firma. Restano da collegare gli effetti tecnici, le promesse, gli spazi degli sponsor commerciali e il passaggio giocabile al 1998. La scadenza pluriennale è verificata con date simulate. Il calendario giocabile resta il 1997.

# F1man 0.3.33 • Riparazioni in sede

Compila con `make -j3 release ISO=/percorso/F1_PRO.iso` e avvia `./dist/F1man`. La ISO non è inclusa.

In Fabbrica → Magazzino → Condizioni e riparazioni puoi consultare i pezzi a magazzino e quelli montati. La condizione più bassa compare per prima. Ripara ripristina il 100% anche partendo da zero. Scarta è disponibile per gli esemplari prodotti, smontati e in sede. La conferma è separata e le matricole successive non cambiano. Un costo superiore al valore non comporta alcuna eliminazione. Le parti di serie prive di matricola si possono riparare.

Il preventivo ordinario è proporzionale alla percentuale di danno con fattore 1,5. Il motore danneggiato costa metà del valore prima della copertura. La condizione e la cassa si aggiornano alla conferma. La copertura motore usa percentuale e plafond se presenti nel salvataggio. La negoziazione con il fornitore e l’importazione di questi valori dai contratti non sono ancora collegate. La copertura predefinita è quindi nulla.

Durante la gara il motore C++ gestisce incidenti e guasti. Il riepilogo distingue i ritiri. L’usura dei componenti delle due vetture dipende dai metri dei giri completati e dalla durata. Per i pezzi standard uso durate stimate. La probabilità dei guasti è provvisoria e il guasto della squadra è attribuito al motore. In sede la riparazione è immediata. Non è stato verificato un confronto in parallelo con DOS. Per il modulo interno 5 manca il prezzo.

Le note che seguono descrivono le versioni precedenti.

# F1man 0.3.32 • Danni, ricambi e vettura di riserva

Compila con `make -j3 release ISO=/percorso/F1_PRO.iso` e avvia `./dist/F1man`. La ISO non è inclusa. Rigenera i dati dalla ISO per importare gli otto tipi di componente della tabella danni.

In Appuntamenti apri Garage, seleziona la vettura 1, 2 o T. Per un componente danneggiato trovi condizione, preventivo e durata. Le frecce in basso scorrono i danni e i ricambi a bordo. Puoi riparare il pezzo oppure montarne uno integro della stessa categoria. Un esemplare prodotto conserva la condizione per matricola anche dopo lo smontaggio. Per usare il muletto seleziona T e assegna il pilota. La riserva deve essere a bordo, integra e libera. Le vetture danneggiate restano ai box. Prima della gara una vettura qualificata danneggiata richiede intervento o sostituzione.

In prova ogni avversario ha tre uscite programmate intervallate da soste. In qualifica ogni uscita include un giro di lancio, due veloci e un rientro. Il limite di sessione può troncare il programma. Durate e distribuzione dei turni sono stime.

La tabella dei tipi proviene dall'eseguibile della ISO. Per un incidente in prova si applicano da due a quattro colpi da 30 a 70 punti anche ripetuti. Il costo ordinario è proporzionale al valore e alla perdita di condizione con fattore 1,5. Per i componenti di serie uso il preventivo di produzione standard. Il tipo interno 5 non è identificato e richiede tempo senza addebito. Le riparazioni figurano in Parti vettura. Il tempo provvisorio è un minuto più un minuto ogni dieci punti persi arrotondando in alto. Il montaggio impiega due minuti. Il tempo viene sottratto alla sessione selezionata, mentre prima della gara è solo registrato. Non sono inclusi rimborso del fornitore, scarto automatico oltre il valore, danni da gara e riparazioni in sede. La logica di gara rimane invariata.

Le note seguenti si riferiscono alle versioni precedenti.

# F1man 0.3.31 • Tempo e traffico nelle prove

Compila con `make -j3 release ISO=/percorso/F1_PRO.iso` e avvia `./dist/F1man`. La ISO non è inclusa.

In Appuntamenti apri Tattica. In basso una spia rossa indica che almeno una vettura della squadra avversaria è in pista. Attendi 1 min fa trascorrere un minuto ai box. Via giro per giro mostra il tempo residuo, le interferenze sul giro e gli eventuali incidenti. Il tempo è condiviso dalle due auto e persiste tra uscite. Al termine del tempo si completa il giro iniziato e non si può ripartire. In qualifica i risultati intermedi escludono i tempi futuri dei rivali.

Le spie e il legame tra aggressività e rischio sono descritti nel manuale. Le durate in minuti sono provvisorie, modificabili nella costante LIMITS di weekend.py (60, 60, 45, 60, 30). La simulazione procede a passi di giro, con il tempo della vettura che impiega più tempo per completare il passo. Le sessioni della 0.3.30 senza cronometro riprendono da zero.

Ogni rivale ha una sola uscita programmata. Il motore sovrappone i passaggi al traguardo dei 22 avversari e stima il ritardo quando una vettura della squadra raggiunge un rivale. Non simula il contatto geometrico tra monoposto. I risultati delle libere riassumono l’intero programma dei rivali. Le stime di ritardo e rischio sono sperimentali. Gli incidenti possono interrompere l’uscita dei propri piloti nei giri veloci con stile positivo. Sul bagnato il rischio è triplicato. Non vengono ancora applicati danni alle singole parti. Queste modifiche non cambiano la simulazione della gara.

# F1man 0.3.30 • Monitor delle prove

Compila con `make -j3 release ISO=/percorso/F1_PRO.iso` e avvia `./dist/F1man`. La ISO non è inclusa.

In Appuntamenti apri Tattica, regola lo stile e seleziona Via giro per giro. Il monitor mostra tempo, carburante e stato del treno per ogni auto. Premi Garage sotto il pilota per richiamarlo al termine del giro successivo. Il giro di rientro consuma carburante, gomme e disponibilità in qualifica, ma non dà un tempo valido. Completa uscita conclude entrambe le simulazioni rispettando i richiami. Il pulsante Via in Appuntamenti mantiene la simulazione rapida.

Nei risultati delle libere e del warm-up premi Altra uscita prima di avanzare alla fase successiva. Puoi cambiare assetto e pneumatici. La classifica conserva il miglior tempo. La carriera salva anche il giro corrente e gli ordini di richiamo.

Il monitor procede a passi di un giro. Il motore calcola la sequenza e la riproduce fino al rientro richiesto. Non c’è ancora un cronometro condiviso con scadenza della sessione. Lo stile, da −100 a +100, influenza curva e consumo nelle prove, senza incidenti aggiuntivi. La stima del direttore è sperimentale. Per ogni livello sotto 5 adotto cinque punti percentuali di probabilità di sottostima e un litro in meno in caso di errore. Senza direttore non applico questa correzione. Il manuale non specifica questi coefficienti. La gara mantiene la gestione precedente.

Le note che seguono descrivono le versioni precedenti.

# F1man 0.3.29 • Tattica delle prove

Da Appuntamenti scegli Tattica prima delle libere, della qualifica o del warm-up. Imposta i giri veloci di ogni pilota. Il totale include uscita e rientro. In qualifica il limite è 12 giri complessivi, con più uscite possibili.

Il primo intervento sulle frecce dell’autonomia fissa il carico di riferimento per entrambi i piloti. Le richieste in rosso restano in attesa finché premi Automatico per il singolo pilota. Senza interventi il carico segue il programma. Torna ad Appuntamenti e premi Via. Il riepilogo delle prove mostra il carburante iniziale e residuo in litri. Se finisce la benzina il motore interrompe l’uscita e conserva i giri lanciati già completati. In qualifica il giro interrotto consuma un giro del limite. Le regolazioni del carburante valgono per una sola uscita.

Il calcolo in C++ usa distanza e consumo del pilota, con margine e arrotondamento al litro. La calibrazione è provvisoria. Non sono ancora simulati gli errori del direttore tecnico o l’effetto dell’aggressività sulla stima. I limiti di 30 giri veloci nelle libere e 32 di autonomia sono tecnici. Le libere e il warm-up hanno ancora una sola uscita per sessione e il richiamo durante la simulazione non è disponibile. La schermata Tattica è ricostruita. Per la gara resta la gestione precedente.

# F1man 0.3.28 • Appuntamenti

Compila con `make -j3 release ISO=/percorso/F1_PRO.iso` e avvia `./dist/F1man`. La ISO non è inclusa. Il motore di pista è in C++ e l’eseguibile incorpora ancora i moduli Python.

Dopo Partenza e il viaggio, premi Via accanto alla sessione corrente. Le spunte delle libere e del warm-up permettono di saltare anche più sessioni consecutive. Senza direttore tecnico i tuoi piloti restano ai box nelle sessioni saltate. Da Statistiche puoi consultare i risultati. In Garage regola ali e sospensioni oppure monta i pezzi trasportati. Le modifiche valgono dalla prossima uscita.

In qualifica usa + e − per ciascun pilota. Il primo numero indica i giri dell’uscita, il secondo quanti ne restano sui 12 complessivi. Zero lascia il pilota ai box. Con entrambi a zero, Fine chiude la qualifica anche senza un tempo valido. Ogni uscita comprende un giro di uscita e uno di rientro. Il minimo selezionabile è quindi tre giri. Il miglior tempo lanciato resta valido tra uscite. Dopo il warm-up controlla soste e treni prima del via.

Limiti attuali. Le libere e il warm-up simulano tre giri per vettura partecipante. Gli avversari eseguono una sola uscita di qualifica. Il carburante viene calcolato automaticamente. Il monitor usa il meteo impostato e il calendario mantiene la data del GP per tutte le fasi. La gara restituisce la classifica senza regia dal vivo né assegnazione dei punti. Le vecchie classifiche non vengono ricostruite per le sessioni mancanti.

# F1man 0.3.27 • Tipi di gomme

Dopo la trasferta apri Tipi di gomme dai Box, dall’Ufficio gara oppure dalla schermata delle sessioni. Per ogni pilota seleziona la fase in alto, poi il treno da montare. Il 100% indica gomme nuove. Dopo le qualifiche imposta una o due soste nella griglia e riapri Tipi di gomme per scegliere separatamente partenza e soste. La lettera è la mescola, il numero identifica il treno di quel pilota. Le slick grigie hanno una mescola diversa da quella usata in qualifica. R indica il bagnato.

Il carico determina le nove slick e la riserva R per pilota. L’usura viene calcolata in C++ a ogni giro e resta sul treno anche se lo si rimonta. Il salvataggio conserva le scelte, la condizione e la cronologia per sessione. Le soste della squadra utilizzano il modulo BoxGestito, con personale e rifornimento automatico. I rivali mantengono il modello semplificato precedente.

Riscontri nelle sezioni Tipi di gomme e Qualifica del manuale italiano. La disposizione della schermata è adattata al widescreen. Le slick vengono numerate in ordine di mescola perché la rampa registra quantità. La riserva da pioggia è aggregata, con un treno attivo e ricambi nuovi. Il suggerimento automatico privilegia i treni meno usurati della mescola selezionata. Le sessioni già concluse nei salvataggi precedenti non contengono usura per esemplare e la nuova gestione parte da gomme al 100%. Per vecchi weekend privi di carico resta la gestione precedente. La gestione manuale in tempo reale dei box resta da collegare.

# F1man 0.3.26 • Partenza

In ufficio scegli Alla gara oppure usa Partenza nella barra della fabbrica. Dalla rampa apri il carico. La data in alto permette di avanzare verso la trasferta passando per gli avvisi. Le date del calendario 1997 lette dal CD sono i lunedì di partenza. La scorciatoia della 0.3.25 che apriva direttamente le sessioni è stata rimossa. Le sessioni già iniziate restano accessibili nei vecchi salvataggi.

Se il direttore tecnico è in servizio, entrando alla data prevista prepara il mezzo. Puoi modificare il carico prima di partire. Vetture apre le tre caselle gialle 1, 2 e T. Servono almeno due auto. Le posizioni di serie sono considerate complete. La riserva prende il posto di una titolare lasciata a casa. La pagina Gomme gestisce i due piloti, nove treni slick ciascuno, fino a due mescole per pilota, più gomme da pioggia. La capienza rimane vincolante.

Scegli il componente e clicca su un esemplare per spostarlo. Carica sceglie la qualità indicata o superiore. Scarica sceglie la qualità indicata o inferiore. Le matricole caricate non sono disponibili in sede. La partenza verde avvia il viaggio. In Ufficio gara entra nei Box prima delle libere per montare ricambi dal carico. Appuntamenti apre le sessioni della 0.3.25. Al termine della gara i ricambi rientrano automaticamente.

Riscontri: manuale italiano nelle sezioni Partenza, Trasporto e Gomme, filmato dell'utente da 03:11 a 03:25, PCX 22, 49, 51, 52 e 90–92. Il calcolo del volume usa la tabella del CD a +0xd6cc, il valore a +0xd5dc per centro di carico attivo (edificio 5), 300 unità per vettura e 30 per treno. Riferimenti del codice originale 0x7a33c, 0x7b6fc, 0x7e049 e 0x7e0ed.

Limiti: nove tipi prodotti, senza lo stock completo di componenti acquistati come radiatori e freni. Il carico automatico privilegia la qualità e propone sei slick della prima mescola e tre della seconda. Questa ripartizione, la livrea rossa e la scelta aereo/camion in base al circuito sono approssimazioni. Le gomme disponibili influenzano la scelta iniziale ma non sono ancora scalate treno per treno durante il weekend. I box restano modificabili fino alle libere. Mancano ancora le sanzioni per gara saltata e la simulazione completa dell'ufficio gara.

# F1man 0.3.25 • Weekend di gara

Nel giorno del GP apri Calendario → Weekend GP. Avvia le libere, poi le qualifiche. I primi 15 sono ammessi anche oltre il 107%. Per ogni tuo pilota qualificato clicca sulla strategia per scegliere una o due soste equidistanti. Il rifornimento automatico copre la frazione con un margine. Simula gara esegue il GP completo e mostra tempi, doppiaggi, soste e tempo ai box. Dal calendario puoi rivedere le sessioni salvate. Salta gara permette di proseguire senza risultati.

Le libere fissano partecipanti, assetti e componenti. Il meteo resta quello della prima vettura. Le qualifiche usano un carico iniziale ridotto. La griglia comprende il giocatore e le prime undici rivali disponibili tra i dodici profili tecnici. Le prestazioni IA, il carburante e i tempi sono stime. Il GP è calcolato in una sola operazione, senza visualizzazione 3D, traffico, ordini dal vivo, punti, premi o usura permanente.

# F1man 0.3.24 • Assetto e prove

In Fabbrica → Galleria del vento → Assetto e prove scegli circuito e vettura. Cambia ali, sospensioni, gomme, stato iniziale e pista, poi seleziona Simula 3 giri. Il miglior tempo viene confrontato con la prova precedente nella stessa sessione e con la stessa vettura con pezzi di serie, a parità di pilota e impostazioni. Un delta negativo indica un miglioramento. I parametri sono salvati per ciascuna delle 34 combinazioni di circuito e vettura. I tempi restano nella sessione. Le prove non consumano risorse della carriera.

Il motore C++ usa i tratti del circuito, i dati dei piloti, del motore, delle gomme e della galleria estratti dalla ISO. La conversione di qualità, materiale e revisione in coefficienti e massa è provvisoria. Le misure regolamentari non definiscono la geometria aerodinamica. I tempi sono stime senza traffico, non confrontate con DOS. Nessun risultato viene assegnato al campionato.

# F1man 0.3.23 • Regolamento e rivali

In Fabbrica apri Regolamento e rivali. Seleziona un componente, regola lunghezza, larghezza e altezza nelle unità interne del gioco oppure usa Adatta ai due regolamenti. Il comando imposta il massimo comune consentito su ciascun asse. Solo i nuovi ordini adottano le misure scelte. Clicca sul nome della vettura per passare alle altre. Serie indica la dotazione iniziale, N/D un lotto senza misure. Il controllo riguarda le dimensioni, non il peso totale.

I limiti 1997 provengono dal CD. La proposta 1998 viene simulata con un seme conservato nella carriera. Le vecchie carriere ricevono il seme 1997. La stagione 1998 non è giocabile. I primi 12 profili usano i dati tecnici del CD e il livello della scuderia. Massa iniziale di 530 kg e associazione dei profili per ordine sono ipotesi di simulazione. Il modello esclude la scuderia del giocatore. I risultati mensili sono ricostruiti alla data di gioco, senza effetti in pista per ora.

# F1man 0.3.22 • Stato della carriera

Il codice C++ controlla squadra, piloti, data e piano di produzione sia in lettura sia prima della scrittura. Le carriere prive di data iniziano il 1 gennaio 1997. Un piano di otto componenti riceve una nona voce a zero. La migrazione avviene in memoria. I file con date impossibili, piloti incompatibili o piani malformati vengono esclusi dalla lista. Il formato JSON rimane invariato. Esegui make check-native per provare la migrazione senza Python. La carriera completa usa ancora Python per assemblare e applicare i dati dei reparti.

# F1man 0.3.21 • Calendario della carriera

Il codice C++17 in motore/calendario1997.hpp determina il prossimo GP, la data di arrivo, gli arresti per preparazione gara e offerte in scadenza e il mese contabile. make check-native verifica garage e calendario senza Python. Il coordinamento della carriera, la gestione dei messaggi, il caricamento dello stato e il disegno richiedono ancora Python. Il formato dei salvataggi resta invariato.

# F1man 0.3.20 • Migrazione C++17

Le regole di montaggio e il conteggio delle scorte usano motore/garage.hpp. Il comando make check-native compila ed esegue il test del garage senza Python. Con make import-assets ISO="/percorso/F1_PRO.iso" gli importatori C++ preparano i dati in build/data senza Python. La build completa usa make, richiede zip e incorpora ancora Python per la carriera e le schermate. Il nuovo Makefile sostituisce build.py.

# F1man 0.3.19 • Montaggio

In Fabbrica → Vetture scegli una delle due auto o il muletto. Clicca sul pezzo disponibile per scorrere gli esemplari, poi scegli Monta o Sostituisci. M indica il materiale e Q la qualità. Smonta ripristina il componente di serie. Sostituzione e smontaggio riportano il pezzo in magazzino senza ulteriori addebiti. I vecchi salvataggi partono con componenti di serie. Gli effetti in pista restano da integrare.

# F1man 0.3.18 • Impegni contrattuali

In Bilancio seleziona Stagione, poi Impegni contrattuali nei Movimenti di cassa. La previsione al 31 dicembre considera soltanto stipendi e rate sponsor residue. Il salvataggio conserva il compenso concordato alla firma. Per i salvataggi precedenti viene ricavato dalla tabella sponsor.

Il riepilogo 1998 include solo contratti piloti firmati, senza premi e senza addebiti nel 1997. La stagione 1998 non è ancora giocabile.

# F1man 0.3.17 • Magazzino C++ e calendario

Il magazzino usa motore/ponte.cpp per ricostruire gli esemplari prodotti e in attesa alla data della carriera. Ogni esemplare riceve un numero in ordine di conferma e consegna. Gli ordini sono definitivi. Il salvataggio conserva questi numeri e al caricamento ne verifica la sequenza. Le carriere precedenti ricevono gli ID al prossimo salvataggio. Se mancano le specifiche, qualità e durata restano sconosciute. La spesa viene calcolata una sola volta dagli ordini.

In Fabbrica → Produzione → Magazzino compare il numero dell’ultimo esemplare consegnato per tipo. La disponibilità per le revisioni segue le stesse consegne. Gli ID sono locali alla carriera. I pezzi vengono ricostruiti a condizione iniziale. Montaggio, usura persistente, cantieri e simulazione dei GP del laboratorio restano da collegare. La data di riferimento rimane quella del calendario 1997.


Premi F in ufficio, apri Produzione, scegli il componente e la quantità. Inizio mostra il riepilogo. Conferma addebita il costo intero e impegna una sola linea fino alla consegna finale. Ogni pezzo entra in Magazzino alla sua data. I piani delle vecchie carriere restano bozze. Un ordine confermato è definitivo e deve terminare nel 1997. Il costo appare in Bilancio sotto Parti vettura.

Scegli il materiale da 1 a 5 e regola Risorse per variare tempi e costi. In Progettazione puoi creare una revisione a partire da un lotto completato con origine nota. Vedi MECCANICHE.md per i limiti della simulazione.

In ufficio premi S, scegli un marchio interessato e apri Contratto. Controlla il primo incasso e il totale residuo prima di firmare. Il contratto è esclusivo fino al 31 dicembre 1997. Inserisci nel bilancio modifica solo il preventivo. Premi B per il Bilancio. Seleziona una voce per i dettagli e Stagione per i movimenti mensili. Banca apre il simulatore, Annulla torna alla pagina precedente e OK torna in ufficio. Il preventivo resta accessibile da Banca, Sponsor e Personale.

La cassa iniziale è di 15 milioni. Le carriere precedenti iniziano a contabilizzare dalla prima chiusura successiva alla data caricata. Non vengono ricostruite spese passate. I prestiti rimangono simulazioni.

In Organizzazione e Sviluppo usa il display nero GG.MM. La metà sinistra avanza di un giorno e la destra di un mese. A fine mese viene scelto il giorno disponibile più vicino. La data si salva subito. Una risposta di mercato può fermare il tempo prima della data richiesta. Tre giorni prima del GP il display interrompe il salto e compare un avviso in alto. Per proseguire clicca ancora sul giorno o sul mese. Al GP il clic apre il calendario. Alla gara seleziona il prossimo circuito. La gara non è ancora simulata.

Nel calendario puoi cliccare sulla data in alto o sul nome del mese. I giorni futuri ordinari avanzano fino alla data selezionata, rispettando le soste. I GP viola aprono il circuito. Le frecce sfogliano i mesi senza cambiare la data della carriera. I pulsanti di avanzamento in basso mantengono la conferma nella posta.

costs.cpp calcola stipendi, premi, preventivo, rate versate e cassa prevista. Il bilancio resta una simulazione. storage.cpp usa json-c per leggere, controllare e riscrivere carriere e note in JSON UTF-8. Il limite per file è 16 MiB. La scrittura usa un file temporaneo nella stessa directory, sincronizzato prima della sostituzione. Python scambia ancora lo stato con il codice nativo tramite JSON. I salvataggi 0.3.8 vengono caricati direttamente.

In Gestione piloti scegli Scheda o premi 1 o 2. Usa le frecce orizzontali per scorrere i 59 piloti e Invio per il negoziato. Per un esterno scegli prima il sedile. Un’offerta già in corso sul sedile ha precedenza. Le regole di accettazione restano quelle sperimentali della 0.3.7. Il video di riferimento mostra il 1998, la carriera inizia nel 1997.

personnel.cpp interpreta i dati numerici di piloti e ingegneri, assegna i reparti e valuta le proposte di rinnovo dei piloti. Python gestisce ancora nomi, schermate, mercato e costruzione dello stato della carriera.

Su Arch Linux e CachyOS estrai lo ZIP e copia F1_PRO.iso accanto al Makefile. Apri qui il terminale.

    sudo pacman -S --needed gcc make zip json-c python python-pillow python-numpy ttf-dejavu sdl3
    make
    ./dist/F1man

In alternativa usa make ISO="/percorso/F1_PRO.iso". Il test automatico deve terminare con OK. I dettagli della conversione grafica sono in build/gallery.log. Dopo la compilazione puoi spostare dist/F1man da solo e conservare la ISO altrove. Per verificare l'eseguibile usa ./dist/F1man --test. Per il Full HD usa ./dist/F1man --size 1920x1080.

Il file ELF integra un avviatore C++, i moduli compilati in bytecode e le risorse estratte. A ogni avvio li decomprime in una cartella temporanea privata. Mantieni Python della stessa versione maggiore e minore, Pillow, NumPy, SDL e i font installati. Dopo un cambio di versione minore di Python ricompila con make. I salvataggi rimangono in ~/.local/share/f1man oppure nella directory XDG_DATA_HOME/f1man. Conserva l'eseguibile per uso personale perché incorpora dati della tua copia.

Il codice in core.cpp gestisce le texture SDL, le dissolvenze, il passaggio dei giorni, le rate bancarie e il livello di interesse degli sponsor. La versione di sviluppo usa core.so. Nella versione finale queste funzioni sono integrate nel file ELF. input.cpp legge gli eventi SDL, individua i pulsanti e le zone degli uffici e gestisce i tasti del menu principale, della difficoltà, della fabbrica e parte delle scorciatoie in ufficio. Il disegno delle schermate, la gestione delle azioni e la pressione prolungata richiedono ancora Python. La 0.3.17 aggiunge manufacturing.ids per le carriere con ordini.

Per lo sviluppo restano disponibili make run e make check con la ISO. I programmi gallery e f1man nella directory sorgente sono strumenti di importazione.

## Ingegneri

Premi I in ufficio oppure seleziona un responsabile in Fabbrica o Personale. Usa le frecce per sfogliare i tecnici. Seleziona un tecnico della scuderia e un reparto. Prima della conferma puoi vedere chi verrà spostato. Due responsabili si scambiano il posto. Se il nuovo responsabile era senza reparto, il precedente lascia il reparto ma resta sotto contratto. Tutti restano a libro paga. La conferma salva gli incarichi e genera un messaggio.

I tecnici esterni sono consultabili. Assunzioni, rinnovi, licenziamenti ed effetti sullo sviluppo non sono attivi. La durata iniziale è una stima e non scala con il calendario.


## Mercato 1998

In ufficio premi P, poi M o Mercato 1998. Seleziona un sedile con 1 o 2, scegli Liberi oppure Altre scuderie e sfoglia le pagine con le frecce. Gli elenchi sono ordinati per talento. La formazione iniziale è importata dalla ISO. Il mercato riguarda il 1998. La sostituzione immediata in Gestione piloti rimane separata.

Scegli un pilota e modifica l'offerta annua con i pulsanti − e +. Invia la proposta entro il 28 dicembre. Puoi avere una trattativa per sedile. Apri il calendario e fai avanzare il tempo. La risposta arriva in posta dopo tre giorni di gioco. Se nel frattempo incontri un GP o un avviso, gestisci prima quell'evento. Puoi ritirare l'offerta fino alla firma. Una risposta positiva richiede una firma esplicita. Se il pilota rifiuta, puoi rilanciare.

Le trattative riservano il posto associato al titolare e impediscono di sostituirlo o rinnovarlo finché non si concludono. Un rinnovo firmato impedisce un altro ingaggio per lo stesso posto. Le firme sono definitive. Scambiando i titolari si spostano anche gli impegni collegati. Le offerte sono registrate per carriera, senza modificare gli stipendi o i piloti del 1997. Il 1998 non è ancora giocabile.

### Ipotesi del prototipo

Le proposte coprono una stagione, con stipendio dal 75 al 175% in incrementi del 5%. La richiesta minima in percentuale è 90 più la parte intera del talento diviso cinque, con cinque punti in più per chi corre altrove. Serve raggiungere questa soglia e superare l'offerta rivale. Per un pilota sotto contratto compete la sua scuderia. Per un libero il gioco sceglie una delle altre 18. La funzione rival_salary riprende la variazione 80–120% documentata in ECONOMIA.md. Il seme dipende da data, pilota e scuderia. I criteri di scelta, i tempi e la soglia sono provvisori. Non viene simulato l'intero mercato delle scuderie avversarie.

## Rinnovi 0.3.2

In ufficio premi P, apri Contratti e attributi e seleziona Rinnova per uno dei due titolari. Imposta da una a tre stagioni e regola stipendio, premio per punto e premio mondiale in passi del 5% rispetto al 1997. Invia la proposta. Se viene rifiutata puoi caricare la controproposta, modificarla e inviarla di nuovo. Ogni modifica richiede una nuova accettazione.

Solo Firma rinnovo registra l'accordo nella carriera. La firma è definitiva per questa versione e impedisce di sostituire quel pilota. Puoi ancora invertire i sedili. L'impegno fisso è lo stipendio annuo moltiplicato per gli anni. I premi sono esclusi. La stagione giocabile termina il 31 dicembre 1997. I rinnovi dal 1998 rimangono registrati senza addebiti o variazioni del preventivo 1997.

Le richieste di rinnovo del 1° novembre e gli avvisi del 15 dicembre appaiono in posta per i titolari senza rinnovo firmato. Sono promemoria informativi ricostruiti dalla formazione corrente. Le richieste spariscono dopo la firma. I salvataggi precedenti partono senza rinnovi registrati.

### Regole provvisorie

La ISO fornisce stipendio e premi. Il 31 dicembre 1997 è una scadenza convenzionale. Durate, notifiche e criterio di accettazione sono regole del prototipo. Le percentuali vanno dal 50% al 200%. Lo stipendio deve raggiungere il 90% della base. La media ponderata (80% stipendio, 10% per ciascun premio) deve raggiungere 100 più la parte intera del talento diviso 10 e due punti per ogni anno oltre il primo. La controproposta riporta i premi al 100% e alza lo stipendio fino alla prima soglia accettabile.

## Messaggi ed eventi 0.3.1

Premi M oppure apri la posta in ufficio o nel calendario. Le frecce verticali selezionano un messaggio, Invio lo segna come letto o conferma un avviso. Esc torna alla schermata precedente senza confermare.

Tre giorni prima di ogni GP il tempo si ferma. Conferma la preparazione e scegli nuovamente di quanto avanzare. Il giorno del GP resta la fermata della 0.3.0. I messaggi di inizio stagione, di fine mese e del giorno di gara sono informativi. Non producono addebiti, risultati o modifiche ai contratti.

Queste regole e i testi sono del prototipo. Le date dei 17 GP provengono dal CD. La posta è ricostruita dalla data e lo stato di lettura viene salvato per carriera. Nelle partite precedenti gli eventi dei giorni passati sono già letti.

## Calendario 0.3.0

Premi C in ufficio oppure clicca sulla pagina sinistra dell’agenda o sulla data in alto. Con le frecce sfogli i mesi senza avanzare. Il pulsante Oggi torna al mese corrente. Seleziona un GP nella lista per visualizzare il mese e premi il giorno viola per aprire la scheda del circuito.

Ogni avanzamento salva subito la data. Puoi procedere di un giorno, di un mese o fino al prossimo GP. Il mese successivo conserva il giorno se possibile, altrimenti usa l’ultimo giorno disponibile. L’avanzamento si ferma al primo GP incontrato. Solo «Supera GP senza simulazione» porta al giorno seguente. La stagione termina il 31 dicembre. Non vengono calcolati risultati, stipendi o progressi tecnici. Le quote del preventivo restano indipendenti.

Le date provengono dai campi giorno, mese e anno agli offset 32, 36 e 40 dei 17 record da 508 byte in DATA97_I/STRINFO.DAT. Per visualizzarle usa ./f1man F1_PRO.iso --calendar. L’edizione italiana riporta date di lunedì. La data iniziale del 1° gennaio e le regole di arresto sono scelte del prototipo. Le vecchie carriere senza data iniziano il 1° gennaio 1997. In Carica partita la data in oro è quella simulata, sotto compare la data del file.

## Circuiti e carriere 0.2.9

Dagli uffici apri Alla gara e scegli un circuito con il mouse o le frecce orizzontali. La scheda mostra la mappa della ISO italiana (gruppi 515–531, palette 23), i giri e le distanze registrate sul CD. Note del circuito apre la pagina corrispondente. La simulazione della gara non è ancora attiva.

Carica partita mostra sette carriere per pagina. Seleziona una riga per riprendere la partita. Data e ora indicano la modifica del file sul computer. I ritratti mostrano la formazione salvata.

## Allineamento 0.2.8

In 16:9 la barra inferiore mantiene la stessa posizione in Organizzazione, Sviluppo e Circuiti. F10 mostra sei scorciatoie dimensionate in base al testo. H mostra le zone attive. I comandi sono verificati a 1920×1080, 2560×1440 e 3840×2160. La modalità Wide usa i due fondali della 0.2.1. La versione 0.2.8 aggiorna la disposizione e le proporzioni dei materiali dei pannelli.

## Effetti 0.2.7

La freccia diventa dorata sui comandi e mostra un punto interrogativo sugli oggetti interattivi in ufficio. I puntatori sono disegnati per questa versione in cinque dimensioni. Se il backend SDL non supporta i puntatori a colori viene mantenuto il cursore di sistema. I pulsanti si illuminano al passaggio del mouse.

F9 attiva o disattiva la dissolvenza di 160 ms durante la sessione. Per partire senza transizioni usa F1MAN_TRANSITIONS=0 make run. I comandi sono attivi anche durante la dissolvenza. Quando la scena è ferma il programma attende gli eventi.

## Grafica 0.2.6

F8 alterna i filtri delle immagini nella sessione. Funziona nelle schermate di carriera fuori dalla scrittura delle note. Il tasto non modifica i font. Per i ritratti si attenua il retino conservando parte dei pixel sorgente. Per logo, freccia, stemmi, sponsor e monoposto si combina Scale2x con un filtro che tiene conto delle differenze di colore. Il risultato viene ridimensionato alla risoluzione della finestra. Le risorse del CD non vengono sovrascritte. I titoli e i pulsanti usano il corsivo condensato.

## Scuderie e piloti

La selezione mostra gli stemmi del gruppo 477 del CD e una monoposto di riferimento comune (gruppo 324). I ritratti sono ingranditi con Lanczos e maschera di contrasto. Attributi e ingaggi sono dati iniziali della ISO. In Gestione piloti usa il mouse oppure Tab e frecce per evidenziare un comando e Invio per eseguirlo. Le modifiche alla formazione sono salvate automaticamente.

## Uffici interattivi

Sposta il puntatore sugli oggetti per leggerne la funzione. Un clic sinistro apre il menu. Tieni premuto il sinistro sul fondale per almeno 280 ms per vedere le zone attive fino al rilascio. H mantiene visibili le etichette. Il destro su un oggetto mostra l’aiuto, su una finestra la chiude e sul fondale libero torna al menu se gli aiuti sono spenti.

Il telefono apre Banca e Sponsor, il monitor apre il bilancio. In Sviluppo usa la zona Fabbrica. Per i fondali originali il programma legge le coordinate da ORGBUERO.HLP ed ENTBUERO.HLP della ISO italiana. Le illustrazioni alternative hanno coordinate adattate a mano.

Sono attive otto zone in Organizzazione e nove in Sviluppo. Alcune destinazioni sono provvisorie. L’agenda sinistra apre il calendario, il quadro apre Piloti e gli ingegneri hanno una scheda dedicata. La banca apre un simulatore di finanziamento.

## Sponsor e bilancio

Dall'ufficio organizzazione o sviluppo premi S per gli sponsor oppure B per il bilancio. F10 mostra o nasconde le scorciatoie in alto. Le quattro schede sono collegate.

- Sponsor mostra i loghi e le stelle degli 85 marchi della ISO. Ordina per nome, forza finanziaria o interesse iniziale. Le frecce cambiano pagina. Seleziona un marchio e inseriscilo nel preventivo. Il nuovo sponsor sostituisce quello precedente.
- Personale mostra gli ingegneri e le quote mensili dei meccanici dei cinque reparti. Le assegnazioni vengono lette dal CD.
- Banca simula da 0 a 20 milioni di dollari in passi di 250.000, da 6 a 60 mesi e un tasso annuo modificabile da 0 a 30%. Il 6% iniziale è un esempio. Il modello è provvisorio. Le quote capitale sono uguali, con i dollari di resto ripartiti sulle prime rate. Gli interessi mensili sono calcolati sul debito prima della rata e arrotondati al dollaro. Il preventivo comprende il prestito e solo le rate del periodo selezionato. Nessun movimento è effettivo.
- Bilancio include un importo sponsor di prova, gli stipendi, i premi dei due piloti e le spese di ricerca. Quote e risultati apre lo scenario piloti. Indietro torna al bilancio. I giorni sono modificabili da 0 a 365 e non cambiano l'interesse. Azzera sponsor e giorni rimuove queste due ipotesi.

Il prospetto non modifica la cassa. Premi «Salva preventivo» per conservare le ipotesi nella carriera. Un nuovo salvataggio del preventivo sostituisce il precedente. I risultati ipotetici dei piloti si ricaricano solo con la stessa formazione nello stesso ordine. L'importo base non è una proposta confermata. La firma diretta è disponibile separatamente. La negoziazione del prezzo e altre spese di gestione restano da implementare. Le decisioni autonome delle scuderie rivali non sono implementate. Vedi ECONOMIA.md per le formule e le ipotesi.

## Novità grafiche

La scritta REMASTERED viene disegnata separatamente sotto il logo originale nella schermata iniziale, nella scelta della difficoltà e in fabbrica. L'interfaccia usa le barre a scacchi della ISO, il fondale di gara PCX 56 e i materiali dei PCX 0, 14 e 98. I testi dinamici sono ridisegnati in alta risoluzione. Non sono inclusi file del CD.

La 0.2.1 usa ricostruzioni grafiche dei PCX 12 e 1 con estensione laterale generata e zone calibrate a mano. Alcuni dettagli sono reinterpretati. Le immagini misurano 1754×897 e 1754×896 pixel. In 16:9 occupano tutta la larghezza e la barra inferiore rimane allineata. Premi O per alternare il Wide e i fondali originali PCX 12 e 1 della ISO ingranditi con Lanczos. La scelta vale per la sessione. Ogni modalità ha le proprie zone cliccabili. Su altri formati possono restare margini di compensazione.

La scelta della squadra, i piloti, le schede e il confronto leggono i primi 59 ritratti da USER_I.RSC con la palette del PCX 98. L'abbinamento per ordine di record resta da verificare in gioco. I nomi sono quelli del database e non sono usati per identificare le persone nelle immagini.

Premi F in ufficio. Le frecce orizzontali cambiano reparto. In Progettazione seleziona un componente, poi apri Produzione. I pulsanti + e − regolano la quantità da 0 a 9. Il piano viene salvato nella carriera. I salvataggi precedenti partono con un piano vuoto. La quantità resta una bozza fino alla conferma. Gli incarichi iniziali della ISO possono essere modificati. Le prove aerodinamiche e la simulazione dello sviluppo sono ancora da implementare. Vetture mostra i due titolari e il muletto con un modello comune. I fondali Wide della fabbrica e della galleria sono ricostruzioni generative dei PCX 2 e 83.

## Grafica e livelli

Il menu principale e la difficoltà usano ambienti/menu-HD.png, una ricostruzione generativa Wide del PCX 56. Il logo e la freccia provengono dai gruppi 928 e 931 della ISO. Le barre viola e i testi vengono disegnati alla risoluzione della finestra. Usa il mouse oppure le frecce verticali e Invio. Esc torna al menu dalla difficoltà. Continua e Carica partita richiedono un salvataggio. Squadra personale consente di scegliere tra le 19 scuderie esistenti.

Usa mouse oppure frecce su e giù e Invio. Esc torna al menu precedente. Senza salvataggi Continua e Carica partita sono disattivati. La versione richiede DejaVu Sans Condensed Bold Oblique, incluso in ttf-dejavu.

Le tre fasce di difficoltà filtrano provvisoriamente le squadre negli intervalli 1–4, 5–9 e 10–19 del database. Gli obiettivi derivano dal manuale. Non sono ancora applicati modificatori economici. Squadra personale consente la scelta libera tra le 19 squadre e la successiva gestione dei piloti. L'editor completo di una scuderia personalizzata resta da implementare.

## Avvio e gestione

- Nuova partita apre la scelta della difficoltà. Seleziona quella desiderata e premi Inizia la carriera. Ogni avvio crea una nuova cartella, anche scegliendo la stessa scuderia.
- Continua apre l'ultima carriera avviata, caricata o aggiornata nella formazione. Carica partita elenca tutte le carriere con data, squadra e piloti.
- Negli uffici usa il quadro sulla parete destra in Organizzazione oppure P. Puoi invertire i sedili o scegliere uno dei 21 piloti attualmente liberi. Prima della conferma puoi confrontare le schede e la differenza mensile. La scelta confermata si salva in automatico. Il pilota uscente torna disponibile. Note apre la scheda personale del pilota.
- Menu torna alla schermata iniziale e salva anche gli appunti in sospeso. Esc torna indietro. F11 passa a schermo intero. H mostra gli oggetti interattivi in ufficio. Le frecce e Invio funzionano in selezione scuderia.
- Alla gara apre le schede dei tracciati. Restano da implementare simulazione di gara, bilancio completo, trattative, difficoltà e multigiocatore.

## Prospetto dei costi

Da un ufficio premi P. Contratti e attributi mostra i dati iniziali dei due titolari. In Simula costi scegli quante quote mensili considerare, un piazzamento per pilota ed eventualmente un campione mondiale. Assegnare lo stesso piazzamento libera quello del compagno. Azzera ripristina una quota senza premi. Il prospetto non addebita denaro alla carriera.

Le carriere 0.6.1 sono leggibili. Mantieni la stessa directory dati. Dettagli tecnici e limiti in ECONOMIA.md.

## Dati e compatibilità

Le carriere sono in ~/.local/share/f1man/carriere/ oppure $XDG_DATA_HOME/f1man/carriere/. Ogni sottocartella contiene carriera.json e, dopo il salvataggio degli appunti, note.json. Le note della 0.5 restano separate e accessibili con make notes. I salvataggi non sono compatibili con il gioco DOS.

Il lettore C++ incrocia TEAMS.DAT (offset 72 e 76) con FAHRER.DAT (offset 92). I riferimenti nel CD partono da 1. In carriera.json gli indici partono da zero. Per questa versione tutte le squadre sono selezionabili e i piloti senza squadra sono disponibili senza costi. Sono scelte provvisorie del prototipo.

## Verifiche

    make check ISO="/percorso/F1_PRO.iso"

Per la galleria usa make viewer. Per provare il visualizzatore degli uffici precedente usa python offices.py F1_PRO.iso dopo make. Dettagli tecnici delle versioni precedenti in UFFICI.md, AGENDA.md, GRAFICA.md e LETTORE.md. La navigazione della versione attuale è descritta qui.

La versione SDL viene scelta durante la compilazione. Su Arch con sdl3 installato viene usata SDL3. Senza le intestazioni SDL3 il compilatore cerca SDL2. Test eseguiti con SDL2 fuori schermo. SDL3 e Gamescope restano da verificare su hardware reale.
