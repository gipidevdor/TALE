# Analisi qualitativa dell'Onda F

Stato rilevato il 2026-08-09. Questa vista è informativa: numeri e stati
ufficiali restano in [`INDICE.md`](../normativa/INDICE.md).

## Esito

L'ultimo incremento completato è PNT-0315/F3km: `talec.seed` accetta fino a
tre binding e 74 operandi e attraversa la catena fino a Mach-O. La baseline
locale ha verificato 299 canoni, 841 negativi, gli artefatti seedbc e la catena
host. Non sono stati rilevati fallimenti preesistenti.

## Classificazione

| Intervallo | Natura prevalente | Proprietà introdotta |
| --- | --- | --- |
| PNT-0016 | Qualitativa | primo periodo TALE compilabile |
| PNT-0017–0231 circa | Mista | binding, nomi, tre operatori e crescita iniziale delle espressioni |
| Famiglia successiva fino a PNT-0315 | Quantitativa | combinazioni di 1…3 binding e soglie adiacenti fino a 74 operandi |
| PNT-0316/0317 | Consolidamento | 0316 e 0317 Accettate (#346); 0317 testa vigente; 0315 Sostituita |
| PNT-0318 | Qualitativa proposta | procedure, parametri, chiamata e ritorno tipati |
| PNT-0319 | Qualitativa proposta | legami locali immutabili, risoluzione ordinata e frame AArch64 |
| PNT-0320 | Qualitativa proposta | uguaglianza e selezione intera pura senza salti |
| PNT-0321 | Qualitativa proposta | ambiti fratelli e controllo con valutazione del solo ramo scelto |
| PNT-0322 | Qualitativa proposta | iterazione finita e riduzione con indice e accumulatore immutabili per passo |
| PNT-0323 | Qualitativa proposta | coppia letterale indicizzabile con accesso totalizzato e ripiego esplicito |
| PNT-0324 | Qualitativa proposta | vettore locale immutabile nominabile con descrittore compatto e accesso totale |
| PNT-0325 | Qualitativa proposta | passaggio del descrittore vettore per valore, controllo di tipo e inoltro tra procedure |
| PNT-0326 | Qualitativa proposta | quarto membro posseduto nel frame, durata locale e assenza di alias; catena prodotto `T0M1` |
| PNT-0327 | Qualitativa proposta | prestito immutabile call-scoped, proprietario conservato e nessuna fuga; catena prodotto `T0R1` |
| PNT-0328 | Qualitativa proposta | due prestiti immutabili simultanei, proprietari distinti e ABI `X0`/`X1`; catena prodotto `T0B1` |
| PNT-0329 | Qualitativa proposta | due oggetti TALO indipendenti, simbolo esterno e risoluzione `AARCH64_CALL26`; catena prodotto VM |
| PNT-0330 | Qualitativa proposta | due unità sorgente con esportazione e uso qualificato, compilate separatamente fino al Mach-O |
| PNT-0331 | Qualitativa proposta | interfaccia ordinata a due simboli, due rilocazioni e destinazioni macchina distinte |
| PNT-0332 | Qualitativa proposta | interfaccia TALI v1 autonoma, parametrica, prodotta e consumata fra compilazioni |
| PNT-0333 | Qualitativa proposta | codegen e linker risolti per nome, indipendenti dall'ordine di importi e record TALI |
| PNT-0334 | Qualitativa proposta | piano iterato per una o due dipendenze, layout TALO derivato e TALI minima |
| PNT-0335 | Qualitativa proposta | firme TALI unarie/nullarie consumate dal codegen, chiamata senza argomento sintetico |
| PNT-0336 | Qualitativa proposta | firma TALI binaria omogenea, argomenti ordinati in `X0`/`X1` e chiamata a `_somma` |
| PNT-0337 | Qualitativa proposta | due librerie con TALI autonome e collegamento deterministico di tre TALO |
| PNT-0338 | Qualitativa proposta | dipendenza transitiva con libreria non foglia e rilocazioni originate da due oggetti |
| PNT-0339 | Qualitativa proposta | diamante di quattro moduli con dipendenza condivisa e sette rilocazioni |
| PNT-0340 | Qualitativa proposta | classificazione dei TALO e collegamento indipendente dall'ordine d'ingresso |
| PNT-0341 | Qualitativa proposta | pacchetto TALP v1 auto-delimitante validato prima del collegamento |
| PNT-0342 | Qualitativa proposta | TALP v2 parametrico per profili da due, tre e quattro oggetti |
| PNT-0343 | Qualitativa proposta | ruoli del diamante derivati da importi e definizioni nelle sezioni TALO |
| PNT-0344 | Qualitativa proposta | risoluzione univoca e ordinamento topologico deterministico con rifiuto dei cicli |
| PNT-0345 | Qualitativa proposta | unico piano topologico parametrico e instradamento dei profili N=2…4 |
| PNT-0346 | Qualitativa proposta | integrazione TALP v2/piano senza classificazione completa pre-ordinamento |
| PNT-0347 | Qualitativa proposta | layout e rilocazioni `CALL26` derivati dal grafo senza linker di profilo |
| PNT-0348 | Qualitativa proposta | pianificazione ed emissione generali estese a un quinto fornitore realmente chiamato |
| PNT-0349 | Qualitativa proposta | TALP v2 auto-delimitante esteso allo stesso grafo di cinque oggetti |
| PNT-0350 | Qualitativa proposta | RIM1 tipizzata, serializzabile e consumata direttamente; profili, confine e diagnostica estesi da PNT-0351…0358 |
| PNT-0351 | Qualitativa proposta | sequenza byte/testo UTF-8 compatta attraversata da `T0Q1` a RIM1 profilo 6 e Mach-O |
| PNT-0352 | Qualitativa proposta | descrittore `SequenzaByte` con lunghezza conservata in esecuzione, passato per valore alla stessa procedura in `T0L1`/RIM1 profilo 7 |
| PNT-0353 | Qualitativa proposta | descrittore `SequenzaByte` conservato lungo due chiamate tipizzate in `T0N1`/RIM1 profilo 8 |
| PNT-0354 | Qualitativa proposta | vista byte call-scoped su memoria posseduta, ABI `X0` puntatore/`X1` lunghezza e accesso totalizzato in `T0W1`/RIM1 profilo 9 |
| PNT-0355 | Qualitativa proposta | somma chiusa di due letterali provata in `1…4`, conservata in `T0W1`/RIM1 e calcolata in `X1` |
| PNT-0356 | Qualitativa proposta | proprietà `1…4` associata a un legame immutabile, ricostruita dalla definizione RIM1 e caricata dal frame in `X1` |
| PNT-0357 | Qualitativa proposta | file RIM1 esterno materializzato senza semantica ospitante e validato dalla parte posteriore Seed |
| PNT-0358 | Qualitativa proposta | diagnostica TRD1 classificata e posizionata per gli ingressi RIM1 illeciti |

La parte quantitativa non è inutile: ha esercitato il ciclo consolidato, il
limite seedbc e il corpus diagnostico. Dopo la generalizzazione interna del
parser, però, le soglie adiacenti non rappresentano più decisioni linguistiche
distinte. I limiti artificiali correnti sono tre binding e 74 operandi; restano
normativi nel profilo consolidato di PNT-0317.

## Duplicazioni e consolidamento

Le PNT della matrice lunghezza × numero di binding × posizione del nome sono
casi applicativi di invarianti comuni: ambiente ordinato, risoluzione locale,
valutazione sinistra-associativa e intervallo 0…255. Non vanno riscritte
retroattivamente. [PNT-0316](../normativa/proposte/PNT-0316-granularita-consolidamento-pnt.md)
è **Accettata** ([#346](https://github.com/gpicchiarelli/TALE/issues/346)) e
fissa la regola di granularità; [PNT-0317](../normativa/proposte/PNT-0317-profilo-aritmetico-talec-consolidato.md)
è **Accettata** e fornisce il contratto parametrico vigente. PNT-0315 è
**Sostituita**; la serie 0016–0314 resta storia. F3kn non è un incremento
previsto.

## Nuova direzione

La [scala di autosufficienza](SCALA-AUTOSUFFICIENZA.md) è la vista operativa
della nuova direzione. Mantiene distinti progresso semantico e maturità dei
confini del compilatore.

La pianificazione usa due assi indipendenti:

| Asse | Tratto corrente | Prossimo avanzamento |
| --- | --- | --- |
| Verticale | sorgente → TALE-0 tipizzata → file RIM1 esterno → AArch64 → TALO → TALI → TALP v2 → piano → layout/`CALL26` → Mach-O; due prodotti Seed da 49.792/30.495 byte e diagnostica TRD1 | capacità dinamica controllata |
| Orizzontale | letterali → nomi → espressioni → procedure → legami locali → selezione → ambiti → controllo → iterazione → vettore nominabile → passaggio per valore → possesso locale → due prestiti call-scoped → libreria non foglia → dipendenza condivisa candidata | catalogo e firma parametrici |

Ogni onda successiva deve dichiarare: quale nuova classe di programmi diventa
esprimibile; quale nuova proprietà del compilatore viene realizzata; quanto
avvicina a `talec` scritto in TALE; tratto verticale; nuovo errore diagnosticato;
evidenza riproducibile. Una soglia numerica merita norma separata soltanto se
attraversa una codifica, rimuove un limite architetturale o dimostra una
proprietà prima non verificata. Il layout posseduto di PNT-0326 verifica durata
locale e assenza di alias nella forma `T0M1` e nel prodotto Seed. Un eventuale
prestito è proposto da PNT-0327 con ABI, durata e alias espliciti e attraversa
la forma binaria `T0R1`. PNT-0328 compone due viste distinte nella forma
`T0B1`, con ordine sinistra-destra e ABI `X0`/`X1`; il prossimo confine utile
resta l'organizzazione modulare della catena. PNT-0329 rende osservabile il
primo confine di compilazione separata a livello TALO; PNT-0330 vi aggiunge
identità, esportazione e uso qualificato in due unità sorgente; PNT-0331
verifica due simboli e due rilocazioni distinti; PNT-0332 rende la tabella
d'interfaccia TALI autonoma e parametrica; PNT-0333 verifica due permutazioni
di importi, simboli e rilocazioni con collegamento per nome; PNT-0334 introduce
il piano iterato e il layout derivato per una o due dipendenze, lasciando
aperti firme e cataloghi generali.
PNT-0335 rende effettiva l'arità TALI distinguendo `costante()` dalle due
procedure unarie. PNT-0336 aggiunge `somma(Intero, Intero)` e rende osservabili
ordine e registri dei due argomenti. PNT-0337 separa `incrementa` e `somma` in
due librerie con TALI autonome; lascia aperti grafi generali e tipi eterogenei.
PNT-0338 rende `matematica` dipendente da `algebra`, verificando il salvataggio
di `X30` e le rilocazioni originate da una libreria non foglia.
PNT-0339 aggiunge `calcolo` come secondo ramo dipendente da `algebra` e verifica
che sette rilocazioni convergano sulle definizioni condivise senza duplicarle.
PNT-0340 rimuove il significato posizionale degli ingressi del linker e
normalizza gli oggetti validi prima del collegamento canonico.
PNT-0341 serializza i quattro oggetti in TALP v1, ne valida delimitazione e
consumo completo e passa al linker una collezione estratta da un solo ingresso.
PNT-0342 rende parametrico il conteggio 2–4 in TALP v2 e seleziona tre profili
chiusi, ciascuno verificato separatamente sulla Seed VM.
PNT-0343 deriva invece i quattro ruoli del diamante dalle sezioni
`SIMBOLI`/`STRINGHE` dei TALO e mantiene separata la validazione integrale
dell'oggetto; lascia aperti ordinamento topologico e cicli generali.
PNT-0344 sostituisce il catalogo dei nomi nel pianificatore con risoluzione
univoca, ordinamento topologico e spareggio lessicografico, rifiutando
auto-dipendenze e stalli ciclici; l'emettitore resta quello del diamante chiuso.
PNT-0345 rende parametrico il pianificatore per N=2…4 e usa il piano per
instradare i tre linker già verificati, senza duplicare risoluzione o
ordinamento; resta aperta l'emissione generale di nuovi profili.
PNT-0346 integra il parser TALP v2 col pianificatore: delimita ed estrae gli
oggetti prima di leggerne i simboli, senza riconoscerne il contenuto completo;
PNT-0347 ne sostituisce ora la validazione finale specifica con controlli
strutturali generali su sezioni, simboli e rilocazioni.
PNT-0347 sostituisce quei tre emettitori con un solo stadio che valida sezioni
e rilocazioni, calcola il layout dai consumatori e applica ogni `CALL26` per
nome. PNT-0348 porta lo stesso stadio a cinque oggetti: il nuovo `_identita` è
chiamato dall'ingresso e non può essere ignorato dal piano o dal collegamento;
PNT-0349 porta il medesimo insieme nel confine TALP v2 e verifica la quinta
lunghezza, il consumo esatto e l'equivalenza con l'emissione diretta;
restano aperti la collezione dinamica, più definizioni e sezioni dati.
