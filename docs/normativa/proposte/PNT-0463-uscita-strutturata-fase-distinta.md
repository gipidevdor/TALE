---
pnt: 0463
titolo: "Uscita strutturata della fase distinta"
stato: Bozza
tipo: Standard
creata: 2026-09-11
aggiornata: 2026-09-11
autori:
  - Giacomo Picchiarelli
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0005
  - 0006
  - 0007
  - 0013
  - 0316
  - 0319
  - 0323
  - 0324
  - 0351
  - 0363
  - 0365
  - 0366
  - 0369
  - 0371
  - 0372
  - 0411
  - 0414
  - 0416
  - 0422
  - 0443
  - 0445
  - 0446
  - 0447
  - 0449
  - 0450
  - 0451
  - 0452
  - 0453
  - 0454
  - 0455
  - 0456
  - 0457
  - 0458
  - 0459
  - 0460
  - 0461
  - 0462
grado: G2
---

# PNT-0463 — Uscita strutturata della fase distinta

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0463 |
| Titolo | Uscita strutturata della fase distinta |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-11 / 2026-09-11 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005…0007, PNT-0013, PNT-0316, PNT-0319, PNT-0323, PNT-0324, PNT-0351, PNT-0363, PNT-0365, PNT-0366, PNT-0369, PNT-0371, PNT-0372, PNT-0411, PNT-0414, PNT-0416, PNT-0422, PNT-0443, PNT-0445…0462 |
| Grado | G2 |
| Stato attuativo | Candidata attuata e verificata |

## 2. Abstract

La proposta permette alla procedura di fase distinta introdotta da PNT-0462
di restituire una coppia di interi espressa in sorgente come `Vettore`
binario non compatto. Il confine semantico la rappresenta con il tipo esistente
`Prodotto[Intero,Intero]`; la coordinatrice riceve quel prodotto per valore,
ne seleziona staticamente una componente e continua il flusso PNT-0411. T0Z1,
RIG1 e TALO usano tipi e operazioni già codificati: non vengono aggiunti tag,
opcode, profili pubblici o regole ABI. La proposta è **Bozza** e non modifica
il canone Accettato.

## 3. Motivazione

PNT-0462 separa la fase dagli osservatori ma conserva un confine scalare
`Intero → Intero`. Un vero stadio di compilatore deve poter consegnare al
successivo più di una proprietà senza nascondere stato nell'ospite o ripetere
la trasformazione.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Coordinatrici alimentate da una fase distinta che produce due valori correlati |
| Nuova proprietà del compilatore | Costruzione, passaggio per valore e proiezione di un risultato composto attraverso TALE, T0Z1 e RIG1 |
| Avvicinamento a `talec` in TALE | Uno stadio può emettere un nodo strutturato consumabile dallo stadio successivo, invece di un solo scalare |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Eseguire due volte una fase scalare | Duplica lavoro ed effetti futuri e perde l'identità del risultato; respinta |
| Codificare la coppia in un intero | Nasconde struttura e limiti numerici; respinta |
| Introdurre un nuovo tipo o opcode | Il prodotto binario esistente è sufficiente; respinta |
| Riutilizzare `Vettore` binario in sorgente e `Prodotto` nei confini | Minima estensione osservabile, tipata e verificabile; adottata |

## 5. Specifica / soluzione

### 5.1 Forma sorgente candidata

La fase distinta può assumere la forma chiusa seguente:

```text
funzione F(x: Intero) restituisce Vettore.
restituisce vettore(E0(x), E1(x)).
```

Il vettore deve essere non compatto, binario e puro. `E0` ed `E1` appartengono
alla grammatica aritmetica già ammessa per la fase e usano entrambe il
parametro. La coordinatrice dichiara un solo parametro `Vettore`, lega una
sola volta `elemento(parametro, i, 0)` con `i` statico in `0…1`, quindi usa lo
scalare nelle due osservazioni e nel consumatore PNT-0411. `principale` passa
direttamente il risultato della fase alla coordinatrice.

Sono rifiutati firma scalare della coordinatrice, vettore di cardinalità
diversa da due, componente non aritmetica, indice di proiezione fuori dominio,
produttore estraneo, ricostruzione o perdita del prodotto e usi fuori ambito.

### 5.2 T0Z1 e RIG1

T0Z1 conserva otto dichiarazioni. La fase all'indice `5` ha firma
`Intero → Prodotto[Intero,Intero]` e un nodo prodotto binario; la coordinatrice
all'indice `6` riceve lo stesso tipo e contiene un accesso totalizzato statico.
La chiamata annidata di `principale` dichiara il risultato composto senza
conversioni intermedie.

RIG1 rende osservabili, nell'ordine:

1. il caricamento del parametro, il calcolo della seconda componente e
   `forma_prodotto` nella fase;
2. il caricamento del parametro composto e `componente_prodotto` nella
   coordinatrice;
3. i due archi `chiama` annidati in `principale` con tipo del valore composto
   conservato.

Il validatore ricostruisce i tre record canonici e controlla firme, indici,
descrittore compatto d'ingresso, densità SSA e assenza di byte residui.

### 5.3 Vettore ed evidenze

Il vettore
[`osservazioni-fase-uscita-strutturata.tale`](../vettori/nucleo-semantico/osservazioni-fase-uscita-strutturata.tale)
costruisce `(1, 7)`, proietta `7` nella coordinatrice e raggiunge l'uscita
nativa 42. Produce:

| Confine | Dimensione | SHA-256 |
| --- | ---: | --- |
| T0Z1 | 894 byte | `679d185f236c4d4b13a8ae2fda82d3039fa2ce7c687b6ed4d32485258126f8e8` |
| RIG1 | 1.001 byte | `20b20eb28777efb22d20a927e157324706440a2ddbc1d146f98b09351df73fbe` |
| TALO | 1.636 byte | `e5c0980eee0ee2029cd33220e61b01431db76caa9ea550c7dfa26d0d223b3b6c` |

I prodotti SeedBC correnti misurano 61.006 byte per la parte anteriore
componibile (184 procedure, SHA-256
`0442358981627e87bac6bbe282a68065440ae2d4432091527696dafcba0d6488`),
62.647 byte per il validatore RIG1 (122 procedure, SHA-256
`b99a6e7877adc54d468a02d2bef1765746f1fca90e155ff9e042341bf02b5aa4`)
e 59.133 byte per la parte posteriore RIG1 (144 procedure, SHA-256
`1ba7eae6412382984b108e44901f3bc65887886ae9301118ea754c94bdcfeb9e`).
L'involucro componibile con 2.048 byte di sorgente misura 63.218 byte e
conserva 2.318 byte sotto `FILE_CAP`.

Le forme PNT-0449…0462 restano byte-identiche. Non cambiano T0Z1, RIG1, TALO,
RIM1, TALI, TALP, diagnostiche pubbliche, ABI o profili.

## 6. Proprietà

### 6.1 Proprietà garantite

- ogni componente della fase è pura, aritmetica e dipende dal parametro;
- il prodotto è costruito una sola volta e inoltrato per valore;
- la proiezione statica usa il medesimo valore composto ricevuto;
- firme e tipo del prodotto coincidono in dichiarazioni e chiamate T0Z1/RIG1;
- validatori e ricodificatori rifiutano mutazioni di tipo, operazione e indice;
- l'uscita TALO e il Mach-O pre-firma sono deterministici;
- i vettori precedenti restano byte-identici.

### 6.2 Proprietà non garantite

La proposta non introduce vettori di cardinalità variabile, prodotti
eterogenei, più risultati strutturati, destrutturazione generale, memoria,
effetti, compilazione separata della fase o una nuova rappresentazione
intermedia. Non consolida T0Z1 o RIG1 nel canone.

## 7. Verifica

1. Compilare il vettore sulla macchina Seed e confrontare T0Z1 con l'oracolo.
2. Verificare il tipo prodotto nelle firme della fase, della coordinatrice e
   delle due chiamate.
3. Ricodificare T0Z1 e RIG1 byte per byte ed eseguire la RI ottenendo 42.
4. Corrompere tipo risultato, `forma_prodotto`, parametro composto e indice di
   proiezione; attendere rifiuto dai validatori.
5. Rifiutare firme sorgente scalari, ritorno non strutturato, componente che
   non dipende dal parametro, cardinalità diversa da due e proiezione fuori
   dominio.
6. Eseguire il comando pubblico fino al Mach-O e attendere uscita 42.
7. Rieseguire regressione SeedBC, documentazione, terminologia, golden e prova
   del limite sorgente da 2.048 byte.

La verifica attuativa copre sei sorgenti ostili, sette mutazioni T0Z1/RIG1,
oracolo indipendente, macchina di Fondazione, parte posteriore e percorso
pubblico.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Confondere `Vettore` dinamico e prodotto binario | Conversione contestuale limitata alla firma della fase e della coordinatrice |
| Ricostruire il prodotto durante la proiezione | Un solo `forma_prodotto`; `componente_prodotto` usa il parametro ricevuto |
| Accettare un indice composto illecito | Dominio statico `0…1` verificato nel sorgente e nella RIG1 |
| Eludere il tipo nella chiamata annidata | Firma completa codificata e ricostruita ai due confini |
| Superare `FILE_CAP` | Prodotti e involucro massimo misurati; margine esplicito di 2.318 byte |

## 9. Evoluzione e compatibilità

Il prossimo incremento utile usa entrambe le componenti in rami distinti della
coordinatrice oppure separa la fase in un'unità compilabile, purché aumenti una
classe di programmi necessaria a `talec` in TALE. Ogni ampliamento osservabile
richiede una proposta dedicata.

## 10. Profili

Non viene introdotto né ampliato alcun profilo pubblico. La forma resta una
candidata selezionata dalla sintassi delimitata.
