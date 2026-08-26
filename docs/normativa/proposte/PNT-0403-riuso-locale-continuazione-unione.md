---
pnt: 0403
titolo: "Riuso locale nella continuazione dell'unione"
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
  - 0402
grado: G2
---

# PNT-0403 — Riuso locale nella continuazione dell'unione

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0403 |
| Titolo | Riuso locale nella continuazione dell'unione |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-26 / 2026-08-26 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0363…0366, PNT-0392, PNT-0394, PNT-0402 |
| Grado | G2 |
| Stato attuativo | Candidato attuato e verificato fino al Mach-O nativo; resta Bozza |

## 2. Abstract

La proposta estende PNT-0402 riusando il parametro tipato di `unione` in due
calcoli locali successivi. Il ramo falso inoltra direttamente il valore
dominante, mentre il ramo vero ne produce uno nuovo. TALE-0 conserva quattro
legami dipendenti; RIG1 mantiene un solo parametro di unione e rende esplicito
che lo stesso valore alimenta sia `ripiego` sia `totale`.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Continuazioni che riusano il valore scelto in più trasformazioni dipendenti |
| Proprietà del compilatore | Identità, tipo e dominanza del parametro di unione sopravvivono a due consumatori nel medesimo successore |
| Avvicinamento a `talec` in TALE | Uno stato ricomposto da analisi alternative può alimentare più passi comuni senza duplicazione dei rami |

PNT-0402 consumava il valore unito una sola volta. Non distingueva un
parametro realmente riusabile da una sostituzione monouso. Questo varco
aggiunge il secondo consumatore senza cambiare firma, ABI o limite di memoria.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Duplicare `totale` nei due rami | Duplica la continuazione e non prova il riuso del parametro di unione |
| Definire un secondo parametro di unione | Inutile: entrambi i calcoli dipendono dallo stesso valore scelto |
| Calcolare un valore nuovo anche nel ramo falso | Consuma una destinazione senza aggiungere una proprietà semantica |
| Inoltrare direttamente `parziale` dal ramo falso | Conserva il significato, libera una destinazione e mantiene sedici celle indirizzate; scelta adottata |

## 5. Specifica / soluzione

### 5.1 Profilo sorgente

Il corpo canonico di `gestisce` è:

```text
sia parziale: Intero = base più incremento.
sia scelto: Intero = se incremento uguale base allora parziale più incremento altrimenti parziale.
sia ripiego: Intero = scelto più incremento.
sia totale: Intero = scelto più ripiego.
restituisce recupera(esito, totale).
```

La firma resta `(RisultatoIntero, Intero, Intero) → Intero`. Il vettore è
[`riuso-locale-continuazione-unione-parametro-risultato-interprocedurale.tale`](../vettori/nucleo-semantico/riuso-locale-continuazione-unione-parametro-risultato-interprocedurale.tale).

### 5.2 TALE-0 e T0Z1

T0Z1 conserva quattro legami immutabili. `scelto` contiene l'alternativa;
`ripiego` legge il locale uno; `totale` legge i locali uno e due; il recupero
legge il locale tre. Il ramo falso dell'alternativa è il riferimento diretto
al locale zero. Il documento canonico misura 382 byte.

### 5.3 RIG1

`gestisce` contiene sei blocchi ordinati:

1. `ingresso` separa `successo` ed `errore`;
2. `successo` restituisce il contenuto composto;
3. `errore` riceve codice, base e incremento, definisce `%5`, confronta `%4`
   con `%3` e salta ai due rami;
4. `ripiego_vero` definisce `%7 = somma(%5, %4)` e invia `%7` a `unione`;
5. `ripiego_falso` invia direttamente `%5` a `unione`;
6. `unione` riceve `%8: Intero`, definisce `%9 = somma(%8, %4)`, quindi
   `%10 = somma(%8, %9)` e restituisce `%10`.

Entrambi gli archi verso `unione` hanno un argomento `Intero`. La
continuazione può leggere soltanto `%8`, non le definizioni dei predecessori.
La RIG1 canonica resta di 416 byte: gli otto byte eliminati dal ramo falso
compensano gli otto byte della seconda somma nel blocco `unione`.

Il prodotto Seed riconosce il profilo chiuso byte-esatto. Non viene proposto
un produttore generale per grafi arbitrari.

### 5.4 Valutazione, ABI e risorse

Il percorso di successo non valuta il ripiego. Nel percorso d'errore viene
eseguito un solo ramo e il parametro di unione viene letto due volte.

Variante e contenuto occupano `X0`/`X1`, `base` occupa `X2` e `incremento`
occupa `X3`. `gestisce` possiede undici destinazioni, tre parametri e un
parametro composto. Il fotogramma riserva ventisei posizioni da sedici byte;
sedici celle, fino all'indice quindici, sono effettivamente indirizzate.

## 6. Proprietà

### 6.1 Proprietà garantite

- un solo blocco di continuazione per i due rami;
- inoltro diretto di una definizione dominante dal ramo falso;
- due consumatori distinti dello stesso parametro di unione;
- rifiuto di usi diretti delle definizioni dei predecessori;
- risultati discriminanti 42, 24 e 70;
- byte-identità Seed/oracolo per T0Z1, RIG1, AArch64, TALO e Mach-O;
- firma, ABI e limite di celle invariati rispetto a PNT-0402;
- compatibilità byte per byte dei profili precedenti.

### 6.2 Proprietà non garantite

Restano esclusi cicli RI, valori `phi` generali, più parametri nel medesimo
blocco di unione, mutabilità, più risultati composti nella stessa firma, spill
generale e traboccamento aritmetico generalizzato.

## 7. Verifica

La verifica deve dimostrare:

1. equivalenza sorgente/TALE-0/T0Z1 e presenza dei quattro legami;
2. grafo RIG1 a sei blocchi, con inoltro diretto `%5` dal ramo falso;
3. due somme nella continuazione che leggono entrambe `%8`;
4. rifiuto di riferimenti, indici locali, argomenti d'arco e destinazioni incompatibili;
5. non valutazione del ripiego per `successo(24)`;
6. byte-identità fra prodotto Seed e oracolo a ogni confine;
7. uscite RI e native 42, 24 e 70;
8. prodotti Seed riproducibili entro 65.536 byte.

### 7.1 Evidenza attuativa

Evidenza eseguita il 2026-08-26:

| Confine / proprietà | Misura / esito riproducibile |
| --- | --- |
| Sorgente canonico | 622 byte; SHA-256 `beb3868c65b21ccd90647dec153b387f7f4abbf6d748f1dd4e44ce5b97449c19` |
| T0Z1 | 382 byte; SHA-256 `5444158bec1b80a7055212482686b0b61b136f73220525ded8505561bc9dc33e`; byte-identica fra Seed e oracolo |
| RIG1 | 416 byte; SHA-256 `bed5bb1c612dc7a65bf03b802a3bc54878564184de767781b7bca53bc0eb12af` |
| Codice AArch64 | 488 byte; SHA-256 `012850768be8d331317508b2c0f8c3589607c302d6aee5441c8b9863e6878221` |
| TALO | 779 byte; SHA-256 `96f61830bd7cc5364974d4e34cefee487a8f0e88efe36783477f90543eb5ca34` |
| Mach-O pre-firma | 20.480 byte; SHA-256 `1bc22255a6bb92faf78d7b6d211a8fc0165e5bf5441c539cba5dd61b1d9c0912`; uscita nativa 42 |
| Simboli | `_inizio` 0, `tenta` 12, `inoltra` 80, `gestisce` 136, `principale` 396 |
| Risorse `gestisce` | 11 destinazioni, 3 parametri, 1 parametro composto; 26 posizioni riservate, 16 indirizzate, massimo indice 15 |
| Stadi Seed osservabili | TALE→T0Z1 27.759 byte; T0Z1→RIG1 6.328; RIG1→TALO 32.774; TALO→Mach-O 7.932 |
| Variante `successo(24)` | T0Z1/RIG1/TALO 382/416/779 byte; uscita nativa 24; stadi Seed 27.771/6.328/32.774/7.932 byte |
| Variante base 10, incremento 10 | T0Z1/RIG1/TALO 382/416/779 byte; uscita nativa 70; stadi Seed 27.763/6.328/32.774/7.932 byte |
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

PNT-0363…0366 e PNT-0392…0403 restano Bozze. I rischi principali sono
ricreare inutilmente il valore nel ramo falso, confondere il parametro `%8`
con `%7`, perdere il primo operando nella seconda somma o accettare un uso
prima della definizione. Le prove negative e le tre uscite native discriminano
questi difetti.

## 9. Evoluzione e compatibilità

Le codifiche e gli artefatti PNT-0392…0402 restano byte-identici. Un incremento
successivo può aggiungere una seconda componente d'unione, più risultati
locali o una struttura dati. Cicli e `phi` generali richiedono una proposta
dedicata.

## 10. Profili

Il profilo sorgente richiede le quattro funzioni canoniche, la firma ternaria
mista, quattro legami `Intero`, il confronto ordinato, i riferimenti e le
somme di §5.1 e argomenti letterali `0…65535`. Il profilo RIG1 richiede il
grafo a sei blocchi descritto in §5.3.

## 11. Domande aperte

1. Più componenti attraverso la stessa unione.
2. Più parametri risultato nella medesima firma.
3. `Risultato[T, E]` oltre la specializzazione intera.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0363…0366 e PNT-0392…0403 (Bozze);
`docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`;
`docs/agentic/policy-evidenze.md`.
