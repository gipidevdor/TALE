---
pnt: 0404
titolo: "Due componenti nella stessa unione"
stato: Bozza
tipo: Standard
creata: 2026-08-26
aggiornata: 2026-08-26
autori:
  - Giacomo Picchiarelli
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0363
  - 0364
  - 0365
  - 0366
  - 0392
  - 0394
  - 0403
grado: G2
---

# PNT-0404 — Due componenti nella stessa unione

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0404 |
| Titolo | Due componenti nella stessa unione |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-26 / 2026-08-26 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0363…0366, PNT-0392, PNT-0394, PNT-0403 |
| Grado | G2 |
| Stato attuativo | Candidato attuato e verificato fino al Mach-O nativo; resta Bozza |

## 2. Abstract

La proposta estende PNT-0403 facendo convergere due componenti `Intero`
correlate attraverso la stessa unione. Ciascun predecessore fornisce entrambi
gli argomenti nello stesso ordine; il blocco `unione` li riceve in due
parametri tipati distinti e li riusa in due somme dipendenti. La firma
pubblica, l'ABI e il limite di memoria restano invariati.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Continuazioni comuni che ricompongono più valori correlati scelti da rami esclusivi |
| Proprietà del compilatore | Arità, ordine, tipo e provenienza di due argomenti d'arco sopravvivono alla stessa unione |
| Avvicinamento a `talec` in TALE | Stato e metadati prodotti da analisi alternative possono convergere insieme senza duplicare la continuazione |

PNT-0403 provava il riuso di un solo parametro di unione. Non distingueva una
trasmissione realmente posizionale da un'implementazione specializzata per un
unico argomento. Questo varco esercita due componenti con valori diversi nel
ramo falso e coincidenti nel ramo vero, rendendo osservabili scambio, perdita
o alias accidentale dei parametri.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Costruire una coppia RI prima dell'unione | Aggiunge una rappresentazione composta e non prova l'arità degli archi |
| Usare due blocchi di unione separati | Perde la correlazione e duplica il controllo di flusso |
| Ricalcolare la seconda componente nella continuazione | Non prova il trasporto di due valori dai predecessori |
| Due argomenti ordinati e due parametri tipati nello stesso blocco | Verifica direttamente il contratto di unione mantenendo invariati firma e ABI; scelta adottata |

## 5. Specifica / soluzione

### 5.1 Profilo sorgente

Il corpo canonico di `gestisce` è:

```text
sia scelto: Intero = se incremento uguale base allora base altrimenti base più incremento.
sia passo: Intero = se incremento uguale base allora incremento altrimenti base.
sia ripiego: Intero = scelto più passo.
sia totale: Intero = scelto più ripiego.
restituisce recupera(esito, totale).
```

La firma resta `(RisultatoIntero, Intero, Intero) → Intero`. Il vettore è
[`due-componenti-unione-parametro-risultato-interprocedurale.tale`](../vettori/nucleo-semantico/due-componenti-unione-parametro-risultato-interprocedurale.tale).

### 5.2 TALE-0 e T0Z1

T0Z1 conserva quattro legami immutabili. `scelto` e `passo` contengono due
alternative con la medesima condizione; `ripiego` legge i locali zero e uno;
`totale` legge i locali zero e due; il recupero legge il locale tre. Il
documento canonico misura 403 byte.

### 5.3 RIG1

`gestisce` contiene sei blocchi ordinati:

1. `ingresso` separa `successo` ed `errore`;
2. `successo` restituisce il contenuto composto;
3. `errore` riceve codice, base e incremento, confronta incremento e base e
   salta ai due rami;
4. `ripiego_vero` invia base e incremento a `unione`;
5. `ripiego_falso` definisce la somma di base e incremento e invia la somma
   insieme a base;
6. `unione` riceve `%7: Intero` e `%8: Intero`, definisce
   `%9 = somma(%7, %8)`, quindi `%10 = somma(%7, %9)` e restituisce `%10`.

Entrambi gli archi verso `unione` hanno arità due e tipi
`(Intero, Intero)`. La continuazione può leggere soltanto `%7` e `%8`, non le
definizioni dei predecessori. La RIG1 canonica misura 417 byte.

Il prodotto Seed riconosce il profilo chiuso byte-esatto. Il validatore e la
parte posteriore trattano invece tutti gli argomenti di `salta_con` secondo
l'arità dichiarata del blocco destinazione; non viene proposto un produttore
generale per grafi arbitrari.

### 5.4 Valutazione, ABI e risorse

Il percorso di successo non valuta il ripiego. Nel percorso d'errore viene
eseguito un solo ramo e i due parametri d'unione alimentano la continuazione
comune.

Variante e contenuto occupano `X0`/`X1`, `base` occupa `X2` e `incremento`
occupa `X3`. `gestisce` possiede undici destinazioni, tre parametri e un
parametro composto. Il fotogramma riserva ventisei posizioni da sedici byte;
sedici celle, fino all'indice quindici, sono effettivamente indirizzate.

## 6. Proprietà

### 6.1 Proprietà garantite

- un solo blocco di continuazione per i due rami;
- due argomenti d'arco ordinati e due parametri `Intero` distinti;
- verifica di arità, tipo e definizione per ciascuna posizione;
- copia nella parte posteriore di ogni argomento nel parametro corrispondente;
- due calcoli dipendenti che riusano la prima componente;
- rifiuto di usi diretti delle definizioni dei predecessori;
- risultati discriminanti 42, 24 e 30;
- byte-identità Seed/oracolo per T0Z1, RIG1, AArch64, TALO e Mach-O;
- firma, ABI e limite di celle invariati rispetto a PNT-0403;
- compatibilità byte per byte degli artefatti prodotti per i profili precedenti.

### 6.2 Proprietà non garantite

Restano esclusi cicli RI, valori `phi` generali, parametri d'unione composti,
mutabilità, più risultati composti nella stessa firma, spill generale e
traboccamento aritmetico generalizzato.

## 7. Verifica

La verifica deve dimostrare:

1. equivalenza sorgente/TALE-0/T0Z1 e presenza dei quattro legami;
2. grafo RIG1 a sei blocchi e arità due dei due `salta_con` verso `unione`;
3. due parametri `Intero` con indici zero e uno e destinazioni distinte;
4. due somme nella continuazione con operandi ordinati;
5. rifiuto di arità, ordine, indici, tipi, riferimenti e destinazioni incompatibili;
6. non valutazione del ripiego per `successo(24)`;
7. byte-identità fra prodotto Seed e oracolo a ogni confine;
8. uscite RI e native 42, 24 e 30;
9. prodotti Seed riproducibili entro 65.536 byte.

### 7.1 Evidenza attuativa

Evidenza eseguita il 2026-08-26:

| Confine / proprietà | Misura / esito riproducibile |
| --- | --- |
| Sorgente canonico | 645 byte; SHA-256 `c35c85343879f98e85bdb4c0bbe891d4c98646695c686db7b37dd61d3e2c028c` |
| T0Z1 | 403 byte; SHA-256 `ef7b06268931d9cfe6733ebd41e8c98b6230bcf2bb32ec66782efa01ff94e310`; byte-identica fra Seed e oracolo |
| RIG1 | 417 byte; SHA-256 `982ebaa0a7e5350a183692d00131ae3e3c1967799243a2b40cda18d7bbba6a82` |
| Codice AArch64 | 488 byte; SHA-256 `e9c6d1d61673d20dd99b62054cbbcf9518360c76e3c148c8a90e076cfa596ecb` |
| TALO | 779 byte; SHA-256 `16874ff03406d66a0cd5f1e55d31a2ffa873bd9c867c1de92ed7249ff60d0c48` |
| Mach-O pre-firma | 20.480 byte; SHA-256 `c9fbaa7f2bad17a579646bd226cf3d5c7e8974515657829d084db4c92e23dba7`; uscita nativa 42 |
| Simboli | `_inizio` 0, `tenta` 12, `inoltra` 80, `gestisce` 136, `principale` 396 |
| Risorse `gestisce` | 11 destinazioni, 3 parametri, 1 parametro composto; 26 posizioni riservate, 16 indirizzate, massimo indice 15 |
| Stadi Seed osservabili | TALE→T0Z1 26.167 byte; T0Z1→RIG1 6.388; RIG1→TALO 32.778; TALO→Mach-O 7.932 |
| Variante `successo(24)` | T0Z1/RIG1/TALO 403/417/779 byte; uscita nativa 24; stadi Seed 26.179/6.388/32.778/7.932 byte |
| Variante base 10, incremento 10 | T0Z1/RIG1/TALO 403/417/779 byte; uscita nativa 30; stadi Seed 26.171/6.388/32.778/7.932 byte |
| Prove negative dedicate | Otto sorgenti nell'oracolo, otto sorgenti Seed, otto T0Z1 centrali, sei T0Z1 nella catena completa e otto RI/RIG1, oltre alle regressioni condivise, rifiutate |

I quattro stadi Seed delle tre varianti sono stati eseguiti separatamente
sulla macchina Seed. Gli artefatti coincidono con gli oracoli a ogni confine;
la firma ad hoc è applicata soltanto alle copie Mach-O eseguite.

Comandi riproducibili:

```text
python3 strumenti/verifica-funzioni-tale.py
python3 strumenti/verifica-nucleo-semantico-tale.py --run
python3 strumenti/verifica-tale0-semantica-seed.py
python3 strumenti/verifica-rig1-seed.py
python3 strumenti/prova-talec-rig1-vm.py
```

## 8. Rischi e interazioni

PNT-0363…0366 e PNT-0392…0404 restano Bozze. I rischi principali sono
perdere il secondo argomento, invertirne l'ordine, associare entrambi gli
argomenti allo stesso parametro, copiare soltanto il primo nella parte
posteriore o accettare una definizione visibile solo nel ramo fratello. Le
prove negative e le tre uscite native discriminano questi difetti.

## 9. Evoluzione e compatibilità

Le codifiche e gli artefatti prodotti per PNT-0392…0403 restano byte-identici.
Un incremento successivo può aggiungere più risultati locali, parametri
d'unione composti o una struttura dati. Cicli e `phi` generali richiedono una
proposta dedicata.

## 10. Profili

Il profilo sorgente richiede le quattro funzioni canoniche, la firma ternaria
mista, quattro legami `Intero`, due selezioni con la stessa condizione, i
riferimenti e le somme di §5.1 e argomenti letterali `0…65535`. Il profilo
RIG1 richiede il grafo a sei blocchi descritto in §5.3.

## 11. Domande aperte

1. Parametri d'unione composti o con tipi eterogenei.
2. Più parametri risultato nella medesima firma.
3. `Risultato[T, E]` oltre la specializzazione intera.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0363…0366 e PNT-0392…0404 (Bozze);
`docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`;
`docs/agentic/policy-evidenze.md`.
