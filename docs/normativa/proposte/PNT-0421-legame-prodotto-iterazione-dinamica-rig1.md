---
pnt: 0421
titolo: "Legame di prodotto nell'iterazione dinamica RIG1"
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
  - 0374
  - 0418
  - 0420
grado: G2
---

# PNT-0421 — Legame di prodotto nell'iterazione dinamica RIG1

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0421 |
| Titolo | Legame di prodotto nell'iterazione dinamica RIG1 |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-01 / 2026-09-01 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005, PNT-0007, PNT-0013, PNT-0316, PNT-0324, PNT-0364…0366, PNT-0374, PNT-0418, PNT-0420 |
| Grado | G2 |
| Stato attuativo | Candidato attuato e verificato dal sorgente al Mach-O nativo; resta Bozza normativa |

## 2. Abstract

La proposta fonde i due incrementi anteriori: il vettore binario nominato di
PNT-0420 resta un valore composto nella T0Z1 e nella RIG1 e viene visitato dal
ciclo PNT-0418 mediante indice calcolato. Il prodotto viene costruito una sola
volta prima del ciclo; il corpo lo usa attraverso il legame risolto, senza
duplicare i membri immediati e senza esporre T0A1 o un nuovo profilo.

## 3. Motivazione

PNT-0420 risolve un nome composto soltanto per una proiezione statica e
PNT-0419 visita dinamicamente soltanto una coppia incorporata. Tenere separate
le due capacità lascia il compilatore organizzato per dimostratori invece che
per composizione di costrutti.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Funzioni con vettore binario locale nominato, conservato e visitato in una riduzione finita |
| Nuova proprietà del compilatore | Un valore composto definito prima del ciclo domina i blocchi e viene consumato con indice dinamico nella stessa RIG1 |
| Avvicinamento a `talec` in TALE | Rende componibili nomi, dati e controllo senza selezione esterna di profili |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Copiare i due membri nell'istruzione di accesso PNT-0419 | Perde il legame e rende morta la costruzione del prodotto; respinta |
| Esporre T0A1 o un profilo vettore | Reintroduce una decisione semantica nel chiamante; respinta |
| Portare subito il descrittore da tre elementi | Richiede un nuovo tipo rappresentativo; rinviata a un incremento dedicato |
| Conservare il prodotto binario e indirizzarlo come valore virtuale | Minima estensione compositiva; adottata |

## 5. Specifica / soluzione

### 5.1 Sorgente

Il comando pubblico accetta senza opzioni aggiuntive:

```text
funzione principale() restituisce Intero.
sia dati: Vettore = vettore(19, 42).
itera i da 0 fino lunghezza(dati) con corrente: Intero = 0.
prosegue elemento(dati, i, 0).
fine.
```

Il sottoinsieme resta binario: membri e ripiego sono letterali `u16`; indice e
accumulatore sono quelli del ciclo. Il risultato è `42`. Le forme da uno o tre
elementi restano disponibili nella verticale Accettata PNT-0324, ma non fanno
parte di questo candidato comune.

### 5.2 T0Z1 interno

La forma T0A1 del parser Accettato resta incorporata. La conversione produce:

- un legame T0Z1 `18`, inizializzatore di tipo
  `Prodotto[Intero,Intero]` e indice locale zero;
- un nodo iterazione `20` i cui locali indice e accumulatore sono uno e due;
- un accesso `17` la cui struttura è il riferimento locale composto `19` e il
  cui indice è il riferimento locale del ciclo.

`lunghezza(dati)` viene normalizzata al letterale `2`, proprietà nota del
costruttore binario. Il prodotto non viene ricostruito nel corpo.

### 5.3 RIG1

PNT-0366 aggiunge il codice candidato:

| Codice | Istruzione | Carico successivo |
| ---: | --- | --- |
| 20 | `elemento_prodotto_totalizzato` | destinazione `u16`, tipo Intero `u8`, prodotto `u16`, indice `u16`, ripiego immediato `u16` |

Il prodotto deve avere tipo `Prodotto[Intero,Intero]`; l'indice deve essere
`Intero`; il ripiego è `u16`. L'operazione restituisce la prima componente per
indice zero, la seconda per indice uno e il ripiego per ogni altro indice.

Il ciclo usa quattro blocchi. Solo l'intestazione possiede la terna di
parametri indice, limite e accumulatore; corpo e uscita usano i valori che li
dominano. Questa forma mantiene il documento entro il limite vigente di
sedici valori virtuali senza modificare il contratto di risorse.

### 5.4 Parte posteriore

Il prodotto occupa le due celle già previste da `forma_prodotto`. L'accesso
carica entrambe le celle, confronta l'indice con zero e uno e seleziona il
risultato con istruzioni condizionali; non deriva indirizzi dall'indice e non
accede a memoria esterna al telaio validato.

## 6. Proprietà

- una sola costruzione del prodotto, precedente al ciclo;
- accesso totale e deterministico;
- legame composto osservabile fino alla RIG1;
- nessun nuovo profilo, selettore pubblico, formato o dipendenza ospitante;
- T0A1, RIM1 `0…9` e i grafi scalari precedenti restano invariati.

## 7. Verifica

Il vettore positivo attraversa parser Seed, T0Z1, RIG1, TALO e Mach-O e
termina nativamente con `42`. Le misure sono 176/124/209/452/20.480 byte. La
RIG1 ha quattro blocchi, dodici valori virtuali, una sola `forma_prodotto` e
una sola `elemento_prodotto_totalizzato`; la decodifica dell'oracolo e la
ricodifica coincidono byte per byte.

La prova negativa rifiuta con TFD1 il descrittore a tre elementi nel solo
ingresso candidato, senza alterare la verticale Accettata PNT-0324. Tre
mutazioni RIG1 — prodotto scalare, indice composto e prodotto non definito —
sono respinte sia dall'oracolo sia dal validatore/backend Seed con TRG1. Due
compilazioni indipendenti producono RIG1 e Mach-O pre-firma identici.
La regressione `calcolo-con-legame.tale`, che condivide lunghezza T0Z1 e
radice `legame` col nuovo caso, continua a produrre la propria RIG1 da 102
byte: il selettore usa l'intestazione strutturale, non la sola dimensione.

Impronte SHA-256 riproducibili:

- sorgente: `8ec7a3be4c8dfd6d531c5a42388002cd42c94caa53eb85c863b7cbeb42dca448`;
- T0Z1: `c1ee83b32f089e9fdf536cc2f904ea10ded334be77cad3b8addc44763a9e2dbf`;
- RIG1: `45e311b72b441967629dd756bfcf21240172dfb7ee87fa16a401332f042f2bf4`;
- TALO: `3e9e470025ab560d1453b3047fca5e0ee5f7d7b55fb4029dd430e0864214d4ff`;
- parte anteriore scalare seedbc, 64.922 byte:
  `8c163def1a459ff47df40d3198b769ff2d60b60c6db14fea054daeb138c87ef4`;
- Mach-O pre-firma: `99b2b2be5595dc0b94c2c205246935ad6927f7ee55a22bbec744017fb3f6c166`.

L'ingresso massimo dichiarato di 485 byte produce un involucro da 65.536
byte, esattamente `FILE_CAP`; 486 byte sono rifiutati prima
della materializzazione. `make prova-talec-ri-minima-vm` riproduce il percorso
positivo, i confini ostili, il round-trip e l'esecuzione nativa.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Il prodotto viene ricostruito nel corpo | Conteggio obbligatorio di una sola `forma_prodotto` |
| Collisione con un altro legame T0Z1 della stessa dimensione | Riconoscimento su intestazione completa e regressione del prodotto con legame |
| Uso fuori dominio dell'indice | Semantica totalizzata e nessun indirizzo derivato |
| Il nuovo ciclo elude il contratto RIG1 | Decodifica, validazione semantica, risorse e round-trip comuni |
| Il caso binario viene scambiato per PNT-0324 completa | Confine negativo a tre elementi e limite dichiarato |

## 9. Evoluzione e compatibilità

Il prossimo incremento sui dati deve rappresentare il descrittore PNT-0324 da
uno a tre elementi nella RI comune. Solo dopo è utile fondere il passaggio per
valore PNT-0325 e la memoria PNT-0326. Non è necessario aggiungere profili.

## 10. Profili

Non viene definito alcun profilo.

## 11. Riferimenti

- [PNT-0324](PNT-0324-vettore-immutabile-nominabile.md)
- [PNT-0366](PNT-0366-codifica-binaria-ri-generale.md)
- [PNT-0374](PNT-0374-riuso-prodotto-locale-nei-confini-centrali.md)
- [PNT-0418](PNT-0418-iterazione-scalare-comune-t0z1-rig1.md)
- [PNT-0420](PNT-0420-vettore-nominabile-ingresso-scalare-rig1.md)
- [`policy-evidenze.md`](../../agentic/policy-evidenze.md)
