---
pnt: 0002
titolo: "Formato oggetto TALO minimo"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Progetto TALE
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0001
---

# PNT-0002 — Formato oggetto TALO minimo

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0002 |
| Titolo | Formato oggetto TALO minimo |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Progetto TALE |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | — |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001 |

## 2. Abstract

Questa proposta definisce la versione **minima** del formato oggetto proprietario **TALO**, sufficiente a trasportare codice macchina AArch64, simboli e rilocazioni semplici dal produttore (`taleas` o `talec`) al collegatore (`taleld`) fino al primo eseguibile Mach-O che restituisce 42. Il formato è indipendente da Mach-O, versionato, little-endian, validabile senza allocazioni incontrollate e serializzato in modo deterministico.

## 3. Motivazione

### 3.1 Problema

PNT-0001 (§31, §36, §50.20) richiede un formato oggetto proprio, ma non ne fissa il layout. Senza una specifica minima, l’implementazione di `taleas` e `taleld` rischia formati ad hoc incompatibili, dipendenza implicita da Mach-O come IR, o campi non validabili.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

TALO è il confine binario interno della catena TALE. Appartiene alla toolchain, non a un’applicazione utente. Deve essere stabile abbastanza da consentire prove differenziali e autocompilazione futura, e semplice abbastanza da essere letto in Fase 1 senza librerie esterne.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto |
| --- | --- |
| Non fare nulla | Blocca Fase 1–4; ogni strumento reinventerebbe un formato. |
| Usare direttamente Mach-O come oggetto intermedio | Viola PNT-0001 §31 e §32; confonde formato oggetto e formato eseguibile. |
| Usare ELF o COFF | Dipendenza concettuale e strumentale da ecosistemi esterni; non allineata alla catena proprietaria. |
| TALO «completo» (§31 intero) al primo passo | Troppo ampio per il traguardo 42; ritarda la verifica end-to-end. |

## 5. Specifica / soluzione

### 5.1 Nome, versione e ambito

- Nome del formato: **TALO** (provvisorio secondo PNT-0001; qui reso normativo per la versione minima).
- Identificatore di versione del layout: **1** (campo `versione_formato`, intero senza segno a 16 bit).
- Ambito: oggetti prodotti per AArch64 little-endian destinati a `taleld` verso Mach-O macOS.
- Un file TALO rappresenta **un** modulo oggetto. Gli archivi multipli sono fuori ambito (`talear`).

### 5.2 Convenzioni generali

1. **Endianness:** tutti i multi-byte sono **little-endian**.
2. **Allineamento:** ogni intestazione di sezione inizia a un offset multiplo di 8; i payload di codice AArch64 sono allineati a 4.
3. **Interi:** assenza di overflow nella lettura: ogni campo di lunghezza o offset deve soddisfare `inizio + lunghezza ≤ dimensione_file` e non superare `2^32 − 1` nella versione 1.
4. **Determinismo:** a parità di contenuto logico, la serializzazione produce la stessa sequenza di byte (ordine delle tabelle e padding definiti sotto).
5. **Padding:** byte di riempimento = `0x00`.
6. **Ingressi ostili:** ogni lettore deve validare prima di usare offset/lunghezze; in caso di violazione, rifiuto con diagnosi strutturata (nessun comportamento indefinito).

### 5.3 Struttura del file

```text
IntestazioneTALO
TabellaSezioni          (conteggio_sezioni elementi)
Payload concatenati     (nell’ordine della tabella; ciascuno allineato)
```

#### 5.3.1 IntestazioneTALO (32 byte)

| Offset | Dim. | Campo | Valore / significato |
| ---: | ---: | --- | --- |
| 0 | 4 | `magia` | Byte ASCII `T` `A` `L` `O` (`0x54 0x41 0x4C 0x4F`) |
| 4 | 2 | `versione_formato` | `1` |
| 6 | 2 | `architettura` | `1` = AArch64 |
| 8 | 2 | `ordine_byte` | `1` = little-endian |
| 10 | 2 | `conteggio_sezioni` | Numero di descrittori in TabellaSezioni (≥ 1) |
| 12 | 4 | `riservato` | `0` |
| 16 | 8 | `dimensione_file` | Dimensione totale del file in byte |
| 24 | 8 | `impronta` | CRC-32/ISO-HDLC dei byte `[0, dimensione_file)` con i 8 byte `impronta` azzerati in fase di calcolo; risultato zero-esteso a 64 bit |

Il lettore deve verificare: magia, versione, architettura, ordine_byte, `dimensione_file ==` lunghezza reale, impronta.

#### 5.3.2 Descrittore di sezione (32 byte ciascuno)

| Offset | Dim. | Campo | Significato |
| ---: | ---: | --- | --- |
| 0 | 4 | `tipo` | Vedi §5.4 |
| 4 | 4 | `flag` | Bitmask §5.5 |
| 8 | 8 | `offset` | Offset assoluto del payload nel file |
| 16 | 8 | `dimensione` | Dimensione del payload in byte |
| 24 | 4 | `allineamento` | Potenza di due richiesta (≥ 1; per codice AArch64 ≥ 4) |
| 28 | 4 | `riservato` | `0` |

Vincoli:

- `offset ≥ 32 + 32 × conteggio_sezioni`;
- `offset` multiplo di `max(8, allineamento)` rispetto all’inizio file per i payload della versione 1;
- sezioni non sovrapposte;
- ordine dei descrittori: per `tipo` crescente; a parità di tipo, per `offset` crescente.

### 5.4 Tipi di sezione (versione 1)

| `tipo` | Nome | Contenuto |
| ---: | --- | --- |
| 1 | `CODICE` | Sequenza di istruzioni AArch64 (multiplo di 4 byte) |
| 2 | `SIMBOLI` | Tabella simboli (§5.6) |
| 3 | `RILOCAZIONI` | Tabella rilocazioni (§5.7) |
| 4 | `STRINGHE` | Tabella stringhe UTF-8 (§5.8) |

Nella versione 1:

- è obbligatoria **almeno** una sezione `CODICE`;
- `SIMBOLI` e `STRINGHE` sono obbligatorie se esiste almeno un simbolo o una rilocazione;
- al più una sezione per ciascun `tipo`.

### 5.5 Flag di sezione

| Bit | Nome | Significato |
| ---: | --- | --- |
| 0 | `ESEGUIBILE` | Contiene codice eseguibile (`CODICE` deve averlo) |
| 1 | `SOLETTURA` | Destinata a regione non scrivibile dopo il carico |
| 2–31 | — | Riservati; devono essere 0 |

### 5.6 Tabella simboli

Record di 24 byte, ordinati per `indice_nome` crescente:

| Offset | Dim. | Campo | Significato |
| ---: | ---: | --- | --- |
| 0 | 4 | `indice_nome` | Offset nella sezione `STRINGHE` (byte di inizio del nome) |
| 4 | 4 | `sezione` | Indice 0-based nella TabellaSezioni, oppure `0xFFFFFFFF` = assoluto/esterno |
| 8 | 8 | `valore` | Offset nella sezione (o valore assoluto se esterno non risolto: 0 in oggetto locale) |
| 16 | 4 | `legame` | `1` locale, `2` globale, `3` esterno non definito |
| 20 | 4 | `tipo_simbolo` | `1` funzione/codice, `2` dato, `3` altro |

Per il traguardo 42 è sufficiente un simbolo globale di tipo funzione (punto d’ingresso del modulo), tipicamente denominato `_inizio` o il nome richiesto da PNT-0004.

### 5.7 Tabella rilocazioni

Record di 16 byte, ordinati per `(indice_sezione_bersaglio, offset)`:

| Offset | Dim. | Campo | Significato |
| ---: | ---: | --- | --- |
| 0 | 4 | `indice_sezione_bersaglio` | Sezione il cui contenuto è modificato |
| 4 | 4 | `offset` | Offset nel payload della sezione bersaglio |
| 8 | 4 | `indice_simbolo` | Indice 0-based nella tabella `SIMBOLI` |
| 12 | 4 | `tipo_rilocazione` | Vedi sotto |

Tipi ammessi in versione 1:

| Codice | Nome | Semantica |
| ---: | --- | --- |
| 1 | `ASSOLUTO64` | Scrive l’indirizzo assoluto a 64 bit little-endian alla posizione |
| 2 | `AARCH64_CALL26` | Campo immediato di ramo/chiamata AArch64 a ±128 MiB (se usato) |
| 3 | `AARCH64_ADR_PRELPAGE` | Riservato; non obbligatorio per il traguardo 42 |

Il programma «restituisci 42» **può** non richiedere rilocazioni se tutto il codice è posizionato senza riferimenti esterni. In tal caso la sezione `RILOCAZIONI` può essere assente.

### 5.8 Tabella stringhe

- Sequenza di stringhe UTF-8 terminate da `0x00`.
- La prima stringa (offset 0) è la stringa vuota (un solo byte `0x00`), per consentire indici stabili.
- Nessun byte NUL interno nelle stringhe.
- Ordine: stringa vuota, poi le altre in ordine lessicografico crescente dei byte UTF-8 (determinismo).

### 5.9 Ruoli degli strumenti

- **`taleas` / `talec`:** producono TALO valido versione 1.
- **`taleld`:** legge e valida TALO; non deve accettare magie, versioni o architetture sconosciute senza errore esplicito.
- **`taleobj`:** (futuro) ispeziona; fuori ambito implementativo di questa PNT.

### 5.10 Diagnosi

I lettori devono poter emettere almeno:

- `TALE-E-TALO-0001` magia non valida;
- `TALE-E-TALO-0002` versione non supportata;
- `TALE-E-TALO-0003` dimensione o offset fuori dai limiti;
- `TALE-E-TALO-0004` impronta non corrispondente;
- `TALE-E-TALO-0005` sezione obbligatoria mancante o duplicata;
- `TALE-E-TALO-0006` rilocazione o simbolo inconsistente.

## 6. Proprietà

### 6.1 Proprietà garantite

- Indipendenza dal formato eseguibile Mach-O.
- Layout versionato e validabile.
- Serializzazione deterministica per oggetti semanticamente uguali costruiti secondo queste regole.
- Resistenza di base a offset/lunghezze malformati (rifiuto, non UB).

### 6.2 Proprietà non garantite

- Completezza rispetto a PNT-0001 §31 (tipi, contratti, evidenze, firme crittografiche forti, profili embedded).
- Compatibilità con versioni future senza migrazione.
- Compressione, cifratura, archivi multipli.
- Modello di debug ricco.

## 7. Verifica

Checklist obbligatoria prima dell’accettazione e per ogni implementazione:

1. Round-trip: scrivere un oggetto minimo (solo `CODICE` + `SIMBOLI` + `STRINGHE`) e rileggerlo byte-identico.
2. Rifiuto di: magia alterata; `dimensione_file` mentitrice; overlap di sezioni; codice non multiplo di 4.
3. Determinismo: due serializzazioni dello stesso oggetto logico → stesso file.
4. Corpus negativo di almeno 10 file malformati.
5. Coerenza con PNT-0003 (payload `CODICE`) e PNT-0004 (simbolo d’ingresso).

## 8. Rischi e interazioni

- **Rischio:** fissare troppo presto i tipi di rilocazione. Mitigazione: insieme minimo; estensioni in PNT successive con `versione_formato` > 1.
- **Interazione:** richiede PNT-0003 per il contenuto di `CODICE`; PNT-0004 per il consumo da parte di `taleld`.
- **Rischio CRC debole:** l’impronta è un controllo di integrità accidentale, non autenticazione. Le firme forti arriveranno con profili ad alta integrità.

## 9. Evoluzione e compatibilità

- `versione_formato = 1` è il primo layout stabile proposto.
- Campi `riservato` devono essere scritti a 0 e rifiutati se ≠ 0 (rigore iniziale) **oppure**, se in discussione si preferisce estendibilità silenziosa, ignorati con diagnostica di avviso: **proposta di questa bozza = rifiuto se ≠ 0**.
- Cambi incompatibili → nuova versione di formato e PNT dedicata; oggetti v1 restano leggibili dai collegatori che dichiarano supporto v1.

## 10. Profili

I profili di PNT-0001 §24 non sono ancora dettagliati da PNT dedicate. Ipotesi minima:

- **Tutti i profili** che usano la catena oggetto TALE: TALO v1 obbligatorio come formato intermedio.
- Profili che vietano tool esterni: TALO non introduce dipendenze di runtime.

## 11. Domande aperte

1. Nome definitivo del simbolo di ingresso del modulo (`_inizio` vs altro).
2. Se mantenere il rifiuto stretto dei campi `riservato` ≠ 0.
3. Se includere subito una sezione `NOTE` per metadati di origine (fuori dal minimo attuale).

## 12. Riferimenti

- PNT-0001 §§31, 32, 36, 44, 48 (Fasi 2–4), 50.20
- PNT-0003 — Sottoinsieme AArch64 minimo
- PNT-0004 — Mach-O minimo e punto d’ingresso
