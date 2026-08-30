---
pnt: 0355
titolo: "Lunghezza byte composta verificata"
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
  - 0013
  - 0350
  - 0354
grado: G2
---

# PNT-0355 — Lunghezza byte composta verificata

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0355 |
| Titolo | Lunghezza byte composta verificata |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-16 / 2026-08-30 |
| Discussione | [#355](https://github.com/gpicchiarelli/TALE/issues/355) |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0350, PNT-0354 |
| Grado | G2 |
| Stato attuativo | Accettata; lunghezza composta verificata su `T0W1`/RIM1 profilo 9 |

## 2. Abstract

La proposta permette di fornire a una vista byte una lunghezza composta dalla
somma di due letterali, purché il compilatore dimostri che il risultato appartiene
all'intervallo `1…4`. Il valore calcolato continua ad attraversare l'ABI in `X1`;
la capacità non è dedotta a tempo di esecuzione né affidata al chiamato.

## 3. Motivazione

PNT-0354 ammette soltanto una lunghezza letterale. Un compilatore deve però
comporre quantità e conservarne i vincoli prima di usarle come limiti. Il caso
minimo qui proposto introduce una prova statica riproducibile senza richiedere
ancora errori dinamici, memoria generale o ingresso esterno.

### 3.1 Avanzamento verso l'autocompilazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Chiamate su viste la cui estensione deriva da una composizione aritmetica verificata |
| Nuova proprietà del compilatore | Valutazione statica di un'espressione di capacità e conservazione del valore nell'ABI |
| Avvicinamento a `talec` in TALE | Scanner e decodificatori possono comporre piccoli limiti senza perdere la prova di validità |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Accettare qualsiasi espressione intera | Non permette ancora di provare `n ≤ capacità` |
| Limitare silenziosamente il valore a quattro | Introduce una normalizzazione nascosta |
| Sollevare un errore dinamico | Richiede prima una gestione esplicita degli errori |
| Somma chiusa di due letterali | Minima espressione composta valutabile e verificabile in modo deterministico |

## 5. Specifica / soluzione

### 5.1 Formazione candidata

Nel solo argomento di lunghezza della chiamata definita da PNT-0354 è ammessa,
oltre al letterale, la forma:

```text
LunghezzaVista ::= LetteraleIntero
                 | LetteraleIntero "più" LetteraleIntero
```

La forma composta contiene esattamente due operandi e una sola operazione.
Espressioni annidate, nomi locali, parametri e altre operazioni restano escluse.

### 5.2 Tipizzazione e prova di capacità

1. Entrambi gli operandi hanno tipo `Intero` e rappresentazione `u16`.
2. Il compilatore calcola la somma senza traboccamento nel proprio dominio di
   validazione.
3. La chiamata è ben formata soltanto se la somma appartiene a `1…4`.
4. Una somma fuori intervallo è un errore semantico deterministico.
5. Nessuna saturazione, troncatura o limitazione implicita è ammessa.

### 5.3 TALE-0, RIM1 e ABI

La forma resta `T0W1` e RIM1 resta nel profilo 9. I due letterali e l'operazione
postfix `13` rimangono osservabili prima dell'operazione di chiamata `25`; la
parte posteriore non sostituisce l'espressione con un valore incorporato.
Il risultato calcolato viene collocato in `X1`, mentre `X0` conserva il puntatore
della vista. La validazione RIM1 ripete la prova `1…4` prima del codegen.

### 5.4 Limiti intenzionali

Restano esclusi valori provenienti da nomi o parametri, più di due addendi,
capacità oltre quattro, vista vuota, errori dinamici e ingresso esterno.

## 6. Proprietà

L'estensione conserva provenienza, durata call-scoped, accesso totalizzato,
esplicitezza dell'ABI e determinismo. Aggiunge una prova statica di capacità
ripetuta ai due confini serializzati TALE-0 e RIM1.

## 7. Verifica

Il programma canonico chiama la stessa procedura con `1 più 0` e `1 più 1`.
Le due lunghezze producono gli stessi risultati osservabili 1 e 22 del profilo
precedente e conducono all'uscita 42. Le prove negative coprono somma maggiore
di quattro, forma annidata e operandi non letterali; le prove ostili alterano
operandi e tag dell'espressione nella RIM1.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Confondere valutazione statica e piegatura del codice | L'operazione `13` resta nella RI e viene eseguita |
| Accettare una capacità non provata | Grammatica chiusa e seconda validazione RIM1 |
| Ampliare implicitamente PNT-0354 | Nuova PNT; il sottoinsieme letterale resta valido e invariato |
| Trattare la Bozza come canone | Stato registrato nell'indice e profilo candidato isolato |

## 9. Evoluzione e compatibilità

Tutti i programmi di PNT-0354 restano validi. PNT-0356 propone separatamente
il trasporto della stessa prova tramite un legame immutabile, senza
reinterpretare la somma chiusa qui definita. Un incremento successivo potrà
introdurre intervalli statici generali o un controllo dinamico esplicito.

## 10. Profili

Profilo candidato del compilatore TALE per Apple Silicon/AArch64/Mach-O;
escluso dai profili Accettati finché questa proposta resta Bozza.

## 11. Domande aperte

1. Rappresentazione di intervalli statici per legami immutabili.
2. Tipo dell'errore per una lunghezza proveniente dall'esterno.
3. Contratto di capacità per buffer non incorporati nel frame.

## 12. Riferimenti

PNT-0000; PNT-0001 §§19, 24, 40–42, 50.5; PNT-0013; PNT-0350 e PNT-0354
(Bozze); `docs/progetto/SCALA-AUTOSUFFICIENZA.md`;
`docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`.
