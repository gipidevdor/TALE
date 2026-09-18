---
pnt: 0467
titolo: "Carico diagnostico calcolato nella totalizzazione distinta"
stato: Bozza
tipo: Standard
creata: 2026-09-15
aggiornata: 2026-09-15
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
  - 0463
  - 0464
  - 0465
  - 0466
grado: G2
---

# PNT-0467 — Carico diagnostico calcolato nella totalizzazione distinta

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0467 |
| Titolo | Carico diagnostico calcolato nella totalizzazione distinta |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-15 / 2026-09-15 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005…0007, PNT-0013, PNT-0316, PNT-0319, PNT-0323, PNT-0324, PNT-0351, PNT-0363, PNT-0365, PNT-0366, PNT-0369, PNT-0371, PNT-0372, PNT-0411, PNT-0414, PNT-0416, PNT-0422, PNT-0443, PNT-0445…0466 |
| Grado | G2 |
| Stato attuativo | Candidata attuata e verificata |

## 2. Abstract

La proposta sostituisce l'esito neutro costante di PNT-0466 con un errore il
cui carico è prodotto da una chiamata unaria nominata. `principale` passa a
`combina` il risultato della coordinatrice, `errore(sondaSintassi(1))` e il
ripiego finale zero. La chiamata scalare viene valutata una volta prima della
costruzione del secondo `RisultatoIntero`. Non vengono aggiunti tipi,
operazioni, ABI, formati o profili pubblici. La proposta è **Bozza** e non
modifica il canone Accettato.

## 3. Motivazione

PNT-0466 dimostra il passaggio di due risultati composti a un totalizzatore
distinto, ma costruisce il secondo carico come costante. Una catena di
compilazione più autosufficiente deve poter calcolare quel dato attraverso un
confine nominale, conservarne ordine e singola valutazione e costruire soltanto
dopo il valore somma che lo trasporta.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Programmi che costruiscono il carico di un esito diagnostico mediante una procedura nominata e lo inoltrano come argomento composto |
| Nuova proprietà del compilatore | Chiamata scalare annidata nel costruttore di `RisultatoIntero`, valutata una volta e ordinata rispetto agli altri argomenti |
| Avvicinamento a `talec` in TALE | Una fase può produrre dati diagnostici calcolati senza scalarizzarli o incorporarli come costanti nel coordinamento |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare il carico costante di PNT-0466 | Non esercita una produzione diagnostica calcolata; respinta |
| Calcolare il carico nella coordinatrice | Confonde coordinamento e preparazione dell'esito secondario; respinta |
| Aggiungere una nona procedura | Amplia inutilmente la raccolta nominale; respinta |
| Riutilizzare `sondaSintassi` nel costruttore `errore` | Esercita chiamata, ordine e costruzione senza nuovi simboli; adottata |

## 5. Specifica / soluzione

### 5.1 Forma sorgente candidata

La forma positiva conserva le otto procedure di PNT-0466 e termina con:

```text
restituisce combina(
  coordinaDiagnostica(preparaFase(elemento(sequenza(1, 2), 0, 0))),
  errore(sondaSintassi(1)),
  0
).
```

`sondaSintassi(1)` produce 7; il valore viene costruito nella variante
`errore` e attraversa la chiamata ternaria. Il primo argomento resta
`successo(42)`, quindi l'uscita osservabile rimane 42. Nome, variante,
argomento o ripiego diversi sono fuori dalla classe delimitata.

### 5.2 Confini binari e risorse

T0Z1 deve conservare la chiamata unaria dentro il nodo risultato. RIG1 deve
emettere nell'involucro, in ordine, la coordinatrice, il letterale uno, la
chiamata alla prima procedura, la costruzione dell'errore, il ripiego zero e
la chiamata al consumatore. Il documento resta di otto procedure e non supera
sedici valori virtuali né 32 celle interne indirizzabili.

## 6. Proprietà

### 6.1 Proprietà garantite

- le forme PNT-0449…0466 devono restare byte-identiche;
- T0Z1, RIG1, TALO e Mach-O pre-firma devono essere deterministici;
- il carico diagnostico deve essere valutato una sola volta prima della
  costruzione `errore`;
- il comando pubblico deve terminare con 42;
- sorgenti con nome, variante, argomento o ripiego corrotti devono produrre
  TFD1 senza uscita parziale;
- mutazioni degli indici o della variante nei confini binari devono essere
  rifiutate;
- i prodotti SeedBC e l'involucro sorgente massimo devono restare sotto
  `FILE_CAP`.

### 6.2 Proprietà non garantite

La proposta non introduce risultati parametrici, diagnostiche testuali,
accumulo di errori, effetti, memoria, compilazione separata della fase o un
profilo pubblico. Non consolida T0Z1 o RIG1 nel canone.

## 7. Verifica

1. Confrontare il T0Z1 Seed con l'oracolo indipendente e ricodificarlo.
2. Verificare nome, variante, chiamata unaria, argomento e ripiego.
3. Abbassare in RIG1 e verificare ordine e singola valutazione del carico.
4. Ricodificare ed eseguire RIG1 ottenendo 42.
5. Rifiutare le mutazioni sorgente, T0Z1 e RIG1 delimitate.
6. Produrre TALO, collegare il Mach-O ed eseguire il comando pubblico.
7. Ripetere la catena positiva e due casi negativi nella macchina di Fondazione.
8. Rieseguire regressioni SeedBC, terminologia e documentazione.

Il vettore
[`osservazioni-fase-carico-diagnostico-calcolato.tale`](../vettori/nucleo-semantico/osservazioni-fase-carico-diagnostico-calcolato.tale)
è stato attraversato dal prodotto Seed, dall'oracolo indipendente, dalla
macchina di Fondazione e dal comando pubblico; l'uscita nativa è 42.

| Confine | Dimensione | SHA-256 |
| --- | ---: | --- |
| T0Z1 | 988 byte | `f35d3fa8688252eee8aed36b2426c98f44317df0f8d057d7e889718b97656913` |
| RIG1 | 1.119 byte | `35360ecc621ddc5f61465dd55128b183ed62c9b231af7c281c2d8e60c30f11b6` |
| TALO | 1.764 byte | `9201d4f48e808025bf4fb0c93021e33f3950fb2ede219fdac9f832dfce74850a` |

I prodotti SeedBC dipendenti misurano 63.899 byte per la parte anteriore
componibile (199 procedure, SHA-256
`65cee02e96887a46ee982657a8b23aaafe42c46ec753c9f9f23346707960117a`),
19.607 byte per il trasformatore RIG1 (54 procedure, SHA-256
`560ed3f26400b83cd79eb7a4455ec71feb12f63c0de37a92295a674bb8abfbf9`),
65.153 byte per il validatore RIG1 (126 procedure, SHA-256
`a0e430e66708e689c24873c0a887c73ee801cf81bf232d21b1820d492fa6d185`)
e 61.786 byte per la parte posteriore RIG1 (148 procedure, SHA-256
`c1bb224711a24269e9f2c4540bef649b867d210b7a7aa1b541eb58f5e6907a9e`).
L'involucro con 2.048 byte di sorgente misura 65.331 byte e lascia 205 byte
sotto `FILE_CAP`. La compattazione elimina confronti ridondanti a uno soltanto
quando l'analisi statica dimostra che il valore è limitato a zero o uno.

La verifica attuativa copre quattro sorgenti ostili, due mutazioni T0Z1 e tre
mutazioni RIG1; due sorgenti ostili attraversano inoltre la macchina di
Fondazione e producono TFD1. Le forme PNT-0449…0466 restano byte-identiche.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Valutare due volte il carico | Un solo valore virtuale alimenta il costruttore dell'errore |
| Perdere tipo o variante | Ricodifica T0Z1/RIG1 e mutazioni negative dedicate |
| Alterare il consumatore storico | Le prime sette procedure restano byte-identiche a PNT-0466 |
| Esaurire `FILE_CAP` | Compattazione verificata anche sull'ingresso da 2.048 byte |

## 9. Evoluzione e compatibilità

Il prossimo incremento utile può calcolare anche il ripiego finale oppure
produrre il secondo esito in una fase nominata distinta, mantenendo immutati i
formati. Ogni variazione osservabile richiede una proposta dedicata.

## 10. Profili

La proposta non introduce un profilo pubblico. Estende soltanto la classe
candidata PNT-0411 riconosciuta dal comando unificato.

## 11. Riferimenti

- [PNT-0466](PNT-0466-totalizzazione-distinta-esito-coordinatrice.md)
- [`progetto-tale.md`](../../agentic/progetto-tale.md)
- [`SCALA-AUTOSUFFICIENZA.md`](../../progetto/SCALA-AUTOSUFFICIENZA.md)
- [`STRATEGIA-DI-AUTOCOMPILAZIONE.md`](../../progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md)
