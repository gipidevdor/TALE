---
pnt: 0318
titolo: "Funzioni intere minime nel primo compilatore TALE"
stato: Bozza
tipo: Standard
creata: 2026-08-01
aggiornata: 2026-08-01
autori:
  - Giacomo Picchiarelli
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0002
  - 0003
  - 0004
  - 0005
  - 0013
grado: G2
---

# PNT-0318 — Funzioni intere minime nel primo compilatore TALE

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0318 |
| Titolo | Funzioni intere minime nel primo compilatore TALE |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-08-01 |
| Aggiornata | 2026-08-01 |
| Discussione | — |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0002, PNT-0003, PNT-0004, PNT-0005, PNT-0013 |
| Grado | G2 |
| Stato attuativo | Candidato completo in Seed: frontend, TALE-0, semantica, AArch64, TALO e Mach-O eseguiti sulla Seed VM; la proposta resta Bozza |

## 2. Abstract

La proposta definisce il primo sottoinsieme completo di procedure intere nel
compilatore TALE: firme esplicite, parametri, chiamate come espressioni e
restituzione. Il sottoinsieme attraversa TALE, TALE-0, AArch64, TALO e Mach-O,
senza estendere quantitativamente la famiglia F3 e senza dichiarare chiusa la
forma generale delle funzioni aperta in PNT-0001 §50.5.

## 3. Motivazione

### 3.1 Problema

Il profilo F2–F3km calcola un solo periodo di modulo e cresce soprattutto lungo
numero di binding e operandi. Non può esprimere astrazione, passaggio di valori,
riuso o trasferimento di controllo fra corpi dichiarati.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Firme, risoluzione, tipizzazione, chiamata, ritorno, convenzione binaria,
simboli e collegamento sono contratti osservabili della lingua e della catena.
Richiedono pertanto una PNT Standard; codice e vettori da soli non fanno norma.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Continuare con 75 operandi | Non introduce una classe nuova di programmi |
| Usare la parola `funzione` | PNT-0006 ha già normato `procedura` e vietato il sinonimo nel Seed; divergere ora non è giustificato |
| Sostituire la chiamata con il valore calcolato | Elimina la proprietà da verificare ed è vietato come prova della catena |
| Adottare subito l'ABI completa di piattaforma | Superiore al fabbisogno e prematuro per PNT-0001 §50.19 |
| Profilo minimo, esplicito ed estendibile | Soluzione proposta |

## 5. Specifica / soluzione

### 5.1 Terminologia e ambito

Una **procedura** associa un elenco ordinato di parametri a un corpo e a un
tipo restituito. Una **chiamata** applica una procedura a un elenco ordinato di
argomenti. Il profilo iniziale ammette soltanto `Intero`, procedure pure, un
corpo costituito da una restituzione e le espressioni letterale, parametro,
somma e chiamata. Non esistono conversioni implicite.

### 5.2 Sintassi concreta

```text
Modulo       ::= Procedura { Procedura }
Procedura    ::= 'procedura' Identificatore '(' [ Parametri ] ')'
                 'restituisce' 'Intero' '.' Corpo
Parametri    ::= Parametro { ',' Parametro }
Parametro    ::= Identificatore ':' 'Intero'
Corpo        ::= 'restituisce' Espressione '.'
Espressione  ::= Primaria { 'più' Primaria }
Primaria     ::= Letterale | Identificatore | Chiamata
Chiamata     ::= Identificatore '(' [ Argomenti ] ')'
Argomenti    ::= Espressione { ',' Espressione }
```

Identificatori e letterali seguono il profilo aritmetico vigente. `.` chiude
intestazione e restituzione; non introduce `fine` e l'indentazione non è
semantica. La grammatica è LL(1), salvo l'unico sguardo dopo identificatore
che distingue parametro da chiamata compatta, coerente con PNT-0001 §14.3–14.4.

### 5.3 Sintassi astratta e TALE-0

```text
Modulo(procedure: Elenco[Procedura])
Procedura(nome, parametri: Elenco[Parametro], risultato: Tipo, corpo)
Parametro(nome, tipo)
Restituzione(espressione)
Espressione = LetteraleIntero | RiferimentoParametro | Somma | Chiamata
Chiamata(destinazione: RiferimentoProcedura, argomenti: Elenco[Espressione])
```

La serializzazione canonica candidata `TALE-0-funzioni-v1` è binaria,
deterministica e indipendente dalla lingua naturale. Inizia con `T0F1`, il
numero `u16le` di procedure, la dimensione `u16le` della tabella UTF-8 di
provenienza, la tabella stessa e una sequenza di record autodelimitati. Ogni
record conserva nome e parametri come intervalli `u16le` in tale tabella e il
corpo come forma postfix tipizzata:

| Tag | Forma | Operandi serializzati |
| --- | --- | --- |
| `1` | procedura | dimensione, nome, arità, parametri, corpo, `14`, `2` |
| `10` | letterale `Intero` | valore `u16le` |
| `11` | parametro risolto | indice nella firma |
| `12` | chiamata risolta | nome sorgente e arità |
| `13` | somma `Intero` | nessuno; consuma due forme precedenti |
| `14` | restituzione | chiusura del corpo |

Il pacchetto è quindi autosufficiente: il backend riceve soltanto la TALE-0,
non il sorgente separato. La tabella conserva grafie e posizioni, mentre la
semantica è interamente nei record tipizzati e non viene ricostruita dal testo.
La proiezione JSON a chiavi ordinate usata dall'oracolo è informativa e deve
decodificare nello stesso albero. I riferimenti sono risolti e tipizzati prima
dell'abbassamento; la provenienza UTF-8 non funge da RI.

### 5.4 Formazione, nomi e tipizzazione

1. I nomi di procedura sono unici nel modulo.
2. I nomi dei parametri sono unici nella relativa procedura.
3. Esiste esattamente una `principale`, senza parametri e con risultato
   `Intero`.
4. Ogni procedura possiede una restituzione su tutti i percorsi; nel profilo a
   un solo periodo ciò equivale alla presenza del corpo prescritto.
5. Un nome primario risolve soltanto un parametro della procedura corrente.
6. Il nome di una chiamata risolve una procedura del modulo, indipendentemente
   dall'ordine testuale delle definizioni.
7. Numero e tipi degli argomenti coincidono con la firma. Ogni espressione e
   ogni restituzione hanno tipo `Intero`.

### 5.5 Semantica dinamica

Gli argomenti sono valutati da sinistra a destra. I valori sono associati ai
parametri nello stesso ordine. Il corpo viene valutato in un nuovo quadro di
attivazione; `restituisce` termina il quadro e trasferisce il valore al
chiamante. Una chiamata è un'espressione e il valore restituito può essere
argomento o operando. `più` è sinistra-associativo. Il valore finale di
`principale` diventa lo stato di uscita e deve appartenere a `0…255`.

### 5.6 Abbassamento e convenzione AArch64 candidata

La convenzione interna iniziale, compatibile con AAPCS64 nel tratto usato, è:

- argomenti interi 0…1 in `X0`…`X1`; il profilo attuativo iniziale limita
  l'emissione a due parametri, pur lasciando la grammatica parametrica;
- risultato in `X0`;
- `BL` salva l'indirizzo di ritorno in `X30`; `RET` lo usa;
- `X19` e `X20` preservano i parametri attraverso chiamate annidate;
- una procedura non foglia salva `X29`, `X30`, `X19` e `X20`;
- la pila resta allineata a 16 byte a ogni confine di chiamata;
- i temporanei d'espressione possono occupare celle da 16 byte;
- `principale` è chiamata da `_inizio`; al ritorno `_inizio` invoca
  `SYS_exit` con il valore già presente in `X0`.

Procedure con più di due parametri sono ben formate a livello sintattico ma
ricevono `TALE-E-TALEC-ABI-001` nel profilo AArch64 iniziale. Estendere il
limite richiede regola ABI esplicita, non una serie di PNT numeriche.

### 5.7 TALO e collegamento

TALO contiene una sezione `CODICE`, una `SIMBOLI` e una `STRINGHE`. `_inizio`
e ogni procedura sono simboli globali di tipo funzione con valore pari
all'offset nella sezione codice. Le chiamate interne possono essere risolte
deterministicamente dal produttore quando tutte le definizioni sono nello
stesso modulo; in tal caso non resta una rilocazione. Una chiamata non risolta
richiede `AARCH64_CALL26` secondo PNT-0002. `taleld` colloca il codice senza
alterarne l'ordine, usa `_inizio` come punto di ingresso e produce Mach-O
secondo PNT-0004.

### 5.8 Diagnostica minima

| Codice | Condizione |
| --- | --- |
| `TALE-E-TALEC-LESSICO-FUNZIONE-001` | carattere o parola fuori lessico |
| `TALE-E-TALEC-SINTASSI-FUNZIONE-001` | firma, chiamata o corpo incompleti |
| `TALE-E-TALEC-NOME-001` | procedura chiamata non dichiarata |
| `TALE-E-TALEC-NOME-002` | procedura duplicata |
| `TALE-E-TALEC-NOME-003` | parametro duplicato |
| `TALE-E-TALEC-NOME-004` | parametro usato ma non dichiarato |
| `TALE-E-TALEC-TIPO-ARGOMENTI-001` | arità errata |
| `TALE-E-TALEC-TIPO-ARGOMENTI-002` | tipo di parametro o argomento errato |
| `TALE-E-TALEC-TIPO-RISULTATO-001` | tipo restituito incompatibile |
| `TALE-E-TALEC-FLUSSO-001` | restituzione mancante |
| `TALE-E-TALEC-INGRESSO-001/002/003` | principale assente, con firma non valida o duplicata |
| `TALE-E-TALEC-ABI-001` | firma oltre il profilo macchina corrente |
| `TALE-E-TALEC-SEMANTICA-FUNZIONE-001` | risultato di `principale` fuori `0…255` |
| `TALE-E-TALEC-SEMANTICA-FUNZIONE-002` | ricorsione fuori dal profilo iniziale |

Ogni diagnosi include riga e colonna del token determinante e non dipende da
eccezioni o messaggi dell'ambiente ospite.

## 6. Proprietà

### 6.1 Proprietà garantite

Se Accettata e attuata, la proposta rende osservabili definizione, chiamata e
ritorno tipati; conserva ordine degli argomenti, determinismo, chiamate reali
`BL`/`RET`, simboli TALO e un eseguibile senza ambiente di esecuzione.

### 6.2 Proprietà non garantite

Non definisce variabili locali, mutabilità, selezione, iterazione, ricorsione
(che riceve diagnostica esplicita),
funzioni come valori, procedure senza risultato, sovraccarico, moduli esterni,
tipi diversi da `Intero`, overflow generale o ABI oltre due argomenti.

I limiti attuativi candidati sono motivati da codifiche verificabili, non da
profili numerici adiacenti: sorgente massimo 65.535 byte per gli intervalli
`u16le` della TALE-0; letterali `0…65.535` per `MOVZ`; massimo due parametri
per la convenzione `X0`/`X1`; codice massimo 12.288 byte per la pagina `__TEXT`
del Mach-O minimo. Il numero di procedure non ha un tetto distinto: è limitato
soltanto dalle dimensioni precedenti e dal `FILE_CAP` seedbc.

## 7. Verifica

Sono obbligatori i sette vettori positivi in `vettori/funzioni/`, compreso
`somma-42.tale`, e i sedici negativi elencati nel relativo `manifesto.yml`. La prova
deve controllare: RI byte-identica su due emissioni; presenza di `BL` e `RET`;
simboli `_inizio`, `principale` e procedure; TALO valido; Mach-O pre-firma
deterministico; esecuzione Apple Silicon con stato 42; regressione F2–F3km.

Tracciabilità candidata: PNT ↔ `docs/normativa/vettori/funzioni/` ↔ frontend
prodotto `src/seed/talec-funzioni-frontend.seed` ↔ backend/linker prodotto
`src/seed/talec-funzioni.seed`. `strumenti/verifica-funzioni-tale.py` resta un
oracolo distinto. `talec-funzioni-e2e.seedbc.bin` attraversa sulla VM macchina
sorgente → TALE-0 → AArch64/TALO → Mach-O; il corpus host confronta tutti i
sette alberi con l'oracolo ed esegue i sette Mach-O. L'attuazione non modifica
lo stato normativo di Bozza.

Comandi riproducibili:

```bash
make verifica-funzioni-tale
make verifica-talec-seedbc
make prova-talec-funzioni-vm
make verifica-onda-f-host
```

Il primo confronta i sette alberi TALE-0 Seed con l'oracolo, verifica le
sedici diagnostiche e, su Apple Silicon, esegue i sette Mach-O. Il secondo
rigenera senza scrivere i seedbc e li confronta byte per byte. Il terzo
attraversa la VM macchina con il seedbc E2E e verifica l'uscita 42. Il quarto
prova l'assenza di regressioni F2–F3km.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Confondere Bozza e canone | Stato ripetuto in indice, metadati e documentazione |
| Costante 42 mascherata | Vettori diversi, ispezione `BL`/`RET`, valori ricavati dal sorgente |
| Perdita del link register | Prologo/epilogo e chiamate annidate obbligatorie |
| ABI temporanea interpretata come generale | Limite e codice diagnostico espliciti |
| Oracolo Python scambiato per prodotto | Dicitura e prova Seed/VM distinte |

### 8.1 Gate PNT-0013 e autorità dell'incarico

PNT-0013 §5.6.3 normalmente subordina il codice di un nuovo sottoinsieme a
una PNT figlia Accettata. L'incarico corrente, di autorità superiore secondo
`AGENTS.md` §2, richiede esplicitamente sia l'attuazione completa sia il
mantenimento della proposta in Bozza. La decisione conservativa è isolare il
candidato nei moduli e target `*-funzioni*`, senza modificare `talec.seed`, i
target F2–F3km o il canone Accettato. Integrazione nel compilatore vigente e
promozione normativa restano soggette al processo PNT; le prove del candidato
non costituiscono accettazione di fatto.

## 9. Evoluzione e compatibilità

F2–F3km restano validi e invariati. La proposta non dipende dalle Bozze
PNT-0316/0317. Il passo qualitativo successivo raccomandato è **variabili
locali**, che riusa quadro di attivazione, nomi e tipi senza richiedere subito
flusso di controllo generale.

## 10. Profili

Profilo candidato del primo `talec` su AArch64/Mach-O. Non applicabile a
TALE-Seed come lingua di avvio né alle piattaforme non normate.

## 11. Domande aperte

1. Se l'accettazione debba elevare subito l'ABI da due a otto argomenti in
   registro oppure conservare il limite attuativo iniziale.
2. Se procedure pure senza risultato debbano usare un termine distinto in una
   proposta successiva.

## 12. Riferimenti

- PNT-0001 §§14–16, §§19, §§40–42, §§48–51
- PNT-0002, PNT-0003, PNT-0004, PNT-0005
- PNT-0013
- `src/bootstrap/SPEC-seed-vm.md` per il precedente interno Seed, distinto
  dalla convenzione nativa qui proposta
