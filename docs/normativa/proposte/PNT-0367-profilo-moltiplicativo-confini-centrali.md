---
pnt: 0367
titolo: "Profilo moltiplicativo dei confini centrali"
stato: Bozza
tipo: Standard
creata: 2026-08-17
aggiornata: 2026-08-17
autori:
  - Giacomo Picchiarelli
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0021
  - 0360
  - 0364
  - 0365
  - 0366
grado: G2
---

# PNT-0367 — Profilo moltiplicativo dei confini centrali

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0367 |
| Titolo | Profilo moltiplicativo dei confini centrali |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-17 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0021, PNT-0360, PNT-0364, PNT-0365, PNT-0366 |
| Grado | G2 |
| Stato attuativo | Candidato completo nel prodotto Seed: sorgente → T0Z1 → RIG1 → MUL AArch64/TALO → Mach-O, fattoriale(5) = 120 |

## 2. Abstract

La proposta porta l'operatore canonico `per`, già Accettato nel profilo
ristretto di PNT-0021, attraverso i nuovi confini centrali. Il prodotto può
comporre parametri, applicazioni e altre espressioni del calcolo funzionale
disciplinato. `T0Z1` lo conserva come operatore semantico, la RI generale come
istruzione tipata e `RIG1` come estensione compatibile esplicitamente profilata.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Riduzioni ricorsive moltiplicative, incluso il fattoriale disciplinato |
| Proprietà del compilatore | Selezione di un'operazione aritmetica non additiva attraverso due confini binari validati |
| Avvicinamento a `talec` in TALE | Dimostra che l'abbassatore e il backend Seed dipendono dall'operatore d'ingresso, non da un catalogo additivo chiuso |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Simulare il prodotto con somme | Perde l'operatore sorgente e non prova la selezione `MUL`; respinta |
| Aggiungere il solo `MUL` al backend | Lascia interrotti TALE-0 e RI; respinta |
| Cambiare immediatamente firma a T0Z2/RIG2 | Non cambia campi esistenti e PNT-0366 ammette un profilo compatibile formalmente definito; differita |
| Profilo compatibile con codici liberi | Conserva i documenti precedenti byte per byte; proposta |

## 5. Specifica / soluzione

### 5.1 Semantica e dominio verificato

`a per b` richiede due `Intero` e produce un `Intero`. Il candidato copre le
esecuzioni nelle quali ogni risultato aritmetico resta nel dominio centrale
iniziale `0…65.535`. Il vettore normativo usa soltanto valori `0…120`; nessuna
semantica di traboccamento viene introdotta.
Gli ingressi fuori da questo dominio non sono attestati da questa Bozza.

### 5.2 TALE-0 semantica e T0Z1

La forma centrale usa `operazione/prodotto` con due operandi `Intero`. Nel
record T0Z1 di etichetta `13`, il codice operatore `3` identifica il prodotto;
quantità e dimensionamento degli operandi restano invariati.

### 5.3 RI generale e RIG1

`moltiplica` consuma due valori `Intero` definiti nello stesso blocco e produce
un nuovo `Intero`. In RIG1 usa il codice libero `10` e lo stesso carico binario
delle istruzioni `somma` e `sottrai`: destinazione `u16`, tipo `u8`, operando
sinistro `u16`, operando destro `u16`. I consumatori privi di questo profilo
continuano a rifiutare il codice sconosciuto.

### 5.4 Parte posteriore

Il backend AArch64 carica i due valori virtuali e seleziona `MUL X0, X1, X0`
(`0x9b007c20`). Costi, celle di quadro e conteggio dei valori includono
l'istruzione prima dell'emissione.

### 5.5 Vettore

[`fattoriale-5.tale`](../vettori/nucleo-semantico/fattoriale-5.tale) definisce
una funzione unaria con guardia `n uguale 0`, base `1` e ramo
`n per fattoriale(n meno 1)`. `principale` invoca `fattoriale(5)` e produce
`120`.

## 6. Proprietà

La sintassi resta quella italiana canonica; TALE-0 resta priva di blocchi;
RIG1 resta priva di dettagli macchina; RIM1 e seedbc non cambiano formato. Il
prodotto è tipato e validato prima della selezione macchina. Non sono definite
divisione, traboccamento o memoria nella RI generale. PNT-0368 propone i valori
fra blocchi come profilo distinto.

## 7. Verifica

1. Oracolo e prodotto Seed producono la stessa T0Z1 semantica.
2. Con l'abbassamento a unione di PNT-0368, oracolo e Seed producono la stessa
   RIG1 da 253 byte e lo stesso TALO da 495 byte.
3. Decodifica e ricodifica RIG1 coincidono byte per byte.
4. L'interprete RI calcola `120` e il codice contiene `0x9b007c20`.
5. Il backend e il collegatore eseguiti sulla macchina Seed producono il Mach-O atteso.
6. Il Mach-O firmato ad hoc termina con stato `120` su Apple Silicon.
7. I vettori Fibonacci e tutti i rifiuti strutturali, semantici e di risorse restano verdi.

## 8. Rischi e interazioni

Il codice `10` estende il profilo compatibile di RIG1 ma non rende PNT-0366
Accettata. Un futuro contratto generale degli interi dovrà chiudere
traboccamento e rappresentazione; questa Bozza non usa l'esito di processo per
attestare valori maggiori di 255.

## 9. Evoluzione e compatibilità

Le RIG1 precedenti non cambiano. Una modifica ai campi esistenti o alla
semantica dei codici 1…10 richiede una nuova firma. Ulteriori operatori
richiedono un profilo formalmente definito oppure una nuova versione.

## 10. Profili

Profilo funzionale puro e disciplinato delle PNT 0360–0366, con prodotto su
`Intero`, costanti sorgente `u16`, esecuzioni verificate entro `u16`, massimo
otto parametri e sedici valori virtuali per procedura nel backend candidato.

## 11. Domande aperte

1. Contratto generale di traboccamento per `Intero` oltre i profili chiusi.
2. Analisi statica di intervallo per prodotti dipendenti da ingressi esterni.
3. Generalizzazione dei parametri di blocco oltre PNT-0368.

## 12. Riferimenti

PNT-0001; PNT-0021 (Accettata); PNT-0360, PNT-0364, PNT-0365 e PNT-0366
(Bozze); `docs/agentic/policy-evidenze.md`.
