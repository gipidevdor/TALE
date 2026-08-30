# Il profilo aritmetico F2–F3km

Le sigle F2–F3km raccontano la storia incrementale del primo compilatore TALE.
Non rappresentano trecento linguaggi diversi e non sono opzioni da passare a
`talec`. Nel loro insieme descrivono un solo sottoinsieme aritmetico, cresciuto
per piccoli passi fino ai limiti attuali.

Questa pagina è una spiegazione informativa. Il canone vigente resta formato
dalle PNT Accettate elencate nell’[INDICE](../normativa/INDICE.md).
[PNT-0316](../normativa/proposte/PNT-0316-granularita-consolidamento-pnt.md)
e [PNT-0317](../normativa/proposte/PNT-0317-profilo-aritmetico-talec-consolidato.md)
sono **Accettate** ([#346](https://github.com/gpicchiarelli/TALE/issues/346)):
0316 governa granularità e consolidamento; 0317 è la testa vigente del profilo
aritmetico parametrico (PNT-0315/F3km è **Sostituita**). F3kn non è un passo
previsto.

## Intuizione

Un modulo del profilo calcola un numero compreso tra `0` e `255`. Quel numero
diventa il codice con cui termina il processo. Il caso minimo è:

```tale
restituisce 42.
```

Il profilo esteso permette di assegnare nomi a un massimo di tre valori e di
comporli con operazioni aritmetiche:

```tale
sia base: Intero = 40.
sia incremento: Intero = 1.
sia altroIncremento: Intero = 1.
restituisce base più incremento più altroIncremento.
```

Il risultato è `42`; la catena genera quindi il codice necessario a terminare
il processo con stato `42`.

## Costrutti disponibili

### Binding

La forma:

```tale
sia nome: Intero = 17.
```

introduce un binding immutabile. Il nome contiene soltanto lettere ASCII; il
tipo ammesso in questo profilo è `Intero`; il valore iniziale è un letterale
decimale tra `0` e `255`. I nomi dei binding nello stesso modulo devono essere
distinti.

### Restituzione

La forma minima restituisce un letterale. Quando sono presenti binding, la
restituzione può usare i loro nomi. Il profilo ammette fino a settantaquattro
operandi complessivi.

### Operatori

Gli operatori disponibili sono:

| Operatore | Significato |
| --- | --- |
| `più` | addizione |
| `meno` | sottrazione |
| `per` | moltiplicazione |

La valutazione procede rigorosamente da sinistra verso destra. Non esistono
parentesi né una precedenza implicita della moltiplicazione. Pertanto:

```tale
restituisce 10 più 4 per 3.
```

denota `(10 più 4) per 3`, cioè `42`, non `10 più (4 per 3)`.

Ogni risultato intermedio deve restare nell’intervallo `0…255`. Una
sottrazione sotto zero o una somma o moltiplicazione oltre `255` produce una
diagnostica semantica e non un valore ridotto implicitamente.

## Scarto e punteggiatura

Spazi, righe vuote e commenti introdotti da `;` sono ignorati tra i token. Il
punto `.` termina ogni periodo. I caratteri `:` e `=` appartengono alla forma
del binding. Non sono ammessi sinonimi delle parole operative né identificatori
con cifre o `_`.

## Significato delle tappe storiche

La famiglia può essere letta in quattro blocchi concettuali:

| Tappe | Capacità introdotta |
| --- | --- |
| F2 | restituzione di un solo letterale |
| F3a–F3g | da uno a tre binding, restituzione di nomi e prime operazioni tra nomi |
| F3h–F3o | combinazioni di nomi e letterali, quindi prime catene di tre operandi |
| F3p–F3km | crescita parametrica della catena fino a settantaquattro operandi, con zero, uno, due o tre binding |

Dopo le prime tappe, la maggior parte delle PNT non introduce un nuovo
concetto linguistico: aumenta di uno la lunghezza verificata o replica la
stessa lunghezza con un diverso numero di binding. Questa storia resta utile
come evidenza di avanzamento, ma non è il modo migliore di spiegare il modello
al lettore.

## Risultato dell’analisi

L’analizzatore produce:

- un valore `0…255`, se il modulo è valido;
- una diagnostica `TALE-E-TALEC-*`, se incontra un errore lessicale,
  sintattico, di tipo o semantico.

Il valore valido può essere trasformato in una breve sequenza AArch64 che
invoca la terminazione del processo oppure in un oggetto TALO minimo. `taleld`
costruisce quindi il Mach-O corrispondente.

## Limiti intenzionali

Il profilo non possiede variabili mutabili, parentesi, precedenze aritmetiche,
numeri negativi, valori oltre `255`, più di tre binding o più di
settantaquattro operandi. Non include procedure utente generali, strutture
dati, concorrenza o libreria standard. Tali assenze delimitano il primo
traguardo e non descrivono necessariamente il linguaggio TALE futuro.
