---
pnt: 0319
titolo: "Legami locali immutabili nelle procedure intere"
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
  - 0002
  - 0003
  - 0004
  - 0005
  - 0013
  - 0318
grado: G2
---

# PNT-0319 — Legami locali immutabili nelle procedure intere

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0319 |
| Titolo | Legami locali immutabili nelle procedure intere |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-08-09 |
| Aggiornata | 2026-08-30 |
| Discussione | [#347](https://github.com/gpicchiarelli/TALE/issues/347) |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0002, PNT-0003, PNT-0004, PNT-0005, PNT-0013, PNT-0318 |
| Grado | G2 |
| Stato attuativo | Accettata; prodotto Seed nel profilo nominato `talec-funzioni*` (`T0V1`, frame AArch64) |

## 2. Abstract

La proposta aggiunge alle procedure intere candidate di PNT-0318 legami locali
immutabili, inizializzati in ordine e risolti staticamente. Introduce la forma
TALE-0 `T0V1`, l'allocazione automatica su pila AArch64 e diagnostiche per
duplicazione, tipo e limite macchina, senza introdurre assegnazione, mutazione
o durata oltre la chiamata.

## 3. Motivazione

### 3.1 Problema

PNT-0318 permette parametri, chiamate e restituzione, ma ogni valore intermedio
deve restare annidato nell'espressione finale. Non è possibile nominare una
chiamata, riusarne il risultato o rendere esplicita una sequenza di calcoli.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Ambito, risoluzione, inizializzazione, durata, rappresentazione TALE-0 e
posizione nella pila sono contratti osservabili. Codice e prove non possono
stabilirli senza una PNT Standard.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Sostituzione testuale del nome | Perde identità, ambito e tracciabilità |
| Variabili mutabili generali | Richiede assegnazione, flusso e analisi di inizializzazione più ampi |
| Conservare ogni locale in un registro | Non scala, rende nascosta la pressione dei registri e complica le chiamate |
| Legami immutabili su pila | Minimo verificabile, deterministico e coerente con il quadro di attivazione |

## 5. Specifica / soluzione

### 5.1 Sintassi

Il corpo di PNT-0318 è esteso come segue:

```text
Corpo        ::= { LegameLocale } Restituzione
LegameLocale ::= 'sia' Identificatore ':' 'Intero' '=' Espressione '.'
Restituzione ::= 'restituisce' Espressione '.'
```

La parola `sia`, `:`, `=` e `.` conservano il significato già normato nel
profilo aritmetico Accettato. `=` appartiene alla definizione immutabile e non
denota assegnazione distruttiva.

### 5.2 Formazione, tipo e ambito

1. Un legame locale ha sempre tipo esplicito `Intero`.
2. L'inizializzatore è valutato una volta, da sinistra a destra.
3. Il nome diventa visibile soltanto dopo il punto che chiude il legame.
4. Un inizializzatore può riferire parametri e legami precedenti della stessa
   procedura, non il legame che sta definendo né legami successivi.
5. Parametri e legami locali condividono lo stesso spazio dei nomi; sono vietati
   duplicazione e ombreggiamento.
6. Il legame termina con il quadro di attivazione della procedura e non è
   visibile in altre procedure.
7. Non esistono riassegnazione, mutazione, cattura o indirizzo del legame.
8. Il profilo macchina iniziale ammette al massimo sedici legami per procedura.

### 5.3 TALE-0

`TALE-0-variabili-v1`, con firma binaria `T0V1`, conserva intestazione,
provenienza e record autodelimitati di `T0F1` e aggiunge:

| Tag | Forma | Operandi |
| --- | --- | --- |
| `15` | definizione locale | intervallo del nome `u16le`, indice `u8`; consuma l'inizializzatore precedente |
| `16` | riferimento locale risolto | indice `u8` |

Gli indici sono assegnati in ordine testuale da zero. Un record serializza ogni
inizializzatore in forma postfix, il relativo tag `15`, quindi l'espressione di
restituzione. `T0F1` rimane l'uscita dell'ingresso PNT-0318; `T0V1` è prodotto
soltanto dall'ingresso del nuovo profilo.

### 5.4 Abbassamento AArch64

Dopo il prologo PNT-0318, `X29` identifica la base stabile del quadro. Il valore
inizializzato viene conservato in una cella di sedici byte sotto `X29`; il
locale di indice `i` è letto a scostamento `-16 × (i + 1)` mediante `LDUR X0,
[X29,#scostamento]`. I temporanei restano celle da sedici byte sotto i locali.

Prima dell'epilogo, il valore restituito viene estratto in `X0` e `SP` viene
ripristinato da `X29`, eliminando deterministicamente tutti i locali. Il limite
di sedici usa l'intervallo negativo della forma `LDUR` con immediato firmato a
nove bit; superarlo richiede una successiva regola di indirizzamento, non una
serie di soglie adiacenti.

### 5.5 Validazione

Il consumatore TALE-0 deve rifiutare prima dell'emissione: firma sconosciuta,
record troncati o sovrapposti, tag ignoti, indici locali non sequenziali,
riferimenti a locali non ancora definiti, profondità postfix incoerente e
conteggi diversi dall'intestazione.

### 5.6 Diagnostica aggiunta

| Codice | Condizione |
| --- | --- |
| `TALE-E-TALEC-NOME-LOCALE-001` | locale duplicato o in conflitto con un parametro |
| `TALE-E-TALEC-TIPO-LOCALE-001` | tipo locale diverso da `Intero` |
| `TALE-E-TALEC-ABI-LOCALE-001` | oltre sedici locali nella procedura |

Uso prima della dichiarazione, uso da altra procedura e auto-riferimento usano
`TALE-E-TALEC-NOME-004`; una dichiarazione incompleta usa la diagnostica
sintattica PNT-0318.

## 6. Proprietà

### 6.1 Proprietà garantite

- inizializzazione definita prima dell'uso;
- immutabilità e assenza di alias modificabili;
- ambito lessicale confinato alla procedura;
- ordine di valutazione e disposizione di pila deterministici;
- eliminazione automatica dei locali al ritorno senza ambiente di esecuzione;
- forma TALE-0 serializzabile e validabile indipendentemente.

### 6.2 Proprietà non garantite

Non introduce mutabilità, assegnazione, selezione, iterazione, ricorsione,
prestiti, indirizzi, tipi diversi da `Intero`, distruttori o durata oltre la
chiamata. Non promuove PNT-0318 né questa proposta a canone.

## 7. Verifica

Il corpus `docs/normativa/vettori/variabili/` deve includere almeno: uno e più
locali, dipendenza ordinata, inizializzazione da parametro e da chiamata, uso
nella restituzione, conflitti di nome, tipo errato, uso anticipato, ambito
esterno e limite macchina.

La prova prodotto deve confrontare l'albero `T0V1` con un oracolo distinto,
controllare emissione byte-identica, osservare `LDUR`, accessi di pila e
`MOV SP,X29`, validare TALO, generare Mach-O ed eseguirlo con uscita 42. Deve
inoltre corrompere una `T0V1` e dimostrare il rifiuto del backend.

Tracciabilità candidata:

`PNT-0319` ↔ `vettori/variabili/` ↔
`src/seed/talec-funzioni-frontend.seed` ↔
`src/seed/talec-funzioni.seed` ↔ prove `verifica-*variabili*`.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Confondere legame e variabile mutabile | Immutabilità esplicita e nessuna sintassi di riassegnazione |
| Corrompere PNT-0318 | Ingressi e firme `T0F1`/`T0V1` distinti, regressione byte-identica |
| Accesso oltre il quadro | Indice risolto, limite 16 e validatore indipendente |
| Pila non bilanciata | celle uniformi, ripristino `SP` da `X29`, esecuzione annidata |
| Confondere profilo e canone aritmetico | profilo `talec-funzioni*` e stato ripetuto in indice/documentazione |

Come per PNT-0318 §8.1, il prodotto ufficiale di questo sottoinsieme resta nel
profilo nominato `talec-funzioni*`, distinto da `talec.seed` (F2–F3km).

## 9. Evoluzione e compatibilità

PNT-0318 e F2–F3km restano invariati. L'incremento qualitativo successivo
raccomandato è la selezione condizionale, che potrà riusare ambienti e valori
locali senza introdurre ancora mutazione.

## 10. Profili

Profilo prodotto del primo `talec` AArch64/Mach-O per legami locali immutabili
nel profilo nominato `talec-funzioni*`. Non applicabile al canone TALE-Seed né
al profilo aritmetico F2–F3km.

## 11. Domande aperte

1. Se l'accettazione debba mantenere il limite 16 o introdurre un calcolo
   generale dell'indirizzo del locale.
2. Se una futura forma mutabile debba usare un sostantivo diverso da `sia`.

## 12. Riferimenti

- PNT-0001 §§16, 19, 24, 40–42, 48–51
- PNT-0002, PNT-0003, PNT-0004, PNT-0005
- PNT-0013
- PNT-0318 (Accettata)
