---
pnt: 0474
titolo: "Due risultati locali distinti nel chiamante"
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
  - 0471
  - 0472
  - 0473
grado: G2
---

# PNT-0474 — Due risultati locali distinti nel chiamante

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0474 |
| Titolo | Due risultati locali distinti nel chiamante |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-15 / 2026-09-15 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005…0007, PNT-0013, PNT-0316, PNT-0319, PNT-0323, PNT-0324, PNT-0351, PNT-0363, PNT-0365, PNT-0366, PNT-0369, PNT-0371, PNT-0372, PNT-0393, PNT-0411, PNT-0414, PNT-0416, PNT-0422, PNT-0443, PNT-0445…0473 |
| Grado | G2 |
| Stato attuativo | Implementata come candidata; catena diretta, VM e casi ostili verificati |

## 2. Abstract

La proposta estende il chiamante di PNT-0473 con un secondo legame locale
`s: RisultatoIntero`, prodotto da `controllaSintassi`. `s` attraversa la
procedura identità `inoltraDiagnostica`, mentre il precedente `r`, prodotto da
`controllaTipi`, resta lo scrutinio del `recupera` terminale. Il grafo conserva
così due valori strutturati distinti fino ai rispettivi consumatori, senza
nuovi tipi, tag, opcode, ABI, formati o profili pubblici. La proposta è
**Bozza** e non modifica il canone Accettato.

## 3. Motivazione

Uno stadio di compilazione deve poter mantenere simultaneamente diagnostiche
provenienti da verifiche differenti e applicare a ciascuna una politica
diversa. Il solo riuso di PNT-0473 dimostra l'identità di un valore; non
dimostra che due produzioni composte convivano nello stesso ambito senza essere
fuse, scambiate o rivalutate.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Chiamanti con due risultati locali immutabili distinti e consumatori strutturali differenti |
| Nuova proprietà del compilatore | Due produzioni composte conservano identità, indice locale e valore SSA separati attraverso inoltro e recupero |
| Avvicinamento a `talec` in TALE | Più esiti di fase possono restare disponibili nello stesso stadio prima della politica diagnostica finale |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare un solo locale e produrre l'altro inline | Non esercita la coesistenza dei risultati nell'ambito; respinta |
| Riutilizzare `r` per entrambe le produzioni | Introduce sovrascrittura e perde l'identità distinta; respinta |
| Inserire una coppia o un contenitore nuovo | Estenderebbe inutilmente tipi e rappresentazione; respinta |
| Due legami immutabili annidati | Usa i contratti esistenti e rende verificabile ogni arco; adottata |

## 5. Specifica / soluzione

### 5.1 Forma sorgente candidata

Le nove procedure e la procedura identità di PNT-0473 restano invariate. Il
solo corpo terminale diventa:

```text
funzione principale() restituisce Intero.
sia r: RisultatoIntero = controllaTipi(0, sondaTipi(1)).
sia s: RisultatoIntero = controllaSintassi(0, sondaSintassi(1)).
restituisce combina(
  coordinaDiagnostica(preparaFase(elemento(sequenza(1, 2), 0, 0))),
  inoltraDiagnostica(s),
  recupera(r, 1)
).
```

`r` e `s` sono rispettivamente i locali zero e uno di `principale`. Entrambi
hanno tipo `RisultatoIntero`, sono prodotti una sola volta e restano
immutabili. L'inoltro deve ricevere esclusivamente `s`; il recupero deve
scrutinare esclusivamente `r`. Nome, ordine, tipo, produttore o consumatore
scambiati restano fuori dalla classe delimitata. L'uscita osservabile resta 42.

### 5.2 Confini binari e risorse

T0Z1 conserva i due legami come nodi `18` annidati, con indici zero e uno e
riferimenti locali `19` distinti. RIG1 costruisce la catena sintattica in `%7`
e `%8`, passa `%8` all'inoltratore e conserva il risultato della catena dei tipi
in `%11` come discriminante di `salta_somma`. Nessuna delle due produzioni è
ricostruita o condivisa con l'altra.

Il limite dei valori virtuali resta sedici e quello delle celle interne
indirizzabili resta 32. L'involucro sorgente usa una codifica reversibile di
lessemi ricorrenti soltanto quando riduce il carico; ingressi non comprimibili
restano materializzati direttamente. `FILE_CAP` rimane 65.536 byte.

## 6. Proprietà

### 6.1 Proprietà garantite

- le forme PNT-0449…0473 restano byte-identiche nei confini T0Z1 e RIG1;
- i due inizializzatori sono valutati una sola volta e in ordine;
- `r` e `s` hanno indici, produttori e usi distinti;
- soltanto `s` attraversa `inoltraDiagnostica`;
- soltanto `r` controlla il recupero terminale;
- T0Z1, RIG1, TALO e Mach-O pre-firma sono deterministici;
- sorgenti e artefatti con legami, produttori, riferimenti o usi scambiati sono rifiutati;
- la codifica dell'involucro ricostruisce il sorgente byte per byte;
- il comando pubblico termina con 42 e ogni prodotto resta sotto `FILE_CAP`.

### 6.2 Proprietà non garantite

La proposta non introduce collezioni generali di diagnostiche, locali mutabili,
alias, selezione dinamica del consumatore, moduli di fase o un profilo pubblico.
Non consolida T0Z1 o RIG1 nel canone.

## 7. Verifica

1. Confrontare il T0Z1 Seed con l'oracolo indipendente e ricodificarlo.
2. Verificare i due legami, gli indici locali e i riferimenti separati.
3. Verificare in RIG1 le due catene di produzione, l'inoltro di `%8` e il
   recupero controllato dal valore dei tipi.
4. Ricodificare ed eseguire RIG1 ottenendo 42.
5. Rifiutare sorgenti e mutazioni T0Z1/RIG1 che duplicano o scambiano i valori.
6. Produrre TALO, collegare il Mach-O ed eseguire il comando pubblico.
7. Ripetere la catena positiva e i casi negativi nella macchina di Fondazione.
8. Verificare ricostruzione byte-esatta e limite degli involucri esterni.

Il vettore
[`osservazioni-fase-due-risultati-locali.tale`](../vettori/nucleo-semantico/osservazioni-fase-due-risultati-locali.tale)
costituisce l'evidenza positiva. Le misure riproducibili sono:

| Evidenza | Misura / SHA-256 |
| --- | --- |
| Sorgente | 1.623 byte / `af51d7bad6bb4d03d49d577ebb607979773310b5b521d76987c70079c6c9b5b3` |
| T0Z1 | 1.138 byte / `52a7ad4812bc9b686f8a7cee320dc33a2722314c2badae0de525e5a6788d8e28` |
| RIG1 | 1.284 byte / `727559cead430017798067b34df333e6269f002eabd1e522a41dea33d0e1725a` |
| TALO | 1.975 byte / `fc4d95c74bbc002331bd92c4697497e4c4b1465d1970505245592b7c5affad71` |
| Involucro del vettore | 65.473 byte / `993e040bc08e2e781606412c05c4225afa85708b738d11a3d86c94912f6ab86b` |
| Parte anteriore componibile | 65.134 byte / `8116b637880c0b8f771e4e64c316a915a2e4590bfb239c963ad0ccbe02dcb1c6` |
| Trasformatore RIG1 | 19.607 byte / `560ed3f26400b83cd79eb7a4455ec71feb12f63c0de37a92295a674bb8abfbf9` |
| Validatore RIG1 | 57.286 byte / `e80725d4ac7eb48670aa76434ffb89210a0404e6a2dacd04bd3ea3d017ad78d9` |
| Parte posteriore RIG1 | 63.175 byte / `166b2cc5eedd66be94cca2b774c9a6b57307042b62eb13bd6d2b509e85d2068b` |

L'involucro positivo lascia 63 byte sotto `FILE_CAP`. Il caso limite uniforme
da 2.048 byte misura 64.118 byte e lascia 1.418 byte; la selezione adattiva
evita che l'escaping ingrandisca gli ingressi uniformi. Tre sorgenti, cinque
mutazioni T0Z1 e tre mutazioni RIG1 mirate sono rifiutate. I 56 percorsi diretti,
le 64 varianti e tutti i profili PNT-0449…0473 restano positivi e byte-identici.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Confondere `r` e `s` | Indici, produttori e consumatori verificati a ogni confine |
| Rivalutare uno degli inizializzatori | Conteggio delle due sole catene SSA e assenza di definizioni morte |
| Far controllare il recupero dall'esito inoltrato | Discriminante RIG1 e riferimento T0Z1 verificati separatamente |
| Esaurire `FILE_CAP` | Codifica reversibile adattiva e misure sia del vettore sia del caso uniforme massimo |

## 9. Evoluzione e compatibilità

Il prossimo incremento utile può far convergere esplicitamente i due risultati
in una procedura di politica oppure propagare la stessa capacità a un'altra
grammatica candidata. Ogni variazione osservabile richiede una proposta
dedicata.

## 10. Profili

La proposta non introduce un profilo pubblico. Estende soltanto la classe
candidata PNT-0411 riconosciuta dal comando unificato.

## 11. Riferimenti

- [PNT-0393](PNT-0393-legame-locale-risultato-interprocedurale.md)
- [PNT-0473](PNT-0473-inoltro-intermedio-risultato-locale.md)
- [`progetto-tale.md`](../../agentic/progetto-tale.md)
- [`SCALA-AUTOSUFFICIENZA.md`](../../progetto/SCALA-AUTOSUFFICIENZA.md)
- [`STRATEGIA-DI-AUTOCOMPILAZIONE.md`](../../progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md)
