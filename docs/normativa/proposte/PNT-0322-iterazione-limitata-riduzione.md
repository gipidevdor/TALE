---
pnt: 0322
titolo: "Iterazione limitata e riduzione immutabile"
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
  - 0321
grado: G2
---

# PNT-0322 — Iterazione limitata e riduzione immutabile

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0322 |
| Titolo | Iterazione limitata e riduzione immutabile |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-08-09 |
| Aggiornata | 2026-08-30 |
| Discussione | [#347](https://github.com/gpicchiarelli/TALE/issues/347) |
| Richiede | PNT-0001, PNT-0003, PNT-0005, PNT-0013, PNT-0318, PNT-0319, PNT-0321 |
| Grado | G2 |
| Stato attuativo | Accettata; prodotto Seed nel profilo nominato `talec-funzioni*` (`T0I1`, `B.HS` e arco all'indietro) |

## 2. Abstract

La proposta introduce una riduzione su un intervallo intero finito. A ogni
passo l'indice e il valore corrente dell'accumulatore sono legami immutabili;
l'espressione `prosegue` produce il valore dell'iterazione successiva. La forma
TALE-0 `T0I1` rende osservabili corpo e legami del ciclo; l'abbassamento AArch64
usa un arco in avanti e uno all'indietro verificabili.

## 3. Motivazione

PNT-0321 abilita decisioni e blocchi, ma non può visitare sequenze di elementi.
Lexer, parser, validatori e trasformazioni del compilatore richiedono visite e
riduzioni finite. Il primo ciclo deve essere abbastanza espressivo per tali
percorsi, senza introdurre mutazione generale o terminazione non dimostrabile.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| `mentre` generale | Non garantisce terminazione e richiede mutazione |
| Srotolamento a compilazione | Non gestisce limiti calcolati a esecuzione |
| Indice mutabile | Introduce assegnazione prima che ne sia definito il modello |
| Riduzione con rilegatura immutabile | Minimo varco per visite finite e archi all'indietro |

## 5. Specifica / soluzione

### 5.1 Sintassi

Nel profilo candidato, il corpo terminale di una procedura può essere:

```text
Iterazione ::= 'itera' Nome 'da' Espressione 'fino' Espressione
               'con' Nome ':' 'Intero' '=' Espressione '.'
               'prosegue' Espressione '.'
               'fine' '.'
```

Il primo `Nome` è l'indice; il secondo è l'accumulatore. Il primo profilo non
ammette dichiarazioni o controlli annidati nel corpo dell'iterazione.

### 5.2 Semantica e tipi

1. Inizio, limite, valore iniziale e passo hanno tipo `Intero`.
2. Inizio, limite e valore iniziale sono valutati una sola volta, nell'ordine.
3. L'intervallo è crescente e semiaperto `[inizio, limite)`; se
   `inizio >= limite`, il corpo non viene valutato.
4. A ogni passo l'indice e l'accumulatore corrente sono legami immutabili.
5. `prosegue` viene valutato con entrambi visibili e diventa il nuovo
   accumulatore; poi l'indice aumenta di uno.
6. Il risultato della procedura è l'accumulatore finale.
7. I due nomi non possono coincidere né ombreggiare parametri o legami esterni.
8. Indice e accumulatore consumano due dei sedici legami attivi di PNT-0319.
9. Il corpo non viene valutato quando l'intervallo è vuoto; le regole
   aritmetiche del profilo candidato si applicano soltanto ai passi eseguiti.

### 5.3 TALE-0

La firma binaria è `T0I1`. Inizio, limite e inizializzatore precedono il tag
`20` in forma postfix. Il record del ciclo contiene:

| Campo | Codifica |
| --- | --- |
| tag iterazione | `u8 = 20` |
| dimensione corpo | `u16le` |
| indice del legame d'iterazione | `u8` |
| indice del legame accumulatore | `u8` |
| intervallo sorgente dell'indice | due `u16le` |
| intervallo sorgente dell'accumulatore | due `u16le` |
| corpo `prosegue` | espressione postfix autodelimitata |

Gli indici seguono i legami della procedura e il corpo deve lasciare un solo
valore. Il consumatore valida dimensioni, indici, profondità e chiamate prima
dell'emissione.

### 5.4 Abbassamento AArch64

Il backend materializza limite, indice e accumulatore nel quadro. L'intestazione
confronta indice e limite con `CMP`; `B.HS` raggiunge l'uscita quando l'indice è
maggiore o uguale. Il corpo produce il nuovo accumulatore, incrementa l'indice
di uno e usa `B` verso l'intestazione. All'uscita i legami del ciclo vengono
rimossi e il risultato resta in `X0`.

### 5.5 Validazione e diagnostiche

La sintassi incompleta usa `TALE-E-TALEC-SINTASSI-FUNZIONE-001`. Un nome
duplicato o che ombreggia usa `TALE-E-TALEC-NOME-LOCALE-001`; un nome di ciclo
fuori dal corpo usa `TALE-E-TALEC-NOME-004`; un tipo diverso da `Intero` usa
`TALE-E-TALEC-TIPO-LOCALE-001`; oltre sedici legami attivi usa
`TALE-E-TALEC-ABI-LOCALE-001`.

## 6. Proprietà

Sono garantiti finitezza strutturale, ordine di valutazione, zero iterazioni,
indice e accumulatore immutabili per passo, abbassamento deterministico e
validazione prima dell'emissione.

Non sono introdotti cicli generali, passo variabile, discesa, uscita anticipata,
mutazione, annidamento, collezioni o promozione delle PNT richieste.

## 7. Verifica

Il corpus `vettori/iterazione/` include zero iterazioni, riduzioni da limiti
letterali e calcolati, uso di legami esterni e casi negativi di sintassi,
ambito, duplicazione e capacità. Le prove confrontano oracolo e prodotto sulla
`T0I1`, corrompono dimensioni e indici, osservano `B.HS` e l'arco
all'indietro, validano TALO e ottengono uscita 42 dal Mach-O tramite Seed VM.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Ciclo non terminante | Passo implicito `+1` e limite acquisito una volta |
| Mutazione nascosta | Accumulatore descritto come rilegatura tra passi |
| Stato di pila divergente | Quadro fisso e corpo con un solo valore |
| Confondere profilo e canone aritmetico | Firma e profilo `talec-funzioni*`, stato ripetuto nell'indice |

## 9. Evoluzione e compatibilità

Le firme `T0F1`…`T0C1` restano invariate. Il passo successivo è una struttura
dati minima indicizzabile, così che l'iterazione possa visitare dati reali e non
soltanto intervalli numerici.

## 10. Profili

Profilo prodotto del primo `talec` AArch64/Mach-O per iterazione limitata nel
profilo nominato `talec-funzioni*`; distinto dal profilo aritmetico F2–F3km.

## 11. Domande aperte

La composizione futura con blocchi annidati, interruzione anticipata e intervalli
decrescenti.

## 12. Riferimenti

PNT-0001 §§16, 19, 24, 40–42, PNT-0013, PNT-0318, PNT-0319 e PNT-0321.
