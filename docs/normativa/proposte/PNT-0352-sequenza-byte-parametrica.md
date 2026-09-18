---
pnt: 0352
titolo: "Sequenza byte compatta come parametro di procedura"
stato: Accettata
tipo: Standard
creata: 2026-08-16
aggiornata: 2026-08-30
autori:
  - Giacomo Picchiarelli
discussione: "https://github.com/gpicchiarelli/TALE/issues/355"
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0005
  - 0013
  - 0318
  - 0322
  - 0324
  - 0350
  - 0351
grado: G2
---

# PNT-0352 — Sequenza byte compatta come parametro di procedura

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0352 |
| Titolo | Sequenza byte compatta come parametro di procedura |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-16 / 2026-08-30 |
| Discussione | [#355](https://github.com/gpicchiarelli/TALE/issues/355) |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005, PNT-0013, PNT-0318, PNT-0322, PNT-0324, PNT-0350, PNT-0351 |
| Grado | G2 |
| Stato attuativo | Accettata; `T0L1` e RIM1 profilo 7; sequenza parametrica; VM → uscita 42 |

## 2. Abstract

La proposta rende il descrittore compatto di PNT-0351 un valore di tipo
`SequenzaByte` passabile a una procedura. La lunghezza viaggia nel descrittore
e viene interrogata in esecuzione: la stessa procedura può quindi elaborare valori
di lunghezza diversa senza incorporarla nel proprio corpo. Il limite resta da
uno a tre byte e non vengono introdotti puntatori, allocazione o alias.

## 3. Motivazione

Una sequenza soltanto incorporata nell'espressione non permette di scrivere una
routine riutilizzabile. Per avvicinare il frontend a scanner e classificatori
lessicali serve almeno separare il codice che elabora i byte dal valore concreto
ricevuto. Il passaggio per valore conserva il modello deterministico già provato
e rinvia consapevolmente capacità, indirizzi e durata della memoria.

### 3.1 Avanzamento verso l'autocompilazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Procedure riutilizzabili che elaborano brevi sequenze con lunghezza nota soltanto in esecuzione |
| Nuova proprietà del compilatore | Tipo aggregato di parametro e conservazione del descrittore, inclusa la lunghezza, attraverso una chiamata |
| Avvicinamento a `talec` in TALE | Scanner compatti possono essere espressi senza incorporare nel loro corpo ogni sequenza concreta |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Duplicare una procedura per ogni lunghezza | Non prova il trasporto della lunghezza in esecuzione |
| Introdurre subito puntatore, capacità e allocazione | Anticipa proprietà e fallimenti non ancora specificati |
| Riutilizzare `Vettore` o `PrestitoVettore` | Confonderebbe valore byte compatto, memoria posseduta e vista call-scoped |
| Passare il descrittore per valore | Estensione minima, deterministica e priva di alias |

## 5. Specifica / soluzione

### 5.1 Sintassi candidata

```text
ParametroSequenza ::= Identificatore ':' 'SequenzaByte'
ArgomentoSequenza ::= SequenzaByte | Testo
```

Una procedura non principale può dichiarare esattamente un parametro
`SequenzaByte`. Nel profilo corrente una chiamata a tale procedura riceve
esattamente un costruttore `sequenza(...)` o `testo(...)`. Il parametro può
comparire come primo operando di `lunghezza` ed `elemento`; non è utilizzabile
come intero e non può ancora essere inoltrato a un'altra procedura.

### 5.2 Semantica

1. Il descrittore compatto viene copiato per valore nel primo argomento ABI.
2. La lunghezza è letta dalla corsia alta del valore ricevuto, non dalla
   sintassi del chiamante.
3. `elemento` mantiene l'accesso totalizzato di PNT-0351.
4. Chiamate successive della stessa procedura possono passare lunghezze
   differenti da uno a tre byte.
5. I vincoli UTF-8 di `testo` sono verificati prima della chiamata.

### 5.3 Rappresentazione e ABI

`SequenzaByte` usa senza reinterpretazioni il descrittore `u64` di PNT-0351:
tre corsie `u16` per i byte e la corsia alta per la lunghezza. Il valore occupa
`X0` nella chiamata AArch64. La firma della procedura marca il parametro come
aggregato; validatore e generatore rifiutano la confusione con `Intero`.

La forma TALE-0 candidata è `T0L1`; RIM1 usa il profilo `7`. Le operazioni
restano `22` costruzione, `23` lunghezza, `24` accesso totalizzato e `25`
chiamata aggregata tipizzata.

### 5.4 Limiti intenzionali

Il termine “parametrica” riguarda la lunghezza trasportata in esecuzione entro la
capacità compatta. Non indica una sequenza arbitrariamente lunga. Restano fuori
sequenze vuote, capacità maggiore di tre, indirizzo osservabile, ingresso
esterno, slicing, mutazione, allocazione, inoltro del parametro e più parametri
aggregati.

## 6. Proprietà

Sono garantiti passaggio per valore, distinzione statica da `Intero`, lunghezza
in esecuzione, accesso totale, assenza di alias e allocazione, serializzazione
deterministica e conservazione attraverso TALE-0, RIM1 e codegen.

## 7. Verifica

Il vettore canonico invoca la stessa procedura con `sequenza(19)` e
`sequenza(20, 0)`: i risultati 20 e 22 producono uscita 42. Le prove negative
coprono tipo di parametro, uso scalare, argomento scalare, capacità ecceduta,
UTF-8 malformato e corruzione delle forme. La catena verificabile è
`sorgente → T0L1 → RIM1 profilo 7 → TALO → Mach-O → uscita 42`.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Presentare tre byte come ingresso generale | Capacità e assenza di I/O sono esplicite |
| Confondere il descrittore con un puntatore | ABI e rappresentazione restano valori `u64` senza indirizzo |
| Perdere la lunghezza nella chiamata | Vettore canonico usa la stessa procedura con due lunghezze |
| Trattare la Bozza come canone | Firma e profilo isolati; stato ripetuto nell'indice |

## 9. Evoluzione e compatibilità

Le firme precedenti restano invariate. Una futura sequenza indirizzabile dovrà
definire almeno puntatore, lunghezza, capacità, provenienza, durata e modalità
di fallimento, senza reinterpretare retroattivamente questo valore compatto.

## 10. Profili

Profilo candidato del compilatore TALE per Apple Silicon/AArch64/Mach-O;
escluso dai profili Accettati finché questa proposta resta Bozza.

## 11. Domande aperte

1. Contratto di proprietà e capacità per una sequenza indirizzabile.
2. Provenienza e durata di una vista su ingresso esterno.
3. Regole per inoltro, restituzione e memorizzazione di una vista.

## 12. Riferimenti

PNT-0000; PNT-0001 §§19, 24, 40–42, 50.5; PNT-0005; PNT-0013;
PNT-0318, PNT-0322, PNT-0324, PNT-0350 e PNT-0351 (Bozze);
`docs/progetto/SCALA-AUTOSUFFICIENZA.md`;
`docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`.
