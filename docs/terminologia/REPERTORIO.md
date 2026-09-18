# Repertorio terminologico

Il repertorio è organizzato per concetti. I campi vuoti non sono impliciti:
quando una forma non esiste si usa «nessuna».

## Associazione di nome

Termine principale: associazione di nome
Categoria: semantica
Stato: Preferito
Definizione: relazione fra un nome e l'entità che esso denota in un ambiente dei nomi.
Forme ammesse: associazione, quando il dominio è già inequivocabile.
Forme sconsigliate: legame, dichiarazione, se usati come sinonimi generici.
Forme vietate: `binding` nella nuova prosa ordinaria.
Corrispondente internazionale: *binding*.
Da non confondere con: dichiarazione immutabile, parametro, assegnazione.
Ambito: linguaggio, risoluzione dei nomi.
Fonte normativa: nessuna denominazione italiana ancora Accettata; semantica dei profili in PNT-0017…0315.
Note di migrazione: non riscrivere le PNT Accettate che usano la forma storica.

## Dichiarazione immutabile

Termine principale: dichiarazione immutabile
Categoria: costrutto del linguaggio
Stato: Preferito
Definizione: costrutto che introduce un nome inizializzato il cui valore non può essere riassegnato.
Forme ammesse: dichiarazione `sia`, dopo aver distinto parola e costrutto.
Forme sconsigliate: valore locale, legame locale.
Forme vietate: `binding sia`.
Corrispondente internazionale: *immutable declaration*.
Da non confondere con: parola riservata `sia`, associazione di nome.
Ambito: linguaggio, tipi.
Fonte normativa: PNT-0017 e successive PNT F3 Accettate per il costrutto attuale.
Note di migrazione: la terminologia preferita non amplia la semantica vigente.

## Parte anteriore del compilatore

Termine principale: parte anteriore del compilatore
Categoria: compilazione
Stato: Preferito
Definizione: insieme di analisi lessicale, analisi sintattica, risoluzione dei nomi, semantica e tipizzazione.
Forme ammesse: parte anteriore, dopo la prima definizione.
Forme sconsigliate: catena iniziale, analizzatore generale.
Forme vietate: `frontend`, `front-end` nella nuova prosa ordinaria.
Corrispondente internazionale: *compiler front end*.
Da non confondere con: un singolo analizzatore sintattico.
Ambito: compilazione.
Fonte normativa: nessuna; denominazione informativa.
Note di migrazione: i nomi di file esistenti che contengono `frontend` restano identificatori storici.

## Parte posteriore del compilatore

Termine principale: parte posteriore del compilatore
Categoria: compilazione
Stato: Preferito
Definizione: trasformazioni dalla rappresentazione semantica o intermedia al codice e ai formati della piattaforma.
Forme ammesse: parte posteriore, dopo la prima definizione.
Forme sconsigliate: emettitore, quando indica più stadi distinti.
Forme vietate: `backend`, `back-end` nella nuova prosa ordinaria.
Corrispondente internazionale: *compiler back end*.
Da non confondere con: generazione del codice, che ne è uno stadio.
Ambito: compilazione.
Fonte normativa: nessuna; denominazione informativa.
Note di migrazione: preservare identificatori e titoli storici.

## Trasformazione di livello

Termine principale: trasformazione di livello
Categoria: compilazione
Stato: Preferito
Definizione: passaggio deterministico da una rappresentazione a una rappresentazione di livello più vicino alla macchina.
Forme ammesse: traduzione, quando non implica necessariamente discesa di livello.
Forme sconsigliate: abbassamento, se non è già un nome pubblico o normato.
Forme vietate: `lowering` nella nuova prosa ordinaria.
Corrispondente internazionale: *lowering*.
Da non confondere con: serializzazione della stessa rappresentazione.
Ambito: compilazione.
Fonte normativa: PNT-0012 Accettata conserva nomi pubblici storici; denominazione concettuale preferita non normativa.
Note di migrazione: `abbassa.seed` e i comandi esistenti non cambiano.

## Ambiente ospitante

Termine principale: ambiente ospitante
Categoria: fondazione e verifica
Stato: Preferito
Definizione: insieme di sistema, linguaggi e strumenti esterni usati per costruire o verificare TALE.
Forme ammesse: sistema ospitante quando si intende il sistema operativo.
Forme sconsigliate: ambiente esterno, piattaforma locale.
Forme vietate: `host` nella nuova prosa ordinaria.
Corrispondente internazionale: *host environment*.
Da non confondere con: macchina di fondazione, che appartiene al prodotto.
Ambito: fondazione, prove.
Fonte normativa: PNT-0005 Accettata disciplina il ruolo degli strumenti esterni.
Note di migrazione: conservare nomi di comandi e campi storici contenenti `host`.

## Analizzatore lessicale

Termine principale: analizzatore lessicale
Categoria: compilazione
Stato: Preferito
Definizione: stadio che riconosce unità lessicali e posizioni nel testo sorgente.
Forme ammesse: analisi lessicale.
Forme sconsigliate: classificatore, se omette la produzione di posizioni.
Forme vietate: `lexer` nella nuova prosa ordinaria.
Corrispondente internazionale: *lexer*, *lexical analyzer*.
Da non confondere con: analizzatore sintattico.
Ambito: compilazione.
Fonte normativa: PNT-0008 Accettata per la grammatica di TALE-Seed; denominazione generale informativa.
Note di migrazione: nessuna rinominazione di identificatori.

## Unità lessicale

Termine principale: unità lessicale
Categoria: rappresentazione del sorgente
Stato: Preferito
Definizione: occorrenza classificata prodotta dall'analisi lessicale, con categoria e posizione.
Forme ammesse: unità, in un contesto già definito.
Forme sconsigliate: parola, simbolo, quando la categoria è più generale.
Forme vietate: `token` nella nuova prosa ordinaria.
Corrispondente internazionale: *token*.
Da non confondere con: parola riservata, che è una categoria di unità lessicale.
Ambito: linguaggio, compilazione.
Fonte normativa: nessuna denominazione generale Accettata.
Note di migrazione: le tabelle normative storiche non vengono riscritte.

## Analizzatore sintattico

Termine principale: analizzatore sintattico
Categoria: compilazione
Stato: Preferito
Definizione: stadio che riconosce la struttura grammaticale delle unità lessicali.
Forme ammesse: analisi sintattica.
Forme sconsigliate: riconoscitore, se non definito.
Forme vietate: `parser` nella nuova prosa ordinaria.
Corrispondente internazionale: *parser*, *syntactic analyzer*.
Da non confondere con: analizzatore semantico.
Ambito: compilazione.
Fonte normativa: PNT-0008 Accettata per TALE-Seed; denominazione generale informativa.
Note di migrazione: conservare identificatori tecnici storici.

## Rappresentazione intermedia

Termine principale: rappresentazione intermedia
Categoria: compilazione e formato
Stato: Normato
Definizione: forma interna tra semantica validata e codice della piattaforma, distinta da TALE-0.
Forme ammesse: RI dopo la denominazione estesa alla prima occorrenza; RIM1 per il formato canonico definito dalla PNT-0350.
Forme sconsigliate: forma interna, codice intermedio.
Forme vietate: `IR` usato al posto di RI nella nuova prosa italiana.
Corrispondente internazionale: *intermediate representation* (IR).
Da non confondere con: TALE-0, albero sintattico astratto, AArch64.
Ambito: compilazione.
Fonte normativa: PNT-0001 Accettata, sezioni sull'architettura del compilatore; PNT-0350 Accettata per RIM1, PNT-0357 per il suo ingresso esterno e PNT-0358 per la diagnostica TRD1.
Note di migrazione: RIM1 è il confine minimo canonico, serializzato in un file esterno e consumato direttamente fino alla vista byte puntatore-lunghezza; gli errori TRD1 sono strutturati, ma RIM1 non costituisce ancora la RI generale.

## Vista byte

Termine principale: vista byte
Categoria: tipi e memoria
Stato: Normato
Definizione: prestito immutabile call-scoped su un prefisso di un vettore byte posseduto, rappresentato da puntatore e lunghezza esplicita.
Forma tecnica: `VistaByte`.
Forme ammesse: vista byte; `VistaByte` nel sorgente e nei contratti tecnici.
Forme sconsigliate: fetta, slice non qualificato.
Forme vietate: sequenza byte quando il valore è una coppia puntatore-lunghezza.
Corrispondente internazionale: *byte view*, *borrowed byte slice*.
Da non confondere con: `SequenzaByte`, che è un descrittore compatto passato per valore.
Ambito: PNT-0354…0356 Accettate e profilo canonico `T0W1`.
Fonte normativa: PNT-0354…0356 Accettate.
Note di migrazione: il termine appartiene al profilo limitato `T0W1`; non implica una vista generale o una lunghezza arbitraria.

## Lunghezza composta verificata

Termine principale: lunghezza composta verificata
Categoria: tipi e capacità
Stato: Normato
Definizione: lunghezza ottenuta da una forma aritmetica chiusa il cui risultato è dimostrato staticamente entro la capacità ammessa.
Forma tecnica: nel profilo minimo, `LetteraleIntero più LetteraleIntero` con risultato `1…4`.
Forme ammesse: lunghezza composta verificata; somma di lunghezza provata.
Forme sconsigliate: lunghezza dinamica, quando il valore è interamente determinato in compilazione.
Forme vietate: lunghezza sicura senza indicare quale prova o controllo la renda tale.
Corrispondente internazionale: *statically verified composed length*.
Da non confondere con: limitazione o saturazione in esecuzione, che PNT-0355 non ammette.
Ambito: PNT-0355 Accettata e profilo canonico `T0W1`.
Fonte normativa: PNT-0355 Accettata.
Note di migrazione: il termine resta limitato alla forma aritmetica chiusa ammessa dalla PNT-0355.

## Legame di lunghezza verificato

Termine principale: legame di lunghezza verificato
Categoria: tipi e capacità
Stato: Normato
Definizione: legame locale immutabile `Intero` il cui inizializzatore chiuso dimostra staticamente una lunghezza entro la capacità ammessa e la cui prova viene ricostruita al confine RIM1.
Forma tecnica: nel profilo minimo, un letterale o una somma esatta di due letterali con risultato `1…4`, usato senza ulteriore aritmetica.
Forme ammesse: legame di lunghezza verificato; limite nominale verificato.
Forme sconsigliate: intervallo del nome, perché il profilo conserva un singolo valore provato e non un intervallo generale.
Forme vietate: lunghezza dinamica verificata, in assenza di controllo in esecuzione.
Corrispondente internazionale: *verified length binding*.
Da non confondere con: metadato serializzato autorevole; RIM1 ricostruisce la prova dall'inizializzatore osservabile.
Ambito: PNT-0356 Accettata e profilo canonico `T0W1`.
Fonte normativa: PNT-0356 Accettata.
Note di migrazione: il termine conserva un singolo valore provato e non definisce un intervallo generale.

## Fondazione

Termine principale: Fondazione
Categoria: avvio della catena
Stato: Preferito
Definizione: nucleo linguistico e macchina minima usati per costruire i primi strumenti TALE.
Forme ammesse: TALE-Fondazione, macchina di fondazione, catena di fondazione.
Forme sconsigliate: avvio minimo, nucleo provvisorio.
Forme vietate: germe.
Corrispondente internazionale: *bootstrap substrate*.
Da non confondere con: Profilo di autocompilazione TALE.
Ambito: fondazione, compilazione.
Fonte normativa: PNT-0006…0012 Accettate normano i nomi pubblici storici, non questa sostituzione redazionale.
Note di migrazione: `Seed`, `.seed` e `seedbc` restano nomi storici e identificatori pubblici.

## Seed

Termine principale: `Seed`
Categoria: nome storico
Stato: Storico
Definizione: denominazione storica del nucleo oggi descritto concettualmente come Fondazione.
Forme ammesse: nei nomi propri, percorsi, identificatori, titoli storici e citazioni.
Forme sconsigliate: nella nuova prosa concettuale non qualificata.
Forme vietate: nessuna, perché resta necessario alla compatibilità storica.
Corrispondente internazionale: *seed*.
Da non confondere con: `seedbc`, nome del formato storico.
Ambito: fondazione, storia.
Fonte normativa: PNT-0006…0012 Accettate.
Note di migrazione: nessuna rinominazione automatica; una migrazione pubblica richiede PNT.

## Riferimento canonico

Termine principale: riferimento canonico
Categoria: prove
Stato: Preferito
Definizione: artefatto deterministico approvato contro cui confrontare byte o struttura.
Forme ammesse: vettore canonico, quando è un ingresso o una coppia ingresso/uscita.
Forme sconsigliate: file atteso.
Forme vietate: `golden file` nella nuova prosa ordinaria.
Corrispondente internazionale: *golden file*.
Da non confondere con: strumento di riferimento, che calcola un esito.
Ambito: prove, formati.
Fonte normativa: PNT-0002…0004 Accettate per i riferimenti correnti.
Note di migrazione: i percorsi esistenti non cambiano.

## Prova preliminare di funzionamento

Termine principale: prova preliminare di funzionamento
Categoria: prove
Stato: Preferito
Definizione: controllo breve che accerta l'avvio di un percorso senza dimostrarne la conformità completa.
Forme ammesse: prova minima di esecuzione, quando si osserva un solo esito.
Forme sconsigliate: prova rapida.
Forme vietate: `smoke test` nella nuova prosa ordinaria.
Corrispondente internazionale: *smoke test*.
Da non confondere con: prova di conformità o di regressione.
Ambito: prove.
Fonte normativa: nessuna; denominazione redazionale.
Note di migrazione: i nomi di obiettivi esistenti restano invariati.

## Catena degli strumenti

Termine principale: catena degli strumenti
Categoria: architettura
Stato: Normato
Definizione: insieme ordinato di compilatore, assemblatore, collegatore e strumenti necessari a produrre un eseguibile TALE.
Forme ammesse: catena, dopo definizione inequivocabile.
Forme sconsigliate: catena di elaborazione, se indica specificamente gli strumenti di compilazione.
Forme vietate: `toolchain` nella nuova prosa ordinaria.
Corrispondente internazionale: *toolchain*.
Da non confondere con: catena di analisi del sorgente.
Ambito: compilazione, fondazione.
Fonte normativa: PNT-0001 e PNT-0005 Accettate.
Note di migrazione: nessuna.

## Profilo di autocompilazione TALE

Termine principale: Profilo di autocompilazione TALE
Categoria: strategia
Stato: Preferito
Definizione: sottoinsieme minimo necessario per scrivere, compilare e ricompilare `talec`.
Forme ammesse: il Profilo, dopo la prima definizione nel documento.
Forme sconsigliate: profilo autonomo, nucleo completo.
Forme vietate: NAT; `self-hosting profile`.
Corrispondente internazionale: *self-hosting profile*.
Da non confondere con: TALE-Fondazione o con il linguaggio completo.
Ambito: strategia, compilazione.
Fonte normativa: nessuna; definizione strategica informativa.
Note di migrazione: una futura adozione normativa richiederà una PNT.
