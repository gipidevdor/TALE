---
pnt: 0387
titolo: "Due procedure produttrici distinte"
stato: Bozza
tipo: Standard
creata: 2026-08-25
aggiornata: 2026-08-25
autori:
  - Giacomo Picchiarelli
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0318
  - 0319
  - 0324
  - 0365
  - 0366
  - 0369
  - 0386
grado: G2
---

# PNT-0387 — Due procedure produttrici distinte

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0387 |
| Titolo | Due procedure produttrici distinte |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-25 / 2026-08-25 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0318, PNT-0319, PNT-0324, PNT-0365, PNT-0366, PNT-0369, PNT-0386 |
| Grado | G2 |
| Stato attuativo | Candidato attuato e provato dal sorgente al Mach-O nativo sulla macchina Seed; la verifica completa è registrata in §7 |

## 2. Abstract

La proposta estende il percorso diretto candidato di PNT-0386 permettendo ai
due legami immutabili di `principale` di essere inizializzati da due procedure
unarie distinte. Le procedure, i corpi e le destinazioni delle chiamate
rimangono separati in T0Z1 e RIG1 fino al consumo binario ordinato.

La capacità riusa codifiche, istruzioni e ABI esistenti. Non vengono aggiunti
tag, tipi, formati, rilocazioni o regole di chiamata.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Procedure che combinano risultati provenienti da trasformazioni diverse |
| Proprietà del compilatore | Due identità procedurali, due corpi e due destinazioni di chiamata restano distinti attraverso i confini centrali |
| Avvicinamento a `talec` in TALE | Uno stadio può combinare risultati prodotti da passaggi diversi, come analisi e risoluzione oppure nodo e contesto |

PNT-0386 distingue valori e legami, ma usa lo stesso produttore due volte. Il
nuovo profilo rende osservabili l'alias fra procedure, la perdita di un record,
lo scambio delle destinazioni e l'associazione del risultato al legame errato.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Usare due chiamate alla stessa procedura | Già coperto da PNT-0386; non prova la provenienza procedurale |
| Distinguere soltanto i nomi mantenendo corpi equivalenti | Non rende osservabile lo scambio delle destinazioni nel vettore canonico; respinta |
| Aggiungere un identificatore di provenienza al formato | Non necessario: l'indice di procedura T0Z1/RIG1 è già sufficiente; respinta |
| Riutilizzare record e chiamate esistenti | Conserva compatibilità e rende verificabile il varco minimo; proposta |

## 5. Specifica / soluzione

### 5.1 Profilo sorgente

Il documento contiene esattamente quattro procedure, nell'ordine seguente:

1. la procedura binaria senza effetti del profilo PNT-0382;
2. una prima procedura unaria pura `Intero → Intero`;
3. una seconda procedura unaria pura `Intero → Intero`, con nome distinto;
4. `principale`, nullaria e con risultato `Intero`.

`principale` dichiara esattamente due legami immutabili `Intero`. Il primo è
inizializzato da una chiamata alla prima procedura unaria con un letterale
`Intero`; il secondo da una chiamata alla seconda procedura unaria con un altro
letterale. La chiamata finale passa i due legami, nello stesso ordine, alla
procedura binaria.

Non sono ammessi produttori duplicati, alias fra le due destinazioni, ordine
invertito, un solo produttore, un terzo legame, inizializzatori non letterali,
una quinta procedura, arità diverse, ricorsione, effetti o profondità di
chiamata maggiore di due.

### 5.2 Semantica

La prima chiamata viene valutata una volta e il risultato inizializza il legame
zero. La seconda chiamata, diretta a una procedura diversa, viene quindi
valutata una volta e inizializza il legame uno. La chiamata binaria legge i due
legami nello stesso ordine.

Nel vettore canonico `incrementa(9)` produce 10 e `raddoppia(11)` produce 22;
`calcola(10, 22)` restituisce 42. L'inversione degli argomenti finali produce
54, mentre l'alias della seconda destinazione su `incrementa` produce 32.

### 5.3 Confini centrali

La T0Z1 contiene quattro record di procedura. Le chiamate inizializzatrici
puntano rispettivamente agli indici uno e due; i due legami usano gli indici
locali zero e uno. L'abbassamento RIG1 mantiene i due record unari e genera due
istruzioni di chiamata con destinazioni distinte, seguite dalla chiamata
binaria con i valori virtuali prodotti.

### 5.4 Compatibilità

TALE-Seed, T0Z1, RIG1, TALO, Mach-O e la convenzione di chiamata esistente non
cambiano. L'ingresso dedicato è isolato dal generatore condiviso, quindi i
prodotti transitori PNT-0381…0386 restano binariamente invariati.

## 6. Proprietà

### 6.1 Proprietà garantite

- determinismo byte per byte degli artefatti prodotti;
- due procedure unarie con nomi, record e corpi distinti;
- destinazioni di chiamata T0Z1/RIG1 rispettivamente uno e due;
- valutazione da sinistra a destra, una sola volta per produttore;
- indici locali zero e uno e valori virtuali distinti;
- verifica di nomi, tipi, arità e quantità prima dell'abbassamento;
- conservazione dell'ordine fino all'ABI e al risultato nativo;
- rifiuto totale delle forme sintatticamente valide ma fuori profilo.

### 6.2 Proprietà non garantite

La proposta non definisce provenienza autenticata nelle diagnostiche, più di
due produttori, riuso multiplo dei risultati, chiamate condizionali, effetti,
ricorsione o un contratto generale di risorse per grafi di chiamata.

## 7. Verifica

Il vettore `vettori/aggregati/due-produttori-distinti-nominati.tale` deve
attraversare:

```text
TALE → T0Z1 → RIG1 → TALO → Mach-O → uscita 42
```

La verifica deve dimostrare:

1. coincidenza byte per byte fra macchina Seed e oracoli per T0Z1, RIG1, TALO
   e Mach-O;
2. quattro record T0Z1 e chiamate unarie dirette agli indici uno e due;
3. due legami e due riferimenti locali distinti, conservati in ordine;
4. due destinazioni nominate diverse nella RIG1 e uscita RI/native 42;
5. discriminazione dell'inversione finale con risultato 54;
6. rifiuto di produttori duplicati, alias, arità, quantità, legami e
   riferimenti fuori profilo;
7. rifiuto di corruzioni T0Z1 su destinazione, indici, riferimenti, arità e
   dimensioni.

Le evidenze riproducibili del candidato sono:

| Confine | Misura / risultato |
| --- | --- |
| Sorgente TALE | 545 byte |
| T0Z1 diretta | 354 byte, byte-identica all'oracolo |
| RIG1 | 302 byte, byte-identica all'oracolo |
| TALO | 681 byte, byte-identico all'oracolo |
| Mach-O pre-firma | 20.480 byte, byte-identico all'oracolo |
| Frontend Seed transitorio | 55.053 byte, entro il limite di 65.536 byte |
| Esecuzione RI / nativa | stato 42 / stato 42 |
| Prove dedicate | una variante positiva, sedici sorgenti fuori profilo e sette corruzioni T0Z1 |
| Suite condivisa T0Z1 | 42 forme, tredici prodotti diretti, quattordici varianti, 157 ingressi sorgente/storici e 55 T0Z1 ostili |
| Suite condivisa RIG1 | 48 T0Z1 ostili, 14 corruzioni RIG1 e cinque TALO ostili rifiutati |

I collegamenti riproducibili PNT↔codice↔prove e le misure finali degli
artefatti sono registrati secondo `docs/agentic/policy-evidenze.md`.

## 8. Rischi e interazioni

PNT-0318, PNT-0319, PNT-0324, PNT-0365, PNT-0366, PNT-0369, PNT-0386 e questa
proposta restano Bozze. PNT-0384 resta ortogonale perché riguarda il riuso di
un singolo risultato composto. Il nuovo ingresso dedicato evita di consumare
il margine residuo di 814 byte del prodotto transitorio PNT-0386.

## 9. Evoluzione e compatibilità

Un incremento successivo può riusare uno dei due risultati presso più
consumatori, autenticare la provenienza nelle diagnostiche oppure definire un
contratto generale per più produttori. Nessuno di questi casi è implicato
dalla presente proposta.

## 10. Profili

Quattro procedure: consumatrice binaria `(Intero, Intero) → Intero`; due
produttrici unarie distinte `(Intero) → Intero`; `principale` nullaria; due
legami `Intero` inizializzati dai rispettivi produttori e passati in ordine al
consumatore.

## 11. Domande aperte

1. Riuso di uno dei risultati presso più consumatori.
2. Provenienza autenticata nelle diagnostiche strutturate.
3. Contratto di risorse per quantità e profondità generali.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0318, PNT-0319, PNT-0324, PNT-0365, PNT-0366,
PNT-0369, PNT-0386 e questa proposta (Bozze); PNT-0384 (Bozza, interazione
ortogonale); `docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`;
`docs/agentic/policy-evidenze.md`.
