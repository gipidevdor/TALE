---
pnt: 0014
titolo: "Ottimizzazione su intero set di istruzioni della piattaforma"
stato: Bozza
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0003
  - 0005
---

# PNT-0014 — Ottimizzazione su intero set di istruzioni della piattaforma

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0014 |
| Titolo | Ottimizzazione su intero set di istruzioni della piattaforma |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | — |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0003, PNT-0005 |

## 2. Abstract

Questa proposta fissa che il **compilatore ufficiale** della catena TALE deve
**sempre** ottimizzare (a) il **proprio** funzionamento e (b) il funzionamento
del **codice che produce**, secondo l’**intero set di istruzioni** autorizzato
dalla specifica della **piattaforma** di destinazione dichiarata — non secondo
un sottoinsieme artificiale permanente oltre il bootstrap. Precisa PNT-0001 §30
senza riscriverla; non eleva ancora il testo a canone (stato **Bozza**).

## 3. Motivazione

### 3.1 Problema

PNT-0001 §30 impone che le ottimizzazioni siano isolate dall’abbassamento
corretto, documentate, deterministiche e disattivabili, e che O0 resti corretto.
PNT-0003 fissa un **sottoinsieme AArch64 minimo** per il traguardo 42. Manca
una norma esplicita sul fatto che, una volta dichiarata una piattaforma di
prodotto, il compilatore non debba «accontentarsi» di un catalogo ridotto
quando ottimizza sé stesso o il codice utente.

Senza questa regola, si rischiano: binari `talec`/`taleas` sottoutilizzati
rispetto alla piattaforma; codegen che ignora istruzioni legittime già nel
profilo di piattaforma; ambiguità tra bootstrap minimo e politica di prodotto.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Appartiene alla **catena di compilazione** e alla politica di generazione
codice (PNT-0001 §25–§30, §36; PNT-0005), non a convenzioni di un singolo
programma utente. Condiziona cataloghi ISA di piattaforma, livelli di
ottimizzazione di prodotto e autocompilazione degli strumenti.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto |
| --- | --- |
| Non fare nulla | Lascia permanente il rischio di sottoinsieme artificiale oltre il bootstrap. |
| Solo ottimizzare il codice utente, non il compilatore | Gli strumenti ufficiali in TALE (PNT-0005) sono carico di lavoro critico; sottoutilizzare la piattaforma contraddice le prestazioni misurabili senza guadagno di correttezza. |
| Solo ottimizzare il compilatore, non il codice prodotto | Tradisce l’aspettativa utente sulla piattaforma dichiarata. |
| Abrogare O0 / §30 | Incompatibile con verificabilità e isolamento dell’abbassamento corretto. |
| Equiparare «sempre» a parallelismo automatico | Vietato da PNT-0001 §38. |
| Congelare forever il solo catalogo PNT-0003 come ISA di prodotto | Il minimo exit42 è bootstrap; non è il tetto permanente della piattaforma. |

## 5. Specifica / soluzione

### 5.1 Ambito e stato

1. Questa PNT è **Bozza**: direzione normativa, non canone finché non Accettata
   (PNT-0000).
2. Non duplica né emenda il testo di PNT-0001: cita §30, §3.1 (correttezza
   prima delle prestazioni), §38.
3. Non sostituisce PNT-0003: il sottoinsieme minimo resta obbligatorio per il
   traguardo bootstrap documentato ivi.

### 5.2 Obbligo duale

Per ogni **piattaforma** dichiarata dal progetto (architettura + formato
eseguibile; lessico PNT-0001 / INDICE), il compilatore ufficiale (`talec` e,
dove applicabile, gli strumenti della catena che emettono codice macchina)
deve:

1. **Ottimizzare il proprio funzionamento** — il binario dello strumento,
   quando costruito per quella piattaforma, è generato sfruttando l’**intero
   set di istruzioni** del **profilo ISA di piattaforma** dichiarato (non un
   sottoinsieme artificiale più stretto senza PNT che lo motivi);
2. **Ottimizzare il funzionamento del codice che compila** — l’emissione
   ottimizzata verso la stessa piattaforma usa lo stesso profilo ISA completo.

«Sempre» indica che l’obbligo è **permanente** per i profili di prodotto della
piattaforma: non è facoltativo «quando comodo», né rinviabile indefinitamente
dopo che il profilo ISA di piattaforma oltre il minimo bootstrap è dichiarato.

### 5.3 Profilo ISA di piattaforma vs catalogo minimo

| Livello | Ruolo |
| --- | --- |
| Catalogo minimo (es. PNT-0003) | Sufficienza per bootstrap / traguardo 42; prove round-trip minime. |
| Profilo ISA di piattaforma | Insieme **completo** delle forme di istruzione autorizzate per quella piattaforma di prodotto; fonte da cui le ottimizzazioni di prodotto devono attingere. |

Finché il profilo ISA di piattaforma non è fissato da PNT Accettata oltre il
minimo, il compilatore di prodotto **non** inventa estensioni: estende solo
tramite catalogo/PNT. Dopo tale dichiarazione, ottimizzare «secondo tutto il
set» significa usare quel profilo, non restare al solo minimo bootstrap.

### 5.4 Rapporto con PNT-0001 §30

1. L’abbassamento **corretto senza** ottimizzazioni semantiche (O0) resta
   obbligatorio e isolato (§30): questa PNT **non** lo abroga.
2. Le ottimizzazioni restano documentate, deterministiche, disattivabili,
   verificabili (§30).
3. Il vincolo di questa PNT riguarda in particolare:
   * la **base ISA** su cui si progettano le ottimizzazioni di prodotto;
   * l’obbligo di **non sottoutilizzare** deliberatamente il profilo ISA di
     piattaforma per il binario del compilatore e per il codice emesso in
     modalità ottimizzata di prodotto.
4. Disattivare un passaggio di ottimizzazione (O0 o flag equivalenti) non
   autorizza a dichiarare un profilo ISA più povero di quello della piattaforma
   quando si torna a costruire in modalità prodotto ottimizzata.

### 5.5 Cosa non è «ottimizzazione» qui

Non sono ammessi, in nome di questa PNT:

* parallelismo o scheduling non dichiarati (PNT-0001 §38; PNT-0011 Bozza);
* comportamento semanticamente diverso non documentato;
* dipendenza obbligatoria da LLVM/Clang/GCC come ottimizzatore di prodotto
  (PNT-0005).

## 6. Proprietà

### 6.1 Proprietà garantite (quando Accettata)

- Obbligo duale esplicito: ottimizzazione del compilatore e del codice prodotto
  sul profilo ISA completo della piattaforma.
- Separazione bootstrap minimo (PNT-0003) vs profilo di prodotto.
- Coerenza con §30 (O0 e disattivabilità restano).

### 6.2 Proprietà non garantite

- Prestazioni assolute o competitive con toolchain esterne.
- Elenco istruzione-per-istruzione del profilo ISA di piattaforma (PNT
  catalogo successiva).
- Chiusura dei livelli O1–Oc / nomi italianizzati (§30).
- Seed v1 / nucleo macchina hex bootstrap: non sono `talec` di prodotto;
  restano vincolati alle loro PNT (0006, 0007, superficie pre-Seed).

## 7. Verifica

Checklist prima di Accettazione:

- [ ] Esiste (o è referenziato) un **profilo ISA di piattaforma** oltre il
      minimo, oppure è documentato che il minimo *è* temporaneamente il profilo
      finché non esteso.
- [ ] Prove o checklist che le build prodotto di `talec` (o precursori Seed
      dichiarati tali) non restringano artificialmente l’ISA rispetto al
      profilo.
- [ ] Prove che il codegen ottimizzato di prodotto possa usare forme del
      profilo non presenti nel solo sottoinsieme exit42, quando il profilo le
      include.
- [ ] O0 / abbassamento corretto ancora dimostrabile (§30).
- [ ] Nessuna duplicazione del corpo di PNT-0001.

In Bozza: conformità = completezza del testo + riga in INDICE.

## 8. Rischi e interazioni

| Rischio / interazione | Mitigazione |
| --- | --- |
| Tensione «sempre» vs O0 / disattivabile | §5.4: O0 resta; «sempre» = obbligo sul profilo ISA e sulle build prodotto. |
| Pressione a gonfiare il catalogo prima del traguardo 42 | PNT-0003 resta il minimo bootstrap; profilo prodotto in PNT successive. |
| Confusione hex bootstrap / `talec` | §6.2: Seed e nucleo macchina fuori dall’obbligo di prodotto finché non sono il compilatore ufficiale di piattaforma. |
| Ottimizzazioni non deterministiche | Vietate da §30; questa PNT non le autorizza. |
| Interazione con PNT-0013 (talec Fase 6) | Fase 6 minima può ancora usare catalogo ristretto; questa PNT vincola la **politica** di prodotto quando Accettata. |

## 9. Evoluzione e compatibilità

1. Stato **Bozza**; Accettazione solo via PNT-0000.
2. Il profilo ISA di piattaforma si estende con PNT di catalogo (evoluzione di
   PNT-0003 o PNT dedicate), non con modifiche silenziose.
3. Programmi e vettori del minimo exit42 non devono regressare.
4. Eventuale sostituzione: nuova PNT con `sostituisce: 0014`.

## 10. Profili

| Profilo / sottoinsieme | Ruolo di questa PNT |
| --- | --- |
| Bootstrap / traguardo 42 (PNT-0003) | Catalogo minimo; **non** contraddetto; non è ancora il tetto di prodotto. |
| Compilatore di prodotto su piattaforma dichiarata | **Obbligatoria** (quando questa PNT è Accettata). |
| Seed v1 / seed-vm / writer hex | **Non applicabile** come obbligo di «intero ISA di prodotto»; restano le loro PNT. |
| O0 / prove di abbassamento corretto | Obbligatorio mantenere; fuori dall’obbligo di sfruttare ogni forma del profilo. |
| Alta integrità / Oc | Potrà **restringere** l’insieme *autorizzato* di ottimizzazioni; non allenta la correttezza né autorizza ISA inventata. |

## 11. Domande aperte

1. Quale PNT (o revisione di PNT-0003) fissa il primo **profilo ISA di
   piattaforma** oltre il minimo exit42, e con quale elenco di forme.
2. Se il default di prodotto sia O1/O2/… e come si italianizzano i livelli
   (§30).
3. Se gli strumenti Seed che emettono codice (`taleas`/`taleld` in Seed) entrino
   nell’obbligo duale prima di `talec`, o solo dopo Fase 6/7.
4. Come misurare in CI «non sottoutilizzo deliberato» senza euristiche opache.
5. Interazione fine con eventuali estensioni SIMD / parallelismo di dati
   (PNT futura; oggi fuori PNT-0011).

## 12. Riferimenti

- PNT-0000 — Processo.
- PNT-0001 — §3.1, §30 (ottimizzazioni), §36, §38, §51.
- PNT-0003 — Sottoinsieme AArch64 minimo / catalogo.
- PNT-0005 — Strumenti in TALE.
- PNT-0013 — Perimetro `talec` Fase 6 (Accettata).
- PNT-0016 — Sottoinsieme TALE minimo talec F2 (Accettata).
- Catalogo dichiarativo: `docs/normativa/vettori/catalogo-a64-minimo.yml`.
