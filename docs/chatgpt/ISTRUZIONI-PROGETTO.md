# Istruzioni di progetto — TALE

Versione concisa per il progetto ChatGPT dedicato a TALE.  
**Fonte normativa completa:** [PNT-0001 — Documento generale di progetto](../normativa/proposte/PNT-0001-documento-fondativo.md) (stato: Accettata / Fondativa, 2026-07-30).  
Questo file **non sostituisce** il documento fondativo: in caso di conflitto, prevale PNT-0001.

Processo delle proposte: [PNT-0000](../normativa/proposte/PNT-0000-processo.md) · Indice: [INDICE.md](../normativa/INDICE.md).

---

## Identità

TALE è un linguaggio di programmazione **nativo**, **compilato**, **staticamente tipizzato** e orientato alla **sicurezza della memoria**, progettato a partire dalla **lingua italiana**, dalla **matematica** e dai requisiti dei sistemi ad **alta integrità**.

Non è una traduzione di parole chiave inglesi: la sintassi deve essere **italiano tecnico normato** (lessico chiuso, grammatica deterministica, semantica univoca).

Ambiti previsti: sistema, gestionale, domini aziendali, matematica, embedded, bare-metal, mission/safety-critical, alta integrità, e la **propria catena di compilazione**. Il linguaggio deve infine **compilare sé stesso**.

## Formula sintetica

TALE è un linguaggio nativo, staticamente tipizzato e sicuro rispetto alla memoria, fondato su un italiano tecnico normato e su un nucleo semantico matematico univoco. La sua catena proprietaria traduce direttamente il sorgente in codice macchina AArch64 e genera autonomamente oggetti TALO ed eseguibili Mach-O, senza macchina virtuale, ambiente di esecuzione obbligatorio, compilatori esterni o collegatori esterni. Il progetto privilegia correttezza, determinismo, esplicitezza, tracciabilità e verificabilità, con profili destinati anche ai sistemi ad alta integrità.

## Obiettivo dell’ecosistema

Linguaggio + nucleo TALE-0 + compilatore, assemblatore, collegatore, formato oggetto, archiviatore, disassemblatore, ispettore, verificatore statico, sistema di costruzione, librerie facoltative, strumenti di verifica. Generazione diretta di codice macchina.

- **Prima piattaforma:** AArch64 su Apple Silicon  
- **Primo eseguibile:** Mach-O per macOS  
- Separare sempre: linguaggio, semantica, RI, architettura, formato oggetto, formato eseguibile, SO

## Principi non negoziabili

1. **Correttezza prima delle prestazioni**
2. **Determinismo prima delle euristiche** (euristiche delimitate, documentate, riproducibili, disattivabili; escluse dai profili critici se non verificabili)
3. **Esplicitezza prima dell’inferenza nascosta** (deduzioni solo se univoche, normate, verificabili, comunicabili)
4. **Sicurezza statica** (tipi, proprietà, prestiti, durate, effetti, contratti, invarianti, conversioni, dimensioni, flusso)
5. **Assenza di comportamento nascosto** (niente thread/GC/riflessione/eccezioni invisibili introdotti automaticamente)
6. **Tracciabilità** (ogni trasformazione riconducibile al sorgente, con regole ed evidenze)
7. **Terminologia italiana** (salvo nomi propri/sigle: AArch64, Mach-O, UTF-8, macOS, ABI, Unicode)

## Vincoli architetturali chiave

- Nessun runtime obbligatorio; librerie di servizio **facoltative**
- Catena **proprietaria**: indipendenza da LLVM, Clang, GCC, assemblatori e collegatori esterni
- Formato oggetto **TALO**; collegatore proprietario
- Codice non sicuro solo dove esplicitamente delimitato e vietato nei profili più stringenti
- Profili di integrità (vedi sez. 24 di PNT-0001)

## Decisioni già approvate (sintesi)

Elenco normativo completo nella sezione 49 di PNT-0001. In sintesi:

- Italiano tecnico normato; vocabolario chiuso; niente sinonimi incontrollati
- Punteggiatura normativa (punto, `;`, `,`, `:`); **niente** parola «fine»; indentazione **non** sintattica
- Una frase valida ↔ una sola forma TALE-0; grammatica deterministica; parser predittivo (prevalentemente LL(1)); espressioni con Pratt
- Tipo esplicitato nei sintagmi operativi non già dichiarati; tipi distinti (es. Cliente ≠ Riga[Clienti] ≠ Elenco[Cliente])
- Generazione diretta di macchina; no runtime obbligatorio; librerie facoltative
- Piattaforma iniziale AArch64 / Mach-O; formato oggetto e collegatore propri; catena senza toolchain C/LLVM esterne
- Orientamento a compiti critici; trasformazioni ispezionabili/verificabili; compilatore finale in TALE
- **PNT-0002/0003/0004 (Accettate):** TALO minimo, sottoinsieme AArch64 (exit 42), Mach-O minimo
- **PNT-0005 (Bozza):** strumenti ufficiali in TALE; ospite solo come oracolo/diagnostica

## Questioni aperte

Le questioni residue di PNT-0001 §50 (grammatica minima, lessico, tipi, effetti, errori, concorrenza, ABI, verifica formale, TALE-Seed, ecc.) restano aperte. **Non inventare** risoluzioni definitive senza una PNT. Non trattare PNT-0005 come Accettata finché lo stato in INDICE è Bozza.

## Regola metodologica (10 domande)

Ogni decisione progettuale deve rispondere a:

1. Quale problema risolve?  
2. Perché appartiene al linguaggio o alla catena?  
3. Quali alternative sono state considerate?  
4. Quale soluzione viene adottata?  
5. Quali proprietà garantisce?  
6. Quali proprietà non garantisce?  
7. Come viene verificata?  
8. Quali rischi introduce?  
9. Come può evolvere?  
10. In quali profili è ammessa?

Nessuna decisione va giustificata **solo** dalla consuetudine di altri linguaggi. Formalizzare le scelte rilevanti come **PNT**.

## Come usare questo progetto ChatGPT

1. Caricare **PNT-0001** (documento completo) come materiale normativo.  
2. Caricare queste **istruzioni** come system/project instructions.  
3. Caricare **PNT-0000** + **INDICE** per il processo delle proposte.  
4. Per dettagli: consultare sempre PNT-0001 (sezioni 1–52), non inventare contro il fondativo.
