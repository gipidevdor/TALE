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
| Procedure minime | Scomporre gli stadi; chiamate e restituzioni tipate | calcolatore con procedure | arità, ordine argomenti, chiamata e ritorno; arità errata | PNT-0318 Bozza; completare il processo e separare la rappresentazione |
| Stato locale | Costruire analizzatori; dichiarazioni immutabili e variabili inizializzate | classificatore di byte | letture definite, assegnazioni valide; uso prima dell'inizializzazione | PNT-0319 copre solo immutabili ed è Bozza; serve PNT per mutabilità |
| Selezione | Riconoscere alternative senza valutare il ramo escluso | classificatore lessicale | entrambi i rami e annidamento; tipi discordanti e nome fuori ambito | PNT-0320/0321 Bozze; generalizzazione ancora necessaria |
| Iterazione | Visitare ingressi di lunghezza non fissata | analizzatore di sequenze | zero, uno e molti passi; limite, overflow e mancata terminazione strutturale | PNT-0322 Bozza; serve forma componibile |
| Tipi composti | Rappresentare posizioni, unità lessicali e nodi | albero di espressione | costruzione, selezione di variante; campo o variante illeciti | vettori candidati PNT-0323…0326; servono record e unioni discriminate |
| Sequenze e testo | Analizzare sorgenti UTF-8 senza quantità predisposte | classificatore di unità lessicali | PNT-0351 prova UTF-8 e accesso sicuro; PNT-0352/0353 trasportano il descrittore; PNT-0354 presta un prefisso; PNT-0355/0356 provano composizione e legame di lunghezza | PNT-0351…0356 Bozze entro capacità quattro; PNT-0357 porta RIM1 dall'esterno, serve capacità dinamica nel linguaggio |
| Memoria controllata | Conservare alberi e tabelle con durata esplicita | analizzatore sintattico | proprietà, prestiti e rilascio; alias, fuga e uso oltre durata | PNT-0326…0328 sono Bozze limitate; serve modello componibile |
| Moduli ed errori | Separare stadi e propagare errori senza sentinelle ambigue | verificatore TALE-0 | importi, esportazioni e risultato d'errore; cicli, simboli e varianti errate | PNT-0329…0349 sono Bozze; serve gestione esplicita degli errori |
| Parte anteriore sostanziale | Produrre albero, nomi risolti e TALE-0 con il prodotto | analizzatore di espressioni | confronto differenziale e diagnostiche con posizione | nuove PNT semantiche e contratti serializzati |
| Nucleo semantico | Stabilizzare valore, tipo, funzione, applicazione, risultato ed effetto | Fibonacci funzionale | `funzione`, riferimenti risolti, purezza e alternativa non stretta | PNT-0359/0361/0362 Bozze; oracolo iniziale completo |
| TALE-0 centrale | Separare significato sorgente risolto dal calcolo eseguibile | Fibonacci funzionale | forma testuale completa nell'oracolo; venticinque `T0Z1` binarie nel prodotto, incluse catene ricorsive di somme e una coppia mutuamente ricorsiva | PNT-0363/0365 Bozze; generalizzare oltre componenti di due funzioni |
| RI autonoma | Separare significato e macchina di destinazione | generatore e verificatore RI | RIM1 valida dieci profili nel prodotto; RI generale a blocchi valida cinque corruzioni e guida AArch64 nell'oracolo | PNT-0350…0358 e 0364 Bozze; trasferire il nuovo confine nel prodotto senza estendere Seed |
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

1. Completare nel prodotto la TALE-0 semantica centrale generalizzando la prova
   dalle componenti di due funzioni alle componenti ricorsive generali e a operatori ulteriori, senza
   estendere Seed.
2. Portare nel prodotto validatore e parte posteriore della RI generale,
   conservando RIM1 come confine storico finché manca una migrazione formale.
3. Introdurre tipi prodotto e somma soltanto dopo questi confini, quindi
   errori come valori ed effetti dichiarati prima della mutabilità generale.

Più definizioni per modulo e sezioni dati sono utili soltanto quando uno di
questi tre incrementi le richiede. Ulteriori aumenti di cardinalità restano
secondari.
