---
pnt: 0356
titolo: "Legame immutabile di lunghezza verificato"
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
  - 0013
  - 0319
  - 0350
  - 0355
grado: G2
---

# PNT-0356 — Legame immutabile di lunghezza verificato

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0356 |
| Titolo | Legame immutabile di lunghezza verificato |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-16 / 2026-08-30 |
| Discussione | [#355](https://github.com/gpicchiarelli/TALE/issues/355) |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0319, PNT-0350, PNT-0355 |
| Grado | G2 |
| Stato attuativo | Accettata; legame immutabile di lunghezza su `T0W1`/RIM1 profilo 9 |

## 2. Abstract

La proposta permette di associare a un legame locale immutabile la prova che
il suo inizializzatore produce una lunghezza nell'intervallo `1…4`. Il nome può
quindi essere usato come lunghezza di una `VistaByte`; TALE-0 e RIM1 conservano
sia la definizione sia la lettura locale, senza sostituirle con un letterale.

## 3. Motivazione

PNT-0355 prova una somma soltanto nel punto di chiamata. Per esprimere stadi di
un compilatore occorre nominare una quantità verificata, conservarla nel frame e
riutilizzarla senza perdere il vincolo. Questo incremento introduce la prima
propagazione nominale circoscritta di una proprietà statica.

### 3.1 Avanzamento verso l'autocompilazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Procedure principali che nominano e riusano una lunghezza verificata per una vista |
| Nuova proprietà del compilatore | Ambiente dei nomi arricchito con una proprietà statica e validazione indipendente della sua provenienza |
| Avvicinamento a `talec` in TALE | Scanner e analizzatori possono nominare limiti intermedi senza incorporarli nel punto d'uso |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Sostituire il nome col valore | Perde la lettura locale osservabile e non prova propagazione nominale |
| Fidarsi di un attributo RI non verificato | Un ingresso ostile potrebbe dichiarare una capacità falsa |
| Ammettere intervalli generali | Richiede un dominio astratto e regole di unione non ancora necessarie |
| Registrare il valore provato dall'inizializzatore chiuso | Minimo contratto nominale ripetibile ai confini |

## 5. Specifica / soluzione

### 5.1 Formazione candidata

Nel profilo `T0W1`, un legame locale `Intero` può essere usato come secondo
argomento di una chiamata `VistaByte` quando il suo inizializzatore è una delle
forme di lunghezza ammesse da PNT-0355:

```text
sia limite: Intero = LunghezzaVista.
misura(presta(dati), limite)
```

Il legame è immutabile, deve precedere l'uso e appartiene alla stessa procedura
del vettore prestato.

### 5.2 Propagazione della proprietà

1. Il frontend calcola il valore dell'inizializzatore chiuso.
2. Soltanto un risultato `1…4` produce il metadato interno di limite provato.
3. Il nome mantiene tipo `Intero`; non viene introdotta una conversione implicita.
4. Un inizializzatore non chiuso o fuori intervallo resta un intero ordinario e
   non può occupare la posizione di lunghezza della vista.
5. Il metadato del frontend non è serializzato come autorità: il validatore
   RIM1 ricostruisce la prova dalla definizione osservabile.

### 5.3 TALE-0, RIM1 e ABI

La definizione usa l'operazione `15`; il punto d'uso usa la lettura locale `16`.
La RIM1 conserva entrambe nel profilo 9. Il validatore associa l'indice locale
all'inizializzatore esatto, ricostruisce la prova `1…4` e rifiuta riferimenti a
definizioni non provate. Il backend carica il valore dal frame e lo colloca in
`X1`; `X0` continua a contenere il puntatore della vista.

### 5.4 Limiti intenzionali

Restano esclusi assegnazione, alias di limiti, inizializzatori dipendenti da
parametri o altri nomi, unioni di intervalli, valori oltre quattro, ingressi
esterni e controllo dinamico degli errori.

## 6. Proprietà

La proprietà è nominale ma non fiduciaria: viene derivata due volte da dati
osservabili. Definizione e lettura restano nella RI, il valore viene realmente
caricato dal frame e nessuna piegatura costante è richiesta al backend.

## 7. Verifica

Il programma canonico definisce `limite = 1 più 1`, conserva la prima chiamata
diretta `1 più 0` e usa `limite` nella seconda. Le letture producono 1 e 22 e
l'esecuzione termina con 42. Le prove negative coprono valore fuori intervallo,
alias e inizializzatore non chiuso; le prove ostili alterano inizializzatore,
indice locale e forma della lettura in RIM1.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Metadato frontend falsificabile | Ricalcolo dal flusso TALE-0/RIM1 |
| Confondere un intero con una capacità | Uso speciale ammesso soltanto nella posizione di lunghezza |
| Perdere la lettura effettiva | Operazione `16` conservata fino al codegen |
| Trattare la Bozza come canone | Stato e perimetro registrati nell'indice |

## 9. Evoluzione e compatibilità

I programmi PNT-0354/0355 restano invariati. Un incremento successivo potrà
definire un dominio di intervalli per selezioni o parametri, oppure introdurre
una convalida dinamica esplicita per ingressi non dimostrabili.

## 10. Profili

Profilo candidato del compilatore TALE per Apple Silicon/AArch64/Mach-O;
escluso dai profili Accettati finché questa proposta resta Bozza.

## 11. Domande aperte

1. Dominio astratto minimo per unioni di intervalli.
2. Forma tipizzata di una convalida dinamica fallibile.
3. Esportazione di proprietà di capacità attraverso un'interfaccia di modulo.

## 12. Riferimenti

PNT-0000; PNT-0001 §§19, 24, 40–42, 50.5; PNT-0013; PNT-0319, PNT-0350 e
PNT-0355 (Bozze); `docs/progetto/SCALA-AUTOSUFFICIENZA.md`;
`docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`.
