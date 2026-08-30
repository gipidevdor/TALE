---
pnt: 0325
titolo: "Passaggio per valore del vettore compatto"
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
  - 0319
  - 0324
grado: G2
---

# PNT-0325 — Passaggio per valore del vettore compatto

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0325 |
| Titolo | Passaggio per valore del vettore compatto |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-08-09 |
| Aggiornata | 2026-08-30 |
| Discussione | [#348](https://github.com/gpicchiarelli/TALE/issues/348) |
| Richiede | PNT-0001, PNT-0003, PNT-0005, PNT-0013, PNT-0318, PNT-0319, PNT-0324 |
| Grado | G2 |
| Stato attuativo | Accettata; prodotto Seed nel profilo nominato `talec-funzioni*` (`T0P1`, descrittore compatto in `X0`) |

## 2. Abstract

La proposta permette a una procedura di ricevere per valore un solo parametro
`Vettore` compatto PNT-0324 e di produrre ancora un `Intero`. Il descrittore
`u64` attraversa `X0`; il chiamato ne riceve una copia, senza riferimenti,
allocazione, durata condivisa o alias impliciti.

## 3. Motivazione

PNT-0324 confina ogni vettore alla procedura che lo dichiara. Lexer, parser e
trasformazioni hanno invece bisogno di passare tabelle immutabili tra funzioni.
Il layout già chiuso in una parola macchina permette di verificare prima il
passaggio per valore, rinviando memoria e proprietà a una proposta distinta.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Puntatore implicito al vettore locale | Introduce alias e durata nascosti |
| Passaggio di vettori arbitrari | Richiede subito memoria e convenzioni di proprietà |
| Restituzione simultanea di vettori | Allarga due confini ABI nello stesso incremento |
| Un descrittore per valore in `X0` | Copia deterministica, nessun alias, ABI minima |

## 5. Specifica / soluzione

### 5.1 Sintassi e tipi

```text
ParametroVettore ::= Nome ':' 'Vettore'
```

Una procedura candidata può avere esattamente un parametro `Vettore` e deve
restituire `Intero`. `principale` conserva firma senza parametri. Il parametro
può essere usato da `lunghezza`, `elemento` o inoltrato a una procedura con la
stessa firma. Un argomento `Intero` non è compatibile con `Vettore` e viceversa.
Non sono ammesse firme miste, due vettori o risultati `Vettore`.

### 5.2 Semantica

La chiamata valuta l'argomento, copia il descrittore e avvia il chiamato. Le
operazioni nel chiamato osservano lo stesso valore immutabile; nessuna modifica
del chiamato può essere osservata dal chiamante perché la mutazione non esiste.

### 5.3 TALE-0 `T0P1`

Il byte di arità nel record usa il bit alto per indicare che il primo e unico
parametro è `Vettore`; i sette bit bassi conservano l'arità. Il tag `25` ha la
stessa estensione della chiamata `12`, ma dichiara un argomento vettore:

| Tag | Forma | Effetto pila |
| --- | --- | --- |
| `25` + intervallo nome + `u8 = 1` | chiamata vettore | `1 → 1` |

Il consumatore verifica firma del destinatario, arità, profilo e pila prima di
emettere codice. Il tag `12` non può chiamare una firma vettore e il tag `25`
non può chiamare una firma scalare.

### 5.4 ABI AArch64

Il descrittore completo è passato in `X0`. Il prologo del chiamato lo conserva
come gli altri parametri e non ne interpreta l'indirizzo. Risultato `Intero` in
`X0`, `BL`/`RET`, frame e registri preservati restano quelli di PNT-0318.

## 6. Proprietà

Sono garantiti passaggio per valore, determinismo, assenza di alias, accesso
totalizzato e compatibilità binaria con il descrittore PNT-0324. Non sono
introdotti riferimenti, prestito, mutazione, risultati aggregati, memoria
dinamica o compatibilità implicita tra `Intero` e `Vettore`.

## 7. Verifica

Il corpus `vettori/passaggio-aggregati/` copre lunghezza, accesso, visita nel
chiamato e inoltro fra procedure. I negativi coprono direzioni incompatibili,
firma mista e risultato aggregato. Le prove confrontano `T0P1`, corrompono il
tipo di firma e il tag di chiamata, osservano `BL` e accesso totalizzato e
eseguono il Mach-O prodotto dalla Seed VM con uscita 42.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Confondere la parola con un indirizzo | ABI dichiara esplicitamente un valore `u64` |
| Chiamare una firma con tipo errato | Tag distinto e firma tipata validate prima dell'emissione |
| Anticipare una ABI generale | Un solo parametro vettore e risultato intero |
| Confondere profilo e canone aritmetico | Firma `T0P1` e profilo `talec-funzioni*`, stato ripetuto nell'indice |

## 9. Evoluzione e compatibilità

Le firme candidate precedenti e tutti i profili Accettati restano invariati.
Un passo successivo potrà definire risultati aggregati oppure memoria per
vettori maggiori, con una nuova proposta che espliciti proprietà e durata.

## 10. Profili

Profilo prodotto del primo `talec` AArch64/Mach-O per il passaggio del vettore
nel profilo nominato `talec-funzioni*`; distinto dal profilo aritmetico F2–F3km.

## 11. Domande aperte

Convenzione futura per più aggregati, restituzione di valori composti e
relazione con un eventuale layout in memoria.

## 12. Riferimenti

PNT-0001 §§16, 19, 24, 40–42; PNT-0013; PNT-0318; PNT-0319; PNT-0324.
