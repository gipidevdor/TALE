# Coordinamento onde parallele — freeze map

Regole anti-collisione tra chat/agent che lavorano in parallelo sulla roadmap
TALE. **Onda C3 (Seed VM) è chiusa** ([#8](https://github.com/gpicchiarelli/TALE/issues/8)).
**Onda D (lower Seed) è chiusa** ([#10](https://github.com/gpicchiarelli/TALE/issues/10)):
norma 0008/0009 Accettate, SPEC lower, oracolo `verifica-seed-lower`, CI e
smoke C3 invariati. **Onda E (lower prodotto) è chiusa**
([#21](https://github.com/gpicchiarelli/TALE/issues/21)): **E4/E5** —
`abbassa` su seed-vm (taleas+taleld); hex E2 deprecato come path primario;
PNT-0012 Accettata. **Onda F è attuata fino a F3km**: PNT-0013 e
PNT-0016…0315 Accettate, con catena prodotto verificabile fino a Mach-O/exit 42.
Freeze attivo = path
caldi **post-E**; sync prima di toccare lower, body `.seed` o golden.

Prima di aprire PR su path «caldi», sincronizzare con l’owner dell’ambito.

## Nota umana — CI Actions / billing

Actions su `main` risulta bloccata da **billing/spending** (job non avviati),
non da regressione codice. Sblocco a carico umano; agent verificano in locale.
Vedi anche [`src/bootstrap/onda-e/LEGGIMI.md`](../../src/bootstrap/onda-e/LEGGIMI.md).

## Path in freeze (non modificare senza sync)

| Path / pattern | Motivo |
| --- | --- |
| Body `src/seed/*.seed` (scrittura) | Sync — lower prodotto (Onda E) / bump lessico |
| `src/seed/taleas.seedbc.*` / `taleld.seedbc.*` | Golden C2 flattened — read-only salvo PNT Accettata |
| `src/seed/abbassa.seedbc.*` / `abbassa-taleld.seedbc.*` / `abbassa-talec.seedbc.*` / `abbassa-taleld-strutturato.seedbc.*` | Golden strutturati — sync se si rigenera (`--write` / fixture flags) |
| `src/seed/abbassa.seed` (blocchi `EmettiSeedbc*Canone`) | Fixture embed — sync: `genera-abbassa-fixture-embed.py` dopo `--talec` / `--taleld-strutturato --write` |
| `src/seed/talec.seedbc.*` / `talec-talo.seedbc.*` / `taleld-strutturato.seedbc.*` | Seedbc F2b — sync se si rigenera (`--talec` / `--talec-talo` / `--taleld-strutturato`) |
| `src/bootstrap/SPEC-seed-lower.md` | Contratto lower — sync se cambia criterio byte-identico |
| `strumenti/seed-lower*` | Oracolo regressione — sync se cambia contratto |
| `docs/normativa/proposte/PNT-0007*` | Accettata — non riscrivere il body |
| `docs/assets/tale-hero.*` | Asset hero — ownership dedicata |
| `docs/assets/tale-{og,square,banner,mark}.*` | Bundle manifesto (stesso stile hero) — sync con owner hero |

## Path scongelati (salvo sync strutturale)

| Path / pattern | Nota |
| --- | --- |
| `src/bootstrap/nucleo/seed-vm*` | C3 chiusa; sync prima di modifiche strutturali |
| `src/bootstrap/nucleo/**` (altri) | Nuclei writer/encode / **lower E** — sync strutturale |
| `PNT-0008*` / `PNT-0009*` | Accettate (Onda D); non riscrivere body senza PNT |

## Owner di ambito — Onda E (chiusa; E4/E5)

| Ambito | Branch tipico | Stato |
| --- | --- | --- |
| **E0** Igiene / freeze / LEGGIMI | `main` (#22) | In main (#21) |
| **E1** Design hex/nucleo (storico) | `main` (#22) | Documentato in `onda-e/LEGGIMI` |
| **E2** Spike lower hex (intermedio) | `main` (#23) | **Deprecato** path primario; `verifica-seed-lower-hex-e2` |
| **E3** Seed + PNT seedbc strutturato | `main` (Slice 1) | `abbassa.seed` + PNT-0012 Accettata + host |
| **E4** Make/CI + abbassa su VM | `onda-e-e4-abbassa-vm` | prodotto = VM/abbassa taleas+taleld |
| **E5** Chiusura / deprecare hex E2 | `main` (#21) | **Chiusa** — VM+host taleas/taleld |

## Owner di ambito (storico Onda D — chiusa)

| Ambito | Branch | Esito |
| --- | --- | --- |
| **D0** Igiene | `onda-d-d0-igiene` | Merged |
| **D1** PNT-0008 | `onda-d-d1-pnt-0008` | Accettata |
| **D2** PNT-0009 | `onda-d-d2-pnt-0009` | Accettata |
| **D3** SPEC lower | `onda-d-d3-spec-lower` | Merged |
| **D4** Oracolo lower | `onda-d-d4-lower-oracolo` | Merged |
| **D5** Integrazione | `onda-d-d5-integrazione` | CI + chiusura #10 |

`seed-lower.py` ≠ `taleas`/`taleld` (PNT-0005); resta oracolo regressione sotto
Onda E. Marker `.github/TOOLCHAIN_READY` resta (smoke C3); non = compilatore
TALE completo.

## Terminologia

Usare **piattaforma** (non «bersaglio») per architettura / formato eseguibile.
Allineato a PNT-0001 e alle regole agentic del repository.

## Lavoro parallelo ammesso

| Ambito | Path tipici |
| --- | --- |
| Vettori / oracoli esistenti | `docs/normativa/vettori/`, `strumenti/verifica-*`, smoke C3 |
| Prove negative | `prove/`, `vettori/negativi/` (senza bump golden seedbc) |
| Docs / freeze E0–E1 | `onda-e/LEGGIMI`, coordinamento, puntatori agentic |
| PNT oltre Seed | nuove PNT / INDICE — sync se tocca lower / Fase 6 |
| Hero | solo owner `docs/assets/tale-hero.*` |
| `talec` F2/F3 | `src/seed/talec*`; sync freeze prima di modificare `.seed` o rigenerare seedbc |
| Oracolo PNT-0016 | `verifica-exit42-tale`, `exit42.tale.txt`, `negativi/tale/` |

Oracoli host restano consentiti come prova; non sono `taleas`/`taleld`
(PNT-0005 / analogia PNT-0010).

## Orizzonte (E chiusa; F documentata)

| Onda | Stato | Obiettivo |
| --- | --- | --- |
| **E** | **Chiusa** (#21) | `abbassa`@VM taleas+taleld; host ≡ golden; hex E2 deprecato; PNT-0012 Accettata |
| **F** | **F3km attuato** | PNT-0013 e PNT-0016…0315 Accettate; 299 profili verificati; e2e seed-vm → exit 42; `onda-f/LEGGIMI` |

## Griglia per le nuove onde

Da PNT-0318 in avanti, ogni onda candidata registra due coordinate:

- **asse verticale:** sorgente → analisi → semantica → abbassamento →
  macchina → oggetto → eseguibile;
- **asse orizzontale:** letterali → nomi → espressioni → procedure →
  legami locali immutabili → selezione → controllo → iterazione → strutture dati → memoria.

PNT-0318…0350 attraversano in forma candidata procedure, legami locali,
selezione pura, ambiti, controllo, iterazione limitata e coppia indicizzabile
totalizzata, fino al vettore immutabile nominabile, al suo passaggio per valore
fra procedure, al possesso locale nel frame, ai prestiti immutabili call-scoped
singolo e doppio, al collegamento separato minimo e a due moduli sorgente con
esportazione/uso qualificato, un'interfaccia ordinata di due simboli e infine
una TALI v1 parametrica prodotta e consumata e un codegen/linker indipendente
dall'ordine grazie alla risoluzione per nome, quindi un piano iterato per una o
due dipendenze e layout TALO derivato, fino al Mach-O eseguito sulla Seed VM.
PNT-0335 aggiunge firme TALI unarie/nullarie consumate dal codegen; PNT-0336
aggiunge la firma binaria omogenea e i registri `X0`/`X1`, sempre fino
al Mach-O eseguito sulla Seed VM.
Restano Bozze: questa evidenza attuativa non ne modifica lo stato normativo.

Il resoconto dell'onda risponde inoltre ai tre quesiti della
[`scala di autosufficienza`](../progetto/SCALA-AUTOSUFFICIENZA.md): nuova classe
di programmi, nuova proprietà del compilatore e avanzamento verso `talec` in
TALE. Registra anche il nuovo errore diagnosticabile e l'evidenza
riproducibile. Un mero incremento di una soglia non costituisce una nuova onda,
salvo attraversamento di una codifica o rimozione documentata di un limite
architetturale. PNT-0334 sostituisce le due alternative di PNT-0333 con un
ciclo parametrico rispetto a TALI; PNT-0335 rende osservabile l'arità zero/uno;
PNT-0336 estende il candidato all'arità due omogenea.
PNT-0337 aggiunge due librerie con TALI autonome e un collegamento a tre TALO.
PNT-0338 aggiunge una dipendenza transitiva: una libreria non foglia conserva
rilocazioni esterne risolte insieme a quella del principale.
PNT-0339 forma un diamante di quattro moduli: due librerie condividono una TALI
e convergono sulla stessa definizione senza duplicarla.
PNT-0340 classifica i quattro TALO e rende il collegamento indipendente
dall'ordine nel quale sono forniti.
PNT-0341 introduce TALP v1, un singolo contenitore auto-delimitante validato
prima di estrarre e collegare i quattro TALO.
PNT-0342 introduce TALP v2: il conteggio 2–4 deriva tabella e profilo di
collegamento, mantenendo la normalizzazione per contenuto.
PNT-0343 deriva i ruoli del diamante dagli importi e dalle definizioni delle
sezioni TALO, conservando una validazione integrale distinta.
PNT-0344 risolve ogni importo contro una definizione, ordina topologicamente i
quattro nodi con spareggio lessicografico e rifiuta gli stalli ciclici.
PNT-0345 rende parametrico il piano per N=2…4 e instrada i tre emettitori
esistenti senza duplicare l'algoritmo di grafo.
PNT-0346 integra TALP v2 e piano, validando gli intervalli prima dell'estrazione
e ordinando dai simboli senza classificazione completa preventiva.
PNT-0347 generalizza layout e rilocazioni `CALL26` e rimuove l'instradamento ai
tre emettitori di profilo.
PNT-0348 supera il limite architetturale di quattro oggetti con un quinto
fornitore realmente chiamato e conserva i prodotti N=2…4 byte-identici.
PNT-0349 estende al quinto oggetto anche il confine auto-delimitante TALP v2,
conservando validazione degli intervalli, piano ed emissione generali.
PNT-0350 rende osservabile RIM1, PNT-0351 vi aggiunge sequenza byte e testo
UTF-8 compatti, PNT-0352 il parametro `SequenzaByte` con lunghezza conservata
in esecuzione, PNT-0353 il suo inoltro, PNT-0354 una vista immutabile su memoria
posseduta con ABI puntatore-lunghezza, PNT-0355 una somma di lunghezza provata
staticamente, PNT-0356 il trasporto della stessa prova tramite un legame
immutabile, PNT-0357 il file RIM1 esterno della parte posteriore e PNT-0358 la
diagnostica strutturata `TRD1`; i dieci
profili sono consumati direttamente senza ricostruire TALE-0. Il monolite
storico da 64.780 byte è affiancato da due prodotti Seed separati da 49.792 e
30.495 byte, con confine intermedio byte-identico e quattro ingressi ostili
diagnosticati con codice e posizione. Sul fronte normativo F, il prossimo
varco prioritario è l’accettazione di PNT-0316 ([#346](https://github.com/gpicchiarelli/TALE/issues/346)),
poi PNT-0317; non F3kn. Sul fronte attuativo oltre il consolidamento, resta
la capacità dinamica per la parte anteriore del compilatore.
Collezioni, più
definizioni e sezioni dati avanzano soltanto quando questi dimostratori ne
fissano il requisito; la restituzione di aggregati resta coordinata con la
relativa ABI.
Analisi storica:
[`ANALISI-ONDA-F.md`](../progetto/ANALISI-ONDA-F.md).

Mappa completa: [`progetto-tale.md`](progetto-tale.md) §9.
Guida E (chiusa): [`src/bootstrap/onda-e/LEGGIMI.md`](../../src/bootstrap/onda-e/LEGGIMI.md).
Guida F: [`src/bootstrap/onda-f/LEGGIMI.md`](../../src/bootstrap/onda-f/LEGGIMI.md).
Path primario lower = `verifica-seed-lower-prodotto` (VM).
