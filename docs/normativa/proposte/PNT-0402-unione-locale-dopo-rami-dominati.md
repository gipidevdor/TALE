---
pnt: 0402
titolo: "Unione locale dopo rami dominati"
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
  - 0401
grado: G2
---

# PNT-0402 — Unione locale dopo rami dominati

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0402 |
| Titolo | Unione locale dopo rami dominati |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-26 / 2026-08-26 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0363…0366, PNT-0392, PNT-0394, PNT-0401 |
| Grado | G2 |
| Stato attuativo | Candidato attuato e verificato fino al Mach-O nativo; resta Bozza |

## 2. Abstract

La proposta estende PNT-0401 nominando il valore scelto da due rami esclusivi
e consumandolo in un calcolo locale successivo. TALE-0 conserva il terzo
legame dipendente; RIG1 introduce un blocco `unione` con parametro tipato,
riceve da entrambi i predecessori il solo valore del ramo eseguito e rende il
parametro disponibile alla somma successiva.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Calcoli che scelgono un valore in rami esclusivi e continuano con una trasformazione comune |
| Proprietà del compilatore | Costruzione e validazione di un'unione SSA tipata, con argomenti d'arco ordinati e consumo nel blocco successore |
| Avvicinamento a `talec` in TALE | Analisi e trasformazioni possono convergere da due decisioni in uno stato uniforme senza duplicare la continuazione |

PNT-0401 provava il riuso di una definizione dominante dentro due rami, ma i
rami terminavano direttamente. Non provava che valori definiti separatamente
potessero confluire, conservare il tipo e alimentare un calcolo comune. Il
nuovo varco aggiunge questa proprietà senza cambiare firma pubblica o ABI.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Duplicare `più incremento` nei due rami | Non prova la continuazione comune e duplica il lavoro |
| Rendere visibile fuori dal ramo una delle due definizioni | Viola la dominanza e dipende dal cammino non eseguito |
| Introdurre subito valori `phi` generali e cicli | Estende il perimetro oltre il requisito concreto |
| Usare un blocco con parametro e due `salta_con` | Rende espliciti tipo, arità e provenienza dei valori; scelta adottata |

La condizione confronta `incremento` con `base`, già disponibili, invece di
materializzare un ulteriore letterale RI. Così il dimostratore resta nel
contratto corrente di sedici celle effettivamente indirizzabili e non richiede
un aumento di soglia estraneo alla nuova proprietà semantica.

## 5. Specifica / soluzione

### 5.1 Profilo sorgente

Il corpo canonico di `gestisce` è:

```text
sia parziale: Intero = base più incremento.
sia scelto: Intero = se incremento uguale base allora parziale più incremento altrimenti parziale più base.
sia ripiego: Intero = scelto più incremento.
restituisce recupera(esito, ripiego).
```

La firma resta `(RisultatoIntero, Intero, Intero) → Intero`. Il vettore
canonico è
[`unione-locale-post-ramo-parametro-risultato-interprocedurale.tale`](../vettori/nucleo-semantico/unione-locale-post-ramo-parametro-risultato-interprocedurale.tale).

### 5.2 TALE-0 e T0Z1

T0Z1 conserva tre legami immutabili. Il secondo contiene l'alternativa; il
terzo legge il locale uno `scelto` e lo somma a `incremento`. Il documento
canonico misura 366 byte. Ordine, categorie, indici e operandi sono parte del
profilo chiuso.

### 5.3 RIG1 e unione tipata

`gestisce` contiene sei blocchi ordinati:

1. `ingresso` separa `successo` ed `errore` mediante `salta_somma`;
2. `successo` restituisce il contenuto composto;
3. `errore` riceve codice, base e incremento, definisce
   `%5 = somma(%3, %4)`, confronta `%4` con `%3` e salta ai due rami;
4. `ripiego_vero` definisce `%7 = somma(%5, %4)` e invia `%7` a `unione`;
5. `ripiego_falso` definisce `%8 = somma(%5, %3)` e invia `%8` a `unione`;
6. `unione` riceve `%9: Intero`, definisce `%10 = somma(%9, %4)` e lo
   restituisce.

Entrambi gli archi verso `unione` devono avere esattamente un argomento
`Intero`. `%7` resta invisibile al ramo falso, `%8` al ramo vero ed entrambi
restano invisibili direttamente nel blocco di unione; la continuazione legge
soltanto il parametro `%9`. La RIG1 canonica misura 416 byte.

Il prodotto Seed realizza il profilo con riconoscitori chiusi byte-esatti e
continua a usare la validazione semantica condivisa; non propone ancora un
produttore Seed generale per grafi arbitrari.

### 5.4 Valutazione, ABI e risorse

L'interprete RI trasferisce al parametro di unione il valore del solo ramo
eseguito. Il ramo di successo non valuta né la selezione né il ripiego.

Variante e contenuto occupano `X0`/`X1`, `base` occupa `X2` e `incremento`
occupa `X3`. `gestisce` possiede undici destinazioni, tre parametri e un
parametro composto. Il fotogramma riserva ventisei posizioni da sedici byte;
sedici celle, fino all'indice quindici, sono effettivamente indirizzate e
restano nella portata candidata corrente.

## 6. Proprietà

### 6.1 Proprietà garantite

- un solo blocco di continuazione dopo i due rami esclusivi;
- arità e tipo dell'argomento d'arco uguali al parametro di unione;
- rifiuto degli usi diretti di definizioni appartenenti ai blocchi fratelli;
- valutazione del solo ramo scelto e risultati discriminanti 42, 24 e 40;
- byte-identità Seed/oracolo per T0Z1, RIG1, AArch64, TALO e Mach-O;
- firma, ABI e limite di celle candidati invariati rispetto a PNT-0401;
- compatibilità byte per byte dei profili precedenti.

### 6.2 Proprietà non garantite

Restano esclusi cicli RI, valori `phi` generali, unioni con più di un valore
nel profilo chiuso, mutabilità, più risultati composti nella stessa firma,
spill generale e traboccamento aritmetico generalizzato.

## 7. Verifica

La verifica deve dimostrare:

1. equivalenza sorgente/TALE-0/T0Z1 e presenza del terzo legame dipendente;
2. grafo RIG1 a sei blocchi, due `salta_con` e parametro `%9` in `unione`;
3. rifiuto di riferimenti diretti a `%7`/`%8` dal fratello o dall'unione;
4. rifiuto di arità, tipo, destinazione e provenienza d'arco incompatibili;
5. non valutazione del ripiego per `successo(24)`;
6. byte-identità fra prodotto Seed e oracolo a ogni confine;
7. uscite RI e native 42, 24 e 40;
8. prodotti Seed riproducibili entro 65.536 byte.

### 7.1 Evidenza attuativa

Evidenza eseguita il 2026-08-26:

| Confine / proprietà | Misura / esito riproducibile |
| --- | --- |
| Sorgente canonico | 591 byte; SHA-256 `7bd91be9de9cda2865b686cab6e01b281a7d0405a9d549b362992694fa20f1b6` |
| T0Z1 | 366 byte; SHA-256 `c54f4d9831f5362f40e2a4c7b7f1c098d3f09c45d54f4e674590456f4516a745`; byte-identica fra Seed e oracolo |
| RIG1 | 416 byte; SHA-256 `21aedfb35d2fc211fc43d12890fe0a923efaf24671d314c7111206e44d967486` |
| Codice AArch64 | 488 byte; SHA-256 `4eb65e51e9e4deae62891eac6c9adab02a130d5684326c95d98875ad2aa26679` |
| TALO | 779 byte; SHA-256 `3c0cc1392d3c2c540af20bab9100a25d135f7cf363bc74efbf24c7a3a188ee21` |
| Mach-O pre-firma | 20.480 byte; SHA-256 `93d6297aa3bcbe5dd206b9170f90facde9f3bf04969450d0776744b7282a2f72`; uscita nativa 42 |
| Simboli | `_inizio` 0, `tenta` 12, `inoltra` 80, `gestisce` 136, `principale` 396 |
| Risorse `gestisce` | 11 destinazioni, 3 parametri, 1 parametro composto; 26 posizioni riservate, 16 indirizzate, massimo indice 15 |
| Stadi Seed osservabili | TALE→T0Z1 27.635 byte; T0Z1→RIG1 6.168; RIG1→TALO 32.774; TALO→Mach-O 7.932 |
| Variante `successo(24)` | T0Z1/RIG1/TALO 366/416/779 byte; uscita nativa 24; stadi Seed 27.647/6.168/32.774/7.932 byte |
| Variante base 10, incremento 10 | T0Z1/RIG1/TALO 366/416/779 byte; uscita nativa 40; stadi Seed 27.639/6.168/32.774/7.932 byte |
| Prove negative dedicate | Otto sorgenti nell'oracolo, otto sorgenti Seed, otto T0Z1 centrali, sei T0Z1 nella catena completa e otto RI/RIG1 di unione, oltre alle regressioni condivise, rifiutate |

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

PNT-0363…0366 e PNT-0392…0402 restano Bozze. Il validatore RIG1 generale
possedeva già parametri di blocco; la proposta li porta nel profilo del
risultato interprocedurale, mentre il produttore Seed resta chiuso al vettore
PNT-0402. I rischi principali sono leggere il valore del ramo non eseguito,
invertire gli argomenti d'arco o perdere il valore all'ingresso di `unione`;
le prove negative e le tre uscite native discriminano questi difetti.

## 9. Evoluzione e compatibilità

Le codifiche e gli artefatti PNT-0392…0401 restano byte-identici. Un incremento
successivo può aggiungere più legami risultato, una seconda componente
d'unione necessaria al compilatore oppure una struttura dati. Cicli e `phi`
generali richiedono una proposta dedicata.

## 10. Profili

Il profilo sorgente richiede le quattro funzioni canoniche, la firma ternaria
mista, tre legami `Intero`, il confronto ordinato `incremento uguale base`, le
somme ordinate descritte in §5.1, il locale due come ripiego e argomenti
letterali `0…65535`. Il profilo RIG1 richiede il grafo a sei blocchi descritto
in §5.3.

## 11. Domande aperte

1. Più legami o più componenti attraverso la stessa unione.
2. Più parametri risultato nella medesima firma.
3. `Risultato[T, E]` oltre la specializzazione intera.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0363…0366 e PNT-0392…0402 (Bozze);
`docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`;
`docs/agentic/policy-evidenze.md`.
