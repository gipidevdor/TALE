---
pnt: 0336
titolo: "Firma binaria omogenea nell'interfaccia TALI"
stato: Accettata
tipo: Standard
creata: 2026-08-13
aggiornata: 2026-08-13
autori:
  - Giacomo Picchiarelli
discussione: "https://github.com/gpicchiarelli/TALE/issues/351"
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0002
  - 0005
  - 0013
  - 0318
  - 0329
  - 0330
  - 0331
  - 0332
  - 0333
  - 0334
  - 0335
grado: G2
---

# PNT-0336 — Firma binaria omogenea nell'interfaccia TALI

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0336 |
| Titolo | Firma binaria omogenea nell'interfaccia TALI |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-13 |
| Discussione | [#351](https://github.com/gpicchiarelli/TALE/issues/351) |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0002, PNT-0005, PNT-0013, PNT-0318, PNT-0329…0335 |
| Grado | G2 |
| Stato attuativo | Accettata; prodotto Seed: firme `[1,1,0,2]`, `somma(20, 22)` in `X0`/`X1`, VM → uscita 42 |

## 2. Abstract

La proposta ammette nel profilo TALI v1 chiuso una procedura binaria con due
parametri omogenei `Intero`. La libreria `matematica` esporta
`somma(x: Intero, y: Intero)`; il principale importa la firma, verifica arità
e tipo, dispone gli argomenti in `X0` e `X1` e collega la chiamata per nome.

## 3. Motivazione

PNT-0335 prova che l'arità distingue chiamate nullarie e unarie, ma non prova
ancora l'ordinamento di più argomenti né l'uso del secondo registro ABI.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Moduli che importano una procedura binaria intera, per esempio `somma(20, 22)` |
| Nuova proprietà del compilatore | La firma TALI governa due argomenti ordinati e il codegen `X0`/`X1` |
| Avanzamento verso `talec` in TALE | I servizi interni del compilatore possono combinare due valori fra unità separate |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Codificare due tipi parametro separati | Prematuro finché il profilo ammette soltanto `Intero` |
| Abbassare `somma(a,b)` a due chiamate unarie | Perde il contratto binario e non prova `X1` |
| Generalizzare subito ad arità arbitraria | Amplia parser, ABI e limiti senza un incremento minimo verificabile |
| Usare il byte tipo esistente come tipo omogeneo | Estensione minima, deterministica e compatibile con arità 0/1 |

## 5. Specifica / soluzione

### 5.1 Record TALI

Nel candidato TALI v1 l'arità può valere `0`, `1` o `2`. Il risultato deve
essere `1` (`Intero`). Il campo tipo parametro vale `0` soltanto per arità
zero; per arità uno o due vale `1` e designa il tipo omogeneo di tutti i
parametri. Arità maggiori di due e altre combinazioni sono rifiutate.

| Nome | Arità | Parametri | Risultato |
| --- | ---: | --- | --- |
| `incrementa` | 1 | `Intero` | `Intero` |
| `raddoppia` | 1 | `Intero` | `Intero` |
| `costante` | 0 | assenti | `Intero` |
| `somma` | 2 | `Intero`, `Intero` | `Intero` |

La TALI misura 126 byte; conserva record da 12 byte, CRC32, nomi contigui e
ordine dichiarato.

### 5.2 Sorgenti, ABI e oggetti

Il sorgente principale usa esattamente `somma(20, 22)`. Il codegen emette
`MOVZ X0, #20`, `MOVZ X1, #22` e una rilocazione `CALL26` verso `_somma`.
La libreria implementa `_somma` con `ADD X0, X0, X1; RET`.

La libreria TALO misura 297 byte, il principale 264 byte e il TALO collegato
217 byte. Nel codice collegato la chiamata a offset 8 raggiunge `_somma`
all'offset 44 (`BL +9`). Il Mach-O pre-firma misura 20.480 byte e termina 42.

### 5.3 Rifiuti obbligatori

Sono rifiutati: arità oltre due, tipo parametro zero su firma binaria,
chiamata con un solo argomento, firma TALI unaria per `somma`, nome assente,
CRC errato, rilocazione o oggetti TALO incoerenti e ingressi troncati.

## 6. Proprietà

### 6.1 Proprietà garantite

- L'ordine sorgente dei due argomenti coincide con `X0` e `X1`.
- Il codegen avviene soltanto dopo la verifica della firma binaria TALI.
- Interfaccia, oggetti, collegamento e Mach-O sono deterministici.
- I tre artefatti SeedBC restano sotto `FILE_CAP` e sono eseguibili dalla Seed VM.

### 6.2 Proprietà non garantite

Non sono definiti tipi eterogenei, arità oltre due, valori non letterali nel
principale candidato, sovraccarico, variadiche, più unità libreria o un AST
generale delle firme. Il catalogo resta chiuso ai quattro nomi specificati.

## 7. Verifica

1. Il prodotto Seed genera la TALI da 126 byte uguale all'oracolo indipendente.
2. I record espongono arità `[1, 1, 0, 2]` e tipi `[1, 1, 0, 1]`.
3. Il principale dispone `20` in `X0`, `22` in `X1` e riloca `_somma`.
4. Arità, tipo, sorgente e rilocazione incoerenti sono rifiutati.
5. TALI, due TALO e Mach-O coincidono byte per byte con gli oracoli.
6. I tre SeedBC sono riproducibili; la Seed VM produce un eseguibile che termina `42`.

Collegamenti: prodotto ↔ `src/seed/talec-firme-binarie.seed`; vettori ↔
`docs/normativa/vettori/moduli-multipli/{libreria-firme-binarie,principale-somma}.tale`;
oracolo ↔ `strumenti/verifica-firme-binarie-tale.py`; VM ↔
`strumenti/prova-talec-firme-binarie-vm.py`.

## 8. Rischi e interazioni

| Rischio / interazione | Mitigazione |
| --- | --- |
| Tipo singolo scambiato per tipo del solo primo parametro | Regola esplicita di omogeneità e prova su `X1` |
| Argomenti invertiti | Letterali distinti e confronto byte per byte del codice |
| Regressione delle arità 0/1 | Suite PNT-0332…0335 rieseguite |
| Confondere profilo moduli e canone aritmetico | Target dedicati; stato Accettata nell'indice |

## 9. Evoluzione e compatibilità

Le codifiche 0/1 restano immutate. Una proposta successiva potrà aggiungere
una tabella dei tipi per firme eterogenee senza reinterpretare il profilo
omogeneo qui definito. Nessun profilo Accettato viene modificato.

## 10. Profili

Profilo prodotto della firma binaria omogenea TALI; distinto dal profilo aritmetico F2–F3km e dal nucleo `talec-funzioni*`.

## 11. Domande aperte

Restano aperte firme eterogenee, arità superiori, argomenti espressione, più
unità e una rappresentazione autonoma dell'albero delle firme.

## 12. Riferimenti

PNT-0000; PNT-0001 §§14, 40, 50.5, 50.7; PNT-0002; PNT-0005; PNT-0009;
PNT-0013; PNT-0318; PNT-0329; PNT-0330; PNT-0331; PNT-0332; PNT-0333;
PNT-0334; PNT-0335; `docs/agentic/policy-evidenze.md`.
