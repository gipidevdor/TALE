---
pnt: 0385
titolo: "Due risultati calcolati come argomenti"
stato: Bozza
tipo: Standard
creata: 2026-08-25
aggiornata: 2026-08-25
autori:
  - Giacomo Picchiarelli
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0318
  - 0319
  - 0324
  - 0365
  - 0366
  - 0369
  - 0383
grado: G2
---

# PNT-0385 — Due risultati calcolati come argomenti

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0385 |
| Titolo | Due risultati calcolati come argomenti |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-25 / 2026-08-25 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0318, PNT-0319, PNT-0324, PNT-0365, PNT-0366, PNT-0369, PNT-0383 |
| Grado | G2 |
| Stato attuativo | Candidato attuato e provato dal sorgente al Mach-O nativo sulla macchina Seed; la verifica completa è registrata in §7 |

## 2. Abstract

La proposta estende il percorso diretto candidato di PNT-0383 permettendo a
una chiamata binaria di ricevere due risultati calcolati indipendentemente.
Nel profilo dimostrativo, ciascun argomento è prodotto da una chiamata unaria
distinta e la procedura binaria esterna usa entrambe le posizioni.

T0Z1 e RIG1 rappresentano già chiamate annidate, arità binarie e valori
virtuali. La proposta compone tali capacità senza aggiungere tag, istruzioni,
formati, rilocazioni o regole ABI.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Procedure che combinano due risultati prodotti da stadi di calcolo indipendenti |
| Proprietà del compilatore | I risultati delle due chiamate interne restano distinti e alimentano le posizioni zero e uno della chiamata esterna nell'ordine sorgente |
| Avvicinamento a `talec` in TALE | Uno stadio può ricevere separatamente due risultati elaborati, come nodi e contesto o valore e configurazione |

L'incremento rende osservabili perdita, alias o inversione degli argomenti.
Il vettore sceglie valori per cui l'ordine errato produce 54 anziché 42.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Passare due letterali | Già coperto da PNT-0382; non prova risultati di chiamata |
| Nominare prima i due risultati | Prova legami e riferimenti, ma non due espressioni calcolate nelle posizioni della stessa chiamata; rinviata |
| Usare una somma simmetrica come procedura esterna | Non rende osservabile l'inversione delle posizioni; respinta |
| Riutilizzare la produttrice di PNT-0383 come chiamata esterna | La sua semantica pesa diversamente le due posizioni e isola il nuovo varco; proposta |

## 5. Specifica / soluzione

### 5.1 Profilo sorgente

Il documento contiene esattamente tre procedure, nell'ordine seguente:

1. la procedura binaria senza effetti del profilo PNT-0382, con un legame
   `Intero`, un prodotto binario locale e risultato `Intero`;
2. la procedura trasformatrice unaria senza effetti di PNT-0383, con corpo
   aritmetico puro che legge il proprio parametro;
3. `principale`, nullaria e con risultato `Intero`.

Il corpo di `principale` restituisce una chiamata alla prima procedura. I suoi
due argomenti sono due chiamate distinte alla procedura trasformatrice; ciascuna
riceve un solo letterale `Intero` rappresentabile su sedici bit senza segno.

Non sono ammessi argomenti letterali diretti, un solo argomento calcolato,
chiamate interne con arità diversa da uno, espressioni non letterali come
argomento interno, nomi di destinazione diversi, una quarta procedura,
ricorsione, effetti o profondità di chiamata maggiore di due.

### 5.2 Semantica

La prima chiamata unaria è valutata integralmente, poi è valutata la seconda.
I due risultati inizializzano rispettivamente le posizioni zero e uno della
chiamata binaria esterna. Ogni chiamata interna è eseguita una sola volta e
nessun risultato può sostituire l'altro.

Il vettore canonico produce `incrementa(9) = 10` e
`incrementa(21) = 22`; `calcola(10, 22)` restituisce 42, mentre l'inversione
degli argomenti restituirebbe 54.

### 5.3 Confini centrali

La T0Z1 contiene tre dichiarazioni. Il corpo di `principale` è una chiamata
binaria con due nodi di chiamata unaria come argomenti. L'abbassamento RIG1
emette costante e prima chiamata, costante e seconda chiamata, quindi la
chiamata binaria con i due valori virtuali distinti. La parte posteriore
conserva lo stesso ordine nelle istruzioni AArch64.

### 5.4 Compatibilità

TALE-Seed, T0Z1, RIG1, TALO, Mach-O e la convenzione di chiamata esistente non
cambiano. I profili diretti precedenti restano semanticamente e binariamente
invariati. La capacità è confinata al nuovo ingresso diretto candidato.

## 6. Proprietà

### 6.1 Proprietà garantite

- determinismo byte per byte degli artefatti prodotti;
- valutazione da sinistra a destra delle due chiamate interne;
- una sola emissione per ciascun risultato calcolato;
- distinzione fra i due valori virtuali e le due posizioni esterne;
- verifica delle arità unaria e binaria prima dell'abbassamento;
- conservazione dei valori attraverso T0Z1, RIG1 e ABI;
- rifiuto totale delle forme sintatticamente valide ma fuori profilo.

### 6.2 Proprietà non garantite

La proposta non definisce più di due argomenti calcolati, trasformazioni
interne diverse, espressioni arbitrarie negli argomenti interni, profondità
illimitata, valutazione pigra, effetti, ricorsione o un contratto generale di
risorse per alberi di chiamata.

## 7. Verifica

Il vettore `vettori/aggregati/due-risultati-calcolati.tale` deve attraversare:

```text
TALE → T0Z1 → RIG1 → TALO → Mach-O → uscita 42
```

La verifica deve dimostrare:

1. coincidenza byte per byte fra macchina Seed e oracoli per T0Z1, RIG1, TALO
   e Mach-O;
2. presenza nella RIG1 di due chiamate unarie distinte seguite dalla chiamata
   binaria con argomenti nell'ordine dei risultati prodotti;
3. ordine equivalente nelle chiamate AArch64 e uscita nativa 42;
4. rifiuto di nomi, firme, argomenti, arità, ordine e profondità fuori profilo;
5. rifiuto di corruzioni T0Z1 che alterano destinazione, arità o dimensioni di
   una delle tre chiamate.

Le evidenze riproducibili del candidato sono:

| Confine | Misura / risultato |
| --- | --- |
| Sorgente TALE | 399 byte |
| T0Z1 diretta | 269 byte, byte-identica all'oracolo |
| RIG1 | 240 byte, byte-identica all'oracolo |
| TALO | 567 byte, byte-identico all'oracolo |
| Mach-O pre-firma | 20.480 byte, byte-identico all'oracolo |
| Frontend Seed transitorio | 64.474 byte dopo la generalizzazione condivisa PNT-0386, entro il limite di 65.536 byte |
| Esecuzione RI / nativa | stato 42 / stato 42 |
| Prove dedicate | una variante positiva, dodici sorgenti fuori profilo e cinque corruzioni T0Z1 |
| Suite condivisa T0Z1 | 41 forme, dodici prodotti diretti, tredici varianti, 141 ingressi sorgente/storici e 48 T0Z1 ostili |
| Suite condivisa RIG1 | 41 ingressi T0Z1, 14 RIG1 e cinque TALO ostili rifiutati |

I collegamenti riproducibili PNT↔codice↔prove e le misure finali degli
artefatti sono registrati secondo `docs/agentic/policy-evidenze.md`.

## 8. Rischi e interazioni

PNT-0318, PNT-0319, PNT-0324, PNT-0365, PNT-0366, PNT-0369, PNT-0383 e questa
proposta restano Bozze. PNT-0384 resta un'estensione ortogonale che nomina un
solo risultato composto. Il rischio principale è riusare il primo valore per
entrambi gli argomenti o invertirne l'ordine; valori distinti e risultato
posizionale rendono osservabili entrambi gli errori.

## 9. Evoluzione e compatibilità

PNT-0386 propone di nominare separatamente i due risultati. Un incremento
ulteriore può usare due procedure produttrici diverse o definire una profondità
generale con contratto di risorse esplicito. Nessuno di questi casi è implicato
dalla presente proposta.

## 10. Profili

Tre procedure; produttrice binaria `(Intero, Intero) → Intero` con legame e
prodotto; trasformatrice unaria `(Intero) → Intero`; `principale` nullaria; due
chiamate unarie distinte come argomenti di una chiamata binaria.

## 11. Domande aperte

1. Due procedure produttrici distinte.
2. Produttrici diverse nelle due posizioni.
3. Limite normativo di profondità per alberi di chiamata generali.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0318, PNT-0319, PNT-0324, PNT-0365, PNT-0366,
PNT-0369, PNT-0383 e questa proposta (Bozze); PNT-0384 (Bozza, interazione
ortogonale); `docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`;
`docs/agentic/policy-evidenze.md`.
