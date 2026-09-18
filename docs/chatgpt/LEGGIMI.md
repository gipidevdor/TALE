# Materiali ChatGPT — TALE

Guida breve per caricare i materiali in un **progetto ChatGPT** (o sessione Codex)
dedicato a TALE.

## Cosa caricare

| Priorità | File | Ruolo |
| --- | --- | --- |
| 1 | [ISTRUZIONI-PROGETTO.md](ISTRUZIONI-PROGETTO.md) | Prompt fondativo generale (identità, principi, catena, metodo) |
| 2 | [PROMPT-GOVERNO-PNT.md](PROMPT-GOVERNO-PNT.md) | Governo normativo (canone PNT-0000 + fuori canone esplicito) |
| 3 | [PROMPT-DEPOSITO.md](PROMPT-DEPOSITO.md) | Orientamento del deposito esistente (path, onde, verifiche) |
| 4 | [PNT-0001 — Documento fondativo](../normativa/proposte/PNT-0001-documento-fondativo.md) | **Fonte normativa completa** (sezioni 1–52). Non abbreviare. |
| 5 | [PNT-0000 — Processo](../normativa/proposte/PNT-0000-processo.md) | Come scrivere, discutere e approvare le PNT |
| 6 | [INDICE.md](../normativa/INDICE.md) | Elenco ufficiale delle proposte e stati |

Consigliato dopo l’indice: PNT-0002/0003/0004 (Accettate, bootstrap binario),
PNT-0005 e PNT-0006 (Accettate), PNT-0007 (Seed VM, Accettata). Opzionale:
[README normativa](../normativa/README.md), [template PNT](../normativa/template.md),
[vettori](../normativa/vettori/LEGGIMI.md).

Evoluzione di governo già adottata:
[PNT-0015](../normativa/proposte/PNT-0015-evoluzione-governo-pnt.md)
(**Accettata**; grado opzionale, tracciabilità leggera). Ipotesi **non**
adottate restano in [PROMPT-GOVERNO-PNT.md](PROMPT-GOVERNO-PNT.md)
(§ «Fuori canone») e non vincolano.

Metodo permanente degli agenti nel repository: [`AGENTS.md`](../../AGENTS.md)
(§19–§23 autorità normativa, proposte, sicurezza binaria, resoconto).
Dettaglio di prodotto corrispondente: [`progetto-tale.md`](../agentic/progetto-tale.md)
(sezione «Regole permanenti agente»).

## Procedura consigliata

1. Crea un progetto ChatGPT (o GPT personalizzato) chiamato ad es. «TALE».
2. Incolla o carica **ISTRUZIONI-PROGETTO.md** nelle istruzioni di progetto.
3. Per sessioni normative, carica anche **PROMPT-GOVERNO-PNT.md**.
4. Per lavoro sul codice/bootstrap, carica **PROMPT-DEPOSITO.md**.
5. Carica **PNT-0001** nei file/knowledge del progetto (documento completo).
6. Carica **PNT-0000** e **INDICE.md** affinché il modello rispetti il processo normativo.
7. Chiedi al modello di: (a) non contraddire PNT-0001; (b) trattare le questioni aperte come aperte; (c) proporre nuove decisioni solo come bozze PNT; (d) non trattare ipotesi «fuori canone» come vincolanti (elenco in [PROMPT-GOVERNO-PNT.md](PROMPT-GOVERNO-PNT.md); PNT-0015 è Accettata solo per quanto adotta).

## Regola di prevalenza

- **PNT-0001** = fonte normativa fondativa (Accettata / Fondativa).  
- **PNT-0000** + **INDICE** = processo e stati ufficiali.  
- **ISTRUZIONI-PROGETTO.md** / prompt satelliti = riassunti operativi; se divergono, vincono le PNT Accettate.  
- Nuove scelte vincolanti passano dal processo **PNT** (PNT-0000).
