<!-- SPDX-License-Identifier: Apache-2.0 -->

# Indice analitico

La prima tabella raccoglie le parole e i simboli che puoi incontrare nel
sorgente. Per cercare un concetto come «prestito» usa le voci alfabetiche.
Premi `/` per cercare un’espressione nell’intera edizione.

Per controllare un compilatore parti dalla [firma di residuo](specifica.md#ingressi-esito-e-controesempio)
e segui i due parametri fino alle [prove di conformità](revisione.md#matrice-di-tracciabilità).
Le parole della proposta R1 si trovano nel [lessico della revisione](grammatica.md#grammatica-differenziale-di-r1).

## Parole e simboli del sorgente

Per distinguere due simboli simili, guarda dove compaiono. Nella dichiarazione
`costante soglia: Intero = 6` il segno `=` introduce il valore della costante.
Nella clausola `garantisce { risultato == soglia }` l’operatore `==` confronta
il valore restituito con quello della costante. Il [lessico](lessico.md#identificatori)
distingue le parole riservate dai nomi che acquistano un significato particolare
soltanto in alcuni contesti.

| Se trovi… | Quale domanda puoi porti | Esempio o regola |
| --- | --- | --- |
| `//`, `_` | Quale segno apre un commento e quale può far parte di un nome? | [Parole](lessico.md#separare-le-parole) e [identificatori](lessico.md#identificatori) |
| `(`, `)`, `,`, `:` | Come si separano i parametri e dove si indica il tipo? | [Firma](grammatica.md#firme-e-contratti) |
| `{`, `}` | Quale espressione dà il valore del blocco? | [Corpo della funzione](funzioni.md#firma-e-corpo) |
| `[`, `]` | Stai passando tipi, leggendo un byte o ritagliando una vista? | [Parametri di tipo](tipi.md) e [intervalli di memoria](memoria.md) |
| `.` | Il nome dopo il punto identifica un campo o un’alternativa? | [Accesso e costruzione](grammatica.md#espressioni-e-precedenze) |
| `usa` | Quale nome entra nel file? | [Importare una funzione](funzioni.md#usare-una-funzione-di-un-altro-file) |
| `costante` | Come dai un nome a un numero da usare in tutto il file? | [Numeri e costanti](lessico.md#numeri-e-costanti) |
| `sia`, `=` | Dove puoi usare il nome appena introdotto? | [Legami locali](espressioni.md#dare-un-nome-a-un-espressione) |
| `pubblica`, `funzione`, `restituisce` | Chi può chiamare la funzione e quale valore riceve? | [Firma e corpo](funzioni.md#firma-e-corpo) |
| `Intero`, `Intero64` | Su quali valori puoi calcolare e quali limiti devi dimostrare? | [Tipi nella specifica e nei programmi](specifica.md#valori-e-rappresentazioni-nella-0-1-0) e [firme](grammatica.md#firme-e-contratti) |
| `Logico`, `vero`, `falso` | Quali valori può assumere una condizione? | [Tipi scalari](tipi.md) |
| `da`, `a` | Quali estremi sono inclusi nella firma? | [Intervalli dipendenti](grammatica.md#intervalli-dipendenti) |
| `richiede` | Quali ingressi deve fornire chi chiama? | [Dominio](contratti.md#stabilire-il-dominio) |
| `diminuisce` | Quale quantità cala a ogni chiamata ricorsiva? | [Misura](ricorsione.md#scegliere-una-misura) |
| `garantisce`, `risultato` | Che cosa può dedurre chi riceve il risultato? | [Garanzie](contratti.md#descrivere-il-risultato) |
| `dimostra` | Quali proprietà sono state provate prima di questo passo? | [Ordine delle clausole](contratti.md#ordinare-le-clausole) |
| `predicato` | Quale condizione si ottiene sostituendo gli argomenti? | [Predicati](contratti.md#dare-un-nome-a-una-condizione) |
| `+`, `-`, `*` | Quale operazione si esegue per prima? | [Precedenze](espressioni.md#tipi-e-precedenze) |
| `==`, `!=`, `<`, `<=`, `>`, `>=` | Che tipo hanno i valori confrontati? | [Confronti](espressioni.md#tipi-e-precedenze) |
| `non`, `e`, `o`, `implica` | Quale parte della formula devi valutare? | [Ordine e cortocircuito](specifica.md#ordine-di-valutazione-e-sicurezza) |
| `se`, `altrimenti` | Quale ramo fornisce il valore? | [Scelta](espressioni.md#scegliere-fra-due-valori) |
| `esamina`, `caso` | Quali alternative restano da coprire? | [Interi](espressioni.md#distinguere-più-casi) e [varianti](varianti.md) |
| `tipologia` | Che cosa stabilisce una dichiarazione nominale in R1? | [Nome, rappresentazione e contratto](tipologia.md) |
| `struttura` | Quali campi formano insieme un valore? | [Campi](tipi.md#dichiarare-e-costruire-una-struttura) |
| `variante`, `fino` | Quali casi si escludono a vicenda? Quanto spazio riservi? | [Alternative e capienza](varianti.md) |
| `ripeti`, `volte`, `applica` | Quante applicazioni esegui a partire dal valore iniziale? | [Ripetizione](funzioni.md#ripetere-un-passo) |
| `Sequenza`, `di`, `per`, `ogni`, `in`, `calcola` | Quali elementi formano una chiamata? | [Una o due sequenze](tipi.md#applicare-una-funzione-a-una-o-due-sequenze) |
| `spazio`, `scrivi`, `sposta` | Chi possiede il blocco e quali posizioni sono inizializzate? | [Memoria locale](memoria.md) e [spazio per elementi](tipologia.md) |
| `osserva`, `modifica` | Quali letture e scritture consente il prestito? | [Permessi](memoria.md) |
| `Vista`, `modificabile` | Che cosa puoi fare con i byte ricevuti? | [Viste nelle firme](viste.md#scegliere-la-firma-privata) |
| `parole`, `coordinate`, `riga`, `colonna` | Quali informazioni si aggiungono agli intervalli dei nomi? | [Scansione di byte](grammatica.md#scansione-di-byte) |
| `direzione`, `inizio`, `iniziale` | Da dove comincia la lettura e con quale stato? | [Primo passo](scansione.md#sommare-i-byte) |
| `accetta`, `valore`, `stato` | Come riconosci la fine e che cosa restituisci? | [Canale della scansione](scansione.md) |
| `scansione`, `conserva`, `mentre`, `passo` | Quale proprietà del prefisso deve valere a ogni passo? | [Scansione di byte](scansione.md#sommare-i-byte) |

Dopo `Intero` o `Intero64`, `da` apre un intervallo. Dopo `volte`, `da` introduce il valore
iniziale di una [ripetizione](grammatica.md#rami-e-ripetizioni).

Nella mappa `per ogni (x) in (dati) calcola doppio(x)`, `in` indica la sequenza
e `calcola` introduce la funzione che riceve ciascun elemento.

## A – C

| Voce | Regola o esempio |
| --- | --- |
| Albero binario | [Ordine dei figli, misura e lettura](alberi.md) |
| Algebra di TALE | [Interi matematici, sottoinsiemi e operazioni](algebra.md) |
| Algebra fondazionale | [Firma e operazioni](algebra.md#l-algebra-di-una-tipologia) e [ventiquattro voci](libreria.md) |
| Alternative | [Casi e costruttori](varianti.md) |
| Ambiente | [Python, Z3 e avvio](inizio.md) |
| Apple Silicon | [Scelta delle unità](unita.md) e [misure](prestazioni.md) |
| Aritmetica | [Segno, precedenza e traboccamento](espressioni.md) |
| Assiomi | [Calcolo](teoria.md) ed [elettronica](elettronica.md) |
| Autocompilazione | [Compilare TALE con TALE](autocompilazione.md) |
| Blocco | [Legami locali](espressioni.md) e [proprietà dei byte](memoria.md) |
| Byte | [Costruttore di R1](tipologia.md), [bit](libreria.md#bit-e-byte), [scansione](scansione.md) e [prestiti](memoria.md) |
| Campi | [Strutture](tipi.md) |
| Catena nativa | [Dal sorgente al processo](catena.md) |
| Chiamata | [Firma e visibilità](funzioni.md), [discesa](ricorsione.md) |
| Chiamata con viste | [Conservazione dei permessi e dei byte](chiamate-viste.md) |
| Chiamata scalare | [Induzione ben fondata e correttezza totale](chiamate-pure.md) |
| Colonne | [Righe di ingresso](esecuzione.md) e [posizione nel testo](lessico.md) |
| Commento | [Separazione del testo](lessico.md) |
| Compilazione | [Opzioni di talec](comando.md) |
| Condizione | [Rami e valutazione breve](espressioni.md) |
| Contesto di tipo | [Giudizi e ambienti](fondamenti.md#leggere-un-giudizio) |
| Contratto | [Dominio e promesse](contratti.md) |
| Controesempio | [Individuare il primo errore](verifica.md) |
| Correttezza totale | [Chiamate pure](chiamate-pure.md), [stato](chiamate-viste.md) e [traduzione](correttezza.md) |
| Costruttore | [Campi, alternative e validità](tipologia.md) |
| Costante | [Dichiarazioni di file](funzioni.md) |

## D – L

| Voce | Regola o esempio |
| --- | --- |
| Derivazione | [Albero delle premesse](fondamenti.md#costruire-un-albero-di-derivazione) |
| Diagnosi | [Codici di uscita](comando.md) |
| Diminuzione | [Misura di un richiamo](ricorsione.md) e [ciclo di lettura](scansione.md) |
| Dimostrazione | [Lemma](contratti.md) e [ricontrollo](verifica.md) |
| Durata | [Prestiti tra funzioni](viste.md) |
| EBNF | [Produzioni della lingua](grammatica.md) |
| Errore aritmetico | [Il ramo scelto e la somma fuori limite](laboratorio.md#riconoscere-tre-rifiuti-distinti) |
| Esercizi | [Programmi da modificare](esempi.md) |
| Firma | [Parametri](funzioni.md) e [programma nativo](esecuzione.md) |
| Funzione applicativa | [Effetti sul sistema e interazioni con l’ambiente](algebra.md#funzioni-pure-e-funzioni-applicative) |
| Funzione pura | [Spazio di calcolo e sostituzione](algebra.md#definizione-di-purezza) |
| Garanzia | [Risultato ammesso](contratti.md) |
| Generici | [Istanze e tipi concreti](tipi.md) |
| Identificatore | [Accenti e parole riservate](lessico.md) |
| Identità | [Trasportare un termine lungo un’uguaglianza](fondamenti.md#identità-e-trasporto) |
| Indice | [Indice e taglio](libreria.md#indice-e-taglio) e [posizioni nelle viste](viste.md) |
| Intero | [Scelta della base in R1](specifica.md#come-si-sceglie-la-base-in-r1) e [nome nella specifica e nei sorgenti](specifica.md#valori-e-rappresentazioni-nella-0-1-0) |
| Intero64 | [Sottoinsieme con segno a 64 bit](algebra.md) e [intervalli nelle firme](grammatica.md#intervalli-dipendenti) |
| Interprete | [Sessione](sessione.md) e [file](esecuzione.md) |
| Intervallo dipendente | [Estremi inclusi](grammatica.md#intervalli-dipendenti) e [contratto implicito](contratti.md#leggere-il-contratto-nella-firma) |
| Invariante | [Conservazione del prefisso](scansione.md) |
| Libreria standard | [Schede, costi e leggi](libreria.md) |
| Limiti | [Interi](tipi.md), [sorgente](lessico.md#posizioni-e-limiti-del-sorgente) e [dimensione dei calcoli](funzioni.md#dimensione-dei-calcoli) |
| Lista | [Capienza e terminazione](alberi.md) |
| Logico | [Valori](tipi.md) e [operatori](espressioni.md) |
| Lotto | [Righe e rifiuto](esecuzione.md) |

## M – Z

| Voce | Regola o esempio |
| --- | --- |
| Macchina a pila | [Compilazione del frammento scalare](semantica.md#compilazione-verso-una-macchina-a-pila) |
| Marchio | [Formati e composizione](marchio.md) |
| Memoria | [Spostamento e scrittura](memoria.md) |
| Modulo | [Direttiva usa](funzioni.md) |
| Nastro | [Transizione di stato](scansione.md) |
| Notazione | [Lettura di una derivazione](laboratorio.md#leggere-una-formula) |
| Nucleo | [Certificati e ipotesi](verifica.md) |
| Operatore | [Precedenza e associatività](espressioni.md) |
| Parametro | [Firma](funzioni.md) e [parametro di tipo vista](viste.md) |
| Predicato | [Riutilizzare una proprietà](contratti.md) |
| Prestito | [Intervalli di memoria](memoria.md) e [durata delle viste](viste.md) |
| Raffinamento | [Regole di tipizzazione](specifica.md#regole-di-tipizzazione) e [certificato di inclusione](verifica.md#seguire-una-prova-con-estremi-dipendenti) |
| Registri | [Convenzione di chiamata](chiamate-arm64.md) |
| Razionale | [Forma ridotta, equivalenza e inverso](libreria.md#razionale) |
| Requisito | [Precondizione](contratti.md) |
| Revisione R1 | [Confronto con la 0.1.0](revisione.md#riscontro-con-la-0-1-0) e [migrazione](edizione.md#come-migrare-i-sorgenti) |
| Ricorsione | [Coda, rientro, gruppi e misure](ricorsione.md) |
| Ripetizione | [Numero fisso di passi](funzioni.md) |
| Scansione | [Stato, prefisso e coordinate](scansione.md) |
| Semantica operazionale | [Regole e preservazione](semantica.md) |
| Sequenza | [Operazione per elemento](scansione.md) |
| Sottotipo | [Inclusione fra intervalli](specifica.md#regole-di-tipizzazione) |
| Spazio di calcolo | [Confine della chiamata](algebra.md#il-confine-del-calcolo) |
| Specifica | [Criteri di validità](specifica.md) e [grammatica di riferimento](grammatica.md) |
| Struttura | [Campi e costruzione](tipi.md) |
| Sviluppo | [Esperimento sul contratto](sviluppo.md) |
| Taglio | [Estremi di una porzione](dipendenti.md) e [ricostruzione della sequenza](libreria.md) |
| Terminazione | [Misura](ricorsione.md) e [struttura dei dati](alberi.md) |
| Tipologia | [Nome e contratto](tipologia.md) e [produzioni R1](grammatica.md#come-si-legge-una-tipologia) |
| Tipo dipendente | [Intervalli nelle firme e famiglie della teoria proposta](dipendenti.md) |
| Trasporto | [Identità e sostituzione](fondamenti.md#identità-e-trasporto) |
| Unicode | [UTF-8 e NFC](lessico.md) |
| Universo | [Livelli e famiglie](fondamenti.md#formare-universi-e-famiglie) |
| Variante | [Esame dei casi](varianti.md) e [rappresentazione in R1](tipologia.md) |
| Verifica | [Obblighi e piano](verifica.md) |
| Vista | [Accesso in lettura e in scrittura](viste.md) |
| Vuoto e Unità | [Somma e prodotto di arità zero](tipologia.md) |
| Z3 | [SMT-LIB e obblighi](obblighi.md) e [riscrittura](risolutore.md) |
