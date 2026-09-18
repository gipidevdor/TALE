---
numero: PNT-0001
titolo: Documento generale di progetto (fondativo)
stato: Accettata / Fondativa
data: 2026-07-30
sostituisce: nessuno
---

# PNT-0001 — Documento generale di progetto

| Campo | Valore |
| --- | --- |
| **Numero** | PNT-0001 |
| **Titolo** | Documento generale di progetto (fondativo) |
| **Stato** | Accettata / Fondativa |
| **Data** | 2026-07-30 |
| **Sostituisce** | nessuno |

Questo documento è la **fonte normativa fondativa** del progetto TALE. È già approvato; non è una bozza aperta. Le proposte PNT successive lo affinano senza sostituirlo, salvo esplicita decisione normativa.

---

TALE — Documento generale di progetto

1. Identità del progetto

TALE è un linguaggio di programmazione nativo, compilato, staticamente tipizzato e orientato alla sicurezza della memoria, progettato a partire dalla lingua italiana, dalla matematica e dai requisiti dei sistemi ad alta integrità.

TALE non è un linguaggio tradizionale nel quale le parole chiave inglesi siano state semplicemente tradotte in italiano. La sua sintassi deve costituire una forma di italiano tecnico normato, con lessico chiuso, grammatica deterministica e corrispondenza semantica univoca.

TALE deve poter essere impiegato per:

* programmazione di sistema;
* applicazioni gestionali;
* modellazione di domini aziendali;
* elaborazione matematica;
* sistemi incorporati;
* programmi privi di sistema operativo;
* software mission-critical;
* software safety-critical;
* applicazioni ad alta integrità;
* strumenti della propria catena di compilazione.

Il linguaggio deve essere infine capace di compilare sé stesso.

⸻

2. Obiettivo generale

L’obiettivo è costruire un ecosistema indipendente composto da:

* linguaggio TALE;
* nucleo semantico TALE-0;
* compilatore proprietario;
* assemblatore proprietario;
* collegatore proprietario;
* formato oggetto proprietario;
* archiviatore proprietario;
* disassemblatore proprietario;
* ispettore degli oggetti;
* verificatore statico;
* sistema di costruzione;
* librerie facoltative;
* strumenti di verifica e diagnosi.

TALE deve generare direttamente codice macchina per l’architettura della piattaforma.

La prima architettura della piattaforma è:

AArch64 su Apple Silicon.

Il primo formato eseguibile della piattaforma è:

Mach-O per macOS.

La progettazione deve tuttavia mantenere separati:

* linguaggio;
* nucleo semantico;
* rappresentazioni intermedie;
* architettura della macchina;
* formato oggetto;
* formato eseguibile;
* sistema operativo.

Questa separazione deve consentire, in futuro, l’aggiunta di altri sistemi e architetture senza modificare la semantica fondamentale del linguaggio.

⸻

3. Principi non negoziabili

TALE deve rispettare i seguenti principi.

3.1 Correttezza prima delle prestazioni

Una trasformazione più veloce non deve essere adottata quando rende più difficile dimostrare, verificare o comprendere la correttezza del risultato.

3.2 Determinismo prima delle euristiche

La stessa elaborazione, eseguita sugli stessi ingressi dichiarati, deve produrre lo stesso risultato.

Le scelte dipendenti da euristiche devono essere:

* formalmente delimitate;
* documentate;
* riproducibili;
* disattivabili;
* escluse dai profili critici quando non verificabili.

3.3 Esplicitezza prima dell’inferenza nascosta

Il compilatore può dedurre informazioni soltanto quando la deduzione è:

* univoca;
* normata;
* verificabile;
* comunicabile al programmatore.

Il linguaggio deve preferire la dichiarazione esplicita quando essa rende visibili proprietà importanti del programma.

3.4 Sicurezza statica

Le proprietà devono essere garantite principalmente mediante:

* sistema dei tipi;
* controllo della proprietà;
* controllo dei prestiti;
* controllo delle durate;
* controllo degli effetti;
* contratti;
* invarianti;
* verifica delle conversioni;
* verifica delle dimensioni;
* analisi del flusso.

3.5 Assenza di comportamento nascosto

TALE non deve introdurre automaticamente:

* fili di esecuzione;
* allocazioni dinamiche;
* raccolta automatica della memoria;
* riflessione;
* inizializzazioni generali;
* eccezioni invisibili;
* distruzioni non rappresentate semanticamente;
* registrazioni globali;
* dipendenze non dichiarate.

3.6 Tracciabilità completa

Ogni passaggio della compilazione deve poter essere:

* ispezionato;
* serializzato;
* validato;
* confrontato;
* ricondotto al sorgente;
* associato alle regole applicate;
* accompagnato da evidenze.

3.7 Terminologia italiana

La documentazione normativa, la diagnostica e i concetti ufficiali devono essere espressi in italiano tecnico.

Le denominazioni internazionali possono essere mantenute quando sono nomi propri o sigle normative, come:

* AArch64;
* Mach-O;
* UTF-8;
* macOS;
* ABI;
* Unicode.

⸻

4. Natura linguistica di TALE

TALE deve essere progettato a partire dall’italianistica e non dalla sintassi dei linguaggi derivati da C.

Le categorie grammaticali italiane devono avere una funzione semantica definita.

In linea generale:

* i sostantivi rappresentano tipi, valori, entità o risorse;
* i verbi rappresentano operazioni, trasformazioni o relazioni;
* gli aggettivi rappresentano proprietà, qualificazioni o raffinamenti;
* gli articoli contribuiscono a determinazione e cardinalità;
* le preposizioni indicano ruoli semantici;
* le congiunzioni compongono proposizioni;
* i quantificatori esprimono proprietà logiche;
* la punteggiatura definisce la struttura del periodo.

TALE non deve tentare di comprendere liberamente il linguaggio naturale.

Deve invece definire un sottoinsieme tecnico e normato dell’italiano.

⸻

5. Lessico normativo

Il vocabolario di TALE deve essere chiuso e versionato.

A ogni parola normativa deve corrispondere un solo significato fondamentale nel contesto grammaticale previsto.

Non devono essere ammessi sinonimi arbitrari.

Per esempio, qualora il verbo normativo per la restituzione di un valore sia:

restituisce

non devono essere automaticamente accettate forme alternative quali:

ritorna
rende
produce
consegna

salvo che esse siano introdotte formalmente con significati distinti.

Il lessico deve distinguere almeno:

* parole strutturali;
* verbi operativi;
* nomi di tipi;
* qualificatori;
* quantificatori;
* operatori;
* unità di misura;
* identificatori definiti dal programma.

⸻

6. Spazi, righe e indentazione

Gli spazi separano le parole.

Gli spazi non sono semplici caratteri ignorabili: partecipano alla separazione lessicale.

Più spazi consecutivi possono essere normalizzati secondo regole precise.

Il ritorno a capo non chiude un’istruzione.

L’indentazione non possiede significato sintattico, salvo eventuali forme matematiche multilinea definite separatamente.

Le seguenti impaginazioni devono quindi essere semanticamente equivalenti, quando contengono gli stessi simboli lessicali:

se la condizione è valida allora esegui l’operazione; altrimenti registra l’errore.
se la condizione è valida
allora esegui l’operazione;
altrimenti registra l’errore.

La leggibilità può essere regolata da uno strumento di formattazione, ma non deve modificare il significato.

⸻

7. Punteggiatura normativa

Ogni segno di punteggiatura deve possedere un significato unico e documentato.

7.1 Punto

Il punto . termina un periodo completo di TALE.

Può terminare:

* una dichiarazione;
* una definizione;
* un comando;
* una regola;
* un vincolo;
* un periodo condizionale;
* una struttura iterativa;
* una definizione di tipo;
* una definizione di funzione;
* una transazione.

La parola fine non deve esistere come chiusura generale dei costrutti.

Il punto non deve essere usato per accedere ai membri di un valore.

7.2 Punto e virgola

Il punto e virgola ; separa proposizioni appartenenti allo stesso periodo composto.

Esempio canonico:

se la riga della tabella Clienti è attiva allora salva la riga della tabella Clienti; altrimenti registra l’evento.

Il punto e virgola non è un terminatore universale di istruzione.

7.3 Virgola

La virgola , separa elementi semanticamente omogenei appartenenti alla stessa costruzione.

7.4 Due punti

I due punti : introducono:

* una specificazione;
* una firma;
* un dominio;
* un elenco strutturato;
* lo sviluppo di un’intestazione.

7.5 Parentesi tonde

Le parentesi tonde devono essere riservate principalmente a:

* raggruppamento matematico;
* applicazione funzionale compatta;
* prodotti e tuple, quando formalmente previsti.

7.6 Parentesi quadre

Le parentesi quadre possono rappresentare:

* indicizzazione;
* intervalli;
* parametri di tipo;
* dimensioni;
* qualificazioni formalmente definite.

7.7 Parentesi graffe

Le parentesi graffe devono essere riservate alla notazione insiemistica e matematica.

Non devono essere utilizzate come delimitatori generali dei blocchi.

⸻

8. Tipizzazione esplicita del linguaggio

TALE deve essere fortemente e staticamente tipizzato.

La tipizzazione non deve essere nascosta dietro nomi generici.

In particolare, il linguaggio deve distinguere chiaramente fra:

Cliente
Riga[Clienti]
Elenco[Cliente]
Insieme[Cliente]
Sequenza[Cliente]
Vista[Riga[Clienti]]
Tabella[Riga[Clienti]]
Riferimento[Cliente]
Identificatore[Cliente]
PrestitoCondiviso[Cliente]
PrestitoEsclusivo[Cliente]

Queste categorie non sono sinonimi e non devono essere convertite implicitamente.

⸻

9. Esplicitazione nominale del tipo

Quando un oggetto non è già rappresentato da un nome dichiarato con tipo univoco, il sintagma usato nel programma deve dichiararne esplicitamente la categoria.

Sono da evitare forme vaghe come:

salva il cliente.
leggi i clienti.
elimina il cliente.

Le forme normative devono essere simili a:

salva la riga della tabella Clienti.
leggi un elenco di Clienti.
elimina la riga della tabella Clienti.
attraversa una vista delle righe della tabella Clienti.
confronta un identificatore di Cliente con un altro identificatore di Cliente.

La forma plurale non determina automaticamente il genere della raccolta.

Pertanto:

i Clienti

non specifica se si tratti di:

* elenco;
* insieme;
* sequenza;
* vista;
* tabella;
* flusso;
* cursore.

Il compilatore deve richiedere una forma precisa.

⸻

10. Nomi dichiarati

Dopo una dichiarazione esplicita, il nome può essere usato senza ripetere integralmente il tipo, purché non vi siano ambiguità.

Esempio:

sia clientePersistente una riga della tabella Clienti.
salva clientePersistente.

Il nome clientePersistente conserva staticamente il tipo:

Riga[Clienti]

La forma abbreviata non costituisce tipizzazione dinamica né inferenza probabilistica. È un semplice riferimento a un nome già dichiarato.

Il compilatore deve poter mostrare, su richiesta, il tipo completo di ogni nome.

⸻

11. Tipi come fondamento matematico

Il sistema dei tipi deve possedere una base matematica esplicita.

In prima approssimazione:

* un tipo rappresenta un insieme di valori;
* un valore è un elemento di un tipo;
* una funzione associa elementi di un dominio a elementi di un codominio;
* una struttura rappresenta un prodotto;
* una variante rappresenta una somma disgiunta;
* una relazione rappresenta un sottoinsieme di un prodotto cartesiano;
* un tipo raffinato rappresenta un sottoinsieme definito da un predicato.

Devono essere supportati o progettati:

* tipi primitivi;
* tipi nominali;
* tipi strutturali, ove opportuni;
* prodotti;
* somme;
* enumerazioni;
* intervalli;
* tipi raffinati;
* quantità fisiche;
* unità di misura;
* vettori;
* matrici;
* identificatori nominali;
* risultati;
* errori tipizzati;
* risorse;
* proprietà e prestiti.

⸻

12. Distinzioni semantiche fondamentali

TALE deve distinguere formalmente:

* definizione;
* dichiarazione;
* inizializzazione;
* uguaglianza;
* equivalenza;
* identità;
* assegnazione;
* mutazione;
* sostituzione;
* trasformazione;
* transizione di stato.

Il simbolo = non deve assumere automaticamente il significato di assegnazione distruttiva.

Esempi concettuali:

sia quantità un Intero uguale a 10.
quantità diventa 20.
il quadrato di quantità è quantità moltiplicato per quantità.

Le tre frasi devono corrispondere a operazioni semanticamente differenti.

⸻

13. Quantificatori e cardinalità

Articoli e quantificatori devono contribuire alla semantica.

Devono essere distinte forme quali:

un Cliente.
ogni Cliente.
nessun Cliente.
almeno un Cliente.
esattamente un Cliente.
al massimo un Cliente.
uno o più Clienti.

Esempi:

ogni riga della tabella Clienti deve possedere un identificatore di Cliente.
esiste almeno una riga della tabella Clienti il cui stato è attivo.
nessuna riga della tabella Clienti deve avere un credito negativo.

La corrispondenza con la logica deve essere esplicita in TALE-0.

⸻

14. Analisi del sorgente

La parte iniziale del compilatore deve essere organizzata in fasi distinte.

testo sorgente
→ normalizzazione controllata
→ analisi lessicale
→ analisi morfologica
→ analisi sintattica
→ associazione semantica
→ TALE-0

14.1 Analisi lessicale

L’analizzatore lessicale deve riconoscere:

* parole normative;
* identificatori;
* numerali;
* stringhe;
* simboli matematici;
* punteggiatura;
* apostrofi;
* unità;
* commenti;
* caratteri non ammessi.

14.2 Analisi morfologica

L’analisi morfologica deve riconoscere e normalizzare, quando previsto:

* articoli;
* genere;
* numero;
* preposizioni articolate;
* elisioni;
* forme verbali normative;
* concordanze necessarie.

Le forme normalizzate devono restare riconducibili al testo originale.

14.3 Analisi sintattica

La scelta approvata è:

Analizzatore sintattico a discesa ricorsiva predittiva, con analizzatore separato delle espressioni basato sulla tecnica di Pratt.

La grammatica generale deve essere progettata prevalentemente come LL(1).

Sono ammesse previsioni superiori a un simbolo soltanto quando:

* strettamente necessarie;
* limitate;
* documentate;
* deterministiche;
* verificate staticamente.

Non sono ammessi:

* ritorno indietro illimitato;
* esplorazione probabilistica;
* conservazione ordinaria di interpretazioni multiple;
* risoluzione semantica tardiva di ambiguità grammaticali evitabili.

14.4 Espressioni

L’analizzatore di Pratt deve gestire:

* operatori prefissi;
* operatori infissi;
* operatori suffissi eventualmente ammessi;
* precedenza;
* associatività;
* applicazione funzionale;
* raggruppamento;
* operatori matematici;
* operatori logici;
* confronti.

La precedenza degli operatori deve essere normativa e non modificabile liberamente dal programma nei profili critici.

⸻

15. TALE-0

TALE-0 è il nucleo semantico formale del linguaggio.

TALE-0 non è necessariamente il linguaggio scritto dagli utenti.

La catena fondamentale è:

TALE
→ TALE-0
→ rappresentazioni intermedie
→ codice macchina

Ogni frase TALE valida deve corrispondere a una sola costruzione TALE-0.

TALE-0 deve essere:

* piccolo;
* tipizzato;
* esplicito;
* deterministico;
* privo di zucchero sintattico;
* indipendente dall’italiano;
* serializzabile;
* verificabile;
* adatto alla costruzione iniziale;
* sufficiente a implementare il compilatore.

TALE-0 deve rappresentare esplicitamente almeno:

* costanti;
* nomi;
* tipi;
* binding;
* funzioni;
* applicazioni;
* prodotti;
* somme;
* strutture;
* varianti;
* condizioni;
* selezioni;
* sequenze;
* iterazioni;
* memoria;
* caricamenti;
* memorizzazioni;
* proprietà;
* prestiti;
* trasferimenti;
* effetti;
* risultati;
* errori;
* contratti;
* invarianti;
* operazioni atomiche eventualmente previste.

⸻

16. Semantica formale

Ogni costrutto fondamentale deve possedere:

1. sintassi astratta;
2. regole di formazione;
3. regole di tipizzazione;
4. semantica statica;
5. semantica dinamica;
6. condizioni di errore;
7. proprietà garantite;
8. limiti;
9. corrispondenza con TALE;
10. abbassamento verso la rappresentazione successiva.

La semantica dovrà probabilmente adottare una combinazione di:

* semantica operazionale a piccoli passi;
* semantica operazionale a grandi passi per alcune parti;
* descrizioni denotazionali per tipi, funzioni e relazioni.

La scelta definitiva dovrà essere documentata nella specifica di TALE-0.

⸻

17. Sicurezza della memoria

TALE deve essere sicuro rispetto alla memoria nel proprio sottoinsieme ordinario.

Il modello deve impedire staticamente, per quanto possibile:

* uso dopo la liberazione;
* doppia liberazione;
* riferimenti pendenti;
* accessi fuori dai limiti;
* letture di memoria non inizializzata;
* confusione di tipo;
* aliasing modificabile non controllato;
* dereferenziazioni nulle non verificate;
* corse sui dati;
* trasferimenti incoerenti della proprietà;
* overflow nel calcolo delle dimensioni di memoria.

Il sistema deve comprendere:

* proprietà esclusiva;
* prestito condiviso;
* prestito esclusivo;
* trasferimento;
* durate;
* regioni;
* mutabilità;
* inizializzazione;
* distruzione deterministica;
* risorse non duplicabili;
* tipi affini o lineari dove necessari.

Le regole devono essere esprimibili in TALE-0 e verificabili prima della generazione del codice.

⸻

18. Codice non sicuro

Può essere previsto un sottoinsieme non sicuro per:

* accesso diretto a indirizzi;
* interazione con dispositivi;
* interfacce binarie esterne;
* costruzione del sistema;
* implementazione di primitive;
* operazioni non dimostrabili dal compilatore.

Il codice non sicuro deve essere:

* esplicitamente dichiarato;
* confinato;
* individuabile;
* vietabile per profilo;
* accompagnato da obblighi;
* sottoposto a diagnostica specifica;
* riportato nelle evidenze di compilazione.

Il codice non sicuro non deve indebolire automaticamente il resto del programma.

⸻

19. Assenza di ambiente di esecuzione obbligatorio

TALE non deve possedere un ambiente di esecuzione obbligatorio.

Il compilatore genera direttamente codice macchina.

L’esecuzione non deve richiedere:

* macchina virtuale;
* interprete;
* raccoglitore automatico della memoria;
* motore generale delle eccezioni;
* conteggio obbligatorio dei riferimenti;
* inizializzatore generale;
* libreria TALE obbligatoria;
* servizio residente proprietario.

La catena principale è:

sorgente TALE
→ TALE-0
→ rappresentazioni intermedie
→ istruzioni AArch64
→ codice macchina
→ oggetto TALO
→ collegamento
→ eseguibile Mach-O

Gli eventuali controlli dinamici devono essere tradotti direttamente in istruzioni macchina.

Esempio concettuale per un accesso indicizzato:

confronto fra indice e lunghezza
→ prosecuzione se valido
→ arresto o gestione esplicita se invalido
→ calcolo dell’indirizzo
→ caricamento del valore

Non è necessaria una macchina virtuale.

⸻

20. Moduli facoltativi

Funzioni quali:

* allocazione dinamica;
* testo;
* file;
* rete;
* concorrenza;
* tempo;
* diagnostica;
* persistenza;
* comunicazione con il sistema operativo;

devono essere fornite come moduli ordinari, facoltativi e sostituibili.

Il programma finale deve contenere soltanto:

* codice derivato dal programma;
* adattatori strettamente richiesti dalla piattaforma;
* moduli effettivamente utilizzati;
* dati dichiarati;
* controlli dinamici non eliminabili;
* metadati obbligatori del formato eseguibile.

Deve essere possibile generare programmi:

* senza librerie TALE;
* senza allocazione dinamica;
* senza sistema operativo;
* senza concorrenza;
* senza gestione generale degli errori;
* con punto d’ingresso definito direttamente.

⸻

21. Allocazione della memoria

TALE non deve presumere l’esistenza di un allocatore.

Devono essere distinguibili:

* memoria automatica;
* memoria statica;
* memoria di una regione;
* memoria di un’arena;
* memoria dinamica mediante allocatore esplicito;
* memoria esterna o mappata;
* memoria di dispositivo.

Esempi concettuali:

sia clienti un vettore di cento Clienti nella memoria automatica.
sia archivio una regione statica di un milione di Ottetti.
sia cliente un Cliente allocato mediante allocatorePrincipale.

Nei profili critici l’allocazione dinamica può essere vietata oppure limitata alle sole fasi di inizializzazione.

⸻

22. Errori ed eccezioni

TALE deve preferire errori rappresentati nel sistema dei tipi.

Esempio concettuale:

Risultato[Cliente, ErroreDiLettura]

La propagazione degli errori deve essere tradotta in:

* valori;
* selezioni;
* salti;
* ritorni;
* transizioni esplicite.

Un sistema generale di eccezioni con svolgimento invisibile della pila non deve essere obbligatorio.

Le violazioni irrimediabili devono avere un comportamento definito dal profilo:

* arresto;
* segnalazione;
* restituzione di errore;
* trasferimento a una procedura esplicita;
* istruzione di trappola;
* ripristino controllato quando formalmente previsto.

⸻

23. Contratti e invarianti

TALE deve supportare:

* precondizioni;
* postcondizioni;
* invarianti;
* vincoli di tipo;
* vincoli di stato;
* proprietà di dominio;
* asserzioni;
* obblighi di prova.

Un contratto può essere:

* dimostrato staticamente;
* verificato dinamicamente;
* mantenuto come evidenza;
* eliminato quando la sua verità è dimostrata;
* trasformato in un arresto controllato;
* vietato se non verificabile nel profilo adottato.

La rimozione di un controllo dinamico deve essere giustificata da una prova o da un’analisi valida.

⸻

24. Profili di integrità

TALE deve prevedere profili progressivi.

Una classificazione iniziale può comprendere:

24.1 TALE Generale

Consente l’insieme più ampio delle funzionalità sicure.

24.2 TALE Deterministico

Limita le fonti non dichiarate di variabilità.

24.3 TALE ad Alta Integrità

Riduce i costrutti difficili da verificare e richiede maggiori evidenze.

24.4 TALE Safety

Impone restrizioni orientate ai sistemi in cui un errore può provocare danni fisici.

24.5 TALE Autonomo

Non presume sistema operativo né librerie esterne.

24.6 TALE Analizzabile Temporalmente

Limita i costrutti che ostacolano l’analisi del tempo massimo di esecuzione.

Per ciascun profilo devono essere definiti:

* costrutti ammessi;
* costrutti vietati;
* allocazione;
* ricorsione;
* concorrenza;
* aritmetica in virgola mobile;
* chiamate esterne;
* codice non sicuro;
* ottimizzazioni;
* controlli dinamici;
* librerie;
* requisiti di prova;
* evidenze obbligatorie.

TALE non deve essere dichiarato automaticamente certificato.

Occorre distinguere:

* progettazione orientata alla qualificazione;
* qualificazione degli strumenti;
* certificazione del processo;
* certificazione del prodotto;
* conformità a una norma specifica.

⸻

25. Architettura della catena di compilazione

La catena generale deve essere:

sorgente TALE
→ analisi lessicale
→ analisi morfologica
→ analisi sintattica
→ associazione semantica
→ TALE-0
→ albero tipizzato
→ rappresentazione intermedia
→ rappresentazione di controllo
→ rappresentazione della macchina
→ scelta delle istruzioni
→ assegnazione dei registri
→ codifica AArch64
→ oggetto TALO
→ collegamento
→ Mach-O

Ogni passaggio deve disporre di un validatore.

Il compilatore non deve proseguire quando la rappresentazione ricevuta viola gli invarianti della fase.

⸻

26. Strumenti della catena

La prima famiglia di strumenti comprende:

talec
taleas
taleld
talear
taleobj
taledis
talecheck
talefmt
taledoc
taletest
taleverify
talebuild
taledbg
talerun

Denominazioni:

* talec: compilatore TALE;
* taleas: assemblatore TALE;
* taleld: collegatore TALE;
* talear: archiviatore TALE;
* taleobj: ispettore degli oggetti;
* taledis: disassemblatore TALE;
* talecheck: verificatore statico;
* talefmt: formatore normativo;
* taledoc: generatore della documentazione;
* taletest: esecutore delle prove;
* taleverify: verificatore delle evidenze;
* talebuild: sistema di costruzione;
* taledbg: depuratore;
* talerun: esecutore controllato.

I nomi dei programmi possono rimanere compatti, ma le responsabilità ufficiali devono essere documentate in italiano.

⸻

27. Indipendenza dagli strumenti esterni

Il normale processo di costruzione di un programma TALE non deve dipendere da:

* LLVM;
* Clang;
* GCC;
* assemblatori esterni;
* collegatori esterni;
* GNU binutils;
* generatori esterni di oggetti;
* ambienti di esecuzione di altri linguaggi.

Durante lo sviluppo, strumenti esterni possono essere utilizzati come:

* riferimenti;
* strumenti di confronto;
* disassemblatori di controllo;
* verificatori del formato;
* oracoli differenziali;
* strumenti diagnostici.

La loro assenza non deve impedire alla catena TALE completa di generare un eseguibile.

⸻

28. Parte terminale AArch64

Il compilatore deve emettere direttamente istruzioni macchina AArch64.

L’assemblatore testuale deve essere uno strumento utile, ma non un passaggio obbligatorio della compilazione.

Deve esistere un catalogo dichiarativo dell’architettura contenente:

* istruzioni;
* codifiche;
* maschere;
* campi;
* registri;
* immediati;
* vincoli;
* alias;
* estensioni richieste;
* effetti sui registri;
* effetti sulla memoria;
* modifiche ai contrassegni;
* requisiti di privilegio;
* forme riservate;
* condizioni di validità.

Da questo catalogo devono essere generati o derivati:

* codificatore;
* decodificatore;
* assemblatore;
* disassemblatore;
* validatore;
* documentazione;
* prove;
* modello semantico delle istruzioni, dove possibile.

Il catalogo deve essere la fonte unica della definizione dell’architettura.

⸻

29. Rappresentazioni intermedie

TALE deve impiegare soltanto le rappresentazioni realmente necessarie.

Una prima struttura può comprendere:

1. albero grammaticale;
2. albero semantico;
3. TALE-0;
4. rappresentazione intermedia tipizzata;
5. rappresentazione del controllo;
6. rappresentazione della macchina;
7. sequenza finale di istruzioni.

Per ogni rappresentazione devono essere definiti:

* scopo;
* sistema dei tipi;
* invarianti;
* forma del controllo;
* modello della memoria;
* effetti;
* proprietà;
* serializzazione;
* validazione;
* trasformazioni ammesse.

Ogni trasformazione deve specificare:

* precondizioni;
* postcondizioni;
* invarianti preservati;
* errori possibili;
* evidenze prodotte.

⸻

30. Ottimizzazioni

Le ottimizzazioni devono essere isolate dal corretto abbassamento del programma.

La compilazione senza ottimizzazioni deve produrre codice corretto.

Ogni ottimizzazione deve essere:

* documentata;
* deterministica;
* autonoma;
* disattivabile;
* verificabile;
* sottoposta a prove;
* associata a precondizioni;
* accompagnata da un validatore quando possibile.

Possibili livelli:

O0 — nessuna ottimizzazione semantica.
O1 — trasformazioni locali elementari.
O2 — trasformazioni globali validate.
O3 — trasformazioni avanzate.
Os — riduzione della dimensione.
Ot — prevedibilità temporale.
Oc — insieme autorizzato per profili critici.

Le denominazioni definitive dovranno essere italianizzate o formalmente definite.

⸻

31. Formato oggetto TALO

TALE deve possedere un formato oggetto proprietario denominato provvisoriamente TALO.

TALO deve essere indipendente da Mach-O.

Deve poter contenere:

* codice;
* dati modificabili;
* dati costanti;
* dati non inizializzati;
* simboli;
* visibilità;
* versioni;
* rilocazioni;
* tipi;
* effetti;
* proprietà;
* contratti;
* invarianti;
* informazioni di origine;
* informazioni di diagnosi;
* dipendenze;
* requisiti della macchina;
* profilo di integrità;
* impronte crittografiche;
* evidenze di verifica.

Il formato deve essere:

* versionato;
* deterministico;
* validabile;
* resistente a ingressi malformati;
* estendibile;
* leggibile senza allocazioni incontrollate;
* indipendente dal formato eseguibile finale.

⸻

32. Collegatore proprietario

Il collegatore TALE deve:

* leggere e validare oggetti TALO;
* risolvere simboli;
* verificare tipi e convenzioni binarie;
* applicare rilocazioni;
* calcolare il posizionamento;
* selezionare i moduli necessari;
* eliminare codice non raggiungibile quando autorizzato;
* produrre mappe di collegamento;
* verificare i profili;
* verificare le caratteristiche AArch64 richieste;
* generare Mach-O;
* produrre evidenze;
* garantire un risultato deterministico.

Il collegatore non deve limitarsi a concatenare codice: deve verificare la compatibilità semantica e binaria degli oggetti.

⸻

33. Generazione di Mach-O

La generazione di Mach-O deve essere realizzata direttamente dalla catena TALE.

Il supporto iniziale deve essere minimale e progressivo.

Fasi previste:

1. intestazione Mach-O a 64 bit;
2. segmenti e sezioni minime;
3. punto d’ingresso;
4. eseguibile AArch64;
5. importazione delle funzioni di sistema necessarie;
6. simboli;
7. rilocazioni e informazioni per il caricatore dinamico;
8. firma richiesta dal sistema;
9. informazioni di diagnosi;
10. librerie dinamiche, in una fase successiva.

L’interazione con macOS non costituisce un ambiente di esecuzione TALE.

Il programma usa semplicemente le interfacce binarie del sistema ospite.

⸻

34. Convenzione binaria

TALE deve definire:

* una convenzione binaria interna;
* la compatibilità con la convenzione Apple AArch64;
* passaggio dei parametri;
* restituzione dei valori;
* allineamenti;
* stack;
* registri preservati;
* registri temporanei;
* strutture aggregate;
* errori tipizzati;
* trasferimento della proprietà;
* prestiti attraverso le chiamate;
* distruzione;
* chiamate esterne;
* compatibilità con C dove necessaria.

La convenzione interna deve essere versionata.

Il confine con codice esterno deve richiedere dichiarazioni esplicite.

⸻

35. Costruzione iniziale e autocompilazione

TALE deve raggiungere l’autocompilazione mediante una catena iniziale piccola e verificabile.

Possibile percorso:

nucleo iniziale in codice macchina
→ assemblatore minimo
→ TALE-Seed
→ compilatore iniziale
→ compilatore scritto in TALE
→ ricompilazioni successive
→ confronto riproducibile

La parte iniziale deve essere:

* minima;
* completamente ispezionabile;
* riproducibile;
* documentata;
* sostituibile da una costruzione indipendente.

Dovrà essere considerata una strategia contro l’attacco del compilatore infedele, comprendente compilazioni diverse e confronto dei risultati.

⸻

36. Primo traguardo tecnico

Il primo traguardo della catena deve essere:

Generare un eseguibile Mach-O AArch64 che termina restituendo il valore 42, senza usare compilatori, assemblatori o collegatori esterni.

La catena minima sarà:

sorgente dell’assemblatore TALE
→ taleas
→ oggetto TALO
→ taleld
→ eseguibile Mach-O AArch64
→ esecuzione su macOS

Devono essere propri:

* codifica delle istruzioni;
* formato TALO;
* risoluzione dei simboli;
* posizionamento;
* scrittura di Mach-O;
* punto d’ingresso;
* eventuale firma minima necessaria.

Gli strumenti esterni potranno essere usati soltanto per ispezione e confronto.

⸻

37. Dominio gestionale e persistenza

TALE deve supportare la modellazione gestionale senza confondere il linguaggio con un sistema di persistenza specifico.

Devono essere rappresentabili:

* entità;
* valori;
* righe;
* tabelle;
* identificatori;
* relazioni;
* cardinalità;
* vincoli;
* transazioni;
* viste;
* interrogazioni;
* eventi;
* audit;
* versionamento;
* migrazioni;
* denaro;
* valute;
* percentuali;
* intervalli temporali;
* stati;
* flussi di lavoro.

Esempi:

Cliente è un tipo di entità.
Clienti è una tabella le cui righe rappresentano Clienti.
ogni riga della tabella Ordini appartiene a una riga della tabella Clienti.
il credito di ogni Cliente deve essere non negativo.

Occorre distinguere chiaramente:

* valore del dominio;
* rappresentazione persistente;
* riga;
* tabella;
* vista;
* elenco in memoria;
* identificatore;
* riferimento;
* transazione.

⸻

38. Concorrenza

La concorrenza non deve essere introdotta automaticamente.

Il modello futuro deve distinguere:

* fili di esecuzione;
* attività;
* attori;
* canali;
* memoria condivisa;
* atomiche;
* esclusione reciproca;
* attesa;
* priorità;
* interruzioni.

Il sottoinsieme sicuro deve impedire le corse sui dati.

Non devono essere confuse le proprietà di:

* sicurezza della memoria;
* assenza di corse;
* determinismo;
* assenza di stallo;
* assenza di attesa infinita;
* rispetto dei limiti temporali.

⸻

39. Tempo reale

TALE deve poter prevedere un profilo orientato all’analizzabilità temporale.

Tale profilo potrà limitare:

* allocazione dinamica;
* ricorsione;
* dispacciamento dinamico;
* cicli senza limite statico;
* concorrenza non deterministica;
* chiamate esterne;
* strutture dati non limitate;
* operazioni con durata non controllata.

TALE non deve promettere la determinazione generale del tempo massimo di esecuzione.

Deve invece definire restrizioni che rendano l’analisi più praticabile.

⸻

40. Determinismo della costruzione

La stessa costruzione deve produrre lo stesso risultato binario quando sono identici:

* sorgenti;
* dipendenze;
* versioni degli strumenti;
* profilo;
* architettura;
* opzioni;
* manifesto;
* dati esterni dichiarati.

Devono essere controllati:

* ordine delle tabelle;
* ordine dei simboli;
* impronte;
* semi;
* percorsi;
* orario;
* fuso;
* lingua dell’ambiente;
* elaborazione parallela;
* identificatori;
* informazioni di diagnosi;
* firme;
* caratteristiche della macchina ospite.

Ogni costruzione deve poter produrre un manifesto completo.

⸻

41. Evidenze di compilazione

La modalità ad alta integrità deve produrre un fascicolo di evidenze comprendente almeno:

* impronta del sorgente;
* versione del lessico;
* versione della grammatica;
* versione della semantica;
* rappresentazione TALE-0;
* rappresentazioni intermedie;
* verifiche statiche;
* trasformazioni applicate;
* ottimizzazioni applicate;
* istruzioni generate;
* oggetti prodotti;
* mappa di collegamento;
* eseguibile finale;
* impronte di ogni fase;
* diagnostica;
* profilo impiegato;
* dipendenze;
* risultato delle prove richieste.

Le evidenze devono poter essere verificate da uno strumento distinto.

⸻

42. Diagnostica

La diagnostica deve essere:

* italiana;
* precisa;
* stabile;
* deterministica;
* localizzata;
* collegata alla regola violata;
* classificata per fase;
* disponibile anche in forma strutturata.

Esempio:

TALE-E-TIPO-0102
La forma «i Clienti» non specifica il genere di raccolta.
Indicare, per esempio:
«un elenco di Clienti»,
«un insieme di Clienti»
oppure
«una vista delle righe della tabella Clienti».

Ogni diagnosi deve poter comprendere:

* codice;
* gravità;
* posizione;
* messaggio;
* spiegazione;
* riferimento normativo;
* suggerimento;
* profilo interessato.

⸻

43. Unicode

Il sorgente deve usare UTF-8.

La specifica dovrà definire:

* normalizzazione;
* lettere accentate;
* apostrofo ASCII;
* apostrofo tipografico;
* caratteri invisibili;
* caratteri bidirezionali;
* omografi;
* simboli matematici;
* equivalenti testuali;
* identificatori;
* caratteri vietati.

Le normalizzazioni ammesse devono essere deterministiche e visibili nelle evidenze.

⸻

44. Sicurezza della catena

Ogni ingresso deve essere considerato potenzialmente ostile.

Devono essere gestiti:

* sorgenti malformati;
* oggetti TALO malformati;
* archivi corrotti;
* Mach-O corrotti;
* overflow;
* dimensioni eccessive;
* complessità patologica;
* dipendenze cicliche;
* simboli duplicati;
* stringhe invalide;
* percorsi pericolosi;
* collegamenti simbolici;
* condizioni di concorrenza nel sistema dei file;
* dipendenze compromesse;
* caratteri Unicode ingannevoli.

La compilazione non deve richiedere l’esecuzione automatica di codice arbitrario proveniente dal progetto.

Nei profili critici devono poter essere vietati:

* estensioni dinamiche;
* procedure di costruzione eseguibili;
* accesso alla rete;
* dipendenze non vendorizzate;
* sorgenti generati non tracciati.

⸻

45. Strategia di prova

La qualità non deve essere misurata soltanto dalla percentuale di righe eseguite durante le prove.

La strategia deve comprendere:

* prove unitarie;
* prove d’integrazione;
* prove basate su proprietà;
* generazione di ingressi;
* prove differenziali;
* prove metamorfiche;
* prove di regressione;
* prove negative;
* mutazione;
* inserimento controllato di guasti;
* corpus di file malformati;
* prove di riproducibilità;
* prove del collegatore;
* prove dell’assemblatore;
* confronto codificatore-decudificatore;
* confronto assemblatore-disassemblatore;
* prove di autocompilazione.

Le proprietà critiche devono essere associate a prove specifiche.

⸻

46. Verifica formale

La verifica formale deve essere introdotta progressivamente.

Prime aree candidate:

* grammatica;
* determinismo dell’analisi sintattica;
* sicurezza dei tipi;
* proprietà di avanzamento;
* preservazione dei tipi;
* regole di proprietà e prestito;
* correttezza del codificatore AArch64;
* correttezza del decodificatore;
* validazione di TALO;
* applicazione delle rilocazioni;
* determinismo del posizionamento;
* trasformazioni intermedie semplici.

Non è necessario verificare formalmente l’intero compilatore prima di ottenere i primi risultati.

È invece necessario progettare ogni componente affinché possa essere verificato separatamente.

⸻

47. Manuali normativi

Il progetto deve essere documentato mediante manuali distinti.

Documenti previsti:

1. Manuale di riferimento del linguaggio TALE;
2. Semantica formale di TALE-0;
3. Grammatica italiana normativa;
4. Architettura della catena TALE;
5. Specifica della parte AArch64;
6. Specifica del formato TALO;
7. Specifica della convenzione binaria;
8. Specifica del collegatore;
9. Specifica della generazione Mach-O;
10. Manuale dei profili di integrità;
11. Manuale di verifica;
12. Catalogo diagnostico;
13. Specifica della costruzione iniziale;
14. Specifica della riproducibilità;
15. Manuale della libreria fondamentale facoltativa.

⸻

48. Roadmap generale

Fase 0 — Specificazione fondamentale

Definire:

* principi;
* terminologia;
* lessico minimo;
* grammatica minima;
* TALE-0 minimo;
* modello dei tipi;
* modello della memoria;
* sottoinsieme AArch64;
* TALO minimo;
* Mach-O minimo.

Fase 1 — Fondazione binaria

Realizzare:

* scrittura binaria;
* lettura binaria;
* interi a ordine dei byte definito;
* controllo degli overflow;
* codificatore AArch64 minimo;
* decodificatore minimo;
* disassemblatore minimo;
* prove di corrispondenza.

Fase 2 — Assemblatore

Realizzare:

* analisi del testo assembly;
* istruzioni;
* registri;
* etichette;
* simboli;
* rilocazioni;
* produzione TALO.

Fase 3 — Collegatore

Realizzare:

* lettura TALO;
* validazione;
* risoluzione dei simboli;
* posizionamento;
* rilocazioni;
* generazione Mach-O minima.

Fase 4 — Primo eseguibile

Produrre un eseguibile AArch64 che restituisce 42.

Fase 5 — TALE-Seed

Definire un sottoinsieme comprendente:

* numeri;
* valori logici;
* nomi;
* tipi;
* funzioni;
* condizioni;
* iterazioni limitate;
* memoria;
* moduli;
* errori.

Fase 6 — Primo compilatore TALE

Realizzare:

* analizzatore lessicale;
* analizzatore morfologico;
* analizzatore sintattico;
* TALE-0;
* verificatore dei tipi;
* generatore AArch64.

Fase 7 — Autocompilazione

Scrivere il compilatore in TALE e verificarne la ricompilazione.

Fase 8 — Alta integrità

Aggiungere:

* profili;
* contratti;
* evidenze;
* validatori indipendenti;
* verifica formale progressiva;
* riproducibilità completa.

Fase 9 — Dominio gestionale

Aggiungere:

* entità;
* identificatori;
* tabelle;
* righe;
* viste;
* transazioni;
* tipi monetari;
* vincoli di dominio.

⸻

49. Decisioni già approvate

Le seguenti decisioni devono essere considerate attualmente approvate:

1. TALE usa un italiano tecnico normato.
2. Il vocabolario è chiuso.
3. Non sono ammessi sinonimi incontrollati.
4. Il punto termina il periodo.
5. Il punto e virgola separa proposizioni interne.
6. La virgola separa elementi omogenei.
7. I due punti introducono una specificazione.
8. La parola fine non viene utilizzata.
9. L’indentazione non ha significato sintattico.
10. Gli spazi separano le parole.
11. Ogni frase valida corrisponde a una sola forma TALE-0.
12. La grammatica deve essere deterministica.
13. L’analizzatore sintattico generale usa discesa ricorsiva predittiva.
14. La grammatica deve essere prevalentemente LL(1).
15. Le espressioni sono analizzate con la tecnica di Pratt.
16. Il tipo deve essere esplicitato nei sintagmi operativi non già dichiarati.
17. Cliente, Riga[Clienti] ed Elenco[Cliente] sono tipi distinti.
18. TALE genera direttamente codice macchina.
19. TALE non possiede un ambiente di esecuzione obbligatorio.
20. Le librerie di servizio sono facoltative.
21. La prima piattaforma è AArch64 su Apple Silicon.
22. Il primo formato eseguibile è Mach-O.
23. La catena non dipende da LLVM, Clang, GCC, assemblatori o collegatori esterni.
24. TALE possiede un proprio formato oggetto.
25. TALE possiede un proprio collegatore.
26. Il progetto deve essere orientato anche a compiti critici.
27. Ogni trasformazione deve essere ispezionabile e verificabile.
28. Il compilatore deve infine essere scritto in TALE.

⸻

50. Questioni ancora aperte

Restano da definire formalmente:

1. grammatica minima completa;
2. lessico iniziale;
3. sistema nominale dei tipi;
4. forma delle dichiarazioni;
5. forma delle funzioni;
6. forma dell’iterazione;
7. forma dei moduli;
8. forma degli effetti;
9. sintassi della proprietà e dei prestiti;
10. rappresentazione della nullabilità;
11. rappresentazione degli errori;
12. aritmetica e overflow;
13. modello delle stringhe;
14. modello delle collezioni;
15. modello della concorrenza;
16. profili di integrità;
17. struttura completa di TALE-0;
18. numero e natura delle rappresentazioni intermedie;
19. convenzione binaria interna;
20. specifica TALO;
21. punto d’ingresso Mach-O;
22. interoperabilità con macOS;
23. costruzione iniziale;
24. strategia di verifica formale;
25. nomi italiani definitivi dei concetti tecnici.

⸻

51. Regola metodologica del progetto

Ogni decisione progettuale deve rispondere alle seguenti domande:

1. Quale problema risolve?
2. Perché il problema appartiene al linguaggio o alla catena?
3. Quali alternative sono state considerate?
4. Quale soluzione viene adottata?
5. Quali proprietà garantisce?
6. Quali proprietà non garantisce?
7. Come viene verificata?
8. Quali rischi introduce?
9. Come può evolvere?
10. In quali profili è ammessa?

Nessuna decisione deve essere giustificata soltanto dalla consuetudine di altri linguaggi.

⸻

52. Formula sintetica del progetto

TALE può essere descritto sinteticamente nel modo seguente:

TALE è un linguaggio nativo, staticamente tipizzato e sicuro rispetto alla memoria, fondato su un italiano tecnico normato e su un nucleo semantico matematico univoco. La sua catena proprietaria traduce direttamente il sorgente in codice macchina AArch64 e genera autonomamente oggetti TALO ed eseguibili Mach-O, senza macchina virtuale, ambiente di esecuzione obbligatorio, compilatori esterni o collegatori esterni. Il progetto privilegia correttezza, determinismo, esplicitezza, tracciabilità e verificabilità, con profili destinati anche ai sistemi ad alta integrità.
