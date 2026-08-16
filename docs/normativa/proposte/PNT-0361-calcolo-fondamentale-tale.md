---
pnt: 0361
titolo: "Calcolo fondamentale di TALE"
stato: Bozza
tipo: Standard
creata: 2026-08-16
aggiornata: 2026-08-16
autori:
  - Giacomo Picchiarelli
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0359
grado: G1
---

# PNT-0361 — Calcolo fondamentale di TALE

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0361 |
| Titolo | Calcolo fondamentale di TALE |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-16 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0359 |
| Grado | G1 |
| Stato attuativo | Modello proposto; primo sottoinsieme intero puro osservabile nell'oracolo |

## 2. Abstract

La proposta definisce il centro semantico indipendente dalla superficie di
TALE: valore, tipo, espressione, dichiarazione, funzione, applicazione,
ambiente, risultato ed effetto. Stabilisce valutazione stretta e ordinata,
nomi risolti lessicalmente, tipi espliciti, uguaglianza tipata, assenza di
conversioni implicite e distinzione fra risultato ed effetto.

## 3. Motivazione

Seed, TALE-0 sperimentali e RIM1 possiedono già calcolo concreto, ma non devono
diventare per questo la definizione del linguaggio. Una semantica centrale
permette alla superficie italiana, a TALE-0 e alla RI di rispondere a domande
diverse senza reinterpretare lo stesso programma.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Nessuna nuova sintassi obbligatoria; diventa definibile un calcolo tipato comune ai dialetti |
| Proprietà del compilatore | Analisi semantica separata da rappresentazione eseguibile e macchina |
| Avvicinamento a `talec` in TALE | Fornisce il modello stabile per albero, risoluzione, tipi e abbassamento |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Usare Seed come semantica | Confonde linguaggio di fondazione e linguaggio utente; respinta |
| Usare la RI come semantica | Perde tipi e concetti sorgente; respinta |
| Derivare il significato dalla grammatica italiana | Accoppia superficie e compilatore; respinta |
| Definire un calcolo piccolo indipendente dalla sintassi | Conserva identità e verificabilità; proposta |

## 5. Specifica / soluzione

### 5.1 Domini

Un **valore** è un elemento immutabile di un tipo. Un **tipo** determina
costruzione, osservazioni ammesse e uguaglianza. Un'**espressione** viene
valutata in un ambiente lessicale che associa riferimenti risolti a valori.
Una **dichiarazione** introduce un'identità tipata. Un'**applicazione** valuta
il chiamato e gli argomenti secondo una firma.

### 5.2 Giudizio

Il giudizio centrale ha forma concettuale:

```text
ambiente; autorità ⊢ espressione : tipo ! effetti ⇒ risultato
```

`risultato` è un valore oppure un errore esplicito. `effetti` è un insieme
canonico; l'insieme vuoto denota purezza. Le autorità disponibili non sono
dedotte implicitamente dall'ambiente di esecuzione.

### 5.3 Valutazione

Il profilo iniziale è stretto: chiamato e argomenti vengono valutati una sola
volta, da sinistra verso destra. Un'alternativa valuta prima la condizione e
poi soltanto il ramo scelto. Non esistono conversioni, valori predefiniti,
accessi globali o errori nascosti.

### 5.4 Identità e uguaglianza

I nomi sono risolti lessicalmente prima di TALE-0. L'uguaglianza è definita per
tipo; non coincide necessariamente con identità o rappresentazione binaria.
Nel primo profilo `Intero`, due valori sono uguali quando denotano lo stesso
intero matematico nel dominio dichiarato.

### 5.5 Terminazione

Il calcolo generale non promette terminazione implicita. Un profilo può
richiedere prova strutturale o misura decrescente, come PNT-0360 propone per il
candidato ricorsivo. La non terminazione ammessa deve essere osservabile nel
tipo, nel profilo o nel contratto di risorse.

## 6. Proprietà

Il modello garantisce separazione fra superficie e significato, ordine di
valutazione definito, riferimenti risolti, tipi espliciti ed effetti
tracciabili. Non definisce ancora tipi algebraici, memoria, sintassi generale o
un insieme completo di effetti.

## 7. Verifica

1. Ogni riferimento TALE-0 indica categoria e indice risolti.
2. Ogni espressione possiede un tipo.
3. Un solo ramo dell'alternativa viene valutato.
4. Due costruzioni producono la stessa forma semantica byte per byte.
5. Fibonacci conserva risultato 55 lungo TALE-0 e RI.

## 8. Rischi e interazioni

Il rischio principale è duplicare il fondativo: questa proposta ne concreta
soltanto il giudizio di calcolo e rinvia a PNT-0001 per identità e principi.
Seed e seedbc restano fondazione, non istanze normative del calcolo utente.

## 9. Evoluzione e compatibilità

Tipi prodotto e somma, corrispondenza strutturale, effetti e memoria estendono
i domini mediante PNT dedicate senza cambiare il significato delle forme
iniziali.

## 10. Profili

Applicabile a tutti i dialetti; i profili di garanzia possono restringere
valori, effetti, terminazione e risorse.

## 11. Domande aperte

1. Forma generale degli errori come valori.
2. Uguaglianza per tipi composti e identità nominali.
3. Contratto di non terminazione fuori dai profili disciplinati.

## 12. Riferimenti

PNT-0001 §§19, 40, 50; PNT-0359 e PNT-0360 (Bozze);
`docs/progetto/SCALA-AUTOSUFFICIENZA.md`.
