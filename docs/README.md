# Documentazione TALE

La documentazione è organizzata per responsabilità. Questa pagina è una mappa,
non una seconda fonte normativa: quando una guida riassume una decisione, la
PNT Accettata citata conserva l’autorità.

## Progetto

[`progetto/`](progetto/README.md) risponde alle domande di orientamento generale:
che cosa vuole essere TALE, come è costruita la catena e quali parti sono oggi
realmente disponibili.

| Documento | Contenuto |
| --- | --- |
| [`progetto/README.md`](progetto/README.md) | Identità, criteri progettuali e confini |
| [`progetto/ARCHITETTURA.md`](progetto/ARCHITETTURA.md) | Componenti, flussi e fonti di verità |
| [`progetto/STATO.md`](progetto/STATO.md) | Stato verificabile, limiti e prossimo incremento sensato |
| [`progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`](progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md) | Profilo terminale, condizioni e misure di progresso |
| [`progetto/PIANO-DELLE-CAPACITA.md`](progetto/PIANO-DELLE-CAPACITA.md) | Successione qualitativa delle capacità |
| [`progetto/MATRICE-DI-CONFORMITA.md`](progetto/MATRICE-DI-CONFORMITA.md) | Collegamenti fra norma, attuazione, prova ed evidenza |
| [`progetto/BASE-FIDATA.md`](progetto/BASE-FIDATA.md) | Dipendenze esterne residue e loro riduzione |

## Terminologia

[`terminologia/`](terminologia/README.md) contiene il repertorio concettuale,
le corrispondenze internazionali, le forme sconsigliate e le regole
redazionali per la nuova documentazione. Non sostituisce le PNT Accettate.

## Linguaggio

[`linguaggio/`](linguaggio/README.md) contiene spiegazioni informative rivolte
a chi vuole comprendere il linguaggio senza attraversare centinaia di proposte
incrementali. Il profilo attualmente riconosciuto da `talec` è riassunto in
[`profilo-aritmetico.md`](linguaggio/profilo-aritmetico.md).

## Normativa

[`normativa/`](normativa/README.md) contiene il processo PNT, l’indice
ufficiale, tutte le proposte e i vettori di conformità.

| Documento | Autorità |
| --- | --- |
| [`normativa/INDICE.md`](normativa/INDICE.md) | Fonte ufficiale per stati e percorsi |
| [`normativa/proposte/PNT-0000-processo.md`](normativa/proposte/PNT-0000-processo.md) | Processo normativo Accettato |
| [`normativa/proposte/PNT-0001-documento-fondativo.md`](normativa/proposte/PNT-0001-documento-fondativo.md) | Documento fondativo Accettato |
| [`normativa/PANORAMICA.md`](normativa/PANORAMICA.md) | Guida informativa per temi |
| [`normativa/vettori/LEGGIMI.md`](normativa/vettori/LEGGIMI.md) | Vettori positivi, negativi e formati di prova |

## Attuazione e sviluppo

- [`../src/`](../src/README.md) contiene il prodotto, la catena di avvio e i
  sorgenti TALE-Seed.
- [`../prove/`](../prove/README.md) contiene la politica delle prove.
- [`agentic/`](agentic/README.md) contiene procedure operative per agenti.
- [`chatgpt/`](chatgpt/LEGGIMI.md) — materiali ChatGPT/Codex (non canone):
  [ISTRUZIONI-PROGETTO](chatgpt/ISTRUZIONI-PROGETTO.md),
  [PROMPT-GOVERNO-PNT](chatgpt/PROMPT-GOVERNO-PNT.md),
  [PROMPT-DEPOSITO](chatgpt/PROMPT-DEPOSITO.md).
- [`RELEASE.md`](RELEASE.md) descrive la politica di rilascio.

## Deposito e collaborazione

| Documento | Contenuto |
| --- | --- |
| [`../README.md`](../README.md) | Presentazione, stato in breve e prime prove |
| [`../CONTRIBUTING.md`](../CONTRIBUTING.md) | Come contribuire e quali verifiche eseguire |
| [`../CODE_OF_CONDUCT.md`](../CODE_OF_CONDUCT.md) | Codice di condotta |
| [`../SECURITY.md`](../SECURITY.md) | Segnalazione delle vulnerabilità |
| [`../.github/SUPPORT.md`](../.github/SUPPORT.md) | Dove chiedere supporto |
| [`../CHANGELOG.md`](../CHANGELOG.md) | Cronologia delle modifiche rilevanti |
| [`../CITATION.cff`](../CITATION.cff) | Come citare TALE |

## Alberi storici e ausiliari

[`../documentazione/`](../documentazione/README.md) e
[`../chatgpt/`](../chatgpt/README.md) sono puntatori o aree ausiliarie
conservate per compatibilità. I nuovi documenti stabili devono trovare posto
sotto `docs/`, nella sezione corrispondente alla loro responsabilità.
