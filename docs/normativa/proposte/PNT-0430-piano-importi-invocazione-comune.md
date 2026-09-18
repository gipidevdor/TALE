---
pnt: 0430
titolo: "Piano degli importi nell'invocazione comune"
stato: Bozza
tipo: Standard
creata: 2026-09-01
aggiornata: 2026-09-01
autori:
  - Giacomo Picchiarelli
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0004
  - 0005
  - 0013
  - 0316
  - 0329
  - 0330
  - 0331
  - 0332
  - 0333
  - 0334
  - 0414
  - 0428
  - 0429
grado: G2
---

# PNT-0430 — Piano degli importi nell'invocazione comune

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0430 |
| Titolo | Piano degli importi nell'invocazione comune |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-01 / 2026-09-01 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0004, PNT-0005, PNT-0013, PNT-0316, PNT-0329…0334, PNT-0414, PNT-0428, PNT-0429 |
| Grado | G2 |
| Stato attuativo | Attuata e verificata come candidata; resta Bozza normativa |

## 2. Abstract

La proposta porta il piano parametrico PNT-0334 nella stessa invocazione
pubblica delle PNT-0428 e PNT-0429. Il principale importa uno o due nomi fra
`incrementa` e `raddoppia`; il compilatore Seed deriva quantità, ordine,
simboli, rilocazioni e dimensione del TALO dal sorgente e dalla TALI. Il
collegatore pubblico accetta i quattro piani validi e risolve ogni chiamata per
nome.

Il comando, TALI v1, TALO e Mach-O non cambiano. Non vengono introdotti un
profilo, un discriminante, un'opzione o un formato aggiuntivo. L'involucro
ospitante continua a trasportare i byte prodotti dagli stadi Seed senza
interpretarne la semantica.

## 3. Motivazione

PNT-0429 ha eliminato l'associazione posizionale, ma l'invocazione pubblica
richiede ancora due importi. PNT-0334 ha già dimostrato che uno solo è
sufficiente e che il layout deve essere derivato dal piano effettivo. La
fusione evita che il comando pubblico resti meno espressivo del prodotto Seed
Accettato.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Principali modulari che dichiarano una sola dipendenza usata oppure entrambe in qualunque ordine |
| Nuova proprietà del compilatore | Un solo stadio pubblico deriva layout e rilocazioni da uno dei quattro piani validi |
| Avvicinamento a `talec` in TALE | Una fase del compilatore può dipendere soltanto dai servizi realmente usati, senza cambiare eseguibile |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare un prodotto pubblico distinto per un solo importo | Ricrea un profilo operativo; respinta |
| Aggiungere sempre il simbolo esterno non usato | Contraddice il layout derivato PNT-0334; respinta |
| Classificare il piano nello strumento ospitante | Sposta analisi TALE fuori dal prodotto Seed; respinta |
| Integrare analizzatore, generatore e collegatore PNT-0334 negli stadi esistenti | Conserva i confini e rende il piano effettivo; adottata |

## 5. Specifica / soluzione

### 5.1 Ingresso e piano

L'interfaccia resta invariata:

```text
talec libreria.tale principale.tale -o programma
```

La libreria pubblica espone `incrementa` e `raddoppia`. Il principale deve
adottare esattamente uno dei quattro piani PNT-0334:

| Piano | Corpo |
| --- | --- |
| solo `incrementa` | `incrementa(41)` |
| solo `raddoppia` | `raddoppia(21)` |
| `incrementa`, `raddoppia` | `raddoppia(incrementa(20))` |
| `raddoppia`, `incrementa` | `raddoppia(incrementa(20))` |

Zero importi, duplicati, nomi ignoti, corpi incoerenti e più di due importi
sono rifiutati dal prodotto Seed con la diagnostica TFD1 del principale.

### 5.2 Interfaccia e compilazione separata

Nell'invocazione completa la libreria produce la TALI da 87 byte con entrambi
i record. Il compilatore del principale consulta soltanto i record richiesti;
lo stesso stadio accetta quindi anche la TALI minima a un record prevista da
PNT-0334 quando viene eseguito autonomamente.

La libreria continua a produrre il TALO da 216 byte. Il principale produce il
layout corrispondente al piano:

| Piano | Simboli | Rilocazioni | TALO principale |
| --- | ---: | ---: | ---: |
| solo `incrementa` | 2 | 1 | 261 byte |
| solo `raddoppia` | 2 | 1 | 260 byte |
| due importi, entrambi gli ordini | 3 | 2 | 320 byte |

`--conserva-prodotti-modulari` conserva la TALI e i due TALO realmente
prodotti. Non completa né normalizza il TALO del principale.

### 5.3 Collegamento

Il collegatore pubblico classifica il TALO principale mediante il contratto
PNT-0334, percorre le rilocazioni effettive e risolve i nomi nelle definizioni
della libreria. I quattro piani generano Mach-O pre-firma deterministici da
20.480 byte e, una volta firmati ad hoc, terminano con stato `42`.

### 5.4 Diagnostica

Restano invariati i codici TFD1 PNT-0428/PNT-0429. Una TALI priva del record
richiesto produce `TALE-E-TALEC-INTERFACCIA-TALI-001`; un TALO con layout,
nome, indice o rilocazione non appartenente ai quattro piani produce
`TALE-E-TALELD-INTERFACCIA-OGGETTI-001`.

## 6. Proprietà

- quantità e ordine degli importi governano il TALO senza un selettore pubblico;
- un simbolo non usato non compare nel TALO del principale;
- una TALI minima è sufficiente per lo stadio autonomo a un importo;
- ordine sorgente, ordine TALI e risoluzione delle chiamate restano indipendenti;
- TALI e i due TALO restano prodotti distinti, osservabili e conservabili;
- il collegatore accetta soltanto i quattro layout prodotti dal compilatore;
- l'involucro ospitante non analizza sorgente, TALI o TALO;
- i percorsi PNT-0428/PNT-0429 a due importi restano byte-identici.

## 7. Verifica

1. Compilare due volte ognuno dei quattro piani con il comando pubblico.
2. Confrontare TALI, TALO libreria e quattro TALO principali con gli oracoli
   indipendenti PNT-0332/PNT-0334.
3. Eseguire lo stadio del principale anche con le due TALI minime.
4. Conservare i prodotti e verificare dimensioni, nomi e rilocazioni.
5. Collegare tutti i piani sulla macchina Seed ed eseguire almeno un programma
   firmato per ciascuna cardinalità, con stato `42`.
6. Rifiutare sorgenti, TALI e TALO ostili prima di interpretarli o collegarli.

| Evidenza | Dimensione / impronta |
| --- | --- |
| Produttore TALI Seed corrente | 10.611 byte |
| Compilatore TALO libreria Seed corrente | 8.691 byte |
| Compilatore TALO principale parametrico Seed corrente | 10.088 byte |
| Collegatore pubblico parametrico Seed corrente | 12.560 byte |
| TALI / TALO libreria | 87 / 216 byte |
| TALO principale | 260 / 261 / 320 byte |
| SHA-256 TALO, solo `incrementa` | `d6b65ffd499b09a7e55320d9862355c387d0faa06c998a92c44111a8b0edfad9` |
| SHA-256 TALO, due importi canonici | `432d2bc9f47cb874971fef93cc47400a4ceda1c74a3c575953067b432f2f22a4` |
| SHA-256 TALO, due importi invertiti | `f240e1fc50103ef26acfea887c61529326f8758ecc81e16f8fda8b369c2c416b` |
| SHA-256 Mach-O pre-firma, solo `incrementa` | `3192c2ed50a18c777bf3c1c8bd6a119ec5370c2505c227d3f1b34bd76d839b11` |
| SHA-256 Mach-O pre-firma, due importi | `abdf5b32b49f4ecfc55cb381d9b67fdecd1985190def2a6bfa4ae18af42fd354` |

Collegamenti: prodotto ↔ `src/seed/talec-interfaccia-pubblica.seed`; vettori ↔
`docs/normativa/vettori/moduli-multipli/principale-un-importo.tale`,
`principale.tale` e `principale-importi-invertiti.tale`; prova ↔
`strumenti/verifica-interfaccia-pubblica-tale.py`; macchina Seed ↔
`strumenti/prova-talec-interfaccia-pubblica-vm.py`.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Il percorso a un importo conserva un simbolo spurio | Confronto integrale con TALO 260/261 byte |
| La TALI completa maschera un consumo posizionale | Prove autonome con due TALI minime e ordini incrociati |
| Il collegatore accetta layout solo per dimensione | Oggetti ostili con nomi, indici e rilocazioni mutate |
| PNT-0430 viene confusa con un nuovo profilo | Nessun selettore o formato; PNT-0334 resta l'autorità Accettata |

## 9. Evoluzione e compatibilità

PNT-0431 porta nello stesso comando le firme unarie e nullarie PNT-0335,
facendo consumare l'arità TALI senza introdurre un altro profilo. Gli involucri
originali PNT-0430 misuravano 5.597, 4.106, 7.587 e 10.128 byte; le dimensioni
correnti includono anche PNT-0433. Il prossimo incremento utile è PNT-0338.

## 10. Profili

Non viene definito alcun profilo.

## 11. Riferimenti

- [PNT-0332](PNT-0332-interfaccia-binaria-parametrica-moduli.md)
- [PNT-0333](PNT-0333-codegen-collegamento-guidati-interfaccia.md)
- [PNT-0334](PNT-0334-importi-parametrici-guidati-tali.md)
- [PNT-0428](PNT-0428-interfaccia-tali-invocazione-comune.md)
- [PNT-0429](PNT-0429-collegamento-per-nome-invocazione-comune.md)
- [PNT-0431](PNT-0431-firme-nullarie-invocazione-comune.md)
- [`policy-evidenze.md`](../../agentic/policy-evidenze.md)
