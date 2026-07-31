---
pnt: 0000
titolo: "Processo delle Proposte Normative TALE"
stato: Accettata
tipo: Processo
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Progetto TALE
discussione: null
sostituisce: null
sostituita_da: null
richiede: []
---

# PNT-0000 — Processo delle Proposte Normative TALE

## 1. Scopo

Questo documento definisce lo strumento **PNT** (*Proposta Normativa TALE*): il processo formale con cui il progetto TALE registra, discute e adotta decisioni progettuali incrementali.

Ogni modifica rilevante a linguaggio, toolchain, libreria standard, profili o governance normativa deve passare da una PNT, salvo correzioni editoriali non sostanziali ai documenti già accettati.

## 2. Scelta del nome

Si adotta **PNT** (Proposta Normativa TALE), non «TEP». Motivazioni: acronimo italiano; carattere normativo esplicito; analogia funzionale ai PEP di Python senza calco lessicale.

## 3. Ambito

Una PNT può riguardare:

- sintassi, semantica, tipizzazione, modello di memoria e concurrency;
- compilatore, linker, runtime, formati intermedi;
- libreria standard e convenzioni pubbliche;
- profili del linguaggio e sottoinsiemi normativi;
- processo PNT stesso (tipo Processo).

Non sostituisce il codice sorgente: la PNT è la norma; l’implementazione deve potersi verificare rispetto a essa.

## 4. Tipi

| Tipo | Effetto |
| --- | --- |
| **Standard** | Vincola implementazioni e documenti correlati nell’ambito dichiarato |
| **Informativa** | Non vincola da sola; orienta e documenta |
| **Processo** | Vincola il ciclo di vita e la forma delle PNT |

## 5. Numerazione e file

- Numeri a quattro cifre, assegnati in ordine monotono crescente.
- **PNT-0000** è riservata a questo processo.
- **PNT-0001** è riservata al documento fondativo (documento generale di progetto).
- Percorso: `docs/normativa/proposte/PNT-NNNN-titolo-breve-kebab-case.md`.
- L’elenco ufficiale degli stati e dei numeri è `docs/normativa/INDICE.md`.
- Il modello obbligatorio è `docs/normativa/template.md`.

I numeri non si riutilizzano. Una proposta respinta o ritirata conserva il numero.

## 6. Stati

Allineati allo spirito dei PEP:

| Stato | Significato |
| --- | --- |
| **Bozza** | Testo in elaborazione; non sottoposto ancora a decisione |
| **In discussione** | Aperto al commento formale; contenuto stabile quanto basta per essere giudicato |
| **Accettata** | Adottata; vincola secondo tipo e ambito |
| **Respinta** | Non adottata; resta agli atti |
| **Sostituita** | Superata da una PNT successiva dichiarata in `sostituita_da` |
| **Ritirata** | Ritirata dagli autori prima di accettazione o per superamento senza sostituzione formale |

### Transizioni ammesse

```text
Bozza → In discussione | Ritirata
In discussione → Accettata | Respinta | Bozza | Ritirata
Accettata → Sostituita
Respinta → (terminale; eventuale nuova PNT con nuovo numero)
Sostituita → (terminale rispetto al contenuto; il numero resta)
Ritirata → (terminale)
```

Il ritorno da **In discussione** a **Bozza** è consentito solo per revisioni sostanziali che richiedano di sospendere la decisione.

## 7. Come si scrive una proposta

1. Verificare in `INDICE.md` il prossimo numero libero e l’assenza di proposte sovrapposte.
2. Copiare `template.md` nel file `proposte/PNT-NNNN-…`.
3. Compilare front matter YAML e sezioni obbligatorie, inclusa la traccia metodologica TALE:
   - problema;
   - perché nel linguaggio o nella catena degli strumenti;
   - alternative;
   - soluzione;
   - proprietà garantite e non garantite;
   - verifica;
   - rischi;
   - evoluzione / compatibilità;
   - profili.
4. Impostare stato **Bozza**.
5. Aggiungere la riga corrispondente in `INDICE.md`.

Lo stile è italiano tecnico normativo: frasi assertive, termini definiti, niente marketing.

## 8. Come si discute

1. Passare a **In discussione** quando il testo è completo quanto basta per una decisione sì/no/modifica.
2. Registrare il canale di discussione nel campo `discussione` (issue, thread, verbale).
3. Raccogliere obiezioni su: completezza normativa, coerenza con PNT accettate (in particolare PNT-0001), verificabilità, rischi, profili.
4. Le modifiche durante la discussione aggiornano `aggiornata` e, se sostanziali, devono risultare evidenti nel testo (nessuna norma «nascosta» solo nei commenti).

## 9. Come si approva

Una proposta **In discussione** diventa **Accettata** quando:

1. le obiezioni bloccanti sono risolte o esplicitamente respinte con motivazione nel testo;
2. le sezioni di verifica e profili sono giudicate adeguate all’ambito;
3. l’indice e i metadati sono aggiornati;
4. è stata espressa l’accettazione secondo la governance del progetto (finché non ulteriormente normata da una PNT di processo, l’accettazione è registrata dagli maintainer del repository normativo).

Le PNT di tipo **Informativa** possono essere accettate come orientamento senza obbligo di implementazione.

## 10. Come si respinge

**Respinta** quando la discussione conclude che la proposta non deve entrare nello standard. Il testo resta pubblicato con stato Respinta e sintesi del motivo in abstract o sezione dedicata.

## 11. Come si sostituisce

Una PNT **Accettata** può diventare **Sostituita** solo da una nuova PNT che:

1. dichiara `sostituisce: NNNN`;
2. viene accettata;
3. aggiorna sulla PNT precedente il campo `sostituita_da` e lo stato.

## 12. Come si ritira

Gli autori (o i maintainer, se gli autori non sono più disponibili) possono impostare **Ritirata** da Bozza o In discussione. Motivare brevemente. Non si ritira una proposta già Accettata: si usa Sostituita o una PNT di correzione.

## 13. Precedenza e conflitti

1. In caso di conflitto tra PNT **Accettate**, prevale quella più specifica sull’argomento; a parità, la più recente accettata, salvo diversa disposizione in una PNT di processo.
2. PNT-0001 fornisce i principi fondativi; le PNT successive non devono contraddirlo senza sostituirlo o emendarlo esplicitamente.
3. Una Bozza o In discussione non vincola.

## 14. Header obbligatorio

Ogni file di proposta include front matter YAML con almeno: `pnt`, `titolo`, `stato`, `tipo`, `creata`, `aggiornata`, `autori`, `discussione`, `sostituisce`, `sostituita_da`, `richiede`.

## 15. Manutenzione dell’indice

`INDICE.md` è la fonte di verità per numero, titolo, stato e percorso. Ogni cambio di stato aggiorna l’indice nella stessa modifica.

## 16. Riferimenti

- Processo PEP (Python Enhancement Proposals), in particolare PEP 1, come analogia di governance incrementale.
- PNT-0001 — Documento fondativo TALE.
