---
pnt: 0364
titolo: "RI generale a blocchi v1"
stato: Bozza
tipo: Standard
creata: 2026-08-16
aggiornata: 2026-08-26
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
| Creata / aggiornata | 2026-08-16 / 2026-08-26 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0003, PNT-0350, PNT-0361, PNT-0363 |
| Grado | G2 |
| Stato attuativo | Oracolo e prodotto Seed separato completi fino a diagnostica TRG1, Mach-O pre-firma ed esecuzione Fibonacci 55 / fattoriale 120 / risultati 42 e 24 |

## 2. Abstract

La proposta introduce `RI-generale-v1`, una rappresentazione del calcolo
eseguibile distinta da TALE-0, da RIM1 e dalla piattaforma. È organizzata in
procedure, blocchi, valori virtuali tipati e istruzioni. Il profilo iniziale
comprende parametro, costante, somma, sottrazione controllata, prodotto nel
profilo PNT-0367, confronto di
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

Ogni istruzione produttiva definisce una sola volta nella procedura un valore
virtuale tipato. Un uso deve seguire la definizione nello stesso blocco; il profilo
PNT-0368 trasferisce un valore soltanto come argomento esplicito di un arco e
lo ridefinisce come parametro nel successore. I parametri di procedura possono
essere materializzati in più blocchi senza condividere disposizione o registro.

### 5.3 Istruzioni iniziali

| Istruzione | Contratto |
| --- | --- |
| parametro | produce il parametro tipato per indice |
| costante | produce un `Intero` nel dominio |
| somma / sottrai / moltiplica | consumano due `Intero`, producono `Intero` |
| confronta_uguale | consuma due `Intero`, produce `Logico` |
| chiama | consuma gli argomenti della firma, produce il risultato |
| salta | trasferisce il controllo a un blocco esistente |
| parametro_blocco / salta_con | profilo PNT-0368: definisce un ingresso di blocco / trasferisce argomenti tipati |
| forma_prodotto / componente_prodotto | profilo PNT-0369: costruisce una coppia intera locale / proietta una componente statica |
| inietta_somma / salta_somma | profilo PNT-0370: costruisce una variante / analizza esaustivamente i due casi |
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
sono ancora presenti memoria o più risultati. PNT-0366 propone la codifica
binaria separata, PNT-0367 il profilo moltiplicativo e PNT-0368 i parametri di
blocco compatibili.

## 7. Verifica

1. `fibonacci(10)` attraversa TALE-0, RI, AArch64, TALO e Mach-O e restituisce 55.
2. La RI interpretata e il binario nativo coincidono.
3. Due costruzioni dei due confini sono byte-identiche.
4. AArch64 contiene `SUB`, salti, chiamate all'indietro e `RET` reali.
5. Cinque corruzioni coprono formato, operazione, uso, arco ed effetto.
6. Il TALO è validato prima del collegamento.
7. La parte posteriore Seed produce un TALO da 871 byte identico all'oracolo,
   anche come seedbc, e rifiuta ingressi illeciti prima della selezione.
8. Il collegatore Seed separato produce un Mach-O pre-firma da 20.480 byte
   identico all'oracolo, rifiuta cinque TALO ostili e il risultato termina con 55.
9. I rifiuti RIG1 e TALO producono diagnostiche `TRG1` distinte per stadio,
   forma, semantica e risorse, con codice stabile e posizione nell'ingresso.
10. `fattoriale(5)` attraversa il prodotto Seed, seleziona `MUL` reale e
    termina con 120 nel Mach-O nativo.
11. Una selezione converge su un parametro di blocco, attraversa il prodotto
    Seed e termina con 42 nel Mach-O nativo.
12. Una coppia letterale sorgente con indice statico attraversa la TALE-0
    centrale e viene specializzata da PNT-0371 nel prodotto locale della RI;
    validatore, backend e collegatore Seed terminano con 42.

## 8. Rischi e interazioni

RIM1 resta il confine dei profili storici del prodotto Seed; `RI-generale-v1`
non lo sostituisce finché manca una migrazione normativa e di prodotto. La
codifica testuale è evidenza dell'oracolo; il produttore Seed di PNT-0366
emette e valida `RIG1`, incluse firme di chiamata, nomi, raggiungibilità e prova
della sottrazione. La parte posteriore Seed consuma lo stesso documento e
produce AArch64/TALO; un prodotto Seed distinto valida il TALO e collega il
Mach-O pre-firma.

## 9. Evoluzione e compatibilità

Le diagnostiche dei confini RIG1 e TALO sono strutturate da PNT-0366. PNT-0368
propone valori fra blocchi e parametri di blocco; PNT-0371 collega il prodotto
locale al sottoinsieme sorgente statico; PNT-0372 conserva inoltre la categoria
di procedura senza effetti. PNT-0378 conserva componenti calcolate nel prodotto,
PNT-0379 ne condivide un valore scalare già risolto, PNT-0380 compone due
valori scalari dipendenti, PNT-0381 mantiene distinti parametro e legame locale
e PNT-0382 distingue due posizioni parametriche attraverso una chiamata
binaria. PNT-0383 inoltra il risultato della chiamata binaria a una seconda
chiamata unaria; PNT-0384 conserva il risultato composto in un legame locale e
lo riusa due volte senza duplicare le chiamate; PNT-0385 conserva due risultati
unari distinti come argomenti ordinati della chiamata binaria esterna;
PNT-0386 elimina due legami distinti soltanto dopo aver associato a ciascuno il
relativo valore virtuale; PNT-0387 conserva produttori distinti e PNT-0388 usa
il valore virtuale del primo risultato in due chiamate successive; PNT-0389 lo
inoltra a due consumatori distinti e ricompone i valori virtuali derivati;
PNT-0390 usa invece due blocchi esclusivi che leggono lo stesso parametro
formale e confluiscono in un parametro di unione; PNT-0391 ne conserva la RI
invariata rimuovendo T0K1 dal solo confine anteriore osservabile; PNT-0392 usa
la somma binaria come risultato di funzione, la conserva fra chiamate e la
analizza totalmente in due blocchi con parametro. La
provenienza autenticata resta un'estensione
successiva.

## 10. Profili

Profilo intero puro, chiuso e limitato a otto parametri e sedici valori virtuali
per dichiarazione nella parte posteriore candidata. PNT-0372 ammette funzioni e
procedure soltanto con effetti vuoti.

## 11. Domande aperte

1. Provenienza diagnostica associata alla codifica binaria.
2. Generalizzazione dei parametri di blocco oltre il profilo unitario PNT-0368.
3. Contratto di risorse e profondità ricorsiva.

## 12. Riferimenti

PNT-0001 §§40, 50.5; PNT-0003; PNT-0350, PNT-0360, PNT-0361, PNT-0363,
PNT-0366…0392
(Bozze); `docs/agentic/policy-evidenze.md`.
