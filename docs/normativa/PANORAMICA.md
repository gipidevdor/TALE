# Panoramica della normativa

Questa pagina è una vista informativa del canone. Serve a trovare le PNT
pertinenti senza leggere il registro come un’unica sequenza di oltre trecento
documenti. Lo stato ufficiale resta quello dell’[INDICE](INDICE.md).

## Nucleo del progetto

La [PNT-0001](proposte/PNT-0001-documento-fondativo.md) è il documento
fondativo. Definisce identità, principi e orizzonte architetturale. Non ogni
elemento del fondativo è già attuato: le PNT successive delimitano i profili
concreti e il codice deve fornire evidenze proporzionate alle affermazioni.

La [PNT-0000](proposte/PNT-0000-processo.md) governa il ciclo di vita delle
proposte. La [PNT-0015](proposte/PNT-0015-evoluzione-governo-pnt.md) aggiunge
tracciabilità e controlli senza sostituire il processo originario.

## Primo artefatto nativo

Le PNT 0002–0004 definiscono il tratto finale della catena:

| PNT | Contratto |
| --- | --- |
| [0002](proposte/PNT-0002-talo-minimo.md) | formato oggetto TALO minimo |
| [0003](proposte/PNT-0003-aarch64-minimo.md) | istruzioni AArch64 necessarie al primo traguardo |
| [0004](proposte/PNT-0004-mach-o-minimo.md) | eseguibile Mach-O e punto d’ingresso |

Il vettore comune termina il processo con codice `42`. Il numero non possiede
un significato semantico speciale nel linguaggio: è un valore di regressione
facile da riconoscere lungo tutti gli strati.

## Catena di avvio

Le PNT 0005–0010 e 0012 stabiliscono come arrivare agli strumenti ufficiali
senza adottare una catena permanente affidata all’ambiente ospite:

- la PNT-0005 richiede che gli strumenti del prodotto siano scritti in TALE o
  nel linguaggio di avvio ammesso;
- la PNT-0006 definisce TALE-Seed;
- le PNT-0007–0009 definiscono macchina, formato e struttura dei moduli Seed;
- la PNT-0010 delimita l’oracolo ospite, che rimane una prova e non il prodotto;
- la PNT-0012 governa l’emissione seedbc strutturata.

Le specifiche esecutive vivono sotto `src/bootstrap/`; i sorgenti ufficiali
Seed sotto `src/seed/`.

## Primo compilatore TALE

La [PNT-0013](proposte/PNT-0013-talec-fase6.md) delimita la prima fase di
`talec`. La [PNT-0016](proposte/PNT-0016-sottoinsieme-talec-f2.md) introduce il
programma minimo `restituisce 42.`.

Le PNT 0017–0315 estendono poi il profilo con binding, nomi, operatori e catene
sempre più lunghe. Dal punto di vista concettuale, la famiglia realizza un
unico profilo aritmetico:

- zero, uno, due o tre binding immutabili;
- valori e risultati nell’intervallo `0…255`;
- operatori `più`, `meno` e `per`;
- valutazione da sinistra verso destra;
- catene fino a settantaquattro operandi;
- emissione del codice di terminazione corrispondente.

La [guida al profilo](../linguaggio/profilo-aritmetico.md) offre una
spiegazione leggibile. Il canone corrente resta però distribuito nelle PNT
Accettate fino a quando un consolidamento non sarà formalmente adottato.

## Proposte aperte

Le PNT non Accettate devono essere considerate separatamente dal canone. Tra
le aree aperte figurano:

- concorrenza strutturata;
- politica di ottimizzazione sull’intero insieme di istruzioni della
  piattaforma;
- consolidamento del processo PNT e del profilo aritmetico F.

[PNT-0316](proposte/PNT-0316-granularita-consolidamento-pnt.md) e
[PNT-0317](proposte/PNT-0317-profilo-aritmetico-talec-consolidato.md) sono
**Accettate** ([#346](https://github.com/gpicchiarelli/TALE/issues/346)):
unità normative più significative, criterio di fase, e profilo aritmetico
parametrico che sostituisce formalmente PNT-0315/F3km.
[PNT-0318](proposte/PNT-0318-funzioni-intere-minime.md)…
[PNT-0322](proposte/PNT-0322-iterazione-limitata-riduzione.md) sono **Accettate**
([#347](https://github.com/gpicchiarelli/TALE/issues/347)): nucleo di controllo
(`T0F1`…`T0I1`) nel profilo prodotto nominato `talec-funzioni*`.
[PNT-0323](proposte/PNT-0323-coppia-indicizzabile-totalizzata.md) è **Accettata**
([#348](https://github.com/gpicchiarelli/TALE/issues/348)): coppia indicizzabile
`T0D1` nello stesso profilo.
[PNT-0324](proposte/PNT-0324-vettore-immutabile-nominabile.md) è **Accettata**
([#348](https://github.com/gpicchiarelli/TALE/issues/348)): vettore nominabile
`T0A1`.
[PNT-0325](proposte/PNT-0325-passaggio-vettore-per-valore.md) è **Accettata**
([#348](https://github.com/gpicchiarelli/TALE/issues/348)): passaggio per valore
`T0P1`.
[PNT-0326](proposte/PNT-0326-vettore-posseduto-nel-frame.md) è **Accettata**
([#349](https://github.com/gpicchiarelli/TALE/issues/349)): possesso nel frame
`T0M1`.
[PNT-0327](proposte/PNT-0327-prestito-immutabile-call-scoped.md) è **Accettata**
([#349](https://github.com/gpicchiarelli/TALE/issues/349)): prestito call-scoped
`T0R1`.
[PNT-0328](proposte/PNT-0328-doppio-prestito-immutabile.md) è **Accettata**
([#349](https://github.com/gpicchiarelli/TALE/issues/349)): doppio prestito
`T0B1`.
[PNT-0329](proposte/PNT-0329-collegamento-due-oggetti-talo.md) è **Accettata**
([#350](https://github.com/gpicchiarelli/TALE/issues/350)): collegamento
separato minimo di due TALO.
[PNT-0330](proposte/PNT-0330-moduli-sorgente-minimi.md) è **Accettata**
([#350](https://github.com/gpicchiarelli/TALE/issues/350)): moduli sorgente
minimi.
[PNT-0331](proposte/PNT-0331-interfaccia-modulo-due-simboli.md) è **Accettata**
([#350](https://github.com/gpicchiarelli/TALE/issues/350)): interfaccia a due
simboli.
[PNT-0332](proposte/PNT-0332-interfaccia-binaria-parametrica-moduli.md) è
**Accettata** ([#350](https://github.com/gpicchiarelli/TALE/issues/350)): TALI
v1 parametrica.
[PNT-0333](proposte/PNT-0333-codegen-collegamento-guidati-interfaccia.md) è
**Accettata** ([#351](https://github.com/gpicchiarelli/TALE/issues/351)):
codegen e collegamento guidati dall'interfaccia.
[PNT-0334](proposte/PNT-0334-importi-parametrici-guidati-tali.md) è
**Accettata** ([#351](https://github.com/gpicchiarelli/TALE/issues/351)):
importi parametrici guidati da TALI.
[PNT-0335](proposte/PNT-0335-firme-nullarie-interfaccia-tali.md) è
**Accettata** ([#351](https://github.com/gpicchiarelli/TALE/issues/351)):
firme nullarie TALI.
[PNT-0336](proposte/PNT-0336-firma-binaria-omogenea-tali.md) è
**Accettata** ([#351](https://github.com/gpicchiarelli/TALE/issues/351)):
firma binaria omogenea TALI.
[PNT-0337](proposte/PNT-0337-collegamento-tre-moduli-due-interfacce.md) è
**Accettata** ([#352](https://github.com/gpicchiarelli/TALE/issues/352)):
tre moduli / due TALI.

[PNT-0338](proposte/PNT-0338-dipendenza-transitiva-moduli.md) è
**Accettata** ([#352](https://github.com/gpicchiarelli/TALE/issues/352)):
dipendenza transitiva.

[PNT-0339](proposte/PNT-0339-grafo-diamante-moduli.md) è
**Accettata** ([#352](https://github.com/gpicchiarelli/TALE/issues/352)):
grafo a diamante.

[PNT-0340](proposte/PNT-0340-ordine-oggetti-indipendente.md) è
**Accettata** ([#352](https://github.com/gpicchiarelli/TALE/issues/352)):
ordine oggetti indipendente.

[PNT-0341](proposte/PNT-0341-pacchetto-oggetti-talo.md) è
**Accettata** ([#353](https://github.com/gpicchiarelli/TALE/issues/353)):
TALP v1.

[PNT-0342](proposte/PNT-0342-pacchetto-talo-parametrico.md) è
**Accettata** ([#353](https://github.com/gpicchiarelli/TALE/issues/353)):
TALP v2 parametrico.

[PNT-0343](proposte/PNT-0343-grafo-derivato-metadati-talo.md) è
**Accettata** ([#353](https://github.com/gpicchiarelli/TALE/issues/353)):
grafo da metadati TALO.

[PNT-0344](proposte/PNT-0344-ordinamento-topologico-grafo-talo.md) è
**Accettata** ([#353](https://github.com/gpicchiarelli/TALE/issues/353)):
ordinamento topologico.

[PNT-0345](proposte/PNT-0345-piano-topologico-parametrico.md) è
**Accettata** ([#354](https://github.com/gpicchiarelli/TALE/issues/354)):
piano topologico N=2…4.

[PNT-0346](proposte/PNT-0346-pacchetto-talo-topologico.md) è
**Accettata** ([#354](https://github.com/gpicchiarelli/TALE/issues/354)):
pacchetto topologico N=2…4.

[PNT-0347](proposte/PNT-0347-emissione-generale-grafo-talo.md) è
**Accettata** ([#354](https://github.com/gpicchiarelli/TALE/issues/354)):
emissione generale N=2…4.

[PNT-0348](proposte/PNT-0348-grafo-talo-cinque-oggetti.md) è
**Accettata** ([#354](https://github.com/gpicchiarelli/TALE/issues/354)):
emissione N=5.

[PNT-0349](proposte/PNT-0349-pacchetto-topologico-cinque-oggetti.md) è
**Accettata** ([#354](https://github.com/gpicchiarelli/TALE/issues/354)):
pacchetto topologico N=5.

## Come usare questa mappa

Per una modifica al formato TALO non serve leggere tutte le PNT F3: si parte
dalla PNT-0002 e dalle dipendenze esplicite pertinenti. Per una modifica al
analizzatore aritmetico si parte da PNT-0013, PNT-0016 e dalla testa vigente della
famiglia F3. Per una modifica al processo si parte da PNT-0000 e PNT-0015.

Il criterio è seguire la responsabilità, non il numero più recente.
