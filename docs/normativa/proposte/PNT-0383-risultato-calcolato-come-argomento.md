---
pnt: 0383
titolo: "Risultato calcolato come argomento"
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
  - 0382
grado: G2
---

# PNT-0383 — Risultato calcolato come argomento

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0383 |
| Titolo | Risultato calcolato come argomento |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-25 / 2026-08-25 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0318, PNT-0319, PNT-0324, PNT-0365, PNT-0366, PNT-0369, PNT-0382 |
| Grado | G2 |
| Stato attuativo | Candidato attuato e provato dal sorgente al Mach-O nativo sulla macchina Seed; la verifica completa è registrata in §7 |

## 2. Abstract

La proposta estende il percorso diretto candidato con una seconda procedura
ausiliaria unaria. `principale` usa il risultato della procedura binaria di
PNT-0382 come unico argomento della seconda chiamata. Il valore attraversa
quindi due confini di chiamata consecutivi senza essere incorporato nel
sorgente, ricalcolato dall'ambiente ospite o salvato in un formato intermedio
nuovo.

T0Z1 e RIG1 possiedono già espressioni di chiamata annidate e istruzioni di
chiamata sequenziali. La proposta ne rende osservabile la composizione, senza
aggiungere tag, istruzioni, formati, rilocazioni o regole ABI.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Procedure che trasformano il risultato prodotto da un'altra procedura, componendo due stadi di calcolo |
| Proprietà del compilatore | Un risultato di chiamata diventa un valore virtuale ordinario e alimenta la chiamata successiva senza alias o perdita |
| Avvicinamento a `talec` in TALE | Le fasi del compilatore possono essere separate in trasformazioni consecutive invece di concentrare ogni operazione in un solo corpo |

L'incremento non è una nuova cardinalità isolata: introduce una dipendenza
osservabile fra due chiamate e rende verificabili ordine di valutazione,
propagazione del risultato e conservazione del valore attraverso l'ABI.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Incorporare nel chiamante il risultato della prima procedura | Non prova alcuna composizione fra procedure; respinta |
| Salvare prima il risultato in un nuovo costrutto locale | Aggiunge una seconda capacità e rende meno isolato il difetto di chiamata; rinviata |
| Aggiungere un nuovo nodo centrale per la composizione | T0Z1 e RIG1 rappresentano già la forma come chiamate annidate; respinta |
| Usare una seconda procedura identità | Prova il trasporto, ma rende meno distinguibile una perdita o sostituzione del valore; respinta |
| Applicare una trasformazione aritmetica unaria al risultato | Mantiene il profilo minimo e rende il valore intermedio semanticamente osservabile; proposta |

## 5. Specifica / soluzione

### 5.1 Profilo sorgente

Il documento contiene esattamente tre procedure, nell'ordine seguente:

1. la procedura binaria senza effetti del profilo PNT-0382, con un legame
   `Intero`, un prodotto binario locale e risultato `Intero`;
2. una procedura trasformatrice senza effetti, con un solo parametro `Intero`,
   risultato `Intero` e corpo formato da una sola espressione aritmetica pura
   che legge il parametro;
3. `principale`, nullaria e con risultato `Intero`.

Il corpo di `principale` restituisce una chiamata alla procedura trasformatrice.
Il suo unico argomento è una chiamata alla prima procedura con due letterali
`Intero` rappresentabili su sedici bit senza segno. La chiamata interna è
valutata integralmente prima di predisporre l'argomento della chiamata esterna.

Non sono ammessi una quarta procedura, un secondo parametro della
trasformatrice, legami locali nella trasformatrice, chiamate nel suo corpo,
argomenti laterali alla chiamata annidata, ordine inverso delle procedure,
ricorsione, effetti o una profondità di composizione maggiore di due.

### 5.2 Semantica

La prima chiamata produce un valore `Intero`. La seconda procedura riceve
esattamente quel valore nella posizione parametrica zero e lo usa una o più
volte nella propria espressione pura. Nessuna parte della prima procedura viene
rieseguita dalla seconda e nessun valore precedente può sostituire il risultato
della chiamata interna.

### 5.3 Confini centrali

La T0Z1 contiene tre dichiarazioni. Il corpo di `principale` è un nodo di
chiamata unaria il cui unico argomento è il nodo di chiamata binaria esistente.
L'abbassamento RIG1 emette prima gli argomenti e la chiamata interna, assegna il
risultato a un valore virtuale e usa quel valore come argomento della chiamata
esterna. La parte posteriore conserva lo stesso ordine nelle istruzioni AArch64.

### 5.4 Compatibilità

TALE-Seed, T0Z1, RIG1, TALO, Mach-O e la convenzione di chiamata esistente non
cambiano. I profili diretti precedenti restano byte-identici. La capacità è
confinata al nuovo ingresso diretto candidato.

## 6. Proprietà

### 6.1 Proprietà garantite

- determinismo byte per byte degli artefatti prodotti;
- valutazione della chiamata interna prima della chiamata esterna;
- uso del risultato interno come unico argomento esterno;
- distinzione fra le firme binaria e unaria;
- conservazione del valore attraverso T0Z1, RIG1 e ABI;
- rifiuto totale delle forme sintatticamente valide ma fuori profilo.

### 6.2 Proprietà non garantite

La proposta non definisce catene di chiamate senza limite, più argomenti
calcolati, chiamate nel corpo della trasformatrice, ricorsione, effetti,
salvataggio esplicito del risultato in un legame o un contratto generale di
profondità delle espressioni.

## 7. Verifica

Il vettore `vettori/aggregati/calcolo-composto.tale` deve attraversare:

```text
TALE → T0Z1 → RIG1 → TALO → Mach-O → uscita 42
```

La verifica deve dimostrare:

1. coincidenza byte per byte fra macchina Seed e oracoli per T0Z1, RIG1, TALO
   e Mach-O;
2. presenza nella RIG1 di una chiamata binaria seguita da una chiamata unaria
   che usa il valore prodotto dalla prima;
3. ordine equivalente nelle chiamate AArch64 e uscita nativa 42;
4. rifiuto di nomi, firme, corpi, ordine e profondità fuori profilo;
5. rifiuto di corruzioni T0Z1 che alterano l'indice di una delle chiamate,
   l'arità esterna o la dimensione del suo argomento annidato.

Le evidenze riproducibili del candidato sono:

| Confine | Misura / risultato |
| --- | --- |
| Sorgente TALE | 387 byte |
| T0Z1 diretta | 257 byte, byte-identica all'oracolo |
| RIG1 | 231 byte, byte-identica all'oracolo |
| TALO | 559 byte, byte-identico all'oracolo |
| Mach-O pre-firma | 20.480 byte, byte-identico all'oracolo |
| Frontend Seed transitorio | 64.426 byte dopo la generalizzazione condivisa PNT-0386, entro il limite di 65.536 byte |
| Esecuzione RI / nativa | stato 42 / stato 42 |
| Prove dedicate | una variante positiva, dodici sorgenti fuori profilo e quattro corruzioni T0Z1 |
| Suite condivisa T0Z1 | 41 forme, dodici prodotti diretti, tredici varianti, 141 ingressi sorgente/storici e 48 T0Z1 ostili |
| Suite condivisa RIG1 | 41 ingressi T0Z1, 14 RIG1 e cinque TALO ostili rifiutati |

I collegamenti riproducibili PNT↔codice↔prove e le misure finali degli
artefatti sono registrati secondo `docs/agentic/policy-evidenze.md`.

## 8. Rischi e interazioni

PNT-0318, PNT-0319, PNT-0324, PNT-0365, PNT-0366, PNT-0369, PNT-0382 e questa
proposta restano Bozze. Il rischio principale è riusare come argomento esterno
un valore virtuale precedente anziché il risultato della chiamata interna,
oppure invertire le due chiamate nella parte posteriore. Il vettore rende il
risultato intermedio non costante rispetto agli argomenti e applica una
trasformazione ulteriore per rendere osservabili entrambi gli errori.

## 9. Evoluzione e compatibilità

Un incremento successivo può nominare il risultato composto in un legame
locale, usare due risultati calcolati come argomenti distinti o introdurre una
catena di profondità limitata con contratto di risorse esplicito. Nessuno di
questi casi è implicato dalla presente proposta.

## 10. Profili

Tre procedure; produttrice binaria `(Intero, Intero) → Intero` con legame e
prodotto; trasformatrice unaria `(Intero) → Intero` con espressione pura;
`principale` nullaria; una chiamata binaria annidata come unico argomento di una
chiamata unaria.

## 11. Domande aperte

1. Legame locale che nomina il risultato di una chiamata.
2. Due risultati calcolati come argomenti della stessa procedura.
3. Limite normativo di profondità per composizioni di chiamata generali.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0318, PNT-0319, PNT-0324, PNT-0365, PNT-0366,
PNT-0369, PNT-0382 e questa proposta (Bozze);
`docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`;
`docs/agentic/policy-evidenze.md`.
