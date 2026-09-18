---
pnt: 0471
titolo: "Legame locale del ripiego verificato"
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
  - 0393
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
  - 0467
  - 0468
  - 0469
  - 0470
grado: G2
---

# PNT-0471 — Legame locale del ripiego verificato

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0471 |
| Titolo | Legame locale del ripiego verificato |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-15 / 2026-09-15 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005…0007, PNT-0013, PNT-0316, PNT-0319, PNT-0323, PNT-0324, PNT-0351, PNT-0363, PNT-0365, PNT-0366, PNT-0369, PNT-0371, PNT-0372, PNT-0393, PNT-0411, PNT-0414, PNT-0416, PNT-0422, PNT-0443, PNT-0445…0470 |
| Grado | G2 |
| Stato attuativo | Candidata attuata e verificata nel prodotto Seed |

## 2. Abstract

La proposta nomina nel chiamante il secondo `RisultatoIntero` verificato di
PNT-0470 prima di recuperarlo. Il legame locale immutabile conserva il valore
strutturato prodotto da `controllaTipi`; il successivo `recupera` usa un
riferimento risolto senza ripetere la sonda o la verifica. Non vengono aggiunti
tipi, operazioni, ABI, formati o profili pubblici. La proposta è **Bozza** e non
modifica il canone Accettato.

## 3. Motivazione

Una parte anteriore scritta in TALE deve poter separare la produzione di una
diagnostica strutturata dalla politica che la scalarizza. PNT-0470 tiene il
risultato annidato dentro `recupera`; nominarlo rende osservabili durata,
risoluzione locale e singola valutazione nel chiamante.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Chiamanti che conservano un esito verificato in un legame locale tipato prima di applicare il ripiego |
| Nuova proprietà del compilatore | Il legame T0Z1 e il suo riferimento vengono risolti e poi eliminati in RIG1 conservando un solo valore SSA |
| Avvicinamento a `talec` in TALE | Una fase può produrre e trattenere una diagnostica prima del confine di politica che richiede un `Intero` |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare la forma annidata PNT-0470 | Non prova durata e risoluzione di un risultato locale nel chiamante; respinta |
| Duplicare `controllaTipi` al punto d'uso | Viola singola valutazione e perde il valore nominato; respinta |
| Aggiungere un nuovo tag o opcode | Legame, riferimento e SSA esistenti sono sufficienti; respinta |
| Riutilizzare il legame `RisultatoIntero` di PNT-0393 | Mantiene i formati e rende osservabile la proprietà richiesta; adottata |

## 5. Specifica / soluzione

### 5.1 Forma sorgente candidata

La forma positiva conserva le otto procedure di PNT-0470 e termina con:

```text
funzione principale() restituisce Intero.
sia r: RisultatoIntero = controllaTipi(0, sondaTipi(1)).
restituisce combina(
  coordinaDiagnostica(preparaFase(elemento(sequenza(1, 2), 0, 0))),
  controllaSintassi(0, sondaSintassi(1)),
  recupera(r, 1)
).
```

Il nome locale è il simbolo stabile `r`, viene risolto nello stesso corpo e non
può essere sostituito da un simbolo diverso. Il riconoscitore chiuso usa questa
forma minima per conservare sei byte di margine nel proprio involucro SeedBC;
non introduce quindi una regola generale sui nomi locali. Inizializzatore, valore atteso, sonda,
verificatore, ripiego, arità e ordine differenti restano fuori dalla classe
delimitata. L'uscita osservabile resta 42.

### 5.2 Confini binari e risorse

T0Z1 usa il nodo di legame `18` di tipo `RisultatoIntero` e indice locale zero;
`recupera` contiene il riferimento locale `19` con lo stesso tipo e indice.
RIG1 valuta l'inizializzatore una volta prima dell'espressione restituita, ne
riusa il valore SSA nel salto su somma e non emette istruzioni per il nome.

Il documento conserva otto procedure. Il limite dei valori virtuali resta
sedici e quello delle celle interne indirizzabili resta 32. Nessun tag, opcode,
tipo, formato o contratto di chiamata viene esteso.

## 6. Proprietà

### 6.1 Proprietà garantite

- le forme PNT-0449…0470 restano byte-identiche;
- inizializzatore, sonda e verificatore sono valutati una sola volta;
- T0Z1 conserva tipo e indice del legame e del riferimento;
- RIG1 elimina il nome ma conserva ordine, dipendenza e singolo valore SSA;
- il recupero converge mediante due bracci e un parametro di unione;
- sorgenti e artefatti con nome, tipo, indice o uso corrotti sono rifiutati;
- T0Z1, RIG1, TALO e Mach-O pre-firma sono deterministici;
- il comando pubblico termina con 42 e i prodotti restano sotto `FILE_CAP`.

### 6.2 Proprietà non garantite

La proposta non introduce locali mutabili, più risultati locali nel chiamante,
provenienza diagnostica, moduli della fase o un profilo pubblico. Non consolida
T0Z1 o RIG1 nel canone.

## 7. Verifica

1. Confrontare il T0Z1 Seed con l'oracolo indipendente e ricodificarlo.
2. Verificare tag, tipo e indice del legame e del riferimento locale.
3. Verificare che RIG1 contenga una sola catena `sondaTipi`/`controllaTipi`,
   seguita dal salto su somma e dall'unione usata in `combina`.
4. Ricodificare ed eseguire RIG1 ottenendo 42.
5. Rifiutare sorgenti con nome, tipo, inizializzatore o riferimento illeciti e
   mutazioni T0Z1/RIG1 dei relativi confini.
6. Produrre TALO, collegare il Mach-O ed eseguire il comando pubblico.
7. Ripetere la catena positiva e casi negativi nella macchina di Fondazione.
8. Misurare l'ingresso massimo e rigenerare i prodotti SeedBC dipendenti.

Il vettore
[`osservazioni-fase-legame-ripiego-verificato.tale`](../vettori/nucleo-semantico/osservazioni-fase-legame-ripiego-verificato.tale)
costituisce l'evidenza positiva.

| Artefatto del vettore | Dimensione | SHA-256 |
| --- | ---: | --- |
| Sorgente TALE | 1.621 byte | `ffec9365361db49746238c26935ce6280beb3343c4314c748f95c52bf009dffc` |
| T0Z1 | 1.065 byte | `711c9a44371ae633a81744e68a95d8a0114496af9919e23039f05bd5057dda5d` |
| RIG1 | 1.218 byte | `d54b6f783b3b3ce3f82afc762ebd1875fa9340fedec0112f027cf4693df77bc2` |
| TALO | 1.844 byte | `3126a5cf0522ece7d198f4ae2a4181354f00dc7110faf7fb25efc00f472d4c56` |

I prodotti SeedBC rigenerati misurano 64.098 byte (parte anteriore), 19.607
byte (trasformatore), 65.470 byte (validatore) e 62.332 byte (parte
posteriore), con SHA-256 rispettivamente
`83251ecc7fc6b2bdc3d32b7e3f7868842080ad184b8c0a7a6ff4e74bf2ec8f37`,
`560ed3f26400b83cd79eb7a4455ec71feb12f63c0de37a92295a674bb8abfbf9`,
`66224d3d23cb0e0522ea1270f1bad7094950036c32f080d672d333ffeb11eb12`
e `d87fe7a44d70481961cc11c4b6c7ccb7e74d867c3c7e4c0771781922218be6a3`.
L'involucro di prova con 2.048 byte di ingresso misura 65.530 byte e lascia
sei byte sotto `FILE_CAP`; quello che incorpora il vettore positivo misura
65.034 byte e ne lascia 502. La compattazione applicata agli involucri
transitori con sorgente incorporato conserva inoltre il percorso storico
PNT-0411 a 62.546 byte, con 2.990 byte di margine e T0Z1 invariata.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Accettare un riferimento diverso dal legame | Confronto nominale e indice T0Z1 esatto |
| Rivalutare l'inizializzatore | Conteggio della sola catena di chiamate in T0Z1 e RIG1 |
| Alterare l'ordine degli effetti futuri | Inizializzatore emesso prima del corpo secondo la semantica dei legami |
| Esaurire `FILE_CAP` | Riuso degli slot fuori vita e misura del caso massimo |

## 9. Evoluzione e compatibilità

Il prossimo incremento utile può inoltrare il locale strutturato a una
procedura distinta oppure applicare lo stesso schema a un'altra grammatica
composta. Ogni variazione osservabile richiede una proposta dedicata.

## 10. Profili

La proposta non introduce un profilo pubblico. Estende soltanto la classe
candidata PNT-0411 riconosciuta dal comando unificato.

## 11. Riferimenti

- [PNT-0393](PNT-0393-legame-locale-risultato-interprocedurale.md)
- [PNT-0470](PNT-0470-ripiego-verificato-totalizzazione.md)
- [`progetto-tale.md`](../../agentic/progetto-tale.md)
- [`SCALA-AUTOSUFFICIENZA.md`](../../progetto/SCALA-AUTOSUFFICIENZA.md)
- [`STRATEGIA-DI-AUTOCOMPILAZIONE.md`](../../progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md)
