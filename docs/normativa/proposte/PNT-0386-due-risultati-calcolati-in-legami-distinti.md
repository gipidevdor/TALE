---
pnt: 0386
titolo: "Due risultati calcolati in legami distinti"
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
  - 0385
grado: G2
---

# PNT-0386 — Due risultati calcolati in legami distinti

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0386 |
| Titolo | Due risultati calcolati in legami distinti |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-25 / 2026-08-25 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0318, PNT-0319, PNT-0324, PNT-0365, PNT-0366, PNT-0369, PNT-0385 |
| Grado | G2 |
| Stato attuativo | Candidato attuato e provato dal sorgente al Mach-O nativo sulla macchina Seed; la verifica completa è registrata in §7 |

## 2. Abstract

La proposta estende il percorso diretto candidato di PNT-0385 permettendo a
`principale` di inizializzare due legami immutabili `Intero` con due risultati
calcolati indipendentemente e di passarli, nell'ordine, a una chiamata binaria.

T0Z1 rappresenta i due ambiti con i tag di legame e riferimento locale già
esistenti. L'abbassamento RIG1 valuta una sola volta ciascun inizializzatore,
elimina i legami e conserva due valori virtuali distinti. Non vengono aggiunti
tag, istruzioni, formati, rilocazioni o regole ABI.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Procedure che nominano separatamente due risultati intermedi e li combinano in uno stadio successivo |
| Proprietà del compilatore | Due inizializzazioni di chiamata, due indici locali e due riferimenti restano distinti fino alla loro eliminazione verificabile nella RIG1 |
| Avvicinamento a `talec` in TALE | Uno stadio può conservare separatamente nodo e contesto, oppure valore e configurazione, prima di passarli a una trasformazione |

L'incremento rende osservabili perdita di un legame, alias fra indici,
ricalcolo, inversione dei riferimenti e uso del risultato sbagliato. Il vettore
mantiene la discriminazione di PNT-0385: l'ordine errato produce 54 anziché 42.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Lasciare le chiamate incorporate negli argomenti | Già coperto da PNT-0385; non prova due identità locali |
| Usare un solo legame per entrambi gli argomenti | Non conserva due risultati distinti; respinta |
| Generalizzare subito una quantità arbitraria di legami di chiamata | Richiede un contratto di risorse più ampio e non è necessario al varco minimo; rinviata |
| Riutilizzare i tag T0Z1 18 e 19 | Rappresentano già esattamente legame scalare e riferimento risolto; proposta |

## 5. Specifica / soluzione

### 5.1 Profilo sorgente

Il documento contiene esattamente tre procedure, nell'ordine seguente:

1. la procedura binaria senza effetti del profilo PNT-0382, con un legame
   `Intero`, un prodotto binario locale e risultato `Intero`;
2. la procedura trasformatrice unaria senza effetti di PNT-0383;
3. `principale`, nullaria e con risultato `Intero`.

Il corpo di `principale` dichiara esattamente due legami immutabili `Intero`.
Ogni inizializzatore è una chiamata distinta alla procedura trasformatrice con
un solo letterale `Intero` rappresentabile su sedici bit senza segno. Il corpo
restituisce una chiamata alla procedura binaria con il primo e il secondo
legame rispettivamente nelle posizioni zero e uno.

Non sono ammessi nomi duplicati o confliggenti, un solo legame, un terzo
legame, inizializzatori letterali o dipendenti da altri legami, chiamate
interne con arità diversa da uno, riferimenti invertiti o duplicati, una quarta
procedura, ricorsione, effetti o profondità di chiamata maggiore di due.

### 5.2 Semantica

Il primo inizializzatore è valutato integralmente una volta, poi viene valutato
il secondo una volta. I risultati inizializzano indici locali distinti zero e
uno. La chiamata finale legge entrambi gli indici nello stesso ordine.

Il vettore canonico produce `primo = incrementa(9) = 10` e
`secondo = incrementa(21) = 22`; `calcola(primo, secondo)` restituisce 42.

### 5.3 Confini centrali

La T0Z1 contiene due nodi di legame scalare annidati. Ogni inizializzatore è
una chiamata unaria e il corpo più interno è la chiamata binaria con due
riferimenti locali distinti. L'abbassamento RIG1 emette costante e prima
chiamata, costante e seconda chiamata, poi la chiamata binaria con i due valori
virtuali; la RIG1 risultante coincide con quella di PNT-0385.

### 5.4 Compatibilità

TALE-Seed, T0Z1, RIG1, TALO, Mach-O e la convenzione di chiamata esistente non
cambiano. I profili diretti precedenti restano semanticamente e binariamente
invariati. La capacità è confinata al nuovo ingresso diretto candidato.

## 6. Proprietà

### 6.1 Proprietà garantite

- determinismo byte per byte degli artefatti prodotti;
- valutazione lessicale da sinistra a destra dei due inizializzatori;
- una sola emissione per ciascuna chiamata inizializzatrice;
- indici locali zero e uno distinti e riferimenti risolti nello stesso ordine;
- eliminazione dei legami soltanto dopo aver associato i due valori virtuali;
- verifica di nomi, tipi e arità prima dell'abbassamento;
- conservazione dei valori attraverso RIG1 e ABI;
- rifiuto totale delle forme sintatticamente valide ma fuori profilo.

### 6.2 Proprietà non garantite

La proposta non definisce più di due risultati nominati, inizializzatori
arbitrari, dipendenze fra i due legami, produttori diversi, riuso multiplo,
profondità illimitata, effetti, ricorsione o un contratto generale di risorse
per sequenze di legami calcolati.

## 7. Verifica

Il vettore `vettori/aggregati/due-risultati-calcolati-nominati.tale` deve
attraversare:

```text
TALE → T0Z1 → RIG1 → TALO → Mach-O → uscita 42
```

La verifica deve dimostrare:

1. coincidenza byte per byte fra macchina Seed e oracoli per T0Z1, RIG1, TALO
   e Mach-O;
2. presenza nella T0Z1 di due legami annidati con indici zero e uno, ciascuno
   inizializzato da una sola chiamata unaria;
3. presenza nella RIG1 di due chiamate unarie distinte seguite dalla chiamata
   binaria con argomenti nell'ordine dei valori prodotti;
4. coincidenza della RIG1 con il profilo non nominato PNT-0385 e uscita nativa
   42;
5. rifiuto di nomi, tipi, inizializzatori, quantità, riferimenti e ordine fuori
   profilo;
6. rifiuto di corruzioni T0Z1 che alterano indici, riferimenti, arità o
   dimensioni dei due legami.

Le evidenze riproducibili del candidato sono:

| Confine | Misura / risultato |
| --- | --- |
| Sorgente TALE | 461 byte |
| T0Z1 diretta | 301 byte, byte-identica all'oracolo |
| RIG1 | 240 byte, byte-identica all'oracolo e a PNT-0385 |
| TALO | 567 byte, byte-identico all'oracolo |
| Mach-O pre-firma | 20.480 byte, byte-identico all'oracolo |
| Frontend Seed transitorio | 64.722 byte, entro il limite di 65.536 byte |
| Esecuzione RI / nativa | stato 42 / stato 42 |
| Prove dedicate | una variante positiva, quattordici sorgenti fuori profilo e sei corruzioni T0Z1 |
| Suite condivisa T0Z1 | 41 forme, dodici prodotti diretti, tredici varianti, 141 ingressi sorgente/storici e 48 T0Z1 ostili |
| Suite condivisa RIG1 | 41 ingressi T0Z1, 14 RIG1 e cinque TALO ostili rifiutati |

I collegamenti riproducibili PNT↔codice↔prove e le misure finali degli
artefatti sono registrati secondo `docs/agentic/policy-evidenze.md`.

## 8. Rischi e interazioni

PNT-0318, PNT-0319, PNT-0324, PNT-0365, PNT-0366, PNT-0369, PNT-0385 e questa
proposta restano Bozze. PNT-0384 nomina un solo risultato composto e resta
ortogonale. Il prodotto transitorio conserva 814 byte di margine rispetto al
limite Seed; per evitare di superarlo, il costruttore del nuovo documento è
separato dal generatore parametrico condiviso.

## 9. Evoluzione e compatibilità

Un incremento successivo può usare due procedure produttrici diverse, rendere
uno dei risultati riusabile da più consumatori oppure definire una quantità
generale di legami con contratto di risorse esplicito. Nessuno di questi casi è
implicato dalla presente proposta.

## 10. Profili

Tre procedure; produttrice binaria `(Intero, Intero) → Intero` con legame e
prodotto; trasformatrice unaria `(Intero) → Intero`; `principale` nullaria; due
legami `Intero` distinti inizializzati da chiamate unarie e passati in ordine a
una chiamata binaria.

## 11. Domande aperte

1. Procedure produttrici diverse nelle due inizializzazioni.
2. Riuso distinto di uno o entrambi i risultati nominati.
3. Contratto di risorse per quantità e profondità generali.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0318, PNT-0319, PNT-0324, PNT-0365, PNT-0366,
PNT-0369, PNT-0385 e questa proposta (Bozze); PNT-0384 (Bozza, interazione
ortogonale); `docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`;
`docs/agentic/policy-evidenze.md`.
