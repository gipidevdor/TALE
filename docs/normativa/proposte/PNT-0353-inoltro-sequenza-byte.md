---
pnt: 0353
titolo: "Inoltro composabile di una sequenza byte compatta"
stato: Accettata
tipo: Standard
creata: 2026-08-16
aggiornata: 2026-08-30
autori:
  - Giacomo Picchiarelli
discussione: "https://github.com/gpicchiarelli/TALE/issues/355"
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0005
  - 0013
  - 0318
  - 0350
  - 0351
  - 0352
grado: G2
---

# PNT-0353 — Inoltro composabile di una sequenza byte compatta

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0353 |
| Titolo | Inoltro composabile di una sequenza byte compatta |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-16 / 2026-08-30 |
| Discussione | [#355](https://github.com/gpicchiarelli/TALE/issues/355) |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005, PNT-0013, PNT-0318, PNT-0350, PNT-0351, PNT-0352 |
| Grado | G2 |
| Stato attuativo | Accettata; `T0N1` e RIM1 profilo 8; inoltro composabile; VM → uscita 42 |

## 2. Abstract

La proposta consente a una procedura che riceve `SequenzaByte` di inoltrare lo
stesso valore a un'altra procedura compatibile. Descrittore e lunghezza sono
copiati per valore lungo una catena di chiamate, senza introdurre alias,
indirizzi o memoria dinamica.

## 3. Motivazione

PNT-0352 separa il dato concreto dalla procedura che lo elabora, ma arresta la
composizione al primo livello. Un compilatore richiede invece stadi delegabili:
un classificatore deve poter consegnare la stessa unità a un riconoscitore o a
un validatore senza ricostruirla. L'inoltro prova questa proprietà mantenendo il
modello compatto e deterministico.

### 3.1 Avanzamento verso l'autocompilazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Pipeline di procedure che delegano l'elaborazione della stessa sequenza |
| Nuova proprietà del compilatore | Il tipo aggregato e la lunghezza sono conservati attraverso più chiamate |
| Avvicinamento a `talec` in TALE | Classificazione, riconoscimento e validazione possono diventare stadi distinti |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Ricostruire il valore in ogni procedura | Perde identità del valore e non prova la composizione |
| Rendere il parametro un intero non tipizzato | Permette confusione tra descrittore e scalare |
| Introdurre subito una vista puntatore-lunghezza | Richiede provenienza e durata non ancora definite |
| Inoltrare il descrittore tipizzato per valore | Minima estensione sicura e verificabile |

## 5. Specifica / soluzione

### 5.1 Sintassi candidata

```text
ArgomentoSequenza ::= SequenzaByte | Testo | IdentificatoreSequenza
```

`IdentificatoreSequenza` deve essere l'unico parametro `SequenzaByte` della
procedura chiamante. Può essere inoltrato come unico argomento a una procedura
che dichiara a sua volta un unico parametro `SequenzaByte`. Nel profilo isolato
`T0N1`, una procedura parametrica non principale usa necessariamente questa
firma; le procedure con parametro `Intero` restano nei profili precedenti.

### 5.2 Semantica e tipi

1. L'inoltro copia integralmente il descrittore `u64` ricevuto.
2. La procedura destinataria osserva la stessa lunghezza e gli stessi byte.
3. Un parametro `Intero` non può essere inoltrato come `SequenzaByte`.
4. `SequenzaByte` non può essere usato come operando intero.
5. Ogni chiamata resta pura, deterministica e priva di alias.

### 5.3 Rappresentazione

La forma TALE-0 candidata è `T0N1`; RIM1 usa il profilo `8`. Il parametro è
caricato con l'operazione `11` e inoltrato mediante la chiamata aggregata
tipizzata `25`. Il descrittore resta quello definito da PNT-0351/0352 e occupa
`X0` nell'ABI AArch64.

### 5.4 Limiti intenzionali

Restano esclusi restituzione o memorizzazione della sequenza, più parametri
aggregati, sequenze vuote o oltre tre byte, indirizzi, viste, mutazione,
allocazione e ingresso esterno.

## 6. Proprietà

Sono garantiti conservazione byte per byte del descrittore, controllo del tipo
alla chiamata, composizione su più livelli, assenza di alias e allocazione e
attraversamento deterministico di TALE-0, RIM1 e codegen.

## 7. Verifica

Il vettore canonico usa `principale → inoltra → misura` e invoca la catena con
sequenze di lunghezza uno e due. I risultati 20 e 22 producono uscita 42. Le
prove negative coprono inoltro da parametro intero, uso scalare, destinazione
con firma incompatibile e forme TALE-0/RIM1 corrotte.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Perdita del tipo fra due chiamate | Firma aggregata verificata a ogni destinazione |
| Confusione con una vista di memoria | Il valore resta un descrittore copiato, senza indirizzo |
| Presentare l'inoltro come sequenza generale | Capacità massima e assenza di ingresso esterno sono esplicite |
| Trattare la Bozza come canone | Firma e profilo isolati; stato registrato nell'indice |

## 9. Evoluzione e compatibilità

Le firme precedenti restano invariate. La futura forma indirizzabile dovrà
definire puntatore, lunghezza, capacità, provenienza e durata senza cambiare il
significato del descrittore compatto.

## 10. Profili

Profilo candidato del compilatore TALE per Apple Silicon/AArch64/Mach-O;
escluso dai profili Accettati finché questa proposta resta Bozza.

## 11. Domande aperte

1. Contratto di una vista immutabile su memoria posseduta.
2. Regole di durata quando la vista attraversa più chiamate.
3. Rappresentazione di capacità e fallimenti per ingressi non incorporati.

## 12. Riferimenti

PNT-0000; PNT-0001 §§19, 24, 40–42, 50.5; PNT-0005; PNT-0013;
PNT-0318 e PNT-0350…0352 (Bozze);
`docs/progetto/SCALA-AUTOSUFFICIENZA.md`;
`docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`.
