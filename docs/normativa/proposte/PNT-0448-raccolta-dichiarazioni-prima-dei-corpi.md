---
pnt: 0448
titolo: "Raccolta delle dichiarazioni prima dei corpi"
stato: Bozza
tipo: Standard
creata: 2026-09-10
aggiornata: 2026-09-10
autori:
  - Giacomo Picchiarelli
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0005
  - 0006
  - 0007
  - 0013
  - 0316
  - 0363
  - 0365
  - 0366
  - 0406
  - 0414
  - 0416
  - 0443
  - 0447
grado: G2
---

# PNT-0448 — Raccolta delle dichiarazioni prima dei corpi

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0448 |
| Titolo | Raccolta delle dichiarazioni prima dei corpi |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-10 / 2026-09-10 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005…0007, PNT-0013, PNT-0316, PNT-0363, PNT-0365, PNT-0366, PNT-0406, PNT-0414, PNT-0416, PNT-0443, PNT-0447 |
| Grado | G2 |
| Stato attuativo | Candidata attuata e verificata |

## 2. Abstract

La proposta separa, nella grammatica composta PNT-0406, la raccolta delle tre
dichiarazioni dalla lettura dei rispettivi corpi. Un primo passaggio Seed
convalida le testate, costruisce la tabella nominale PNT-0447 e delimita i
corpi; un secondo passaggio interpreta ogni corpo soltanto entro l'intervallo
assegnato. Programmi validi, T0Z1, RIG1, ABI e profili restano invariati. La
precedenza diagnostica diventa osservabile: una dichiarazione duplicata viene
rifiutata prima di un corpo malformato precedente. La proposta è **Bozza** e
non modifica il canone Accettato.

## 3. Motivazione

PNT-0447 condivide unicità e risoluzione nominale fra tre riconoscitori, ma la
classe PNT-0406 continua ad alternare lettura della testata, interpretazione del
corpo e inserimento del simbolo. Di conseguenza la disponibilità dell'ambiente
nominale dipende accidentalmente dalla validità dei corpi già attraversati.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Nessuna: resta la classe PNT-0406; cambia la separazione verificabile delle sue fasi |
| Nuova proprietà del compilatore | Tutte le testate e tutti gli intervalli dei corpi sono convalidati prima di interpretare una sola espressione |
| Avvicinamento a `talec` in TALE | La raccolta dei simboli diventa un passaggio Seed autonomo e riusabile, distinto dall'analisi dei corpi |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare il riconoscitore monolitico | Mantiene la dipendenza fra ambiente nominale e corpo precedente; respinta |
| Serializzare la tabella come nuovo formato | Aggiunge un confine pubblico non necessario; respinta |
| Applicare subito due passaggi a tutte le grammatiche | Amplia troppo il primo incremento e rende meno isolabile la regressione; rinviata |
| Separare PNT-0406 con una tabella interna delimitata | Minimo avanzamento completo, osservabile e compatibile; adottata |

## 5. Specifica / soluzione

### 5.1 Primo passaggio: testate e intervalli

`RaccogliDichiarazioniDueRisultatiF0` riceve il sorgente già entro il limite
della parte anteriore e riconosce, nell'ordine chiuso di PNT-0406:

1. due funzioni nullarie `() → RisultatoIntero`;
2. la funzione d'ingresso `principale() → Intero`.

La scansione cerca soltanto la parola completa `funzione`, esclude i commenti
introdotti da `;` e non interpreta le espressioni incontrate. Per ogni
dichiarazione conserva quattro offset `u16`:

```text
nome_i, nome_f, corpo_i, corpo_f
```

La tabella completa occupa 24 byte. Gli intervalli sono ordinati e non
sovrapposti nel sorgente, non vuoti dove richiesto e limitati da `n`. I primi due nomi
devono essere distinti e diversi da `principale`; il terzo nome deve essere
esattamente `principale`. La tabella resta interna e non è serializzata.

### 5.2 Secondo passaggio: corpi delimitati

Solo dopo il successo del primo passaggio, i due produttori vengono letti come
`successo(Intero)` o `errore(Intero)`. Il corpo di `principale` conserva i due
legami `primo` e `secondo`, risolve le chiamate mediante le prime due voci della
tabella e legge il recupero annidato. Ogni lettore deve consumare esattamente il
proprio `corpo_f`; oltrepassamenti, residui o corpi vuoti sono errori di
sintassi.

La costruzione T0Z1 avviene soltanto dopo il successo dei tre lettori. Nessun
artefatto parziale viene restituito o conservato dal comando pubblico.

### 5.3 Diagnostica e precedenza

Una testata illecita o un corpo illecito produce la diagnostica sintattica
vigente. Un nome duplicato o riservato produce `TALE-E-TALEC-NOME-002`; un
riferimento non risolto produce `TALE-E-TALEC-NOME-001`.

Poiché la raccolta precede i corpi, se lo stesso sorgente contiene un corpo
malformato nella prima funzione e una seconda dichiarazione duplicata, il
risultato deterministico è `TALE-E-TALEC-NOME-002`. Se le dichiarazioni sono
valide, il medesimo corpo malformato produce la diagnostica sintattica.

### 5.4 Compatibilità dei prodotti

Il vettore PNT-0447 conserva T0Z1 da 179 byte, SHA-256
`d140ffde8b285d0cc05799245db2d12c2b22b1a9e5386b7a9fa13a4fa5673847`,
e RIG1 da 333 byte, SHA-256
`3e3be040033144b82458dedd301a21ba5e0f992beb9613f25fe6e4cc5da805c4`.
Il vettore storico PNT-0406 conserva T0Z1/RIG1 da 176/330 byte. Indici, blocchi,
TALO, Mach-O e uscita nativa 42 non cambiano.

Il seedbc della parte anteriore componibile misura 39.587 byte e contiene 83
procedure raggiungibili. L'aumento riguarda soltanto la logica Seed della
separazione; la base fidata ospitante e gli adattatori restano invariati.

## 6. Proprietà

### 6.1 Proprietà garantite

- l'ambiente nominale dei tre simboli è completo prima dell'analisi dei corpi;
- ogni corpo è interpretato entro un intervallo convalidato;
- duplicati e nomi riservati non dipendono dalla validità dei corpi precedenti;
- T0Z1, RIG1 e prodotti successivi validi restano byte-identici;
- diagnostica e mancata emissione parziale sono deterministiche;
- il coordinatore ospite non cerca dichiarazioni e non interpreta corpi.

### 6.2 Proprietà non garantite

La proposta non riordina dichiarazioni, non rende generali firme o corpi, non
estende le altre grammatiche e non rende pubblica la tabella. T0Z1 e RIG1
restano formati candidati e non sostituiscono RIM1 Accettata.

## 7. Verifica

1. Eseguire il primo passaggio sul vettore PNT-0447 e verificare la tabella da
   24 byte e l'ordine stretto degli intervalli.
2. Inserire fra i corpi un commento contenente una dichiarazione apparente e
   verificare che venga ignorato e che la T0Z1 resti byte-identica.
3. Eseguire separatamente i tre lettori dei corpi e ricostruire la T0Z1 da 179
   byte con la stessa impronta PNT-0447.
4. Abbassare e convalidare la RIG1 da 333 byte, quindi produrre TALO e Mach-O
   con uscita nativa 42.
5. Malformare il primo corpo mantenendo testate valide e attendere la
   diagnostica sintattica.
6. Sullo stesso corpo malformato duplicare la seconda dichiarazione e
   attendere `NOME-002`, sia sulla macchina Seed sia dal comando pubblico.
7. Verificare che nessun caso ostile lasci un eseguibile parziale.
8. Rieseguire PNT-0406/PNT-0447, RIG1 ostili, controlli Seed, documentazione e
   terminologia.

Il vettore positivo resta
[`due-risultati-locali-nomi-parametrici.tale`](../vettori/nucleo-semantico/due-risultati-locali-nomi-parametrici.tale);
i due casi di precedenza sono mutazioni deterministiche dello stesso sorgente.

## 8. Rischi e interazioni

La scansione delle dichiarazioni attraversa ingresso non fidato. Il cursore è
monotono, ogni accesso è preceduto dal confronto con `n`, gli offset sono
convalidati prima dell'uso e i lettori richiedono il consumo esatto del proprio
intervallo. I commenti non possono introdurre dichiarazioni spurie. La
proposta interagisce con PNT-0447 per la tabella nominale e con PNT-0443 per il
confine T0Z1 comune; non modifica RIM1, TALI, TALO o TALP.

## 9. Evoluzione e compatibilità

La separazione è interna e non richiede migrazioni. Un incremento successivo
potrà riusare il passaggio sulle altre grammatiche composte oppure
generalizzare il costruttore delle espressioni richieste dal compilatore,
senza introdurre un nuovo contenitore.

## 10. Profili

Non viene introdotto né ampliato alcun profilo pubblico. Il comando continua a
riconoscere la classe candidata PNT-0406 senza opzioni o discriminanti nuovi.

## 11. Sicurezza e determinismo

Il primo passaggio non esegue né seleziona codice in base ai nomi. Testate,
offset e intervalli sono verificati prima della lettura dei corpi; la seconda
fase non può uscire dai limiti assegnati. A parità di sorgente, diagnostica,
T0Z1, RIG1, TALO pre-firma e Mach-O pre-firma restano deterministici.

## 12. Stato attuativo

La candidata è attuata nella parte anteriore Seed componibile, nel golden
seedbc e nelle prove differenziali, di macchina e del comando pubblico. Lo
stato **Bozza** rimane invariato: accettazione e consolidamento richiedono il
processo PNT-0000.
