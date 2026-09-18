---
pnt: 0327
titolo: "Prestito immutabile limitato alla chiamata"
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
grado: G2
---

# PNT-0327 — Prestito immutabile limitato alla chiamata

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0327 |
| Titolo | Prestito immutabile limitato alla chiamata |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-08-11 |
| Aggiornata | 2026-08-30 |
| Discussione | [#349](https://github.com/gpicchiarelli/TALE/issues/349) |
| Richiede | PNT-0001, PNT-0003, PNT-0005, PNT-0013, PNT-0318, PNT-0319, PNT-0326 |
| Grado | G2 |
| Stato attuativo | Accettata; prodotto Seed nel profilo nominato `talec-funzioni*` (`T0R1`, `presta(dati)`, durata call-scoped, puntatore di sola lettura in `X0`) |

## 2. Abstract

La proposta permette di prestare in sola lettura un vettore posseduto PNT-0326
a una procedura durante una singola chiamata. Il chiamante conserva il possesso;
il prestito non può essere copiato, conservato, restituito o inoltrato.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Procedure di visita che leggono un vettore posseduto senza copiarlo o trasferirlo |
| Nuova proprietà del compilatore | Durata call-scoped e distinzione statica fra valore, proprietario e vista immutabile |
| Avanzamento verso `talec` in TALE | Tabelle e buffer del compilatore possono essere consultati da funzioni ausiliarie senza ABI di copia |

PNT-0326 rende la memoria reale ma la confina alla procedura proprietaria. Il
prestito è il minimo passo che rende quella memoria componibile conservando
durata e alias espliciti.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Puntatore implicito per ogni `Vettore` | Nasconde il cambio ABI e confonde PNT-0325 |
| Trasferimento di proprietà | Impone uno stato mosso e regole d'uso successive |
| Prestito conservabile | Richiede durate generali e verifica di fuga |
| Prestito immutabile call-scoped | Un solo alias di lettura, durata strutturale e nessuna fuga |

## 5. Specifica / soluzione

### 5.1 Sintassi e tipi

```text
ParametroPrestato ::= Nome ':' 'PrestitoVettore'
EspressionePrestito ::= 'presta' '(' Nome ')'
```

Una procedura può ricevere esattamente un parametro `PrestitoVettore` e deve
restituire `Intero`. `presta(nome)` è ammesso soltanto come argomento diretto e
soltanto se `nome` identifica un vettore posseduto di quattro membri. Omettere
`presta` è una violazione di proprietà; applicarlo a un descrittore compatto è
`TALE-E-TALEC-PRESTITO-001`.

### 5.2 Durata e alias

La durata inizia dopo la valutazione dell'argomento e termina quando la chiamata
ritorna. Il proprietario resta vivo e non viene trasferito. Il chiamato può
usare soltanto `lunghezza` ed `elemento`; non può restituire, conservare,
inoltrare o convertire il prestito. Non esiste mutazione, quindi l'alias è
esclusivamente di lettura.

### 5.3 Forma osservabile

L'oracolo JSON `TALE-0-prestito-immutabile-v1` distingue il tipo
`PrestitoVettore` e il nodo `prestito_immutabile`. Il prodotto Seed usa il
profilo isolato `T0R1`: il bit alto dell'arità segnala il parametro prestato,
come significato contestuale distinto dal passaggio per valore di `T0P1`.
Il tag `29` seguito dall'indice locale crea una vista verificata della cella
posseduta; il tag `31` esegue l'accesso totalizzato indiretto. I tag `26` e
`27` conservano rispettivamente inizializzazione posseduta e lunghezza quattro.
Il validatore rifiuta profili ignoti, forme troncate, riferimenti a locali
inesistenti o non posseduti e accessi diretti al posto del tag indiretto.

### 5.4 ABI AArch64 candidata

`X0` contiene l'indirizzo della parola `u64` nella cella del frame proprietario.
Il chiamato conserva il valore come parametro, usa `LDR` per la sola lettura e
non espone l'indirizzo. Il frame del chiamante resta attivo per l'intera
chiamata; risultato `Intero`, `BL` e `RET` restano quelli di PNT-0318.

## 6. Proprietà

Durata call-scoped, possesso conservato, sola lettura, accesso totalizzato e
assenza di fuga. Sono esclusi mutazione, prestiti multipli o annidati,
inoltro, restituzione, conservazione e aritmetica sui riferimenti.

## 7. Verifica

Il corpus `vettori/prestiti/` copre accesso e lunghezza nel chiamato, incluso il
prestito del primo fra due proprietari locali. I negativi
coprono prestito omesso e prestito di un vettore compatto. Oracolo e prodotto
confrontano la forma TALE-0; il backend valida `T0R1`, emette TALO, costruzione
dell'indirizzo e `LDR` indiretto. Gli artefatti `talec-prestiti-frontend` e
`talec-prestiti-e2e` sono eseguiti dalla VM macchina; il Mach-O pre-firma è
confrontato byte per byte, firmato ad hoc ed eseguito con uscita 42.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Fuga oltre il ritorno | Il tipo non è restituibile né conservabile |
| Confusione con passaggio per valore | Tipo e operatore `presta` sono espliciti |
| Prestito di memoria non posseduta | Ammesso soltanto per il layout PNT-0326 |
| Confondere profilo e canone aritmetico | Forma `T0R1` e profilo `talec-funzioni*`, stato ripetuto nell'indice |

## 9. Evoluzione e compatibilità

I profili precedenti restano invariati. Inoltro, più prestiti, mutazione o
durate lessicali generali richiedono una proposta distinta. Il prossimo
rafforzamento utile è una composizione più generale della memoria senza
allentare la durata call-scoped.

## 10. Profili

Profilo prodotto del primo `talec` AArch64/Mach-O per il prestito call-scoped
nel profilo nominato `talec-funzioni*`; distinto dal profilo aritmetico F2–F3km.

## 11. Domande aperte

Futura rappresentazione di durate oltre la chiamata e composizione con più
prestiti senza introdurre alias impliciti.

## 12. Riferimenti

PNT-0001 §§16, 19, 24, 40–42; PNT-0013; PNT-0318; PNT-0319; PNT-0326.
