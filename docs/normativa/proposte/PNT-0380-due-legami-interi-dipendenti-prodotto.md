---
pnt: 0380
titolo: "Due legami interi dipendenti nel prodotto"
stato: Bozza
tipo: Standard
creata: 2026-08-17
aggiornata: 2026-08-25
autori:
  - Giacomo Picchiarelli
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0319
  - 0324
  - 0365
  - 0366
  - 0369
  - 0379
grado: G2
---

# PNT-0380 — Due legami interi dipendenti nel prodotto

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0380 |
| Titolo | Due legami interi dipendenti nel prodotto |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-17 / 2026-08-25 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0319, PNT-0324, PNT-0365, PNT-0366, PNT-0369, PNT-0379 |
| Grado | G2 |
| Stato attuativo | Candidato completo da sorgente a Mach-O sulla macchina Seed; non estende il canone Accettato né TALE-Seed |

## 2. Abstract

La proposta estende il profilo candidato di PNT-0379 da uno a due legami
immutabili `Intero` in ordine lessicale. Il secondo inizializzatore deve leggere
il primo; le componenti del prodotto devono usare entrambi i legami. La T0Z1
conserva due legami annidati e la RIG1 valuta ciascun inizializzatore una volta,
riusandone i valori virtuali.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Prodotti alimentati da una breve catena di risultati intermedi nominati |
| Proprietà del compilatore | Ambiente lessicale ordinato con due valori scalari e dipendenza tra inizializzatori |
| Avvicinamento a `talec` in TALE | Consente di comporre dimensioni, scarti e risultati intermedi prima di costruire nodi strutturati |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Sostituire i nomi con letterali durante l'analisi | Non prova l'ambiente lessicale né il riuso dei valori; respinta |
| Duplicare il calcolo del secondo legame in ogni componente | Perde valutazione singola e condivisione; respinta |
| Introdurre subito un ambiente dinamico senza limite | Allarga il profilo oltre il minimo incremento verificabile; rinviata |
| Annidare due legami T0Z1 e riusarli in RIG1 | Riutilizza codifiche e ABI correnti; proposta |

## 5. Specifica / soluzione

### 5.1 Profilo sorgente

La procedura `principale` è nullaria e senza effetti. Contiene, nell'ordine:

1. un legame immutabile `Intero`, inizializzato da aritmetica pura su letterali;
2. un secondo legame immutabile `Intero`, inizializzato da aritmetica pura che
   legge il primo;
3. un legame `Vettore` inizializzato da `vettore(e0, e1)`;
4. un unico accesso statico totalizzato al vettore.

Le due componenti sono pure e, considerate insieme, leggono entrambi i legami.
Sono ammessi letterali, riferimenti ai due legami, parentesi e gli operatori
controllati `più`, `meno`, `per`. Non sono ammessi auto-riferimenti, riferimenti
in avanti, un terzo legame scalare, chiamate, effetti, indice calcolato, ripiego
calcolato o riuso del prodotto.

### 5.2 Semantica

Gli inizializzatori sono valutati una sola volta, nell'ordine sorgente. Il
secondo vede il primo, ma il primo non vede il secondo. Le componenti sono poi
valutate da sinistra a destra e leggono gli stessi valori immutabili.

### 5.3 Confini centrali

La T0Z1 annida due nodi di legame esistenti, con indici locali zero e uno. I
riferimenti locali impiegano il tag già definito. L'abbassamento RIG1 elimina i
legami lessicali e associa ciascun indice al valore virtuale prodotto dal suo
inizializzatore; non introduce istruzioni, tag o formati nuovi.

### 5.4 Compatibilità

Non cambiano TALE-Seed, T0Z1, RIG1, TALO o ABI. I profili diretti precedenti e
gli ingressi storici T0A1/T0D1 restano invariati. La capacità è confinata al
nuovo ingresso diretto candidato.

## 6. Proprietà

Gli indici locali sono contigui e seguono l'ordine sorgente. Ogni riferimento
è entro il proprio ambito. In RIG1 ogni inizializzatore produce una sola
istruzione o catena di istruzioni e tutti gli usi successivi nominano il valore
virtuale già prodotto.

## 7. Verifica

Il vettore `vettori/aggregati/calcolo-con-due-legami.tale` attraversa:

```text
TALE (203 byte) → T0Z1 (156 byte) → RIG1 (110 byte)
                → TALO (348 byte) → Mach-O (20.480 byte) → uscita 42
```

La RIG1 contiene, nell'ordine, inizializzazione `20`, inizializzazione `2` e
somma del secondo legame, somma della prima componente, inizializzazione `1` e
moltiplicazione della seconda, formazione, proiezione e ritorno. `%0` alimenta
il secondo legame e la prima componente; `%2` alimenta entrambe le componenti.
Il seedbc transitorio misura 46.510 byte dopo le estensioni condivise fino a
PNT-0385. Frontend, abbassatore, validatore,
backend, collegatore e Mach-O coincidono byte per byte con gli oracoli; la
macchina Seed e l'esecuzione nativa terminano con 42. Una variante testuale è
accettata; sono rifiutati dieci sorgenti fuori profilo e quattro corruzioni
T0Z1 aggiuntive di ordine, ambito e indice.

## 8. Rischi e interazioni

PNT-0319, PNT-0324, PNT-0365/0366/0369, PNT-0379 e questa proposta restano
Bozze. La trasformazione di livello usa un ambiente locale esplicito e separato dalle due
cache dei parametri; una prova interna compone un parametro e un legame e
verifica il ripristino lessicale. La parte anteriore del profilo resta nullaria: la
composizione sorgente con parametri richiede ancora una proposta dedicata.

## 9. Evoluzione e compatibilità

L'ambiente interno della trasformazione di livello non impone più il limite di due locali; un
incremento successivo può generalizzare la parte anteriore del compilatore e il relativo contratto di
risorse senza cambiare il significato o la codifica dei casi qui definiti.

## 10. Profili

Una procedura nullaria, due legami `Intero` dipendenti, un vettore binario
locale, componenti aritmetiche pure che leggono entrambi i valori, accesso
monouso statico, ripiego letterale e risultato `Intero`.

## 11. Domande aperte

1. Estensione del profilo sorgente oltre due legami, con contratto di risorsa osservabile.
2. Composizione con parametri di procedura.
3. Riuso del prodotto dipendente.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0319, PNT-0324, PNT-0365, PNT-0366, PNT-0369,
PNT-0379 e questa proposta (Bozze); `docs/agentic/policy-evidenze.md`.
