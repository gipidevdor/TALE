---
pnt: 0384
titolo: "Legame locale del risultato composto"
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

# PNT-0384 — Legame locale del risultato composto

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0384 |
| Titolo | Legame locale del risultato composto |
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
`principale` di nominare in un legame `Intero` locale il risultato di due
chiamate composte. Il corpo successivo legge due volte il legame in una somma
pura. La composizione è quindi valutata una sola volta e il valore ottenuto
diventa parte dell'ambiente locale ordinario.

T0Z1 e RIG1 possiedono già il legame scalare, il riferimento locale, la somma e
le chiamate annidate necessari. La proposta li compone senza aggiungere tag,
istruzioni, formati, rilocazioni o regole ABI.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Procedure che conservano il risultato di uno stadio calcolato e lo riusano senza ripetere le chiamate |
| Proprietà del compilatore | Un risultato di chiamata può inizializzare un legame, entrare nell'ambiente locale ed essere letto più volte mantenendo identità e ordine |
| Avvicinamento a `talec` in TALE | Le fasi del compilatore possono nominare risultati intermedi e condividerli fra trasformazioni successive |

L'incremento rende distinguibili una valutazione singola, un ricalcolo
implicito e una sostituzione del valore. Il legame è un confine semantico
necessario per esprimere pipeline non banali senza duplicare il lavoro.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Restituire direttamente la chiamata composta | Già coperto da PNT-0383; non prova l'ambiente locale |
| Legare il valore e restituirlo una sola volta | Prova l'inizializzazione ma rende meno evidente un ricalcolo; respinta |
| Legare separatamente la chiamata interna e quella esterna | Introduce due nuovi punti di osservazione nello stesso incremento; rinviata |
| Usare il legame due volte in una somma pura | Prova inizializzazione unica, risoluzione locale e riuso con il profilo minimo; proposta |

## 5. Specifica / soluzione

### 5.1 Profilo sorgente

Il documento contiene esattamente le tre procedure e nell'ordine definiti da
PNT-0383: produttrice binaria, trasformatrice unaria e `principale` nullaria.
Le prime due procedure conservano gli stessi vincoli.

Il corpo di `principale` contiene esattamente:

1. un legame immutabile `Intero`, il cui inizializzatore è la chiamata unaria
   alla trasformatrice con la chiamata binaria alla produttrice come unico
   argomento;
2. una restituzione formata dalla somma pura di due riferimenti al medesimo
   legame.

La chiamata interna riceve due letterali `Intero` rappresentabili su sedici bit
senza segno. Il nome del legame deve essere distinto dai nomi delle procedure,
dai parametri e dai legami delle procedure precedenti. Non sono ammessi altri
legami o chiamate in `principale`, auto-riferimenti, letture prima
dell'inizializzazione, ricalcolo della composizione nel corpo, operandi diversi,
ordine inverso delle procedure, ricorsione o effetti.

### 5.2 Semantica

La chiamata binaria è valutata prima della chiamata unaria. Il risultato della
chiamata unaria inizializza una sola volta il legame locale. Entrambi gli
operandi della somma leggono il valore già legato; nessuna chiamata è rieseguita
durante la valutazione del corpo.

### 5.3 Confini centrali

La T0Z1 contiene tre dichiarazioni. Il corpo di `principale` è un nodo di
legame scalare: l'inizializzatore è la composizione di chiamate di PNT-0383 e il
corpo è una somma binaria di due riferimenti locali risolti sullo stesso indice.

L'abbassamento RIG1 emette due costanti, la chiamata binaria e la chiamata
unaria una sola volta. Il valore virtuale prodotto dalla chiamata unaria è usato
come entrambi gli operandi della somma successiva. La parte posteriore conserva
lo stesso ordine nelle istruzioni AArch64.

### 5.4 Compatibilità

TALE-Seed, T0Z1, RIG1, TALO, Mach-O e la convenzione di chiamata esistente non
cambiano. I profili diretti precedenti restano byte-identici. La capacità è
confinata al nuovo ingresso diretto candidato.

## 6. Proprietà

### 6.1 Proprietà garantite

- determinismo byte per byte degli artefatti prodotti;
- inizializzazione del legame soltanto dopo entrambe le chiamate;
- una sola emissione della composizione di chiamate;
- due letture risolte sul medesimo legame locale;
- conservazione del valore attraverso T0Z1, RIG1 e ABI;
- rifiuto totale delle forme sintatticamente valide ma fuori profilo.

### 6.2 Proprietà non garantite

La proposta non definisce più legami nel chiamante, assegnazione, legami
inizializzati da chiamate non composte, due risultati calcolati come argomenti,
catene di chiamate senza limite, ricorsione, effetti o un contratto generale di
profondità delle espressioni.

## 7. Verifica

Il vettore `vettori/aggregati/calcolo-composto-nominato.tale` deve attraversare:

```text
TALE → T0Z1 → RIG1 → TALO → Mach-O → uscita 42
```

La verifica deve dimostrare:

1. coincidenza byte per byte fra macchina Seed e oracoli per T0Z1, RIG1, TALO
   e Mach-O;
2. presenza nella RIG1 di due sole chiamate, seguite da una somma i cui due
   operandi coincidono con il risultato della chiamata esterna;
3. ordine equivalente nelle chiamate AArch64 e uscita nativa 42;
4. rifiuto di nomi, tipi, firme, inizializzatori, riferimenti e corpi fuori
   profilo;
5. rifiuto di corruzioni T0Z1 che alterano indice del legame, indice o categoria
   dei riferimenti, struttura delle chiamate o dimensioni dei nodi.

Le evidenze riproducibili del candidato sono:

| Confine | Misura / risultato |
| --- | --- |
| Sorgente TALE | 438 byte |
| T0Z1 diretta | 289 byte, byte-identica all'oracolo |
| RIG1 | 239 byte, byte-identica all'oracolo |
| TALO | 575 byte, byte-identico all'oracolo |
| Mach-O pre-firma | 20.480 byte, byte-identico all'oracolo |
| Frontend Seed transitorio | 64.630 byte dopo la generalizzazione condivisa PNT-0386, entro il limite di 65.536 byte |
| Esecuzione RI / nativa | stato 42 / stato 42 |
| Prove dedicate | una variante positiva, dodici sorgenti fuori profilo e cinque corruzioni T0Z1 |
| Suite condivisa T0Z1 | 41 forme, dodici prodotti diretti, tredici varianti, 141 ingressi sorgente/storici e 48 T0Z1 ostili |
| Suite condivisa RIG1 | 41 ingressi T0Z1, 14 RIG1 e cinque TALO ostili rifiutati |

I collegamenti riproducibili PNT↔codice↔prove e le misure finali degli
artefatti sono registrati secondo `docs/agentic/policy-evidenze.md`.

## 8. Rischi e interazioni

PNT-0318, PNT-0319, PNT-0324, PNT-0365, PNT-0366, PNT-0369, PNT-0383 e questa
proposta restano Bozze. Il rischio principale è espandere implicitamente il
legame sostituendo ciascun riferimento con la chiamata, oppure confondere il
valore virtuale della chiamata esterna con uno dei risultati precedenti. Il
vettore usa due letture e valori intermedi distinti per rendere osservabili
entrambi gli errori.

## 9. Evoluzione e compatibilità

Un incremento successivo può usare due risultati calcolati come argomenti
distinti, nominare separatamente gli stadi della composizione o introdurre una
catena di profondità limitata con contratto di risorse esplicito. Nessuno di
questi casi è implicato dalla presente proposta.

## 10. Profili

Tre procedure; produttrice binaria `(Intero, Intero) → Intero` con legame e
prodotto; trasformatrice unaria `(Intero) → Intero` con espressione pura;
`principale` nullaria; un legame `Intero` inizializzato dalla composizione e una
somma di due riferimenti a quel legame.

## 11. Domande aperte

1. Due risultati calcolati come argomenti della stessa procedura.
2. Nomi distinti per gli stadi interni della composizione.
3. Limite normativo di profondità per composizioni di chiamata generali.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0318, PNT-0319, PNT-0324, PNT-0365, PNT-0366,
PNT-0369, PNT-0383 e questa proposta (Bozze);
`docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`;
`docs/agentic/policy-evidenze.md`.
