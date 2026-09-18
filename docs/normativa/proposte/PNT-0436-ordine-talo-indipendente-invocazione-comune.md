---
pnt: 0436
titolo: "Ordine TALO indipendente nell'invocazione comune"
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
  - 0339
  - 0340
  - 0414
  - 0428
  - 0435
grado: G2
---

# PNT-0436 — Ordine TALO indipendente nell'invocazione comune

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0436 |
| Titolo | Ordine TALO indipendente nell'invocazione comune |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-01 / 2026-09-01 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0004, PNT-0005, PNT-0013, PNT-0316, PNT-0329, PNT-0339, PNT-0340, PNT-0414, PNT-0428, PNT-0435 |
| Grado | G2 |
| Stato attuativo | Attuata e verificata come candidata; resta Bozza normativa |

## 2. Abstract

La proposta integra nel collegatore Seed usato dall'invocazione comune la
classificazione Accettata PNT-0340. I quattro TALO distinti del diamante
PNT-0435 possono raggiungere lo stadio di collegamento in qualunque ordine:
contenuto e dimensione determinano il ruolo, lo stadio normalizza la quaterna e
produce lo stesso Mach-O deterministico di PNT-0339.

L'ordine dei quattro **sorgenti** resta `algebra`, `matematica`, `calcolo`,
`applicazione`, perché governa la produzione e il consumo delle TALI. La nuova
indipendenza riguarda soltanto i TALO già compilati. Non viene introdotto un
profilo, un formato, un contenitore o un comando.

## 3. Motivazione

PNT-0435 conserva correttamente quattro oggetti, ma il suo adattatore pubblico
assegna ancora un ruolo semantico a ciascuna posizione del collegatore. Questo
mantiene nel coordinatore ospite un vincolo che PNT-0340 ha già eliminato dal
prodotto Seed.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Il medesimo diamante modulare quando i TALO arrivano al collegatore in ordine non topologico |
| Nuova proprietà del compilatore | Il collegatore pubblico determina i ruoli dall'identità completa degli oggetti e non dalla posizione |
| Avvicinamento a `talec` in TALE | Il coordinatore non deve più conoscere l'ordine semantico dei prodotti già compilati; classificazione e normalizzazione vivono nello stadio Seed |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare il collegatore pubblico posizionale | Duplica un vincolo già rimosso dal prodotto Accettato; respinta |
| Riordinare i TALO nel coordinatore Python | Sposta identità e classificazione fuori dalla catena Seed; respinta |
| Introdurre subito TALP v1 | Aggiunge un contenitore non necessario a questo incremento; rinviata a PNT-0341 |
| Riutilizzare PNT-0340 nello stadio pubblico esistente | Mantiene quattro TALO autonomi e un solo comando; adottata |

## 5. Specifica / soluzione

### 5.1 Confine d'ingresso

La forma dell'invocazione e l'ordine dei sorgenti restano quelli di PNT-0435:

```text
talec algebra.tale matematica.tale calcolo.tale applicazione.tale -o programma
```

Le TALI continuano a essere prodotte e consumate per ruolo. Dopo la compilazione
separata, il collegatore Seed riceve quattro coppie `(TALO, dimensione)` senza
attribuire significato alla posizione.

### 5.2 Classificazione e normalizzazione

Lo stadio pubblico applica PNT-0340:

1. confronta dimensione e intero contenuto di ogni TALO con i quattro oggetti
   validi della famiglia PNT-0339;
2. assegna le classi chiuse `algebra`, `matematica`, `calcolo`, `principale`;
3. richiede esattamente una occorrenza di ciascuna classe;
4. seleziona gli oggetti per classe e delega al collegamento canonico
   PNT-0339.

L'invocazione comune alimenta deliberatamente lo stadio in un ordine
non canonico stabile. Tale ordine è soltanto un testimone attuativo: il
contratto ammette tutte le 24 permutazioni e nessuna di esse cambia il risultato.

### 5.3 Prodotti e diagnostica

I tre TALI, i quattro TALO conservabili, i loro nomi e le loro dimensioni
restano quelli di PNT-0435. Anche il TALO collegato e il Mach-O pre-firma restano
byte-identici a PNT-0339.

Un oggetto estraneo, troncato, alterato o duplicato, e quindi un ruolo mancante,
produce `TALE-E-TALELD-INTERFACCIA-OGGETTI-001`. Non viene emesso un risultato
parziale.

## 6. Proprietà

- tutte le 24 permutazioni dei quattro TALO validi producono lo stesso Mach-O;
- la classificazione verifica ogni byte e non si affida alla sola dimensione;
- duplicati e ruoli mancanti sono rifiutati nello stadio Seed;
- l'ordine sorgente e l'ordine delle TALI restano invariati;
- il coordinatore ospite non classifica e non riordina i TALO;
- le invocazioni da una a tre unità restano compatibili;
- non viene aggiunto alcun profilo pubblico.

## 7. Verifica

1. Coprire esaustivamente le 24 permutazioni nell'invariante di classificazione
   e confrontare cinque collegamenti rappresentativi con il Mach-O canonico
   PNT-0339 nell'interprete Seed.
2. Eseguire le cinque permutazioni rappresentative e i rifiuti sulla macchina
   Seed.
3. Provare duplicati, ruolo mancante, oggetto alterato di pari dimensione e
   oggetto troncato.
4. Eseguire il comando comune, conservare i sette prodotti e verificare che il
   collegatore riceva un ordine non canonico senza intervento semantico host.
5. Ripetere l'invocazione, confrontare i byte pre-firma, firmare ed eseguire il
   Mach-O con uscita `42`.
6. Rieseguire le regressioni PNT-0339, PNT-0340 e PNT-0428…0435.

| Evidenza | Dimensione / impronta |
| --- | --- |
| Collegatore pubblico con classificazione PNT-0340 | 12.219 byte; SHA-256 `01db50a49c512692d4d08d98d5dd978f7df4b14b6da752b10201fd76ace8fdc1` |
| TALI `algebra` / `matematica` / `calcolo` | 62 / 63 / 60 byte; SHA-256 `c60c1d60b33d15da5a677cdaeaf4a8f4db6991f95b02a9f939288e34002883bd` / `003f6f45da0219a3deb0002ceefafd6ddd8402f3b08a312789fc12ebc52e99ff` / `bd81c25171d8dd5c11edf886f9b465c2667254fb4787f40f954305a775b257cd` |
| TALO `algebra` / `matematica` / `calcolo` / `applicazione` | 173 / 303 / 327 / 317 byte; SHA-256 `10fd7e790ea1163c4589480c3ab94c11a11964d15e5254dbba48b5a77e9ec28f` / `7d3426f6ebb7765e1ad3e1e3577c5f193eccf115a6be0e60e598b65cee02eeac` / `f447145a0bb1fa654c36c938388f552bd2d23a7eed69d2ac4d26742bd520721e` / `e888231e8e033c4353f5589ee5cb682d5528d9717f0c4f5b69ec3a827fdf3155` |
| Mach-O pre-firma per ogni ordine | 20.480 byte; SHA-256 `a771c88d506dc309dc0d7ddf6c96d6100d3984b4a08ed44f1017b2f6ca02a7b6` |

Collegamenti: prodotto ↔ `src/seed/talec-interfaccia-pubblica.seed` e
`src/seed/taleld-ordine-oggetti.seed`; generatore ↔
`strumenti/seed-emit-strutturato.py`; prove ↔
`strumenti/verifica-interfaccia-pubblica-tale.py` e
`strumenti/prova-talec-interfaccia-pubblica-vm.py`; comando ↔
`strumenti/talec.py`.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Confondere ordine dei sorgenti e ordine dei TALO | Il contratto mantiene esplicitamente ordinati sorgenti e TALI; rende indipendente soltanto il collegatore |
| Accettare un oggetto della dimensione corretta ma corrotto | Confronto byte per byte ereditato da PNT-0340 |
| Mascherare un duplicato con la normalizzazione | Presenza esatta delle quattro classi prima del collegamento |
| Reintrodurre la classificazione nell'ospite | L'ordine non canonico è passato intatto allo stadio Seed |

## 9. Evoluzione e compatibilità

Il prossimo incremento utile è integrare PNT-0341, sostituendo le quattro coppie
esterne con un pacchetto TALO auto-delimitante senza fondere gli oggetti. PNT-0436
non definisce quantità variabili, grafi generali o ordinamento topologico.

## 10. Profili

Non viene definito alcun nuovo profilo pubblico.

## 11. Riferimenti

- [PNT-0339](PNT-0339-grafo-diamante-moduli.md)
- [PNT-0340](PNT-0340-ordine-oggetti-indipendente.md)
- [PNT-0435](PNT-0435-grafo-diamante-invocazione-comune.md)
- [`policy-evidenze.md`](../../agentic/policy-evidenze.md)
