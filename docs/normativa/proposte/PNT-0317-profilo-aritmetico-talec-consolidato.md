---
pnt: 0317
titolo: "Profilo aritmetico consolidato di talec"
stato: Accettata
tipo: Standard
creata: 2026-08-01
aggiornata: 2026-08-30
autori:
  - Giacomo Picchiarelli
discussione: "https://github.com/gpicchiarelli/TALE/issues/346"
sostituisce: 0315
sostituita_da: null
richiede:
  - 0001
  - 0013
  - 0016
  - 0315
  - 0316
grado: G1
---

# PNT-0317 — Profilo aritmetico consolidato di `talec`

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0317 |
| Titolo | Profilo aritmetico consolidato di talec |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-08-01 |
| Aggiornata | 2026-08-30 |
| Discussione | [#346](https://github.com/gpicchiarelli/TALE/issues/346) |
| Sostituisce | PNT-0315 |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016, PNT-0315, PNT-0316 |
| Grado | G1 |
| Stato attuativo | Accettata; parser Seed consolidato e prove parametriche presenti |

## 2. Abstract

Questa proposta Standard riscrive in un solo contratto parametrico il profilo
aritmetico cresciuto storicamente da F2 a F3km. Il profilo accetta un modulo con
al massimo tre binding immutabili e una restituzione composta da uno a
settantaquattro operandi, letterali o nomi, collegati da `più`, `meno` e `per`.
La valutazione è sinistra-associativa e ogni valore intermedio resta in
`0…255`. La proposta è **Accettata** e sostituisce la testa cumulativa
PNT-0315 come ingresso ordinario al profilo consolidato.

## 3. Motivazione

### 3.1 Problema

Le PNT 0016–0315 hanno costruito correttamente il primo sottoinsieme di TALE
mediante incrementi verificabili. Dopo l’introduzione di binding, operatori e
catene, le proposte successive hanno però descritto soprattutto una matrice:

```text
lunghezza della catena × numero di binding × ultimo operando nome o letterale
```

La semantica comune è rimasta stabile mentre la specifica si è dispersa in
centinaia di rinvii. La PNT più recente possiede un corpo minimo e una lista di
dipendenze lunga quasi quanto l’intera famiglia; non offre da sola un contratto
sufficiente a comprendere o reimplementare il profilo.

Nel frattempo `talec.seed` ha già assunto la forma architetturalmente naturale:
un analizzatore consolidato percorre binding e operandi con cicli, applica gli
stessi invarianti e usa un limite esplicito. Norma e implementazione devono
convergere su questo modello generale senza perdere la tracciabilità dei casi
storici.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Il profilo definisce sintassi, semantica, tipi, diagnostiche e contratto
d’ingresso del compilatore ufficiale. Appartiene quindi a una PNT Standard. Una
guida o una rifattorizzazione delle prove può migliorare la leggibilità, ma non
può sostituire formalmente la famiglia vigente.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Continuare da F3kn con un operando in più | Aggiunge evidenza ridondante senza una nuova capacità semantica |
| Considerare PNT-0315 sufficiente perché è l’ultima | Il documento rinvia alla catena precedente e non espone il contratto consolidato |
| Rendere la catena illimitata | Eliminerebbe la frammentazione, ma cambierebbe il comportamento osservabile senza un limite di risorse studiato |
| Definire parentesi e precedenza nella stessa proposta | Introdurrebbe semantica nuova, estranea al consolidamento |
| Conservare limite 74 e riscrivere l’intero profilo | Mantiene compatibilità e rende il contratto comprensibile; soluzione proposta |

## 5. Specifica / soluzione

### 5.1 Ambito

Il profilo consolidato è il sottoinsieme di TALE accettato come ingresso dal
primo `talec` della Fase 6. Non definisce TALE completo e non chiude le
questioni aperte del §50 di PNT-0001.

Un modulo valido contiene:

1. da zero a tre binding immutabili;
2. esattamente un periodo `restituisce`;
3. nessun altro costrutto.

La dimensione dell’ingresso UTF-8 non supera 65.536 byte nel profilo di
attuazione corrente.

### 5.2 Lessico

| Classe | Forma |
| --- | --- |
| Verbo di binding | `sia` |
| Verbo di restituzione | `restituisce` |
| Tipo | `Intero` |
| Operatori | `più`, `meno`, `per` |
| Identificatore | una o più lettere ASCII `A`–`Z` o `a`–`z` |
| Letterale | una o più cifre ASCII `0`–`9`, senza segno né separatori |
| Punteggiatura | `.`, `:`, `=` |
| Commento | `;` fino alla fine della riga |

Spazi, tabulazioni, righe vuote e commenti sono scarto tra token. Un
identificatore non contiene cifre o `_`. Non sono ammessi sinonimi delle parole
operative.

### 5.3 Grammatica

La grammatica consolidata, con i vincoli semantici delle sezioni successive, è:

```text
Modulo       ::= { Scarto } { Binding { Scarto } } Restituzione { Scarto }
Binding      ::= 'sia' Identificatore ':' 'Intero' '=' Letterale '.'
Restituzione ::= 'restituisce' Espressione '.'
Espressione  ::= Operando { Operatore Operando }
Operando     ::= Letterale | Identificatore
Operatore    ::= 'più' | 'meno' | 'per'
```

Vincoli di forma:

- il numero di binding è compreso tra zero e tre;
- il numero di operandi è compreso tra uno e settantaquattro;
- con zero binding, ogni operando deve essere un letterale;
- con uno o più binding, un’espressione unaria deve restituire un nome;
- con un solo binding e due operandi deve comparire almeno un letterale, come
  nel vincolo storico F3h; le forme a due nomi già accettate con due o tre
  binding restano valide;
- ogni identificatore usato come operando deve corrispondere a un binding del
  modulo;
- dopo il punto della restituzione sono ammessi soltanto scarti.

Le forme storiche F2–F3km sono casi di questa grammatica vincolata, non profili
selezionati esplicitamente dal programma.

### 5.4 Binding e ambiente

Ogni binding associa un identificatore a un valore intero immutabile. Il
letterale iniziale denota un valore in `0…255`. Due binding dello stesso modulo
non possono avere lo stesso nome.

L’ambiente del modulo è l’associazione ordinata dei binding dichiarati. Un
nome non definito produce una diagnostica semantica; non esistono risoluzione
implicita, ricerca esterna o valore predefinito.

### 5.5 Semantica dell’espressione

L’espressione viene valutata da sinistra verso destra:

```text
a OP1 b OP2 c OP3 d = (((a OP1 b) OP2 c) OP3 d)
```

Non esistono parentesi e gli operatori non possiedono livelli di precedenza
distinti in questo profilo. In particolare, `per` non precede implicitamente
`più` o `meno`.

Gli operatori hanno il significato aritmetico intero consueto. Dopo ogni
applicazione, il risultato deve appartenere a `0…255`. Sono errori semantici:

- una sottrazione con risultato negativo;
- una somma maggiore di `255`;
- una moltiplicazione maggiore di `255`.

Non avvengono riduzione modulo 256, saturazione o conversione implicita.

### 5.6 Forma TALE-0 del profilo

La forma concettuale consolidata è:

```text
Modulo
  binding: Elenco[BindingIntero]       # lunghezza 0…3
  corpo: RestituzioneEspressione
    operandi: Elenco[OperandoIntero]   # lunghezza 1…74
    operatori: Elenco[Operatore]       # lunghezza = operandi - 1
```

`OperandoIntero` è un letterale oppure il riferimento a un binding risolto.
L’abbassamento del profilo calcola il valore denotato e produce
`RestituzioneProcesso(valore)`. Non è richiesta una RI separata per questo
profilo, in conformità a PNT-0013.

### 5.7 Tipi e intervalli

Il solo tipo sorgente esplicito è `Intero`. Letterali, binding e operandi
devono essere interi. Il profilo restringe i valori osservabili e intermedi
all’intervallo `0…255` per corrispondere al codice di uscita del processo.

Il limite non definisce la rappresentazione generale di `Intero` in TALE e non
va esteso per analogia ad altri profili.

### 5.8 Diagnostiche

Il profilo conserva le diagnostiche introdotte dalla famiglia storica:

| Codice | Condizione principale |
| --- | --- |
| `TALE-E-TALEC-LESSICO-001` | carattere, token o confine lessicale non ammesso |
| `TALE-E-TALEC-SINTASSI-001` | forma F2 minima assente o malformata |
| `TALE-E-TALEC-TIPO-001` | tipo o operando non conforme a `Intero` |
| `TALE-E-TALEC-SEMANTICA-001` | valore iniziale, intermedio o finale fuori `0…255` |
| `TALE-E-TALEC-SEMANTICA-002` | nome non definito nell’ambiente |
| `TALE-E-TALEC-SINTASSI-002` | binding o espressione estesa malformati, limiti inclusi |
| `TALE-E-TALEC-SEMANTICA-003` | nome di binding duplicato |

Il compilatore non emette AArch64 o TALO quando l’analisi produce una
diagnostica.

### 5.9 Emissione

Per un modulo valido con valore `N`:

1. `TalecCodice` produce il codice AArch64 che termina il processo con stato
   `N` nel profilo PNT-0003;
2. `TalecTalo` racchiude quel codice in un oggetto TALO conforme al profilo
   PNT-0002;
3. `taleld` produce il Mach-O conforme al profilo PNT-0004.

Il valore `42` resta il canone di regressione, non l’unico valore valido.

### 5.10 Nomenclatura storica

Le etichette F2, F3a, …, F3km restano identificatori storici di vettori,
discussioni e traguardi. Non compaiono nella sintassi e non devono guidare la
struttura interna dell’analizzatore. Una nuova capacità semantica riceverà un
nome descrittivo; un semplice caso interno al dominio consolidato non richiede
una nuova etichetta di profilo.

## 6. Proprietà

### 6.1 Proprietà garantite

La proposta fornisce un contratto autosufficiente e parametrico,
mantiene il comportamento ammesso dalla famiglia F2–F3km, rende espliciti i
limiti 3 × 74 e conserva valutazione deterministica, intervallo numerico e
diagnostiche.

### 6.2 Proprietà non garantite

La proposta non introduce parentesi, precedenze, numeri negativi, mutabilità,
più di tre binding, più di settantaquattro operandi, procedure utente,
strutture dati, RI generale, concorrenza o autocompilazione. Non dichiara
completo `talec` e non estende il profilo ad altre piattaforme.

## 7. Verifica

L’accettazione richiede una verifica di equivalenza tra contratto consolidato
e casi storici:

1. tutti i 299 vettori positivi F3 producono il valore atteso;
2. gli oracoli dei profili storici continuano a verificare i rispettivi 841
   casi negativi; nel profilo consolidato, i casi che rappresentano soltanto
   l’assenza di una capacità introdotta da una PNT successiva sono riclassificati
   come forme valide della famiglia cumulativa, non come errori correnti;
3. il prodotto consolidato conserva il codice diagnostico per gli errori
   intrinseci: lessico, forma globale, tipo, intervallo, nome assente, nome
   duplicato, limite di binding/operandi e coda extra;
4. i limiti inferiori e superiori di binding e operandi sono coperti;
5. `più`, `meno` e `per`, anche mescolati, sono coperti;
6. overflow, underflow, nome assente, nome duplicato, token illegale e coda
   extra sono rifiutati;
7. i comandi storici `make verifica-f3…-tale` restano disponibili come comandi compatibili o
   viene documentata una migrazione equivalente;
8. `make verifica-profili-f3-tale`, `make verifica-onda-f-host`,
   `make docs-check` e `make agent-check` terminano con esito positivo.

Tracciabilità:

- PNT ↔ codice: `src/seed/talec.seed`, procedura `AnalizzaTaleConsolidato`;
- PNT ↔ prove: `strumenti/verifica-profili-f3-tale.py`, vettori sotto
  `docs/normativa/vettori/`;
- PNT ↔ emissione: `TalecCodice`, `TalecTalo` e prove della catena F;
- affermazioni ↔ evidenze: `docs/agentic/policy-evidenze.md`.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| La grammatica consolidata ammette combinazioni non coperte storicamente | Confronto sull’intero manifesto e casi incrociati obbligatori |
| La sostituzione fa perdere la provenienza di un caso | Etichette F3 e vettori storici conservati |
| Il limite 74 viene interpretato come proprietà di TALE completo | Ambito ristretto dichiarato in §5.1 e §6.2 |
| L’oracolo ospite viene scambiato per prodotto | PNT-0005 e diciture esplicite negli strumenti |
| Una PNT storica F3 viene scambiata per la testa vigente | INDICE e `sostituita_da` puntano a PNT-0317 |

## 9. Evoluzione e compatibilità

Con l’Accettazione:

1. PNT-0315 è `Sostituita` e indica PNT-0317 in `sostituita_da`;
2. PNT-0317 è l’ingresso ordinario al profilo consolidato;
3. PNT 0016–0314, vettori e discussioni restano disponibili come storia e
   tracciabilità;
4. documentazione e commenti del codice citano il profilo consolidato, con
   rinvio storico alla famiglia precedente;
5. eventuali nuovi limiti o costrutti passano da una PNT concettuale distinta.

Non è prevista alcuna modifica ai sorgenti validi o agli artefatti prodotti dal
profilo corrente.

## 10. Profili

Obbligatoria per il primo profilo aritmetico di `talec` su Apple Silicon /
Mach-O. Non applicabile ai costrutti TALE fuori dal sottoinsieme, a TALE-Seed
come linguaggio di avvio o a piattaforme non ancora normate.

## 11. Domande aperte

Nessuna domanda bloccante residua dopo l’Accettazione. Decisioni registrate in
discussione ([#346](https://github.com/gpicchiarelli/TALE/issues/346)):

1. il limite di 65.536 byte resta parte del profilo normativo (§5.1), allineato
   all’attuazione Seed;
2. binding inutilizzati restano ammessi senza diagnostica (storico PNT-0018);
   l’espressione a soli letterali con binding segue i vincoli già in §5.3
   (unaria con binding = nome; F3h per un binding e due operandi). Un’eventuale
   citazione più discorsiva in guida informativa non richiede nuova PNT.

## 12. Riferimenti

- [PNT-0001](PNT-0001-documento-fondativo.md)
- [PNT-0013](PNT-0013-talec-fase6.md)
- [PNT-0016](PNT-0016-sottoinsieme-talec-f2.md)
- [PNT-0315](PNT-0315-sottoinsieme-talec-f3km-tre-sia-settantaquattresimo-nome.md)
- [PNT-0316](PNT-0316-granularita-consolidamento-pnt.md)
- [Guida informativa al profilo](../../linguaggio/profilo-aritmetico.md)
- [Panoramica normativa](../PANORAMICA.md)
