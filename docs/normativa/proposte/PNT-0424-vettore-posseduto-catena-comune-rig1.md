---
pnt: 0424
titolo: "Vettore posseduto nella catena comune RIG1"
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
  - 0326
  - 0364
  - 0365
  - 0366
  - 0423
grado: G2
---

# PNT-0424 — Vettore posseduto nella catena comune RIG1

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0424 |
| Titolo | Vettore posseduto nella catena comune RIG1 |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-01 / 2026-09-01 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005, PNT-0007, PNT-0013, PNT-0316, PNT-0326, PNT-0364…0366, PNT-0423 |
| Grado | G2 |
| Stato attuativo | Attuata e verificata come candidata; resta Bozza normativa |

## 2. Abstract

La proposta fonde il vettore immutabile posseduto PNT-0326 nella stessa catena
comune `TALE → T0Z1 → RIG1 → TALO → Mach-O` usata dai candidati precedenti.
Il valore di quattro membri appartiene a una sola procedura, occupa una cella
da sedici byte del suo frame e può essere osservato soltanto mediante
`lunghezza` ed `elemento` totalizzato. `T0M1` resta un ingresso storico di
migrazione e non diventa un profilo pubblico.

## 3. Motivazione

Il descrittore compatto PNT-0422/0423 è copiabile e può attraversare una
chiamata. Il vettore PNT-0326 ha invece una durata e un proprietario: fonderlo
come se fosse il tipo `5` cancellerebbe precisamente la proprietà semantica che
la memoria deve rendere osservabile.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Procedure con una tabella locale immutabile di quattro interi e accesso totalizzato dinamico o statico |
| Nuova proprietà del compilatore | La RI distingue un valore copiabile da una cella posseduta, ne verifica durata e usi e materializza il valore nel frame |
| Avvicinamento a `talec` in TALE | Tabelle più grandi del descrittore immediato possono vivere nel frame di una fase senza alias o allocatore |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Trattare quattro membri come `VettoreCompatto[Intero]` | Renderebbe il valore copiabile e passabile, contro PNT-0326; respinta |
| Riutilizzare l'operazione RIG1 `costante_vettore_compatto` | Non rende osservabile la proprietà della cella né impedisce cessione; respinta |
| Esporre `T0M1` come nuovo profilo pubblico | Conserva la frammentazione storica; respinta |
| Tipo posseduto e operazioni esplicite nella RIG1 comune | Mantiene proprietà, durata e verificabilità senza esporre indirizzi; adottata |

## 5. Specifica / soluzione

### 5.1 Sorgente candidato

Il primo caso comune ammette una procedura nulla che dichiara un solo legame
locale `Vettore`, inizializzato da esattamente quattro letterali `u16`. Il corpo
può osservarlo con `elemento(nome, indice, ripiego)` oppure con `lunghezza(nome)`;
indice e ripiego sono `Intero` e l'accesso resta totalizzato.

Assegnazione, copia, passaggio, restituzione e prestito restano esclusi. Il
tentativo di cessione conserva la diagnostica `TALE-E-TALEC-PROPRIETA-001`.

### 5.2 T0Z1 candidato

Il tipo `6` denota `VettorePosseduto[Intero;4]`. Non è ammesso nelle firme di
procedura o di blocco. Sono aggiunte due etichette candidate:

- `24`: tipo `6`, parola `u64` little-endian con i quattro membri `u16`;
- `25`: tipo `1`, vettore, indice e ripiego dimensionati.

Il nodo `legame` conserva il tipo `6` e il riferimento locale usa il medesimo
tipo. `lunghezza` viene normalizzata nel letterale `Intero` quattro. Nessun nodo
contiene un indirizzo.

### 5.3 RIG1 candidata

Il tipo `6` conserva il significato posseduto. Sono aggiunte:

- operazione `23`, `inizializza_vettore_posseduto`: destinazione `u16`, tipo
  `6`, parola `u64`;
- operazione `24`, `elemento_vettore_posseduto_totalizzato`: destinazione,
  tipo `Intero`, proprietario `u16`, indice valore `u16`, ripiego `u16`.

La destinazione dell'operazione `23` identifica l'unica cella proprietaria.
Il valore di tipo `6` può essere usato soltanto come campo `proprietario`
dell'operazione `24`. È vietato in parametri, risultati, chiamate, parametri di
blocco, archi, somme e prodotti. Il validatore rifiuta uso prima della
definizione, tipo incompatibile, seconda definizione della stessa destinazione
e ogni tentativo di fuga.

### 5.4 Frame e AArch64

La destinazione posseduta riserva la normale cella da sedici byte del frame.
L'inizializzazione costruisce la parola con `MOVZ`/`MOVK` e la salva una volta;
gli otto byte di imbottitura non vengono letti. L'accesso carica la parola dalla
cella con `LDUR`, seleziona uno dei quattro mezzi-word e conserva il ripiego per
indici fuori intervallo. Nessun indirizzo viene prodotto o passato.

## 6. Proprietà

- proprietà esclusiva e durata limitata al frame corrente;
- immutabilità e inizializzazione completa;
- nessun alias, puntatore, prestito o allocazione dinamica;
- accesso totalizzato e lunghezza statica quattro;
- T0M1 incorporata soltanto come migrazione;
- nessun profilo o selettore pubblico nuovo.

## 7. Verifica

Le prove positive devono coprire quarto elemento e lunghezza, confrontare il
percorso diretto con la migrazione T0M1 e attraversare RIG1, TALO, Mach-O ed
esecuzione nativa con stato `42`.

Le prove negative devono coprire cinque membri e cessione. Le prove ostili
RIG1 devono corrompere almeno tipo della destinazione, troncamento dell'inizializzazione,
proprietario dell'accesso, tipo dell'indice e tentativo d'impiego in una
chiamata. Il backend Seed deve produrre `TRG1` senza uscita parziale.

L'attuazione candidata soddisfa questi controlli:

- accesso: T0Z1 da 83 byte, RIG1 da 81 byte e TALO da 316 byte;
- lunghezza: T0Z1 da 77 byte e RIG1 da 85 byte;
- entrambi i Mach-O terminano con stato `42` sia nell'oracolo sia nel comando
  pubblico;
- il percorso diretto e la migrazione T0M1 producono la stessa T0Z1;
- cinque corruzioni RIG1 sono rifiutate dal validatore e dal backend Seed con
  diagnostica `TRG1`;
- i sorgenti con cinque membri o cessione a procedura producono `TFD1` e
  nessuna uscita parziale.

Gli artefatti Seed riproducibili coinvolti misurano 64.919 byte per la parte
anteriore scalare, 56.328 byte per il produttore T0Z1, 19.296 byte per
l'abbassatore RIG1, 57.211 byte per il validatore e 53.434 byte per il backend.
Il caso sorgente più ampio ammesso produce un involucro da 65.525 byte, undici
byte sotto `FILE_CAP`.

Comandi di evidenza:

```bash
python3 strumenti/verifica-nucleo-semantico-tale.py --run
python3 strumenti/verifica-tale0-semantica-seed.py
python3 strumenti/verifica-rig1-seed.py
python3 strumenti/prova-talec-ri-minima-vm.py
python3 strumenti/verifica-talec-seedbc.py
```

SHA-256 degli artefatti principali: parte anteriore scalare
`583875ce50fbfd422f6369f38b78f225c14e1c65b6c800e50c6878ccf0fb9e44`;
RIG1 positiva da 81 byte
`b1a3bba4df371c5aa9825cc7a5862ab2d2c1b6b6a37b9385aa218df2612c47c4`;
TALO da 316 byte
`78f1bcbd5aa18aa0427f384d794f4f3d228ce25d85f8159cbb463a24e81d1a2b`;
Mach-O pre-firma da 20.480 byte
`be90200767318e9197cdd19bae47e4509148cd3d6333ad7c9f4db8fe3a36d946`.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Scambiare la cella per un valore copiabile | Tipo `6` vietato nelle firme e negli archi |
| Esporre implicitamente un indirizzo | La RI nomina il proprietario, non un puntatore |
| Leggere l'imbottitura | Solo il `u64` iniziale viene caricato |
| Rendere T0M1 un nuovo ramo pubblico | Migrazione interna e unica uscita RIG1 del comando |

## 9. Evoluzione e compatibilità

PNT-0326 resta il canone Accettato del comportamento. Le codifiche di questa
proposta restano candidate finché la proposta è Bozza e non modificano RIM1 o
i prodotti Accettati. Il passo successivo potrà fondere il prestito immutabile
PNT-0327 soltanto con una distinta verifica di durata e non per semplice
riutilizzo del tipo posseduto.

## 10. Profili

Non viene definito alcun profilo.

## 11. Riferimenti

- [PNT-0326](PNT-0326-vettore-posseduto-nel-frame.md)
- [PNT-0364](PNT-0364-ri-generale-a-blocchi-v1.md)
- [PNT-0365](PNT-0365-codifica-binaria-tale-zero-semantica.md)
- [PNT-0366](PNT-0366-codifica-binaria-ri-generale.md)
- [PNT-0423](PNT-0423-passaggio-vettore-compatto-catena-rig1.md)
- [`policy-evidenze.md`](../../agentic/policy-evidenze.md)
