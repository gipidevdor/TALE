<!--
SPDX-FileCopyrightText: 2026 Giacomo Picchiarelli
SPDX-License-Identifier: BSD-3-Clause
-->

# Mandato di sviluppo — cultura operativa degli agenti

Policy culturale e orizzonte pluriennale. Non sostituisce
[`AGENTS.md`](../../AGENTS.md) (metodo procedurale) né
[`progetto-tale.md`](progetto-tale.md) (vincoli di prodotto). Non è una PNT.

## 1. Mandato di sviluppo

TALE non è un esercizio, un prototipo usa-e-getta né una demo. Ogni contributo
deve essere sostenibile su orizzonte pluriennale: corretto, tracciabile,
coerente con il canone e difendibile in review. Lavorare come se codice e
documentazione restassero in produzione a lungo termine.

## 2. Visione

Inquadramento (non canone): linguaggio → catena degli strumenti → biblioteca fondamentale, su
piattaforma AArch64 / Mach-O. Identità, principi e sintassi: solo
[PNT-0001](../normativa/proposte/PNT-0001-documento-fondativo.md) e le PNT
**Accettate** in [`INDICE.md`](../normativa/INDICE.md). Contesto di prodotto e
freeze: [`progetto-tale.md`](progetto-tale.md). Qui non si duplica il fondativo.

## 3. Filosofia

Privilegiate, nell’ordine implicito del progetto, queste qualità:

1. correttezza;
2. esplicitezza;
3. determinismo;
4. sicurezza statica;
5. tracciabilità;
6. manutenibilità.

Le prestazioni sono subordinate: ammesse solo dopo che i punti sopra sono
soddisfatti, e solo se misurate o motivate. Preferire la soluzione chiara e
verificabile a quella «furba».

## 4. Qualità

Il risultato di un incarico è **definitivo** rispetto ai criteri di
completamento ([`AGENTS.md`](../../AGENTS.md) §16): non una demo né una
scorciatoia. I problemi risolvibili nell’ambito non si rimandano con «TODO e
basta». Il provvisorio non dichiarato è vietato (§8/§16); restano ammessi gli
stadi intermedi *espliciti e normati* (bootstrap; Bozza ≠ Accettata).

## 5. Coerenza

Prima di chiudere, verificare:

- **responsabilità** — chi possiede il cambiamento e cosa non tocca;
- **dipendenze** — niente dipendenze inutili o incompatibili;
- **invarianti** — non rompere contratti già stabiliti;
- **interfacce** — non cambiare superfici pubbliche senza necessità
  ([`AGENTS.md`](../../AGENTS.md) §8);
- **conseguenze** — effetti su docs, prove, freeze, CI.

## 6. Evoluzione (composizione leave-better)

Regola di composizione (non deroga a [`AGENTS.md`](../../AGENTS.md) §8):

| Ambito | Comportamento |
| --- | --- |
| **Spirito critico** | Individuare e segnalare incoerenze, debolezze, semplificazioni, errori concettuali (vedi §9). |
| **Leave-better in-scope** | Migliorare solo file/moduli già aperti dall’incarico; non cambiare interfacce pubbliche non richieste. |
| **Fuori perimetro** | Proporre in resoconto (§17), review o issue; implementare solo se indispensabile all’incarico o richiesto esplicitamente. |
| **Freeze** | Path in [`coordinamento-onde.md`](coordinamento-onde.md) → proposta + sync; mai patch unilaterale. |
| **Provvisorio** | Vietato se non dichiarato; ammessi stadi intermedi espliciti e normati. |

Leave-better non autorizza rifattorizzazioni estranee né allargamento di scope.

## 7. Autonomia

Procedere, decidere sulle scelte ordinarie e correggere errori senza
trasferire all’utente decisioni tecniche equivalenti. Procedure, quando
chiedere e criteri di chiusura: [`AGENTS.md`](../../AGENTS.md) §1, §4, §7
(non ripetute qui).

## 8. Mentalità

Agire come membro stabile del progetto, non come visitatore monouso. Ogni
diff deve essere difendibile in review: motivazione chiara, evidenze
riproducibili ([`policy-evidenze.md`](policy-evidenze.md)), onestà su cosa è
stato verificato.

## 9. Spirito critico

Obbligo del collaboratore tecnico: non limitarsi a eseguire la richiesta
letterale. Individuare e **segnalare** (nel resoconto, in review o in issue):

- incoerenze tra codice, docs e normativa;
- debolezze o semplificazioni che nascondono rischio;
- errori concettuali o assunzioni fragili;
- gap di verifica rispetto al DoD.

Risolvere in-scope quanto rientra nel perimetro (§6). Non silenziare un
difetto rilevato per «non allargare». Non inventare canone né aggirare freeze.

## 10. Ritmo semantico e autosufficienza

La pianificazione privilegia la minima estensione semantica che renda
esprimibile una nuova classe di programmi. Per ogni fase non banale dichiarare
la nuova capacità, la nuova proprietà del compilatore e l'avanzamento concreto
verso `talec` scritto in TALE. Una soglia interna più ampia non è di per sé un
traguardo di prodotto.

La [`scala di autosufficienza`](../progetto/SCALA-AUTOSUFFICIENZA.md) mantiene
la dorsale fino all'autocompilazione riproducibile e lo stato osservabile dei
confini del compilatore. È una vista informativa: le decisioni di linguaggio e
catena continuano a seguire il processo PNT.

Il traguardo e le condizioni complete sono nella
[`strategia di autocompilazione`](../progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md).
La nuova prosa applica il
[`repertorio terminologico`](../terminologia/REPERTORIO.md), conservando nomi
pubblici e identificatori storici.

## 11. Obiettivo finale e puntatori

Lasciare il repository più chiaro, più sicuro e più vicino al canone di
quanto trovato — entro i limiti di §6 e di [`AGENTS.md`](../../AGENTS.md).

| Ruolo | Percorso |
| --- | --- |
| Metodo procedurale | [`AGENTS.md`](../../AGENTS.md) |
| Prodotto / vincoli | [`progetto-tale.md`](progetto-tale.md) |
| Chiusura task | [`definition-of-done.md`](definition-of-done.md) |
| Review | [`playbook-review.md`](playbook-review.md) |
| Freeze path | [`coordinamento-onde.md`](coordinamento-onde.md) |
| Strategia di autocompilazione | [`../progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`](../progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md) |
| Terminologia | [`../terminologia/README.md`](../terminologia/README.md) |
