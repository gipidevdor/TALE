---
pnt: 0320
titolo: "Selezione intera pura"
stato: Accettata
tipo: Standard
creata: 2026-08-09
aggiornata: 2026-08-30
autori:
  - Giacomo Picchiarelli
discussione: "https://github.com/gpicchiarelli/TALE/issues/347"
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0003
  - 0005
  - 0013
  - 0318
  - 0319
grado: G2
---

# PNT-0320 — Selezione intera pura

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0320 |
| Titolo | Selezione intera pura |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-08-09 |
| Aggiornata | 2026-08-30 |
| Discussione | [#347](https://github.com/gpicchiarelli/TALE/issues/347) |
| Richiede | PNT-0001, PNT-0003, PNT-0005, PNT-0013, PNT-0318, PNT-0319 |
| Grado | G2 |
| Stato attuativo | Accettata; prodotto Seed nel profilo nominato `talec-funzioni*` (`T0S1`, `CSET`/`CSEL`) |

## 2. Abstract

La proposta introduce una selezione pura fra due valori `Intero`, guidata dal
confronto di uguaglianza fra interi. La forma `T0S1` rende espliciti confronto
e selezione; il primo abbassamento AArch64 usa istruzioni senza salto e conserva
determinismo e assenza di ambiente di esecuzione.

## 3. Motivazione

I profili Accettati PNT-0318/0319 possono nominare e comporre valori, ma non
sceglierne uno in base a una condizione. L'obiettivo è introdurre la minima
selezione verificabile. Non sono obiettivi: controllo di flusso generale,
effetti, cortocircuito, logici generali, iterazione o mutazione.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Salti e blocchi generali | Prematuri rispetto alla RI corrente |
| Valore logico implicito | Nasconde la distinzione fra confronto e selezione |
| Selezione pura AArch64 `CSEL` | Minima, totale, deterministica e verificabile |

## 5. Specifica / soluzione

### 5.1 Sintassi

```text
EspressioneSelezione ::= 'se' Espressione 'uguale' Espressione
                        'allora' Espressione 'altrimenti' Espressione
```

La selezione è un'espressione `Intero`. Le parole hanno un solo significato nel
profilo e non introducono sinonimi.

### 5.2 Semantica e tipi

1. I quattro operandi devono avere tipo `Intero`.
2. Gli operandi sono valutati da sinistra a destra: confronto sinistro,
   confronto destro, valore «allora», valore «altrimenti».
3. Se i primi due valori sono uguali, il risultato è il valore «allora»;
   altrimenti è il valore «altrimenti».
4. Entrambi i valori candidati sono valutati. Nel profilo puro non esistono
   effetti osservabili; una futura selezione di controllo richiederà altra PNT.

### 5.3 TALE-0

La firma binaria è `T0S1`. Conserva i record di `T0V1` e aggiunge:

| Tag | Significato | Effetto postfix |
| --- | --- | --- |
| `17` | uguaglianza intera | consuma due interi, produce `0` o `1` |
| `18` | selezione intera | consuma condizione, valore vero e valore falso; produce un intero |

Il produttore serializza `sinistro destro 17 allora altrimenti 18`.

### 5.4 Abbassamento AArch64

L'uguaglianza usa `CMP` e `CSET`; la selezione usa `CMP` e `CSEL`. I temporanei
restano celle da sedici byte. Non sono introdotti salti, ambiente di esecuzione,
allocazioni o comportamento nascosto.

### 5.5 Validazione

Il consumatore deve rifiutare firma ignota, tag troncati, profondità postfix
incompatibile e uso dei tag 17/18 fuori da `T0S1`. La profondità richiesta è
rispettivamente due e tre.

## 6. Proprietà

Sono garantiti tipo unico, ordine deterministico, forma serializzabile,
validazione indipendente e codice macchina diretto. Non sono garantiti
cortocircuito, effetti condizionali, confronti diversi dall'uguaglianza, salti,
blocchi o analisi generale del flusso.

## 7. Verifica

Il corpus `vettori/selezione/` comprende casi vero/falso, parametri, locali,
chiamate, annidamento e sintassi malformata. Oracolo e prodotto devono concordare
sulla `T0S1`; il codice deve contenere `CSET` e `CSEL`; TALO deve essere valido;
il Mach-O prodotto dalla Seed VM deve terminare con 42. Una forma corrotta deve
essere rifiutata prima dell'emissione.

## 8. Rischi e interazioni

Il rischio principale è confondere la selezione pura con controllo di flusso;
la valutazione di entrambi i candidati è quindi normativa ed esplicita.

## 9. Evoluzione e compatibilità

La proposta è additiva: `T0F1` e `T0V1` restano invariati. PNT-0318, PNT-0319 e
questa PNT sono Accettate. PNT-0321 propone separatamente il controllo con
blocchi, senza reinterpretare la valutazione eager definita qui.

## 10. Profili

Profilo prodotto del primo `talec` AArch64/Mach-O per selezione pura nel
profilo nominato `talec-funzioni*`; distinto dal profilo aritmetico F2–F3km.

## 11. Domande aperte

Come una futura espressione di controllo non terminale debba comporsi con la
forma a blocchi proposta da PNT-0321.

## 12. Riferimenti

PNT-0001 §§16, 19, 40–42, PNT-0013, PNT-0318, PNT-0319 e PNT-0321.
