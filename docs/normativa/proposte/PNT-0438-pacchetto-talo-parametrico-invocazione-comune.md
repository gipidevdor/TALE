---
pnt: 0438
titolo: "Pacchetto TALO parametrico nell'invocazione comune"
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
  - 0337
  - 0339
  - 0340
  - 0341
  - 0342
  - 0414
  - 0427
  - 0433
  - 0437
grado: G2
---

# PNT-0438 — Pacchetto TALO parametrico nell'invocazione comune

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0438 |
| Titolo | Pacchetto TALO parametrico nell'invocazione comune |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-01 / 2026-09-01 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0004, PNT-0005, PNT-0013, PNT-0316, PNT-0329, PNT-0330, PNT-0337, PNT-0339, PNT-0340, PNT-0341, PNT-0342, PNT-0414, PNT-0427, PNT-0433, PNT-0437 |
| Grado | G2 |
| Stato attuativo | Attuata e verificata come candidata; resta Bozza normativa |

## 2. Abstract

La proposta integra TALP v2 di PNT-0342 nell'invocazione comune. I tre
insiemi chiusi già Accettati — due moduli minimi, tre moduli indipendenti e
quattro moduli a diamante — convergono sul medesimo produttore parametrico e
sul medesimo consumatore Seed. Il conteggio `N` deriva intestazione, tabella
delle lunghezze, estrazione e collegamento; i TALO restano prodotti separati.

Non viene aggiunto alcun profilo. Le famiglie a due oggetti con più simboli o
firme e la dipendenza transitiva a tre oggetti non vengono reinterpretate come
PNT-0342: conservano i collegatori già verificati finché una norma successiva
non ne definisce la convergenza.

## 3. Motivazione

PNT-0437 rende concreto il confine serializzato, ma soltanto per il diamante e
mediante TALP v1. Nel comando comune il caso minimo a due moduli viene invece
appiattito in RIG1 e quello indipendente a tre moduli passa tre coppie TALO
separate. PNT-0342 ha già unificato esattamente questi tre casi in TALP v2;
manca l'integrazione da sorgenti esterni.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Gli stessi programmi modulari Accettati a due, tre e quattro TALO quando la collezione attraversa il confine pubblico in una sola forma parametrica |
| Nuova proprietà del compilatore | Cardinalità, tabella delle lunghezze e selezione del collegamento sono dati TALP v2 prodotti e validati da Seed |
| Avvicinamento a `talec` in TALE | Tre percorsi di trasporto e il vecchio appiattimento del minimo convergono su due soli stadi Seed, produttore e consumatore del pacchetto |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare TALP v1 per quattro e coppie sciolte per due/tre | Mantiene tre confini di trasporto; respinta |
| Estendere TALP v2 alle firme o alla dipendenza transitiva | Cambierebbe il dominio chiuso Accettato da PNT-0342; respinta |
| Eliminare i TALO separati | Confonderebbe contenitore e compilazione separata; respinta |
| Costruire l'intestazione in Python | Sposterebbe formato e delimitazione nell'ospite; respinta |
| Applicare PNT-0342 ai soli tre insiemi normati | Fonde capacità esistenti senza crearne altre; adottata |

## 5. Specifica / soluzione

### 5.1 Catene convergenti

Il comando e l'ordine dei sorgenti restano invariati. Per i tre casi PNT-0342:

```text
2 sorgenti minimi       → 2 TALO          → TALP v2 (`N=2`) → Mach-O
3 sorgenti indipendenti → 2 TALI + 3 TALO → TALP v2 (`N=3`) → Mach-O
4 sorgenti a diamante   → 3 TALI + 4 TALO → TALP v2 (`N=4`) → Mach-O
```

Il primo percorso non viene più appiattito nella RIG1 candidata PNT-0427: le
unità sono compilate separatamente nei due TALO PNT-0330. Di conseguenza
`--conserva-ri` può ancora conservare la RIG1 prodotta dal riconoscitore
PNT-0427 per compatibilità e diagnosi, ma quella RIG1 non alimenta il backend.
`--conserva-prodotti-modulari` conserva i due oggetti e `oggetti.talp`.

Per `N=3` soltanto l'insieme indipendente PNT-0337 usa TALP v2. La dipendenza
transitiva PNT-0338 continua a usare il collegatore PNT-0434. Per `N=2`, le
famiglie multi-simbolo e a firme PNT-0331…0336 continuano a usare il
collegatore PNT-0428…0432. Il conteggio non viene usato per assimilare insiemi
di oggetti diversi.

### 5.2 Produttore parametrico

Un'unica procedura Seed riceve `N` e fino a quattro coppie
`(TALO, dimensione)`. Tre adattatori di sola arità forniscono le coppie
mancanti come liste vuote non serializzate. Prima dell'emissione, la procedura
applica i classificatori completi Accettati per il conteggio scelto e richiede
ogni ruolo esattamente una volta. Produce poi l'esatta codifica TALP v2 di
PNT-0342, conservando l'ordine degli oggetti ricevuti.

Il coordinatore ospite seleziona soltanto l'adattatore di arità e trasferisce
i byte. Non costruisce intestazione, lunghezze, offset, classi o ordine
topologico.

### 5.3 Consumatore parametrico

Il collegatore pubblico riceve una sola coppia `(TALP, dimensione)`. Valida
prima di estrarre: magia e versione, `N` nel dominio `2…4`, riservato nullo,
tabella completa, lunghezze non nulle, intervalli entro il pacchetto, consumo
esatto e insieme di ruoli previsto da PNT-0342. Solo dopo richiama il
collegatore Accettato `TaleldPacchettoParametrico`.

Ogni errore del produttore TALO genera
`TALE-E-TALELD-INTERFACCIA-OGGETTI-001`; ogni errore di struttura o payload
TALP genera `TALE-E-TALELD-INTERFACCIA-PACCHETTO-001`. Non viene prodotto un
Mach-O parziale.

### 5.4 Prodotti osservabili

`oggetti.talp` usa sempre TALP v2 per i tre casi convergenti. Le dimensioni
canoniche sono 450, 677 e 1.144 byte. Tutti i TALO e le TALI preesistenti
restano file autonomi e byte-identici; il contenitore non li sostituisce.
TALP v1 resta Accettato e provato dal prodotto dedicato PNT-0341, ma non è più
il pacchetto della catena comune a quattro sorgenti.

## 6. Proprietà

- un solo formato e un solo consumatore coprono i tre insiemi PNT-0342;
- nessun nuovo profilo, formato, parola riservata o comando;
- il minimo a due unità conserva la compilazione separata fino al linker;
- la RIG1 minima eventualmente conservata è osservabile ma non viene consumata
  dalla catena TALO/TALP;
- TALI e TALO restano osservabili e byte-identici ai prodotti Accettati;
- ordine d'ingresso dei TALO irrilevante entro ciascun insieme chiuso;
- conteggi, tabelle, troncamenti, code, duplicati, oggetti incrociati o corrotti
  sono rifiutati prima del collegamento;
- i tre Mach-O pre-firma restano byte-identici ai rispettivi canoni e terminano
  con stato `42`;
- TALP v1 e i collegatori delle famiglie non coperte restano regressioni.

## 7. Verifica

1. Produrre TALP v2 per `N=2`, `N=3` e `N=4` da TALO in ordine non topologico
   e confrontarlo con la codifica PNT-0342.
2. Eseguire lo stesso artefatto produttore, variato per arità, e il medesimo
   consumatore sulla macchina Seed.
3. Verificare intestazioni, lunghezze, payload e consumo esatto per i tre casi.
4. Provare conteggi fuori dominio, tabelle incomplete, lunghezze nulle,
   troncamenti, code, duplicati, insiemi incrociati e payload corrotti.
5. Ripetere due invocazioni comuni per ciascun caso, confrontare prodotti e
   Mach-O pre-firma, poi firmare ed eseguire con uscita `42`.
6. Rieseguire PNT-0330, PNT-0337, PNT-0340…0342 e PNT-0427…0437.

| Evidenza | Dimensione / impronta SHA-256 |
| --- | --- |
| Produttore pubblico TALP v2 | 10.122 byte / `89e01e4915d36bc79986c1ebc8fe85a7ebb30a273709e8850b8b0abcc5edefee` |
| Consumatore pubblico TALP v2 | 18.219 byte / `b5e6acba125a9dc8871d4d12792892d802a79733def89af9122b532fd98ba9eb` |
| TALP v2 `N=2` | 450 byte / `07c047c1010069ac16e00bd580752e56bd30dc63b5bf53b29cb0c3b80f82d7e4` |
| TALP v2 `N=3` | 677 byte / `618fdd05d2315ff18002b09d843c69076bd1cc01ad63c2028a847d8ba74606f4` |
| TALP v2 `N=4` | 1.144 byte / `608c7bae8914a1ab281d1a9820d6e7eaad385da7bd4f1f38326eb28894561bef` |
| Mach-O pre-firma `N=2` | 20.480 byte / `3987b2a97297c33b8bf1151059a33a7427db9d114c19ee5426408bdab39db443` |
| Mach-O pre-firma `N=3` | 20.480 byte / `e7af9c5e71997dd8e9348cffa993623228c079150c4b8202d14ad384af3b1e3b` |
| Mach-O pre-firma `N=4` | 20.480 byte / `a771c88d506dc309dc0d7ddf6c96d6100d3984b4a08ed44f1017b2f6ca02a7b6` |

Collegamenti: adattatore ↔ `src/seed/talec-interfaccia-pubblica.seed`;
formato e collegatore Accettato ↔ `src/seed/taleld-pacchetto-parametrico.seed`;
generatore ↔ `strumenti/seed-emit-strutturato.py`; comando ↔
`strumenti/talec.py`; prove ↔
`strumenti/verifica-interfaccia-pubblica-tale.py` e
`strumenti/prova-talec-interfaccia-pubblica-vm.py`.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Chiamare “parametrica” un'estensione implicita di PNT-0342 | Il dominio resta composto dai tre insiemi chiusi già Accettati |
| Nascondere la compilazione separata nel pacchetto | TALO e TALI restano prodotti autonomi e conservabili |
| Usare il conteggio come unico classificatore | Dimensione e contenuto completo identificano ogni ruolo dopo la scelta di `N` |
| Regressione del minimo già fuso in RIG1 | PNT-0427 resta provata separatamente; il comando pubblico usa ora il percorso TALO/TALP più fedele al canone modulare |
| Confondere la Bozza attuativa col canone | Stato, documentazione e verifiche distinguono PNT-0438 da PNT-0342 Accettata |

## 9. Evoluzione e compatibilità

PNT-0439 integra il grafo dai metadati PNT-0343 nel caso `N=4`, senza
aggiungere un profilo pubblico. Le famiglie escluse non possono
essere fatte rientrare in TALP v2 senza una proposta esplicita.

## 10. Profili

Non viene definito alcun nuovo profilo. La proposta fonde nell'invocazione
comune esclusivamente i tre insiemi già normati da PNT-0342.

## 11. Riferimenti

- [PNT-0330](PNT-0330-moduli-sorgente-minimi.md)
- [PNT-0337](PNT-0337-collegamento-tre-moduli-due-interfacce.md)
- [PNT-0342](PNT-0342-pacchetto-talo-parametrico.md)
- [PNT-0437](PNT-0437-pacchetto-talo-invocazione-comune.md)
- [`policy-evidenze.md`](../../agentic/policy-evidenze.md)
