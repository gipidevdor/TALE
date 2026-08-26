---
pnt: 0366
titolo: "Codifica binaria della RI generale v1"
stato: Bozza
tipo: Standard
creata: 2026-08-17
aggiornata: 2026-08-26
autori:
  - Giacomo Picchiarelli
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0364
grado: G2
---

# PNT-0366 — Codifica binaria della RI generale v1

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0366 |
| Titolo | Codifica binaria della RI generale v1 |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-17 / 2026-08-26 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0364 |
| Grado | G2 |
| Stato attuativo | Prodotto Seed separato fino ad AArch64/TALO, diagnostica TRG1, Mach-O pre-firma ed esecuzioni 55/120/42/24; prodotto, somma, chiamate composte, risultati di procedure distinte, riuso, ricomposizione, ventaglio condizionale e risultato d'errore interprocedurali PNT-0369…0392 inclusi |

## 2. Abstract

La proposta assegna la firma `RIG1` alla codifica binaria canonica di
`RI-generale-v1`. Il formato conserva procedure, blocchi, valori virtuali,
tipi, istruzioni e archi; non contiene JSON, sorgente, registri o dettagli di
piattaforma. RIM1 resta invariata.

## 3. Motivazione

La forma testuale di PNT-0364 rende osservabile l'architettura ma non è adatta
come confine prodotto Seed. `RIG1` fornisce un documento piccolo, saltabile e
validabile che un abbassatore TALE-0 può produrre e una parte posteriore può
consumare senza una libreria JSON.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Nessuna; codifica la RI già proposta |
| Proprietà del compilatore | Il confine TALE-0 → RI diventa serializzabile e confrontabile byte per byte |
| Avvicinamento a `talec` in TALE | Elimina la necessità di una rappresentazione ospitante fra parte anteriore e parte posteriore |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| JSON come formato prodotto | Richiede un sottosistema testuale non necessario; respinta |
| Estendere RIM1 | Cambierebbe un confine storico distinto; respinta |
| Riutilizzare `T0Z1` | Confonde significato risolto e calcolo a blocchi; respinta |
| Record binari tipizzati e dimensionati | Deterministici e validabili; proposta |

## 5. Specifica / soluzione

### 5.1 Intestazione e record

Gli interi sono senza segno e little-endian. Il documento contiene firma
`RIG1`, numero procedure `u16`, dimensione totale `u32` e record procedura.
Ogni record procedura usa etichetta `1` e dimensione totale `u32`; ogni record
blocco usa etichetta `2` e la stessa convenzione. Testi UTF-8 e nomi sono
preceduti da dimensione `u16`.

Il carico procedura contiene nome, categoria (`1` funzione, `2` procedura nel
profilo PNT-0372), arità `u8`, tipi
dei parametri, tipo risultato, quantità effetti e quantità blocchi `u16`.
Il profilo iniziale ammette soltanto `Intero`, dichiarazioni con effetti vuoti
e zero effetti osservabili.
Il carico blocco contiene nome, quantità istruzioni `u16` e istruzioni.

### 5.2 Tipi, riferimenti e destinazioni

`Intero` usa codice `1`; `Logico` usa codice `2`. Valori virtuali, indici di
procedura e indici di blocco sono `u16`. I nomi dei valori virtuali testuali
`%N` sono rappresentati dal solo `N`. Chiamate e salti usano indici nell'ordine
dei record, non nomi duplicati.

### 5.3 Istruzioni

| Codice | Istruzione | Carico successivo |
| ---: | --- | --- |
| 1 | parametro | destinazione `u16`, tipo `u8`, indice `u8` |
| 2 | costante | destinazione `u16`, tipo `u8`, valore `u16` |
| 3 | somma | destinazione, tipo, due operandi `u16` |
| 4 | sottrai | destinazione, tipo, due operandi `u16` |
| 5 | confronta_uguale | destinazione, tipo, due operandi `u16` |
| 6 | chiama | destinazione, tipo, procedura `u16`, arità `u8`, argomenti `u16` |
| 7 | salta | blocco `u16` |
| 8 | salta_se | condizione `u16`, blocchi vero e falso `u16` |
| 9 | restituisci | valore `u16` |
| 10 | moltiplica (profilo PNT-0367) | destinazione, tipo, due operandi `u16` |
| 11 | parametro_blocco (profilo PNT-0368) | destinazione `u16`, tipo `u8`, indice `u8` |
| 12 | salta_con (profilo PNT-0368) | blocco `u16`, arità `u8`, argomenti `u16` |
| 13 | forma_prodotto (profilo PNT-0369) | destinazione, tipo, due operandi `u16` |
| 14 | componente_prodotto (profilo PNT-0369) | destinazione, tipo, prodotto `u16`, indice `u8` |
| 15 | inietta_somma (profilo PNT-0370) | destinazione, tipo, lato `u8`, contenuto `u16` |
| 16 | salta_somma (profilo PNT-0370) | somma `u16`, blocchi sinistro e destro `u16` |

### 5.4 Canonicalità e validazione

Il documento deve essere consumato esattamente. Dimensioni, UTF-8, etichette,
codici, tipi e indici sono verificati prima della validazione semantica di
PNT-0364. Una decodifica valida ricodificata deve coincidere byte per byte.

### 5.5 Diagnostica TRG1

Un rifiuto della parte posteriore o del collegatore candidato produce una
diagnostica binaria `TRG1`, senza sostituire l'uscita di successo:

| Offset | Dimensione | Campo |
| ---: | ---: | --- |
| 0 | 4 | magia ASCII `TRG1` |
| 4 | 1 | stadio: `1` RIG1, `2` TALO |
| 5 | 1 | categoria: `1` forma, `2` semantica, `3` risorse |
| 6 | 2 | lunghezza `u16` del codice UTF-8 |
| 8 | variabile | codice diagnostico |
| successivo | 4 | offset `u32` nell'ingresso |

I codici iniziali sono `TALE-E-TALEC-RIG1-FORMATO-001`,
`TALE-E-TALEC-RIG1-SEMANTICA-001`, `TALE-E-TALEC-RIG1-RISORSE-001` e
`TALE-E-TALELD-TALO-FORMATO-001`. La prima diagnosi applicabile termina lo
stadio; nessun ingresso diagnosticato raggiunge l'emissione successiva.

## 6. Proprietà

Determinismo, riferimenti risolti, blocchi osservabili, indipendenza dalla
piattaforma, assenza del sorgente e separazione netta da TALE-0, RIM1 e seedbc.

## 7. Verifica

1. La RI di `fibonacci(10)` produce una `RIG1` di riferimento.
2. Decodifica e ricodifica coincidono byte per byte.
3. La RI decodificata supera il validatore PNT-0364 ed esegue con risultato 55.
4. Firma, troncamento, byte residui ed etichetta procedura corrotti sono rifiutati.
5. Il produttore Seed emette gli stessi 527 byte dell'oracolo, sia interpretato
   sia eseguito come seedbc sulla macchina Seed; sedici T0Z1 ostili sono rifiutate.
6. Il validatore Seed accetta il canone, rifiuta quattordici corruzioni di contenitore,
   firme, blocchi, istruzioni, tipi, valori virtuali e ingresso, ed è eseguito
   anche come seedbc sulla macchina Seed.
7. Sei casi strutturalmente validi ma semanticamente illeciti provano
   unicità dei nomi, arità delle chiamate, raggiungibilità dei blocchi e guardia
   della sottrazione ricorsiva.
8. La parte posteriore Seed consuma il canone validato e produce lo stesso TALO
   AArch64 da 871 byte dell'oracolo, sia interpretata sia eseguita come seedbc;
   quattro casi oltre il profilo di risorse sono rifiutati prima dell'emissione.
9. Il collegatore Seed separato consuma quel TALO, rifiuta cinque corruzioni e
   produce lo stesso Mach-O pre-firma da 20.480 byte dell'oracolo; il prodotto
   eseguito termina con stato 55.
10. Tutti i casi RIG1 strutturali, semantici e di risorse e i cinque TALO
    ostili producono `TRG1` con stadio, categoria, codice e posizione; due casi
    sono eseguiti anche come seedbc sulla macchina Seed.
11. Il profilo PNT-0367 produce una RIG1 da 253 byte e un TALO da 495 byte
    byte-identici all'oracolo; la macchina Seed collega ed esegue il Mach-O con
    risultato 120.
12. Il profilo PNT-0368 produce una RIG1 da 245 byte e un TALO da 478 byte;
    validatore, backend e collegatore Seed conservano il parametro di blocco e
    il Mach-O termina con risultato 42.
13. Il profilo PNT-0369 produce una RIG1 da 95 byte e un TALO da 316 byte;
    validatore, backend e collegatore Seed conservano le due componenti e il
    Mach-O termina con risultato 42.
14. Il profilo PNT-0370 produce una RIG1 da 305 byte e un TALO da 572 byte;
    entrambe le varianti attraversano l'analisi totale e il Mach-O termina con
    risultato 42.
15. Il profilo PNT-0371 riusa senza nuovi codici le istruzioni di prodotto: la
    RIG1 da 80 byte derivata dalla coppia sorgente produce un TALO da 292 byte
    e un Mach-O con risultato 42, byte-identici fra Seed e oracolo.
16. PNT-0372 produce la stessa RIG1 da 80 byte interamente nella parte
    anteriore Seed, conserva la categoria `procedura` nel round-trip e rifiuta
    ogni categoria fuori da `1…2`.
17. PNT-0373 risolve il prodotto nominato T0A1 nella stessa RIG1 da 80 byte;
    backend e collegatore Seed producono il TALO da 292 byte e il Mach-O con
    risultato 42.
18. PNT-0374 conserva il prodotto riusato in una RIG1 da 95 byte con una sola
    costruzione; backend e collegatore Seed producono il TALO da 316 byte e il
    Mach-O con risultato 42 senza nuovi codici RIG1.
19. PNT-0378 conserva due componenti calcolate nella RIG1 da 108 byte; il TALO
    da 340 byte e il Mach-O terminano con 42.
20. PNT-0379 elimina il legame intero in favore di un solo valore virtuale
    condiviso nelle due componenti; la RIG1 da 102 byte produce un TALO da 332
    byte e il Mach-O termina con 42.
21. PNT-0380 elimina due legami interi dipendenti in favore di due valori
    virtuali condivisi; la RIG1 da 110 byte produce un TALO da 348 byte e il
    Mach-O termina con 42.
22. PNT-0381 mantiene distinti parametro e legame locale, verifica l'arità
    della destinazione e produce RIG1 da 151 byte, TALO da 420 byte e Mach-O
    con risultato 42.
23. PNT-0382 mantiene distinte due posizioni parametriche, verifica la chiamata
    binaria e produce RIG1 da 159 byte, TALO da 436 byte e Mach-O con risultato
    42.
24. PNT-0383 conserva il risultato della chiamata binaria come argomento della
    chiamata unaria successiva e produce RIG1 da 231 byte, TALO da 559 byte e
    Mach-O con risultato 42.
25. PNT-0384 conserva il risultato della chiamata unaria in un solo valore
    virtuale, lo usa come entrambi gli operandi della somma e produce RIG1 da
    239 byte, TALO da 575 byte e Mach-O con risultato 42.
26. PNT-0385 conserva due risultati di chiamata unaria in valori virtuali
    distinti, li passa nell'ordine alla chiamata binaria e produce RIG1 da 240
    byte, TALO da 567 byte e Mach-O con risultato 42.
27. PNT-0386 assegna gli stessi risultati a due legami T0Z1 distinti, li elimina
    mantenendo i valori virtuali e produce la medesima RIG1 da 240 byte, TALO
    da 567 byte e Mach-O con risultato 42.
28. PNT-0387 mantiene distinti due produttori e produce RIG1 da 302 byte, TALO
    da 681 byte e Mach-O con risultato 42.
29. PNT-0388 riusa il valore virtuale del primo produttore come argomento del
    secondo e del consumatore finale; produce RIG1 da 294 byte, TALO da 671
    byte e Mach-O con risultato 42.
30. PNT-0389 riusa il valore virtuale del produttore presso due consumatori
    distinti e inoltra in ordine i loro risultati al ricompositore; produce
    RIG1 da 365 byte, TALO da 793 byte e Mach-O con risultato 42.
31. PNT-0390 conserva l'indice dello stesso parametro formale in due blocchi
    esclusivi, esegue una sola chiamata consumatrice e riunisce il risultato;
    produce RIG1 da 438 byte, TALO da 816 byte e Mach-O con risultato 42. La
    testata dell'alternativa viene validata prima dell'abbassamento.

## 8. Rischi e interazioni

Produttore e validatore Seed del profilo iniziale sono attuati: oltre alla
struttura verificano firme di chiamata, unicità dei nomi, raggiungibilità del
grafo e sottrazione ricorsiva guardata. Anche la parte posteriore RIG1 è
attuata nel prodotto Seed e seleziona AArch64 soltanto dopo tali verifiche. Il
collegamento TALO → Mach-O è attuato come ulteriore stadio Seed separato della
catena. Questa attuazione non sostituisce RIM1 e non rende PNT-0364 o questa
proposta Accettate.

## 9. Evoluzione e compatibilità

Nuove istruzioni possono usare codici liberi in una nuova versione o in un
profilo compatibile formalmente definito. Estensioni diagnostiche aggiungono
codici senza cambiare i codici esistenti; provenienza autenticata o nuove
classi semantiche richiedono un incremento separato.

## 10. Profili

Profilo funzionale puro di PNT-0364: tipi `Intero`, `Logico` e, nel profilo
PNT-0369…0392, `Prodotto[Intero,Intero]` e `Somma[Intero,Intero]` locali o,
nel profilo chiuso PNT-0392, restituiti fra funzioni; indici `u16`,
costanti `u16`, nessun effetto e consumo esatto del documento. Il consumatore
Seed iniziale accetta documenti fino a 65.535 byte, al massimo sedici valori
virtuali per procedura e nomi di procedura privi di NUL e diversi da `_inizio`.

## 11. Domande aperte

1. Provenienza diagnostica autenticata e separata.
2. Più parametri di blocco e copie parallele oltre il profilo PNT-0368.
3. Evoluzione del contratto di risorse oltre il profilo iniziale attuato.

## 12. Riferimenti

PNT-0001 §50.5; PNT-0364 e PNT-0369…0392 (Bozze); `docs/agentic/policy-evidenze.md`.
