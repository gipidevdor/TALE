---
pnt: 0422
titolo: "Descrittore di vettore compatto nella catena RIG1"
stato: Bozza
tipo: Standard
creata: 2026-09-01
aggiornata: 2026-09-01
autori:
  - Giacomo Picchiarelli
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0005
  - 0007
  - 0013
  - 0316
  - 0324
  - 0364
  - 0365
  - 0366
  - 0418
  - 0421
grado: G2
---

# PNT-0422 — Descrittore di vettore compatto nella catena RIG1

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0422 |
| Titolo | Descrittore di vettore compatto nella catena RIG1 |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-01 / 2026-09-01 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005, PNT-0007, PNT-0013, PNT-0316, PNT-0324, PNT-0364…0366, PNT-0418, PNT-0421 |
| Grado | G2 |
| Stato attuativo | Candidato attuato e verificato dal sorgente al Mach-O nativo; resta Bozza normativa |

## 2. Abstract

La proposta porta nella catena comune l'intero descrittore compatto definito
da PNT-0324. Un vettore immutabile di uno, due o tre `Intero` `u16` non viene
più ridotto a un prodotto binario: resta un singolo valore `u64` in T0Z1,
RIG1, telaio AArch64 e TALO. L'accesso dinamico nel ciclo è totalizzato e non
deriva indirizzi. PNT-0420 e PNT-0421 vengono così fusi nella stessa
rappresentazione, senza aggiungere profili.

## 3. Motivazione

PNT-0421 ha reso componibili nome, prodotto e iterazione, ma ha conservato
soltanto il caso binario traducendolo nelle operazioni di prodotto. Questa
scorciatoia impediva alla catena comune di rappresentare fedelmente il tipo
già Accettato da PNT-0324 e trasformava il terzo elemento in un confine
artificiale del compilatore.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Funzioni con un vettore locale immutabile di uno, due o tre elementi, visitato mediante indice calcolato in una riduzione finita |
| Nuova proprietà del compilatore | Il descrittore conserva una sola identità e una sola cella dalla parte anteriore alla selezione AArch64 |
| Avvicinamento a `talec` in TALE | Introduce una piccola tabella finita e indicizzabile, utile per classificatori e tabelle del futuro compilatore, nella RI comune |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Aggiungere un profilo per ogni cardinalità | Duplica la catena e trasferisce la scelta al chiamante; respinta |
| Continuare a usare `Prodotto[Intero,Intero]` | Non rappresenta uno o tre elementi e perde il contratto PNT-0324; respinta |
| Materializzare un'area indirizzabile | Introduce memoria e alias prima del necessario; respinta |
| Conservare il descrittore `u64` come valore scalare tipato | Riusa la rappresentazione Accettata, è deterministico e non richiede indirizzi; adottata |

## 5. Specifica / soluzione

### 5.1 Sorgente e descrittore

Il comando pubblico accetta `vettore(e0)`, `vettore(e0, e1)` e
`vettore(e0, e1, e2)` nel legame visitato dal ciclo PNT-0418. Ogni membro e il
ripiego appartengono a `u16`. La codifica del descrittore resta quella di
PNT-0324:

- bit `0…15`, `16…31` e `32…47`: membri nell'ordine, con i membri assenti a zero;
- bit `48…55`: cardinalità `1…3`;
- bit `56…63`: riservati e obbligatoriamente zero.

Quattro o più membri sono fuori dal candidato e producono TFD1 prima della
generazione di T0Z1.

### 5.2 T0Z1 interno

PNT-0365 assegna il codice di tipo candidato `5` a
`VettoreCompatto[Intero]` e due etichette:

| Etichetta | Forma e campi |
| ---: | --- |
| 22 | costante vettore: tipo `5`, descrittore canonico `u64` |
| 23 | accesso totalizzato: tipo `Intero`, vettore, indice e ripiego dimensionati |

Il legame `18` ammette il tipo legato `5`; il riferimento locale `19`
conserva quel tipo. L'indice è il locale del ciclo e il ripiego è un letterale
`Intero`. Il documento prodotto per tutte le cardinalità misura 115 byte e
non contiene il sorgente.

### 5.3 RIG1

PNT-0366 assegna il codice di tipo candidato `5` allo stesso valore e aggiunge:

| Codice | Istruzione | Carico successivo |
| ---: | --- | --- |
| 21 | `costante_vettore_compatto` | destinazione `u16`, tipo `5` `u8`, descrittore `u64` |
| 22 | `elemento_vettore_totalizzato` | destinazione `u16`, tipo Intero `u8`, vettore `u16`, indice `u16`, ripiego `u16` |

Il descrittore deve essere canonico. Il vettore usato dall'accesso deve avere
tipo `5`, l'indice tipo `Intero` e il ripiego è immediato `u16`. L'operazione
restituisce il membro all'indice quando l'indice è minore della cardinalità,
altrimenti il ripiego.

La forma attuata usa quattro blocchi e dieci valori virtuali. La costante
vettore precede il ciclo e domina l'accesso nel corpo. Le tre cardinalità
producono documenti RIG1 di 201 byte con la medesima struttura.

### 5.4 Parte posteriore

`costante_vettore_compatto` materializza il descrittore con `MOVZ`/`MOVK` e
lo conserva in una sola cella del telaio. L'accesso:

1. estrae la cardinalità dai bit `48…55`;
2. confronta senza segno l'indice con la cardinalità;
3. sposta il descrittore di `indice × 16` bit e maschera `0xffff`;
4. seleziona il membro o il ripiego con `CSEL`.

Non viene calcolato alcun indirizzo dal valore dell'indice e non viene letta
memoria esterna al telaio validato.

## 6. Proprietà

- una rappresentazione per tutte le cardinalità ammesse;
- una sola identità del vettore e una sola cella di telaio;
- accesso totale, deterministico e senza indirizzamento dipendente dai dati;
- validazione dei bit riservati e dei membri inutilizzati prima dell'emissione;
- nessun nuovo profilo, selettore pubblico o dipendenza ospitante;
- RIM1 `0…9`, T0A1 e i percorsi Accettati restano invariati.

## 7. Verifica

Tre sorgenti da 172, 176 e 180 byte coprono cardinalità uno, due e tre. Tutte
producono T0Z1/RIG1/TALO da 115/201/444 byte, un Mach-O pre-firma da 20.480
byte e terminano nativamente con stato `42`. L'oracolo prova inoltre indici
zero, uno e fuori limite con ripiego `7`, e il round-trip RIG1 coincide byte
per byte.

Il caso da quattro elementi resta negativo. Mutazioni di byte riservati,
cardinalità, membri inutilizzati, tipo del vettore, tipo dell'indice e valore
non definito sono rifiutate dall'oracolo e dal validatore/backend Seed con
TRG1. I grafi scalari anteriori e i formati Accettati restano in regressione.

Evidenze del caso binario:

- sorgente, 176 byte: `8ec7a3be4c8dfd6d531c5a42388002cd42c94caa53eb85c863b7cbeb42dca448`;
- T0Z1, 115 byte: `5877f7fa76e270b6735aadfbe07d3d3b96f329242f931a436519297733cdd2da`;
- RIG1, 201 byte: `f5d96173ced8148db9e139a39a04facfc7f3c9138bc91fda1bcb9d0673165ab7`;
- TALO, 444 byte: `7e477fd9238ba82c8410bb4ea896e1bfbf6397d19acbce2b8646ae077f656567`;
- Mach-O pre-firma: `c3339a04b8d576dd51217b960b306e7775d657099881f5bdc779e941a5a847d2`;
- parte anteriore scalare seedbc, 64.685 byte:
  `4373adabfea5bfb9fb69a84323a88b3e622c3798105e9fac9804879eae20da32`.

L'ingresso massimo dichiarato di 485 byte produce un involucro da 65.299
byte, lasciando 237 byte sotto `FILE_CAP`; 486 byte sono rifiutati prima della
materializzazione.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Descrittore non canonico accettato dal percorso rapido | Il riconoscitore e il validatore comune controllano cardinalità, bit riservati e membri inutilizzati; prove ostili dedicate |
| Regressione del prodotto PNT-0421 | Il codice RIG1 `20` resta decodificabile e coperto dalle prove storiche; il nuovo sorgente usa esclusivamente `21`/`22` |
| Il valore venga trasformato implicitamente in memoria | Una sola cella e nessun indirizzo derivato sono verificati nella selezione AArch64 |
| Confusione fra canone e candidato | PNT-0324 resta Accettata; i nuovi codici T0Z1/RIG1 restano Bozza con questa proposta |

## 9. Evoluzione e compatibilità

PNT-0423 realizza l'incremento successivo sui dati e fonde nella stessa RIG1
il passaggio per valore PNT-0325, conservando il descrittore nell'argomento.
Il passo seguente può quindi portare nella catena comune la memoria PNT-0326.
Non è necessario aggiungere profili.

## 10. Profili

Non viene definito alcun profilo.

## 11. Riferimenti

- [PNT-0324](PNT-0324-vettore-immutabile-nominabile.md)
- [PNT-0365](PNT-0365-codifica-binaria-tale-zero-semantica.md)
- [PNT-0366](PNT-0366-codifica-binaria-ri-generale.md)
- [PNT-0418](PNT-0418-iterazione-scalare-comune-t0z1-rig1.md)
- [PNT-0421](PNT-0421-legame-prodotto-iterazione-dinamica-rig1.md)
- [`policy-evidenze.md`](../../agentic/policy-evidenze.md)
