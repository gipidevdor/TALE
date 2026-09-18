---
pnt: 0472
titolo: "Riuso strutturato del risultato locale"
stato: Bozza
tipo: Standard
creata: 2026-09-15
aggiornata: 2026-09-15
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
  - 0319
  - 0323
  - 0324
  - 0351
  - 0363
  - 0365
  - 0366
  - 0369
  - 0371
  - 0372
  - 0393
  - 0411
  - 0414
  - 0416
  - 0422
  - 0443
  - 0445
  - 0446
  - 0447
  - 0449
  - 0450
  - 0451
  - 0452
  - 0453
  - 0454
  - 0455
  - 0456
  - 0457
  - 0458
  - 0459
  - 0460
  - 0461
  - 0462
  - 0463
  - 0464
  - 0465
  - 0466
  - 0467
  - 0468
  - 0469
  - 0470
  - 0471
grado: G2
---

# PNT-0472 — Riuso strutturato del risultato locale

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0472 |
| Titolo | Riuso strutturato del risultato locale |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-15 / 2026-09-15 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005…0007, PNT-0013, PNT-0316, PNT-0319, PNT-0323, PNT-0324, PNT-0351, PNT-0363, PNT-0365, PNT-0366, PNT-0369, PNT-0371, PNT-0372, PNT-0393, PNT-0411, PNT-0414, PNT-0416, PNT-0422, PNT-0443, PNT-0445…0471 |
| Grado | G2 |
| Stato attuativo | Candidata attuata e verificata |

## 2. Abstract

La proposta riusa il `RisultatoIntero` locale di PNT-0471 in due posizioni:
lo inoltra direttamente come argomento strutturato di `combina` e lo ispeziona
con `recupera` per produrre il ripiego scalare. La produzione resta singola e
il medesimo valore risolto deve alimentare entrambi gli usi. Non vengono
aggiunti tipi, operazioni, ABI, formati o profili pubblici. La proposta è
**Bozza** e non modifica il canone Accettato.

## 3. Motivazione

Una parte anteriore scritta in TALE deve poter produrre una diagnostica una
volta, inoltrarla oltre un confine procedurale e applicarvi anche una politica
locale. PNT-0471 dimostra il solo recupero dal legame; il doppio uso dimostra
durata, tipizzazione e identità del valore strutturato senza ricomputazione.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Chiamanti che riusano un esito strutturato locale sia come argomento sia dentro un'ulteriore espressione |
| Nuova proprietà del compilatore | Un solo legame T0Z1 alimenta due riferimenti e un solo valore SSA viene inoltrato e ispezionato |
| Avvicinamento a `talec` in TALE | Una diagnostica può attraversare un confine procedurale e concorrere alla politica del chiamante senza essere ricreata |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Calcolare due volte `controllaTipi` | Viola singola valutazione e identità del risultato; respinta |
| Lasciare il secondo argomento verificato separatamente | È la forma PNT-0471 e non prova l'inoltro del locale; respinta |
| Aggiungere alias o un nuovo opcode | Riferimenti locali e SSA esistenti sono sufficienti; respinta |
| Riutilizzare `r` nei due siti | Mantiene formati e contratti invariati; adottata |

## 5. Specifica / soluzione

### 5.1 Forma sorgente candidata

La forma positiva conserva le otto procedure di PNT-0471 e termina con:

```text
funzione principale() restituisce Intero.
sia r: RisultatoIntero = controllaTipi(0, sondaTipi(1)).
restituisce combina(
  coordinaDiagnostica(preparaFase(elemento(sequenza(1, 2), 0, 0))),
  r,
  recupera(r, 1)
).
```

Entrambi gli usi devono risolvere il simbolo stabile `r`, di tipo
`RisultatoIntero` e indice locale zero. Inizializzatore, nome, tipo, numero
degli usi, posizione degli argomenti, ripiego, arità e ordine differenti
restano fuori dalla classe delimitata. L'uscita osservabile resta 42.

### 5.2 Confini binari e risorse

T0Z1 conserva un nodo di legame `18` e due riferimenti locali `19`, tutti con
tipo `RisultatoIntero` e indice zero. RIG1 valuta l'inizializzatore una sola
volta e usa il medesimo valore SSA come secondo argomento di `combina` e come
scrutinio del salto su somma che produce il terzo argomento.

Il documento conserva otto procedure. Il limite dei valori virtuali resta
sedici e quello delle celle interne indirizzabili resta 32. Nessun tag, opcode,
tipo, formato o contratto di chiamata viene esteso.

## 6. Proprietà

### 6.1 Proprietà garantite

- le forme PNT-0449…0471 restano byte-identiche;
- inizializzatore, sonda e verificatore sono valutati una sola volta;
- T0Z1 conserva tipo, indice e due usi risolti dello stesso legame;
- RIG1 elimina il nome ma riusa un solo valore SSA nei due consumatori;
- il recupero converge mediante due bracci e un parametro di unione;
- sorgenti e artefatti con nome, tipo, indice, numero o posizione degli usi
  corrotti sono rifiutati;
- T0Z1, RIG1, TALO e Mach-O pre-firma sono deterministici;
- il comando pubblico termina con 42 e i prodotti restano sotto `FILE_CAP`.

### 6.2 Proprietà non garantite

La proposta non introduce alias generali, locali mutabili, più risultati
prodotti nel chiamante, provenienza diagnostica, moduli della fase o un profilo
pubblico. Non consolida T0Z1 o RIG1 nel canone.

## 7. Verifica

1. Confrontare il T0Z1 Seed con l'oracolo indipendente e ricodificarlo.
2. Verificare il legame e i due riferimenti locali, inclusi tipo e indice.
3. Verificare in RIG1 una sola catena `sondaTipi`/`controllaTipi` e il riuso
   dello stesso valore SSA nell'argomento e nel salto su somma.
4. Ricodificare ed eseguire RIG1 ottenendo 42.
5. Rifiutare sorgenti e mutazioni T0Z1/RIG1 che alterano i due usi.
6. Produrre TALO, collegare il Mach-O ed eseguire il comando pubblico.
7. Ripetere la catena positiva e i casi negativi nella macchina di Fondazione.
8. Misurare l'ingresso massimo e rigenerare i prodotti SeedBC dipendenti.

Il vettore
[`osservazioni-fase-riuso-risultato-locale.tale`](../vettori/nucleo-semantico/osservazioni-fase-riuso-risultato-locale.tale)
costituisce l'evidenza positiva. La catena deterministica misurata è:

| Artefatto | Byte | SHA-256 |
| --- | ---: | --- |
| sorgente | 1.584 | `33d6afa8f0a1cf02d25a29a60e8411c38110c429192aba5b27309736e380e17a` |
| T0Z1 | 1.032 | `e03abdacb2904e42242fd6279aecb1008bbe645c27d80e661c0c89374a7ec8e6` |
| RIG1 | 1.198 | `f5feee0efb3789586623d2682ad3a4fb6c2b048c6cfcc0b2f586c9f90dc145b4` |
| TALO | 1.812 | `31cc51495a09bf2c6a95f44c2298c6a72f15cab6b9b29f8fc23c99aee5b96813` |

Il validatore indipendente ricodifica T0Z1 e RIG1 byte per byte, ricostruisce
il grafo RIG1 a quattro blocchi e lo valuta a 42. La macchina di Fondazione
produce gli stessi T0Z1, RIG1 e TALO; il coordinatore pubblico conserva la
RIG1 e l'eseguibile termina con 42. Le forme PNT-0449…0471 restano
byte-identiche.

I prodotti SeedBC dipendenti misurano 63.688 byte per la parte anteriore
componibile, 19.607 byte per il trasformatore RIG1, 56.703 byte per il
validatore e 62.498 byte per la parte posteriore. L'involucro del nuovo
vettore misura 64.568 byte; quello storico PNT-0411 misura 62.791 byte. Il
caso sorgente massimo da 2.048 byte misura 65.120 byte e lascia 416 byte sotto
`FILE_CAP`. La riduzione è ottenuta nell'emettitore tramite rappresentazioni
equivalenti degli immediati e impacchettamento dei letterali a blocchi, senza
modificare il linguaggio SeedBC né i prodotti non dipendenti.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Risolvere i due usi verso valori differenti | Nome, tipo e indice esatti in T0Z1; identità SSA in RIG1 |
| Rivalutare l'inizializzatore | Conteggio della sola catena di chiamate in T0Z1 e RIG1 |
| Accettare un uso nella posizione errata | Ricostruzione byte-a-byte e mutazioni dedicate |
| Esaurire `FILE_CAP` | Riuso degli slot fuori vita, compattazione verificata e misura del caso massimo |

## 9. Evoluzione e compatibilità

Il prossimo incremento utile può passare il risultato strutturato attraverso
una procedura intermedia oppure conservarne più di uno nel chiamante. Ogni
variazione osservabile richiede una proposta dedicata.

## 10. Profili

La proposta non introduce un profilo pubblico. Estende soltanto la classe
candidata PNT-0411 riconosciuta dal comando unificato.

## 11. Riferimenti

- [PNT-0393](PNT-0393-legame-locale-risultato-interprocedurale.md)
- [PNT-0471](PNT-0471-legame-locale-ripiego-verificato.md)
- [`progetto-tale.md`](../../agentic/progetto-tale.md)
- [`SCALA-AUTOSUFFICIENZA.md`](../../progetto/SCALA-AUTOSUFFICIENZA.md)
- [`STRATEGIA-DI-AUTOCOMPILAZIONE.md`](../../progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md)
