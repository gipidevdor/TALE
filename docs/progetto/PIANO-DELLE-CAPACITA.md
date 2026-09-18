# Piano delle capacità

Questo piano informativo organizza incrementi qualitativi verso il
[Profilo di autocompilazione TALE](STRATEGIA-DI-AUTOCOMPILAZIONE.md). Gli stati
normativi sono esclusivamente quelli dell'[indice PNT](../normativa/INDICE.md).

## Scheda obbligatoria

Ogni incremento futuro registra: necessità nel compilatore; dipendenze;
proprietà osservabile; programma dimostrativo; trasformazioni attraversate;
prove positive e negative; evidenze; variazione della base fidata; condizione
di completamento; PNT applicabili e PNT ancora necessarie.

## Dorsale

| Capacità | Necessità e proprietà osservabile | Dimostratore | Prove ed evidenze | Norma / condizione di completamento |
| --- | --- | --- | --- | --- |
| Procedure minime | Scomporre gli stadi; chiamate e restituzioni tipate | calcolatore con procedure | arità, ordine argomenti, chiamata e ritorno; arità errata | PNT-0318 Accettata e attuata; ampliare soltanto con un nuovo requisito osservabile |
| Stato locale | Costruire analizzatori; dichiarazioni immutabili e variabili inizializzate | classificatore di byte | letture definite, assegnazioni valide; uso prima dell'inizializzazione | PNT-0319 Accettata copre solo immutabili; serve una nuova PNT per la mutabilità |
| Selezione | Riconoscere alternative senza valutare il ramo escluso | classificatore lessicale | entrambi i rami e annidamento; tipi discordanti e nome fuori ambito | PNT-0320/0321 Accettate e attuate nel profilo limitato; generalizzazione ancora necessaria |
| Iterazione | Visitare ingressi di lunghezza non fissata | analizzatore di sequenze | zero, uno e molti passi; limite, overflow e mancata terminazione strutturale | PNT-0322 Accettata e attuata come riduzione finita; serve una forma componibile per cicli generali |
| Tipi composti | Rappresentare posizioni, unità lessicali e nodi | albero di espressione | costruzione, selezione di variante; campo o variante illeciti | PNT-0323…0326 Accettate per coppie e vettori limitati; servono record e unioni discriminate generali |
| Sequenze e testo | Analizzare sorgenti UTF-8 senza quantità predisposte | classificatore di unità lessicali | PNT-0351 prova UTF-8 e accesso sicuro; PNT-0352/0353 trasportano il descrittore; PNT-0354 presta un prefisso; PNT-0355/0356 provano composizione e legame di lunghezza | PNT-0351…0358 Accettate entro capacità quattro e con ingresso RIM1 esterno; serve capacità dinamica nel linguaggio |
| Memoria controllata | Conservare alberi e tabelle con durata esplicita | analizzatore sintattico | proprietà, prestiti e rilascio; alias, fuga e uso oltre durata | PNT-0326…0328 Accettate nel profilo limitato; serve un modello componibile |
| Moduli ed errori | Separare stadi e propagare errori senza sentinelle ambigue | verificatore TALE-0 | importi, esportazioni e risultato d'errore; cicli, simboli e varianti errate | PNT-0329…0349 Accettate e attuate fino a cinque unità acicliche; serve gestione generale degli errori |
| Parte anteriore sostanziale | Produrre albero, nomi risolti e TALE-0 con il prodotto | analizzatore di espressioni | PNT-0412…0479 Bozze portano da uno a quattro file esterni nello stesso comando senza profilo pubblico; PNT-0443…0475 sviluppano il percorso composto fino alla politica finale su tre risultati e PNT-0476…0479 rendono pubbliche le grammatiche PNT-0407…0410 fino ai verificatori binari atteso/osservato | ridurre ulteriormente la base fidata; PNT-0411 è già raggiunta dal comando tramite la parte anteriore componibile PNT-0443, con uscite 42/30/24/37 verificate dalla prova pubblica |
| Nucleo semantico | Stabilizzare valore, tipo, funzione, applicazione, risultato ed effetto | Fibonacci funzionale | `funzione`, riferimenti risolti, purezza e alternativa non stretta | PNT-0359/0361/0362 Bozze; oracolo iniziale completo |
| TALE-0 centrale | Separare significato sorgente risolto dal calcolo eseguibile | Fibonacci, fattoriale, prodotti e risultati d'errore centrali | forma testuale completa nell'oracolo; 73 `T0Z1` binarie di base nel prodotto; cinquantasette prodotti diretti fino alla politica che riceve tre risultati strutturati, oltre a parametro vettore, proprietario e doppio prestito PNT-0426; PNT-0476…0479 riusano le forme PNT-0407…0410 senza introdurne di nuove; T0K1, T0M1, T0R1 e T0B1 restano solo oracoli storici dove applicabile | PNT-0363/0365/0367/0372…0411/0422…0426/0443…0479 Bozze; prossimo nodo: ridurre la base fidata (PNT-0411 è già integrata nel comando tramite PNT-0443) |
| RI autonoma | Separare significato e macchina di destinazione | generatore e verificatore RI | RIM1 Accettata valida dieci profili; PNT-0412…0479 Bozze alimentano da file il comando pubblico lasciando invariati i prodotti Accettati. Seed produce T0Z1/RIG1 per i percorsi comuni, conserva fino alla politica finale tre somme tipate e porta le forme PNT-0407…0410 fino a verificatori binari, risultati composti e ripiego scalare nello stesso comando; conserva inoltre TALI/TALO/TALP v2 e PNT-0346/PNT-0347 collegano i tre conteggi modulari | RIM1 è canone Accettato PNT-0350…0358 per `0…9`; ingresso unificato, estensione `10…14`, T0Z1 e RIG1 restano candidati. Prossimo nodo: estendere la propagazione diagnostica senza ampliare il formato |
| Parte posteriore sostanziale | Tradurre RI in AArch64, TALO e Mach-O | generatore AArch64, assemblatore e collegatore | confronto byte per byte, rilocazioni, esecuzione | estendere soltanto le PNT necessarie alla RI |
| Compilazione incrociata | Costruire `talec` per Apple Silicon da una catena controllata | compilatore del Profilo | equivalenza col riferimento e inventario della base fidata | richiede contratto di costruzione e versione |
| Autocompilazione controllata | Ricompilare `talec` con `talec` | sorgente completo del compilatore | due generazioni, regressioni e confronto riproducibile | richiede PNT del contratto di autocompilazione |

## Trasformazioni obbligatorie

Una capacità completa attraversa, quando pertinente: sorgente → analisi
lessicale → analisi sintattica → risoluzione dei nomi → analisi semantica →
tipizzazione → TALE-0 → RI → AArch64 → TALO → Mach-O → esecuzione →
diagnostica negativa → evidenza riproducibile.

Se uno stadio non è ancora autonomo, la scheda lo marca come incorporato e
indica la PNT o il lavoro necessario a renderlo osservabile. Non sono ammesse
eccezioni private presentate come avanzamento dell'intera catena.

## Ordine dei prossimi incrementi

1. Ridurre i riconoscitori chiusi del comando senza estendere formato, ABI o
   macchina Seed. La grammatica PNT-0411 è già nello stesso comando tramite la
   parte anteriore componibile PNT-0443 e non richiede un candidato dedicato; la
   prova pubblica ne verifica le uscite 42, 30, 24 e 37.
2. Estendere la separazione fra dichiarazioni e corpi ad altre grammatiche
   composte soltanto quando una nuova classe ne dimostra il requisito.
3. Conservare diagnostiche `TRG1` deterministiche e RIM1 come confine storico
   finché manca una migrazione formale; aggiungere provenienza solo con contratto.
4. Portare prodotto e somma oltre il solo confine RI soltanto dopo questi
   confini, quindi
   errori come valori ed effetti dichiarati prima della mutabilità generale.

Più definizioni per modulo e sezioni dati sono utili soltanto quando uno di
questi incrementi le richiede. Ulteriori aumenti di cardinalità restano
secondari.
