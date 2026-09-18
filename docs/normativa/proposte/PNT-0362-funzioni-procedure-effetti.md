---
pnt: 0362
titolo: "Funzioni pure, procedure ed effetti dichiarati"
stato: Bozza
tipo: Standard
creata: 2026-08-16
aggiornata: 2026-08-16
autori:
  - Giacomo Picchiarelli
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0359
  - 0361
grado: G1
---

# PNT-0362 — Funzioni pure, procedure ed effetti dichiarati

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0362 |
| Titolo | Funzioni pure, procedure ed effetti dichiarati |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-16 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0359, PNT-0361 |
| Grado | G1 |
| Stato attuativo | `funzione` riconosciuta dall'oracolo e dal frontend Seed puro, distinta in `T0Z1`; effetti non ancora sintattici |

## 2. Abstract

La proposta assegna significati distinti ai termini: una **funzione** è un
calcolo referenzialmente trasparente con insieme di effetti vuoto; una
**procedura** può richiedere effetti esplicitamente dichiarati. La compatibilità
storica di Seed resta invariata: `procedura` continua a essere il suo termine
generale e non viene reinterpretata retroattivamente.

## 3. Motivazione

Introdurre memoria o ingresso/uscita prima della purezza renderebbe invisibile
il confine degli effetti. La distinzione consente al dialetto funzionale di
essere fondativo e alle capacità di sistema di essere aggiunte con autorità
esplicite.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Sinonimi perfetti | Non rende verificabile la purezza; respinta |
| Solo procedure con annotazione pura | Possibile, ma indebolisce la distinzione italiana; respinta nel candidato |
| Funzione pura e procedura con effetti | Semplice e verificabile; proposta |

## 5. Specifica / soluzione

### 5.1 Funzione

Una dichiarazione `funzione` possiede firma, parametri, risultato e insieme di
effetti vuoto. A parità di argomenti produce lo stesso risultato e non osserva
file, rete, tempo, casualità, stato globale o memoria mutabile esterna.

### 5.2 Procedura

Una procedura dichiara ogni effetto e autorità richiesti. L'assenza di una
dichiarazione non concede autorità implicita. La sintassi concreta degli
effetti e il loro repertorio richiedono una PNT successiva.

### 5.3 Chiamate

Una procedura può chiamare una funzione. Una funzione può chiamare soltanto
funzioni il cui insieme di effetti sia vuoto. Una procedura chiamata da un
contesto deve richiedere un sottoinsieme degli effetti e delle autorità
concessi dal contesto.

### 5.4 Compatibilità Seed

Le `procedura` di TALE-Seed conservano il significato stabilito da PNT-0006.
La distinzione appartiene al linguaggio utente e non richiede di estendere
Seed con il sistema degli effetti finale.

## 6. Proprietà

Purezza nel giudizio di tipo, assenza di autorità implicite e interoperabilità
controllata. La proposta non definisce ancora gestione concreta degli effetti,
ordinamento o eliminazione.

## 7. Verifica

1. TALE-0 e RI conservano la categoria della dichiarazione.
2. Una funzione presenta `effetti: []`.
3. La RI pura rifiuta un insieme di effetti non vuoto.
4. Il canone funzionale ricorsivo contiene soltanto funzioni.
5. Il prodotto Seed conserva la categoria di sette forme aritmetiche pure e
   rifiuta una procedura introdotta nel profilo funzionale.

## 8. Rischi e interazioni

Il termine storico `procedura` è ampiamente usato nei candidati PNT-0318…0358:
non viene convertito automaticamente in calcolo impuro né reso non conforme.

## 9. Evoluzione e compatibilità

Una futura PNT assegnerà nomi, tipi e regole di gestione a effetti quali File,
Rete e Tempo. Nuovi effetti sono additivi soltanto quando esplicitamente
richiesti dalla firma.

## 10. Profili

Obbligatoria nel dialetto funzionale puro; applicabile agli altri dialetti per
isolare sottocalcoli puri.

## 11. Domande aperte

1. Sintassi delle righe d'effetto.
2. Effetti polimorfi e gestione locale.
3. Rapporto fra errore come valore ed effetto eccezionale.

## 12. Riferimenti

PNT-0006 (Accettata); PNT-0318, PNT-0359, PNT-0360 e PNT-0361 (Bozze).
