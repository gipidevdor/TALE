---
pnt: 0405
titolo: "Risultato composto attraverso l'unione"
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
  - 0402
  - 0404
grado: G2
---

# PNT-0405 — Risultato composto attraverso l'unione

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0405 |
| Titolo | Risultato composto attraverso l'unione |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-26 / 2026-08-26 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0363…0366, PNT-0392, PNT-0402, PNT-0404 |
| Grado | G2 |
| Stato attuativo | Candidato attuato e verificato fino al Mach-O nativo; resta Bozza |

## 2. Abstract

La proposta consente a due rami esclusivi di produrre un intero
`RisultatoIntero`, farlo convergere in un solo parametro di blocco
`Somma[Intero,Intero]` e analizzarlo nella continuazione comune. Variante e
contenuto attraversano insieme gli archi `salta_con`; il blocco `unione`
esegue poi `salta_somma`. Le firme pubbliche, l'ABI dei risultati e i formati
binari restano invariati.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Alternative che producono un risultato tipato completo e lo totalizzano in una continuazione comune |
| Proprietà del compilatore | Un parametro di blocco composto conserva insieme discriminante, contenuto, tipo e provenienza attraverso l'unione |
| Avvicinamento a `talec` in TALE | Diagnostiche o esiti prodotti da analisi alternative possono convergere prima di una fase comune di recupero |

PNT-0402…0404 provano parametri di blocco scalari, anche multipli, ma non il
trasporto di un singolo valore logico disposto in due celle macchina. Senza
questo varco un backend potrebbe copiare soltanto la variante o soltanto il
contenuto e superare comunque le regressioni precedenti.

La modifica è osservabile nella RIG1: `parametro_blocco` ammette ora il tipo
composto già codificato per `RisultatoIntero`. Richiede pertanto una proposta
dedicata e non viene trattata come semplice aumento di soglia interno.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Analizzare la somma separatamente in ciascun ramo | Duplica la continuazione e non prova il trasporto del valore composto |
| Inoltrare variante e contenuto come due interi indipendenti | Perde il tipo logico del risultato e non esercita un parametro composto |
| Memorizzare il risultato in uno stato globale temporaneo | Introduce comportamento nascosto e rompe purezza e tracciabilità |
| Un parametro `Somma[Intero,Intero]` nell'unione | Conserva il valore tipato e riusa le regole esistenti di analisi totale; scelta adottata |

## 5. Specifica / soluzione

### 5.1 Profilo sorgente

Il vettore canonico definisce `tenta`, `inoltra` e `principale`:

```text
funzione tenta() restituisce RisultatoIntero.
restituisce errore(7).
funzione inoltra() restituisce RisultatoIntero.
restituisce tenta().
funzione principale() restituisce Intero.
restituisce recupera(se 42 uguale 0 allora successo(30) altrimenti inoltra(), 42).
```

Il vettore è
[`risultato-composto-attraverso-unione.tale`](../vettori/nucleo-semantico/risultato-composto-attraverso-unione.tale).
Il confronto e il ripiego condividono il letterale dominante `42`; il profilo
chiuso rifiuta una loro divergenza invece di normalizzarla implicitamente.

### 5.2 TALE-0 e T0Z1

TALE-0 conserva il tipo `Risultato[Intero,Intero]` per entrambi i rami della
selezione. Il ramo vero costruisce `successo(30)`, quello falso chiama
`inoltra`; `recupera` totalizza il risultato con ripiego 42. La T0Z1 canonica
misura 160 byte.

Il produttore diretto accetta soltanto la forma canonica senza legami locali,
con tre funzioni nullarie e letterali `0…65535`. Non viene proposto un
codificatore generale per alternative composte arbitrarie.

### 5.3 RIG1

`principale` contiene sei blocchi ordinati:

1. `ingresso` definisce i due letterali, li confronta e dirama;
2. `caso_inoltra` chiama `inoltra` e invia il risultato a `unione`;
3. `caso_successo` inietta il contenuto 30 nel lato successo e invia il
   risultato a `unione`;
4. `unione` riceve `%6: Somma[Intero,Intero]` e usa `salta_somma`;
5. `successo` riceve il contenuto intero e lo restituisce;
6. `errore` riceve il contenuto d'errore ma restituisce il ripiego dominante.

I due `salta_con` hanno arità uno: ciascun argomento occupa però due celle,
una per la variante e una per il contenuto. Il validatore controlla il tipo
del parametro rispetto a entrambi gli archi. La parte posteriore copia le due
celle nella destinazione composta prima del salto. La RIG1 canonica misura
325 byte.

Il produttore Seed riconosce il profilo chiuso byte-esatto. Validatore e parte
posteriore applicano invece la disposizione composta in base al tipo del
parametro del blocco destinazione, senza specializzare il nome di `unione`.

### 5.4 Valutazione, ABI e risorse

Viene valutato un solo ramo della selezione. Nel ramo falso `inoltra` conserva
il risultato di `tenta`; nel ramo vero non viene chiamata nessuna delle due
funzioni. L'analisi della somma avviene una volta sola dopo l'unione.

I risultati `RisultatoIntero` continuano a usare `X0` per la variante e `X1`
per il contenuto. `principale` possiede nove destinazioni, nessun parametro e
un parametro di blocco composto. Il fotogramma riserva diciotto posizioni da
sedici byte; sedici celle, fino all'indice quindici, sono effettivamente
indirizzate.

## 6. Proprietà

### 6.1 Proprietà garantite

- un solo parametro composto nella continuazione dei due rami;
- conservazione congiunta di variante e contenuto;
- verifica di arità logica, tipo, definizione e destinazione di entrambi gli archi;
- copia di entrambe le celle prima del trasferimento di controllo;
- analisi totale della somma soltanto dopo l'unione;
- risultati discriminanti 42, 24 e 30;
- byte-identità Seed/oracolo per T0Z1, RIG1, AArch64, TALO e Mach-O;
- ABI `X0`/`X1` e formati T0Z1/RIG1/TALO invariati;
- compatibilità byte per byte degli artefatti prodotti per i profili precedenti.

### 6.2 Proprietà non garantite

Restano esclusi cicli RI, valori `phi` generali, più parametri composti nello
stesso blocco, componenti diverse da `Intero`, somme annidate, mutabilità,
spill generale e traboccamento aritmetico generalizzato.

## 7. Verifica

La verifica deve dimostrare:

1. equivalenza sorgente/TALE-0/T0Z1 e tipo composto dei due rami;
2. grafo RIG1 a sei blocchi con un solo parametro composto in `unione`;
3. due `salta_con` di arità uno e tipo `Somma[Intero,Intero]`;
4. copia distinta della variante e del contenuto nella parte posteriore;
5. `salta_somma` successivo all'unione e parametri interi nei due casi;
6. rifiuto di tipo, arità, indice, destinazione, lato e contenuto incompatibili;
7. byte-identità fra prodotto Seed e oracolo a ogni confine;
8. uscite RI e native 42, 24 e 30;
9. prodotti Seed riproducibili entro 65.536 byte.

### 7.1 Evidenza attuativa

Evidenza eseguita il 2026-08-26:

| Confine / proprietà | Misura / esito riproducibile |
| --- | --- |
| Sorgente canonico | 263 byte; SHA-256 `187cce38689049325009f0deae5d07ff378acd5be6738a6befbf093afe1a1dd6` |
| T0Z1 | 160 byte; SHA-256 `ee752a5169949f993809fa0a909ef7c26dfb0ae1274adea5f840470d60e40f44`; byte-identica fra Seed e oracolo |
| RIG1 | 325 byte; SHA-256 `3d50a64c8c3f0fc7c5a22b2ad7c9a1fbeef801373165334cdf019c648273469d` |
| Codice AArch64 | 352 byte; SHA-256 `d9e23c35543d8f988a3727dc9792e47e86ea4fb626870a8af5ccb4d00075eccd` |
| TALO | 610 byte; SHA-256 `6c66e5d20291517810b9b17ff6bfb014233f89fe7dad1b9f6e29f6f8e6a6d539` |
| Mach-O pre-firma | 20.480 byte; SHA-256 `65ce3a410e259cb57abe84f4585f217aa4a3ba5b19b1f7077b91415f8b978204`; uscita nativa 42 |
| Simboli | `_inizio` 0, `tenta` 12, `inoltra` 80, `principale` 136 |
| Risorse `principale` | 9 destinazioni, 0 parametri, 1 parametro di blocco composto; 18 posizioni riservate, 16 indirizzate, massimo indice 15 |
| Stadi Seed osservabili | TALE→T0Z1 22.216 byte; T0Z1→RIG1 4.077; RIG1→TALO 34.215; TALO→Mach-O 7.256 |
| Variante `successo(24)` | T0Z1/RIG1/TALO 160/325/610 byte; uscita nativa 24; stadi Seed 22.228/4.077/34.215/7.256 byte |
| Variante confronto vero | T0Z1/RIG1/TALO 160/325/610 byte; uscita nativa 30; stadi Seed 22.220/4.077/34.215/7.256 byte |
| Prove negative dedicate | Otto sorgenti nell'oracolo, otto sorgenti Seed, otto T0Z1 centrali, sei T0Z1 nella catena completa e otto RI/RIG1, oltre alle regressioni condivise, rifiutate |

I quattro stadi Seed delle tre varianti sono eseguiti separatamente sulla
macchina Seed. Gli artefatti coincidono con gli oracoli a ogni confine; la
firma ad hoc è applicata soltanto alle copie Mach-O eseguite.

Comandi riproducibili:

```text
python3 strumenti/verifica-funzioni-tale.py
python3 strumenti/verifica-nucleo-semantico-tale.py --run
python3 strumenti/verifica-tale0-semantica-seed.py
python3 strumenti/verifica-rig1-seed.py
python3 strumenti/prova-talec-rig1-vm.py
```

## 8. Rischi e interazioni

PNT-0363…0366 e PNT-0392…0405 restano Bozze. I rischi principali sono
perdere il contenuto durante `salta_con`, scambiare variante e contenuto,
calcolare la destinazione secondaria con l'indice dell'origine, accettare due
tipi di ramo diversi o applicare `salta_somma` a una sola cella. Le prove
strutturali, negative e le tre uscite native discriminano questi difetti.

## 9. Evoluzione e compatibilità

Le codifiche e gli artefatti prodotti per PNT-0392…0404 restano byte-identici.
PNT-0406 propone il primo incremento successivo con due risultati locali
composti; più parametri composti o componenti eterogenee restano aperti. Cicli
e `phi` generali richiedono una proposta dedicata.

## 10. Profili

Il profilo sorgente richiede le tre funzioni nullarie canoniche, il recupero
di una selezione composta, il ramo vero `successo` letterale, il ramo falso
`inoltra()` e il medesimo letterale dominante nel confronto e nel ripiego. Il
profilo RIG1 richiede il grafo a sei blocchi descritto in §5.3.

## 11. Domande aperte

1. Più parametri composti nella stessa unione.
2. Componenti d'unione eterogenee o strutture annidate.
3. `Risultato[T, E]` oltre la specializzazione intera.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0363…0366 e PNT-0392…0405 (Bozze);
`docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`;
`docs/agentic/policy-evidenze.md`.
