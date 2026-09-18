---
pnt: 0323
titolo: "Coppia intera indicizzabile con accesso totalizzato"
stato: Accettata
tipo: Standard
creata: 2026-08-09
aggiornata: 2026-08-30
autori:
  - Giacomo Picchiarelli
discussione: "https://github.com/gpicchiarelli/TALE/issues/348"
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0003
  - 0005
  - 0013
  - 0318
  - 0320
  - 0322
grado: G2
---

# PNT-0323 — Coppia intera indicizzabile con accesso totalizzato

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0323 |
| Titolo | Coppia intera indicizzabile con accesso totalizzato |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-08-09 |
| Aggiornata | 2026-08-30 |
| Discussione | [#348](https://github.com/gpicchiarelli/TALE/issues/348) |
| Richiede | PNT-0001, PNT-0003, PNT-0005, PNT-0013, PNT-0318, PNT-0320, PNT-0322 |
| Grado | G2 |
| Stato attuativo | Accettata; prodotto Seed nel profilo nominato `talec-funzioni*` (`T0D1`, accesso totalizzato con ripiego e `CSEL`) |

## 2. Abstract

La proposta introduce una struttura dati minima: una coppia letterale di
interi, interrogabile per lunghezza e indicizzabile mediante accesso
totalizzato. L'indice fuori intervallo produce un ripiego esplicito. La firma
`T0D1` integra la coppia con l'iterazione limitata di PNT-0322 e rende
verificabile la prima visita di dati aggregati fino al Mach-O.

## 3. Motivazione

PNT-0322 abilita riduzioni su intervalli ma non fornisce dati da visitare. Lexer
e parser richiedono tabelle e sequenze indicizzabili. Una coppia letterale è il
più piccolo aggregato che attraversa parsing, tipi, rappresentazione e
selezione macchina senza anticipare allocazione, alias o durata della memoria.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Vettori di lunghezza arbitraria | Richiedono subito layout e gestione della memoria |
| Accesso parziale con trap | Introduce un nuovo effetto e un contratto d'errore a esecuzione |
| Coppia nominabile e passabile | Richiede ABI per valori composti |
| Coppia letterale con ripiego | Aggregato minimo, puro e totalizzato |

## 5. Specifica / soluzione

### 5.1 Sintassi

Nel profilo candidato sono ammesse nelle espressioni intere:

```text
Coppia     ::= 'coppia' '(' Letterale ',' Letterale ')'
Lunghezza  ::= 'lunghezza' '(' Coppia ')'
Elemento   ::= 'elemento' '(' Coppia ',' Espressione ',' Espressione ')'
```

La coppia non è ancora un'espressione autonoma: compare soltanto come operando
di `lunghezza` o `elemento`. I due membri sono letterali `0…65535`.

### 5.2 Semantica e tipi

1. `lunghezza(coppia(a, b))` vale sempre `2` e non valuta ulteriori effetti.
2. `elemento(coppia(a, b), indice, ripiego)` valuta indice e ripiego
   nell'ordine; restituisce `a` per indice `0`, `b` per indice `1`, altrimenti
   il ripiego.
3. Tutti i valori hanno tipo `Intero`; l'operazione è pura e totale.
4. I letterali della coppia fanno parte del valore e sono conservati nella
   forma intermedia, anche se l'accesso seleziona un solo membro.
5. Il profilo può usare le operazioni nel corpo `prosegue` di PNT-0322.

### 5.3 TALE-0

La firma è `T0D1` e conserva i record di `T0I1`. L'accesso postfix usa:

| Campo | Codifica |
| --- | --- |
| primo membro | espressione letterale postfix |
| secondo membro | espressione letterale postfix |
| indice | espressione postfix |
| ripiego | espressione postfix |
| tag accesso totalizzato | `u8 = 21` |

Il tag consuma quattro valori interi e produce un valore intero. La lunghezza
è normalizzata dal frontend al letterale intero `2`; la coppia resta
osservabile negli operandi del tag `21` quando viene indicizzata.

### 5.4 Abbassamento AArch64

Il backend confronta l'indice con `0` e `1` e usa selezioni condizionali per
scegliere primo membro, secondo membro o ripiego. Non genera accessi a memoria
derivati dall'indice e non può leggere fuori limite.

### 5.5 Validazione e diagnostiche

Il frontend rifiuta coppie incomplete, membri non letterali, arità errata e
letterali fuori intervallo con i codici sintattici o semantici già stabiliti.
Il consumatore `T0D1` richiede quattro valori prima del tag `21`, vieta il tag
nelle altre firme e valida l'intero flusso prima dell'emissione.

## 6. Proprietà

Sono garantiti accesso totale, purezza, determinismo, assenza di accessi fuori
limite, integrazione con l'iterazione finita e rappresentazione osservabile.

Non sono introdotti vettori generali, legami di tipo coppia, ABI composta,
allocazione, riferimenti, mutazione, alias o promozione delle PNT richieste.

## 7. Verifica

Il corpus `vettori/dati/` include visite dei due membri, accessi diretti ai due
indici, ripiego fuori limite e casi negativi di forma e membri. Le prove
confrontano `T0D1` con l'oracolo, corrompono il tag, osservano i `CSEL`, validano
TALO ed eseguono il Mach-O prodotto tramite Seed VM con uscita 42.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Scambiare la coppia per un vettore generale | Limite e non-autonomia dichiarati |
| Accesso fuori limite | Ripiego esplicito e selezione senza lettura indicizzata |
| Perdita dei membri nella RI | Tag `21` conserva entrambi i letterali |
| Confondere profilo e canone aritmetico | Firma e profilo `talec-funzioni*`, stato ripetuto nell'indice |

## 9. Evoluzione e compatibilità

Le firme precedenti restano invariate. PNT-0371 propone di riusare il
sottoinsieme con indice statico nel confine semantico centrale e nel prodotto
RIG1 locale, senza modificare `T0D1`; PNT-0372 propone la migrazione effettiva
da `T0D1` nella catena Seed. Il passo successivo generale è rendere
gli aggregati nominabili e di lunghezza variabile, definendone layout e ABI
senza introdurre alias impliciti.

## 10. Profili

Profilo prodotto del primo `talec` AArch64/Mach-O per la coppia indicizzabile
nel profilo nominato `talec-funzioni*`; distinto dal profilo aritmetico F2–F3km.

## 11. Domande aperte

Layout e passaggio futuro di aggregati nominabili, lunghezze maggiori e accesso
con diagnostica statica quando l'indice è noto.

## 12. Riferimenti

PNT-0001 §§16, 19, 24, 40–42, PNT-0013, PNT-0318, PNT-0320 e PNT-0322.
