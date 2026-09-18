---
pnt: 0330
titolo: "Moduli sorgente minimi con esportazione e uso qualificato"
stato: Accettata
tipo: Standard
creata: 2026-08-11
aggiornata: 2026-08-30
autori:
  - Giacomo Picchiarelli
discussione: "https://github.com/gpicchiarelli/TALE/issues/350"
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
  - 0329
grado: G2
---

# PNT-0330 — Moduli sorgente minimi con esportazione e uso qualificato

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0330 |
| Titolo | Moduli sorgente minimi con esportazione e uso qualificato |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-08-11 |
| Aggiornata | 2026-08-30 |
| Discussione | [#350](https://github.com/gpicchiarelli/TALE/issues/350) |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0002, PNT-0003, PNT-0004, PNT-0005, PNT-0013, PNT-0318, PNT-0329 |
| Grado | G2 |
| Stato attuativo | Accettata; prodotto Seed: `modulo`/`esporta`/`usa`, due sorgenti → due TALO → Mach-O uscita 42 |

## 2. Abstract

La proposta introduce il minimo confine di modulo nel sorgente TALE: ogni
unità dichiara il proprio nome; una libreria esporta una procedura intera e un
principale usa quella procedura mediante un nome qualificato. Le unità sono
analizzate e compilate separatamente negli oggetti TALO della PNT-0329, quindi
collegate senza concatenazione testuale.

## 3. Motivazione

### 3.1 Problema

PNT-0329 dimostra il confine oggetto, ma non esiste ancora un testo sorgente
che dichiari l'origine di `_incrementa`, la sua interfaccia pubblica o la
dipendenza del chiamante. Produrre due oggetti costanti non dimostra che il
frontend rifiuti moduli, firme o dipendenze discordanti.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

`modulo`, `esporta`, `usa`, risoluzione qualificata e abbassamento dei nomi
sono sintassi e semantica osservabili. Non possono essere introdotti come
semplice convenzione del sistema di costruzione.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Programmi composti da unità sorgente distinte con una dipendenza dichiarata |
| Nuova proprietà del compilatore | Il frontend convalida identità e interfaccia prima di produrre simbolo esterno e rilocazione |
| Avanzamento verso `talec` in TALE | Consente di separare sorgenti del compilatore e librerie senza inclusione testuale |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Concatenare i file prima dell'analisi | Elimina il confine di compilazione e può risolvere nomi non dichiarati |
| Ricavare il nome soltanto dal percorso | Rende il significato dipendente dal sistema di costruzione |
| Importare tutti i nomi di un modulo | Introduce conflitti e visibilità non necessari al profilo minimo |
| File di interfaccia separato | Utile in seguito, ma duplicativo per una sola esportazione |
| Dichiarazione esplicita e uso qualificato | Minimo contratto sorgente verificabile sopra PNT-0329 |

## 5. Specifica / soluzione

### 5.1 Unità e sintassi candidata

Il profilo contiene esattamente due unità UTF-8, compilate separatamente.
Spazi, tabulazioni, terminatori di riga e commenti da `;` a fine riga sono
ignorati tra token. Le parole `modulo`, `esporta` e `usa` sono riservate nel
solo profilo candidato PNT-0330.

```text
Libreria ::= 'modulo' 'matematica' '.'
             'esporta' ProceduraIncrementa

ProceduraIncrementa ::=
             'procedura' 'incrementa' '(' 'x' ':' 'Intero' ')'
             'restituisce' 'Intero' '.'
             'restituisce' 'x' 'più' '1' '.'

Principale ::= 'modulo' 'applicazione' '.'
               'usa' 'matematica' '.' 'incrementa' '.'
               'procedura' 'principale' '(' ')'
               'restituisce' 'Intero' '.'
               'restituisce' 'incrementa' '(' '41' ')' '.'
```

Il punto fra `matematica` e `incrementa` forma il nome qualificato della
dipendenza. La chiamata nel corpo usa il nome locale introdotto dall'unica
dichiarazione `usa`; non esiste importazione implicita.

### 5.2 Formazione e interfaccia

1. Il nome dichiarato dalla libreria è `matematica`; quello del principale è
   `applicazione`.
2. La sola dichiarazione esportabile è
   `incrementa(Intero) restituisce Intero`.
3. `usa matematica.incrementa.` introduce nel principale soltanto tale firma.
4. Nome di modulo, nome esportato, arità, tipi e corpo fuori dal profilo sono
   rifiutati prima dell'emissione TALO.
5. Testo residuo dopo l'ultima dichiarazione, salvo spazi o commenti, è errore.
6. L'API assegna ruoli espliciti ai due ingressi, libreria e principale;
   passare il principale nel ruolo libreria o viceversa deve essere rifiutato.

### 5.3 Abbassamento separato

La libreria produce l'oggetto TALO libreria PNT-0329 con definizione globale
`_incrementa`. Il principale produce autonomamente l'oggetto TALO principale
con `_incrementa` esterno, `_inizio` globale e una rilocazione
`AARCH64_CALL26`. Il mapping qualificato
`matematica.incrementa` → `_incrementa` è chiuso nel profilo PNT-0330 e non
definisce ancora una codifica generale dei nomi.

Il linker riceve i due oggetti, non i sorgenti, e applica PNT-0329. Il Mach-O
pre-firma risultante deve essere byte-identico a parità di input e terminare
con stato `42` su macOS arm64.

### 5.4 Diagnostica e rifiuto

L'API Seed candidata segnala il rifiuto con `[]`, coerentemente con gli
strumenti di bootstrap correnti. Le prove devono distinguere almeno: modulo
errato, esportazione assente, firma errata, corpo fuori profilo, uso assente,
dipendenza errata, chiamata non importata e testo residuo.

## 6. Proprietà

### 6.1 Proprietà garantite

- Identità esplicita delle due unità sorgente.
- Interfaccia pubblica unica, tipata e dichiarata.
- Nessuna risoluzione cross-file senza `usa`.
- Compilazione in due oggetti distinti senza concatenazione dei sorgenti.
- Conservazione del simbolo esterno fino al collegamento.
- Uscita pre-firma deterministica ed esecuzione osservabile a stato `42`.

### 6.2 Proprietà non garantite

Non definisce moduli arbitrari, più esportazioni, alias, re-esportazioni,
visibilità privata generale, cicli di dipendenza, ricerca su filesystem,
pacchetti, versioni, file di interfaccia autonomi o codifica generale dei nomi.
Non modifica PNT-0009, che resta il canone distinto dei moduli TALE-Seed v1.

## 7. Verifica

1. I vettori `moduli/libreria.tale` e `moduli/principale.tale` producono
   rispettivamente TALO da 173 e 261 byte, validi secondo PNT-0002.
2. Gli oggetti coincidono byte per byte con il confine PNT-0329.
3. Una variante con spazi e commenti produce gli stessi oggetti.
4. Il corpus negativo di §5.4 produce `[]` prima dell'emissione.
5. La catena Seed sorgenti → TALO → linker → Mach-O eseguita sulla VM termina
   con stato `42`.
6. Gli artefatti `seedbc` sono rigenerabili byte per byte e rispettano il
   limite di formato.

Collegamenti minimi: questa PNT ↔ `src/seed/talec-moduli-sorgente.seed`;
vettori ↔ `docs/normativa/vettori/moduli/`; prodotto e oracolo ↔
`strumenti/verifica-moduli-sorgente-tale.py`; VM ↔
`strumenti/prova-talec-moduli-sorgente-vm.py`.

## 8. Rischi e interazioni

| Rischio / interazione | Mitigazione |
| --- | --- |
| Profilo chiuso scambiato per sistema generale | Limiti espliciti in §§5.3 e 6.2 |
| Collisione futura della codifica `_incrementa` | Mapping dichiarato locale alla PNT-0330 |
| Confondere profilo moduli e canone aritmetico | Artefatti e target dedicati; stato Accettata nell'indice |
| Confusione con moduli Seed PNT-0009 | PNT-0009 esclusa esplicitamente dall'ambito |
| Dipendenza nascosta dal percorso file | Il nome è nel testo e i vettori sono passati come byte |

## 9. Evoluzione e compatibilità

L'estensione a nomi arbitrari deve definire una codifica simbolica priva di
collisioni e una rappresentazione d'interfaccia osservabile. La futura
generalizzazione può accettare la sintassi qui proposta oppure sostituirla con
una PNT successiva; nessun profilo Accettato viene reinterpretato.

## 10. Profili

Profilo prodotto dei moduli sorgente minimi; distinto dal profilo aritmetico F2–F3km, dal nucleo `talec-funzioni*` e dai moduli Seed PNT-0009.

## 11. Domande aperte

Restano aperte la codifica generale dei nomi, la forma serializzata delle
interfacce e la risoluzione di più dipendenze.

## 12. Riferimenti

PNT-0001 §§14, 40, 50.5, 50.7; PNT-0002; PNT-0004; PNT-0009; PNT-0013;
PNT-0318; PNT-0329; `docs/agentic/policy-evidenze.md`.
