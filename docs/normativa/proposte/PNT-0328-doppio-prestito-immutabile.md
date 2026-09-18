---
pnt: 0328
titolo: "Due prestiti immutabili nella stessa chiamata"
stato: Accettata
tipo: Standard
creata: 2026-08-11
aggiornata: 2026-08-30
autori:
  - Giacomo Picchiarelli
discussione: "https://github.com/gpicchiarelli/TALE/issues/349"
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0003
  - 0005
  - 0013
  - 0318
  - 0319
  - 0326
  - 0327
grado: G2
---

# PNT-0328 — Due prestiti immutabili nella stessa chiamata

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0328 |
| Titolo | Due prestiti immutabili nella stessa chiamata |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-08-11 |
| Aggiornata | 2026-08-30 |
| Discussione | [#349](https://github.com/gpicchiarelli/TALE/issues/349) |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0003, PNT-0005, PNT-0013, PNT-0318, PNT-0319, PNT-0326, PNT-0327 |
| Grado | G2 |
| Stato attuativo | Accettata; prodotto Seed nel profilo nominato `talec-funzioni*` (`T0B1`, due proprietari, puntatori in `X0`/`X1`) |

## 2. Abstract

La proposta permette a una procedura di consultare simultaneamente due
vettori posseduti distinti tramite prestiti immutabili limitati alla stessa
chiamata. Estende la composizione della memoria senza copia, trasferimento di
possesso, mutazione o fuga dei riferimenti.

## 3. Motivazione

### 3.1 Problema

PNT-0327 permette una sola vista prestata. Non rende esprimibili confronti,
combinazioni o visite coordinate fra due buffer posseduti. Lexer, parser e
trasformazioni del compilatore richiedono spesso di leggere contemporaneamente
una sorgente e una tabella senza copiarle.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Numero, durata, alias e ABI dei riferimenti sono proprietà osservabili del
linguaggio e del compilatore. Non possono essere affidati a una convenzione
applicativa esterna.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Procedure che combinano in sola lettura due vettori posseduti |
| Nuova proprietà del compilatore | Provenienza e durata di due viste simultanee, con passaggio distinto in `X0` e `X1` |
| Avanzamento verso `talec` in TALE | Le fasi del compilatore possono consultare insieme sorgente, tabelle o buffer senza copie |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Copiare entrambi i vettori | Elimina il vantaggio del possesso e nasconde il costo |
| Prestito singolo più stato globale | Introduce dipendenza nascosta e durata non locale |
| Prestiti generali in numero arbitrario | Anticipa ABI e analisi di durate non necessarie al varco minimo |
| Esattamente due prestiti immutabili | Estensione minima verificabile sugli stessi vincoli di PNT-0327 |

## 5. Specifica / soluzione

Una procedura del profilo riceve esattamente due parametri, entrambi di tipo
`PrestitoVettore`, e restituisce `Intero`:

```text
procedura visita(sinistro: PrestitoVettore, destro: PrestitoVettore) restituisce Intero.
```

La chiamata fornisce esattamente due espressioni `presta(nome)`. I nomi devono
identificare due proprietari locali distinti, vivi per tutta la chiamata. Usare
lo stesso proprietario due volte produce
`TALE-E-TALEC-PRESTITO-DUPLICATO-001`. Omettere `presta` o prestare un vettore
compatto conserva le diagnostiche PNT-0327.

Entrambe le durate iniziano dopo la valutazione dei rispettivi argomenti e
terminano al ritorno. L'ordine di valutazione è sinistra-destra. Il chiamato può
usare soltanto `lunghezza` ed `elemento`; non può inoltrare, restituire,
conservare o convertire le viste.

L'oracolo usa `TALE-0-doppio-prestito-v1`. Il prodotto Seed usa la forma isolata
`T0B1`: la firma aggregata conserva il bit alto di tipo e codifica arità due
(`130`), i locali posseduti usano il tag `26`, gli indirizzi prestati il tag
`29`, la chiamata tipizzata il tag `25` con arità due e gli accessi indiretti il
tag `31`. Il backend rifiuta una coppia di tag `29` riferita allo stesso locale.

Nell'ABI candidata `X0` contiene l'indirizzo del primo proprietario e `X1`
quello del secondo. Entrambi puntano alla parola `u64` nel frame chiamante;
nessuna scrittura è emessa.

## 6. Proprietà

### 6.1 Proprietà garantite

Due proprietari distinti restano vivi e invariati, le viste sono di sola
lettura, call-scoped e non sfuggono. Valutazione e uscita restano
deterministiche.

### 6.2 Proprietà non garantite

Restano esclusi più di due prestiti, alias duplicati, mutazione, inoltro,
restituzione di aggregati, durate lessicali generali e conservazione dei
riferimenti.

## 7. Verifica

Il corpus `vettori/doppio-prestito/` deve coprire accesso a entrambi i
parametri, ordine degli argomenti e proprietari distinti. I negativi devono
coprire alias duplicato, omissione dell'operatore e vettore compatto. Oracolo e
prodotto devono confrontare la forma TALE-0, validare TALO, osservare gli
indirizzi in `X0`/`X1`, due letture indirette, Mach-O byte-identico pre-firma ed
esecuzione con uscita 42.

Collegamenti: questa PNT; `talec-funzioni-frontend.seed` e
`talec-funzioni.seed`; `verifica-funzioni-tale.py`,
`verifica-frontend-funzioni-seed.py` e `prova-talec-funzioni-vm.py`.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Confusione fra valore e indirizzo | Tipo e operatore restano espliciti |
| Scambio di `X0` e `X1` | Vettori con valori asimmetrici e controllo dell'ordine |
| Alias duplicato involontario | Proprietari distinti verificati staticamente |
| Confondere profilo e canone aritmetico | Forma `T0B1` e profilo `talec-funzioni*`, stato ripetuto nell'indice |

## 9. Evoluzione e compatibilità

`T0R1` e tutti i profili precedenti restano invariati. Più di due prestiti,
prestiti annidati o mutabili richiedono una proposta distinta.

## 10. Profili

Profilo prodotto del primo `talec` AArch64/Mach-O per il doppio prestito
nel profilo nominato `talec-funzioni*`; distinto dal profilo aritmetico F2–F3km.

## 11. Domande aperte

Codifica binaria TALE-0 del prodotto e futura generalizzazione dell'arità dei
prestiti.

## 12. Riferimenti

PNT-0001 §§16, 19, 24, 40–42; PNT-0013; PNT-0318; PNT-0319; PNT-0326;
PNT-0327.
