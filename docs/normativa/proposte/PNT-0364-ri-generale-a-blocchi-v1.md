---
pnt: 0364
titolo: "RI generale a blocchi v1"
stato: Bozza
tipo: Standard
creata: 2026-08-16
aggiornata: 2026-08-16
autori:
  - Giacomo Picchiarelli
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0003
  - 0350
  - 0361
  - 0363
grado: G2
---

# PNT-0364 — RI generale a blocchi v1

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0364 |
| Titolo | RI generale a blocchi v1 |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-16 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0003, PNT-0350, PNT-0361, PNT-0363 |
| Grado | G2 |
| Stato attuativo | Oracolo completo per funzioni intere pure e Fibonacci; prodotto Seed assente |

## 2. Abstract

La proposta introduce `RI-generale-v1`, una rappresentazione del calcolo
eseguibile distinta da TALE-0, da RIM1 e dalla piattaforma. È organizzata in
procedure, blocchi, valori virtuali tipati e istruzioni. Il profilo iniziale
comprende parametro, costante, somma, sottrazione controllata, confronto di
uguaglianza, chiamata, salto, salto condizionato e restituzione.

## 3. Motivazione

RIM1 è un confine binario reale e utile, ma conserva record postfix dei dieci
profili verticali. Non va riscritto né rinominato. Una RI a blocchi consente
invece di rappresentare controllo generale e di rendere il retro-end funzione
dei dati d'ingresso, non di una disposizione precostituita.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Calcoli interi puri con blocchi, alternative e ricorsione disciplinata |
| Proprietà del compilatore | TALE-0 → RI e RI → AArch64 sono stadi distinti e osservabili |
| Avvicinamento a `talec` in TALE | Offre un formato piccolo producibile dalla futura parte anteriore e consumabile dalla parte posteriore |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Trasformare seedbc nella RI | Confonde macchina di fondazione e programma compilato; respinta |
| Estendere RIM1 in luogo | Ne cambierebbe ruolo e validatore; respinta |
| Adottare una RI esterna | Introduce dipendenza vietata e semantica estranea; respinta |
| Piccola RI a blocchi propria | Separa il calcolo con un contratto verificabile; proposta |

## 5. Specifica / soluzione

### 5.1 Struttura

Il documento dichiara `formato: RI-generale-v1` e un elenco ordinato di
procedure. Ogni procedura contiene categoria, firma, effetti, blocchi e un
blocco iniziale chiamato `ingresso`. Ogni blocco termina con salto, salto
condizionato o restituzione.

### 5.2 Valori virtuali

Ogni istruzione produttiva definisce una sola volta un valore virtuale tipato
nel blocco. Un uso deve seguire la definizione nello stesso blocco nel profilo
iniziale. I parametri possono essere materializzati in più blocchi senza
condividere disposizione o registro.

### 5.3 Istruzioni iniziali

| Istruzione | Contratto |
| --- | --- |
| parametro | produce il parametro tipato per indice |
| costante | produce un `Intero` nel dominio |
| somma / sottrai | consumano due `Intero`, producono `Intero` |
| confronta_uguale | consuma due `Intero`, produce `Logico` |
| chiama | consuma gli argomenti della firma, produce il risultato |
| salta | trasferisce il controllo a un blocco esistente |
| salta_se | consuma `Logico` e sceglie uno di due blocchi |
| restituisci | consuma il valore del tipo restituito |

La sottrazione del profilo ricorsivo è ammessa nel blocco falso dominato dal
confronto del parametro con zero e soltanto nella forma `n meno 1`.

### 5.4 Validazione

Prima della generazione il consumatore verifica formato, firme, nomi univoci,
tipi, definizioni prima dell'uso, chiamate, terminali, destinazioni degli archi,
raggiungibilità, assenza di effetti nel profilo puro e prova della sottrazione.
Una forma illecita non raggiunge la selezione delle istruzioni.

### 5.5 Parte posteriore candidata

Il generatore AArch64 assegna i valori virtuali a celle del quadro soltanto
dopo la validazione. Gli argomenti e i risultati usano il profilo ABI iniziale;
`SUB`, confronto, salti, `BL` e `RET` sono istruzioni reali. Le etichette dei
blocchi e le chiamate vengono risolte dai dati della RI. La parte posteriore
candidata materializza fino a otto parametri per procedura in celle private del
quadro prima di eseguire i blocchi.

## 6. Proprietà

Controllo di flusso osservabile, nessun dettaglio AArch64 nella RI, generazione
guidata dall'ingresso, determinismo e validazione prima dell'emissione. Non
sono ancora presenti memoria, più risultati, valori fra blocchi, unioni di
flusso, moltiplicazione o codifica binaria.

## 7. Verifica

1. `fibonacci(10)` attraversa TALE-0, RI, AArch64, TALO e Mach-O e restituisce 55.
2. La RI interpretata e il binario nativo coincidono.
3. Due costruzioni dei due confini sono byte-identiche.
4. AArch64 contiene `SUB`, salti, chiamate all'indietro e `RET` reali.
5. Cinque corruzioni coprono formato, operazione, uso, arco ed effetto.
6. Il TALO è validato prima del collegamento.

## 8. Rischi e interazioni

RIM1 resta il confine candidato del prodotto Seed corrente; `RI-generale-v1`
non lo sostituisce finché manca una migrazione normativa e di prodotto. La
codifica testuale è evidenza dell'oracolo, non formato definitivo.

## 9. Evoluzione e compatibilità

Il prossimo incremento aggiunge valori fra blocchi o parametri di blocco,
moltiplicazione e diagnostica strutturata, poi trasferisce validatore e parte
posteriore nel prodotto Seed senza estendere il linguaggio di fondazione.

## 10. Profili

Profilo funzionale intero puro, chiuso e limitato a otto parametri e sedici
valori virtuali per procedura nella parte posteriore candidata.

## 11. Domande aperte

1. Codifica binaria, versione e provenienza.
2. Valori di unione fra predecessori senza imporre subito forma SSA.
3. Contratto di risorse e profondità ricorsiva.

## 12. Riferimenti

PNT-0001 §§40, 50.5; PNT-0003; PNT-0350, PNT-0360, PNT-0361 e PNT-0363
(Bozze); `docs/agentic/policy-evidenze.md`.
