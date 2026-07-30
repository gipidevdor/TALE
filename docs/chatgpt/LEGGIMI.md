# Materiali ChatGPT — TALE

Guida breve per caricare i materiali in un **progetto ChatGPT** dedicato a TALE.

## Cosa caricare

| Priorità | File | Ruolo |
| --- | --- | --- |
| 1 | [ISTRUZIONI-PROGETTO.md](ISTRUZIONI-PROGETTO.md) | Istruzioni concise di progetto (identità, principi, decisioni, metodo) |
| 2 | [PNT-0001 — Documento fondativo](../normativa/proposte/PNT-0001-documento-fondativo.md) | **Fonte normativa completa** (sezioni 1–52). Non abbreviare. |
| 3 | [PNT-0000 — Processo](../normativa/proposte/PNT-0000-processo.md) | Come scrivere, discutere e approvare le PNT |
| 4 | [INDICE.md](../normativa/INDICE.md) | Elenco ufficiale delle proposte e stati |

Consigliato dopo l’indice: PNT-0002/0003/0004 (Accettate, bootstrap binario),
PNT-0005 e PNT-0006 (Accettate), PNT-0007 (Seed VM, Accettata). Opzionale:
[README normativa](../normativa/README.md), [template PNT](../normativa/template.md),
[vettori](../normativa/vettori/LEGGIMI.md).

## Procedura consigliata

1. Crea un progetto ChatGPT (o GPT personalizzato) chiamato ad es. «TALE».
2. Incolla o carica **ISTRUZIONI-PROGETTO.md** nelle istruzioni di progetto.
3. Carica **PNT-0001** nei file/knowledge del progetto (documento completo).
4. Carica **PNT-0000** e **INDICE.md** affinché il modello rispetti il processo normativo.
5. Chiedi al modello di: (a) non contraddire PNT-0001; (b) trattare le questioni aperte come aperte; (c) proporre nuove decisioni solo come bozze PNT.

## Regola di prevalenza

- **PNT-0001** = fonte normativa fondativa (Accettata / Fondativa).  
- **ISTRUZIONI-PROGETTO.md** = riassunto operativo; se diverge, vince PNT-0001.  
- Nuove scelte vincolanti passano dal processo **PNT** (PNT-0000).
