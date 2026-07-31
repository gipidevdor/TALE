# Normativa TALE — Proposte Normative (PNT)

Questo albero ospita il processo formale di decisioni progettuali incrementali per TALE, linguaggio di programmazione nativo italiano.

## Nome dello strumento: PNT

**PNT** = **P**roposta **N**ormativa **T**ALE.

È stato preferito a «TEP» (*TALE Enhancement Proposal*) perché:

1. è acronimo italiano leggibile e normativo;
2. «proposta normativa» comunica autorità di processo, non solo «miglioramento»;
3. evita calchi dall’inglese (PEP/TEP) pur restando analogo nello spirito.

Numerazione a quattro cifre: `PNT-NNNN`. I file vivono in `proposte/` con nome:

```text
PNT-NNNN-titolo-breve-kebab-case.md
```

## Contenuto di questa cartella

| Percorso | Ruolo |
| --- | --- |
| [proposte/PNT-0000-processo.md](proposte/PNT-0000-processo.md) | Processo normativo (come scrivere, discutere, approvare, ritirare) |
| [proposte/PNT-0001-documento-fondativo.md](proposte/PNT-0001-documento-fondativo.md) | Documento fondativo / generale di progetto |
| [proposte/PNT-0002-talo-minimo.md](proposte/PNT-0002-talo-minimo.md) | Formato oggetto TALO minimo *(Accettata)* |
| [proposte/PNT-0003-aarch64-minimo.md](proposte/PNT-0003-aarch64-minimo.md) | Sottoinsieme AArch64 minimo *(Accettata)* |
| [proposte/PNT-0004-mach-o-minimo.md](proposte/PNT-0004-mach-o-minimo.md) | Mach-O minimo e punto d’ingresso *(Accettata)* |
| [proposte/PNT-0005-strumenti-in-tale.md](proposte/PNT-0005-strumenti-in-tale.md) | Strumenti della catena in TALE *(Accettata)* |
| [proposte/PNT-0006-tale-seed.md](proposte/PNT-0006-tale-seed.md) | TALE-Seed bootstrap *(Accettata)* |
| [proposte/PNT-0007-seed-vm.md](proposte/PNT-0007-seed-vm.md) | VM seedbc — bytecode Seed e interprete macchina *(Accettata)* |
| [proposte/PNT-0008-grammatica-ll1-seed.md](proposte/PNT-0008-grammatica-ll1-seed.md) | Grammatica LL(1) di TALE-Seed v1 *(Accettata)* |
| [proposte/PNT-0009-forma-moduli-seed.md](proposte/PNT-0009-forma-moduli-seed.md) | Forma dei moduli TALE-Seed v1 *(Accettata)* |
| [proposte/PNT-0010-onda-c-runtime-seed.md](proposte/PNT-0010-onda-c-runtime-seed.md) | Onda C — runtime Seed host *(Accettata)* |
| [proposte/PNT-0011-concorrenza-strutturata.md](proposte/PNT-0011-concorrenza-strutturata.md) | Concorrenza strutturata (§50.15) *(Bozza)* |
| [proposte/PNT-0012-seedbc-strutturato.md](proposte/PNT-0012-seedbc-strutturato.md) | Emissione seedbc strutturata *(Accettata)* |
| [proposte/PNT-0013-talec-fase6.md](proposte/PNT-0013-talec-fase6.md) | Perimetro `talec` Fase 6 *(Accettata)* |
| [proposte/PNT-0014-ottimizzazione-isa-piattaforma.md](proposte/PNT-0014-ottimizzazione-isa-piattaforma.md) | Ottimizzazione su intero ISA piattaforma *(Bozza)* |
| [proposte/PNT-0015-evoluzione-governo-pnt.md](proposte/PNT-0015-evoluzione-governo-pnt.md) | Evoluzione incrementale del governo PNT *(Accettata)* |
| [proposte/PNT-0016-sottoinsieme-talec-f2.md](proposte/PNT-0016-sottoinsieme-talec-f2.md) | Sottoinsieme TALE minimo talec F2 *(Accettata)* |
| [proposte/PNT-0017-sottoinsieme-talec-f3-sia.md](proposte/PNT-0017-sottoinsieme-talec-f3-sia.md) | Sottoinsieme F3a (`sia`) *(Accettata)* |
| [proposte/PNT-0018-sottoinsieme-talec-f3b-due-sia.md](proposte/PNT-0018-sottoinsieme-talec-f3b-due-sia.md) | Sottoinsieme F3b (due `sia`) *(Accettata)* |
| [proposte/PNT-0019-sottoinsieme-talec-f3c-piu.md](proposte/PNT-0019-sottoinsieme-talec-f3c-piu.md) | Sottoinsieme F3c (`più`) *(Accettata)* |
| [proposte/PNT-0020-sottoinsieme-talec-f3d-meno.md](proposte/PNT-0020-sottoinsieme-talec-f3d-meno.md) | Sottoinsieme F3d (`meno`) *(Accettata)* |
| [proposte/PNT-0021-sottoinsieme-talec-f3e-per.md](proposte/PNT-0021-sottoinsieme-talec-f3e-per.md) | Sottoinsieme F3e (`per`) *(Accettata)* |
| [proposte/PNT-0022-sottoinsieme-talec-f3f-tre-sia.md](proposte/PNT-0022-sottoinsieme-talec-f3f-tre-sia.md) | Sottoinsieme F3f (tre `sia`) *(Accettata)* |
| [proposte/PNT-0023-sottoinsieme-talec-f3g-tre-sia-ops.md](proposte/PNT-0023-sottoinsieme-talec-f3g-tre-sia-ops.md) | Sottoinsieme F3g (tre `sia`+ops) *(Accettata)* |
| [proposte/PNT-0024-sottoinsieme-talec-f3h-sia-misto.md](proposte/PNT-0024-sottoinsieme-talec-f3h-sia-misto.md) | Sottoinsieme F3h (un `sia`+misto) *(Accettata)* |
| [proposte/PNT-0025-sottoinsieme-talec-f3i-due-sia-misto.md](proposte/PNT-0025-sottoinsieme-talec-f3i-due-sia-misto.md) | Sottoinsieme F3i (due `sia`+misto) *(Accettata)* |
| [proposte/PNT-0026-sottoinsieme-talec-f3j-tre-sia-misto.md](proposte/PNT-0026-sottoinsieme-talec-f3j-tre-sia-misto.md) | Sottoinsieme F3j (tre `sia`+misto) *(Bozza)* |
| [vettori/](vettori/LEGGIMI.md) | Vettori golden del traguardo 42 |
| [template.md](template.md) | Modello obbligatorio per nuove proposte |
| [INDICE.md](INDICE.md) | Elenco ufficiale delle proposte e relativi stati |

## Uso rapido

1. Copiare `template.md` in `proposte/PNT-NNNN-titolo.md` con il prossimo numero libero (vedi `INDICE.md`).
2. Compilare metadati e sezioni obbligatorie; stato iniziale: **Bozza**.
3. Aprire discussione secondo `PNT-0000`; aggiornare stato e indice.
4. Solo le proposte **Accettate** vincolano il progetto, nei limiti del loro ambito e dei profili dichiarati.

Le regole complete sono in **PNT-0000**. Il quadro fondativo è **PNT-0001**.
Il bootstrap binario minimo è coperto da **PNT-0002–0004** (Accettate).
La regola «strumenti ufficiali in TALE» è **PNT-0005** (Accettata).
TALE-Seed è **PNT-0006** (Accettata).
La VM seedbc (bytecode + interprete macchina) è **PNT-0007** (Accettata).
Grammatica e forma moduli Seed: **PNT-0008** e **PNT-0009** (Accettate).
Runtime Seed host (Onda C): **PNT-0010** (Accettata).
Concorrenza strutturata (§50.15): **PNT-0011** (Bozza — non canone).
Emissione seedbc strutturata: **PNT-0012** (Accettata).
Perimetro `talec` Fase 6: **PNT-0013** (Accettata).
Sottoinsieme F2 (exit42): **PNT-0016** (Accettata).
Sottoinsieme F3a (`sia`): **PNT-0017** (Accettata).
Sottoinsieme F3b (due `sia`): **PNT-0018** (Accettata).
Sottoinsieme F3c (`più`): **PNT-0019** (Accettata).
Sottoinsieme F3d (`meno`): **PNT-0020** (Accettata).
Sottoinsieme F3e (`per`): **PNT-0021** (Accettata).
Sottoinsieme F3f (tre `sia`): **PNT-0022** (Accettata).
Sottoinsieme F3g (tre `sia`+ops): **PNT-0023** (Accettata).
Sottoinsieme F3h (un `sia`+misto): **PNT-0024** (Accettata).
Sottoinsieme F3i (due `sia`+misto): **PNT-0025** (Accettata).
Sottoinsieme F3j (tre `sia`+misto): **PNT-0026** (Accettata).
Sottoinsieme F3k (catena): **PNT-0027** (Accettata).
Sottoinsieme F3l (due `sia`+catena): **PNT-0028** (Accettata).
Sottoinsieme F3m (tre `sia`+catena): **PNT-0029** (Accettata).
Sottoinsieme F3n (letterali+OP senza `sia`): **PNT-0030** (Accettata).
Sottoinsieme F3o (catena letterali): **PNT-0031** (Accettata).
Sottoinsieme F3p (catena a 4): **PNT-0032** (Accettata).
Sottoinsieme F3q (catena a 5): **PNT-0033** (Accettata).
Sottoinsieme F3r (catena a 6): **PNT-0034** (Accettata).
Sottoinsieme F3s (quarto nome): **PNT-0035** (Accettata).
Sottoinsieme F3t (quarto nome su due binding): **PNT-0036** (Accettata).
Sottoinsieme F3u (quarto nome su tre binding): **PNT-0037** (Accettata).
Sottoinsieme F3v (quinto nome su un binding): **PNT-0038** (Accettata).
Sottoinsieme F3w (quinto nome su due binding): **PNT-0039** (Accettata).
Sottoinsieme F3x (quinto nome su tre binding): **PNT-0040** (Accettata).
Sottoinsieme F3y (sesto nome su un binding): **PNT-0041** (Accettata).
Sottoinsieme F3z (sesto nome su due binding): **PNT-0042** (Accettata).
Sottoinsieme F3aa (sesto nome su tre binding): **PNT-0043** (Accettata).
Sottoinsieme F3ab (catena a sette letterali): **PNT-0044** (Accettata).
Sottoinsieme F3ac (settimo nome su un binding): **PNT-0045** (Accettata).
Sottoinsieme F3ad (settimo nome su due binding): **PNT-0046** (Accettata).
Sottoinsieme F3ae (settimo nome su tre binding): **PNT-0047** (Accettata).
Sottoinsieme F3af (catena a otto letterali): **PNT-0048** (Accettata).
Sottoinsieme F3ag (ottavo nome su un binding): **PNT-0049** (Accettata).
Sottoinsieme F3ah (ottavo nome su due binding): **PNT-0050** (Accettata).
Sottoinsieme F3ai (ottavo nome su tre binding): **PNT-0051** (Accettata).
Sottoinsieme F3aj (catena a nove letterali): **PNT-0052** (Accettata).
Sottoinsieme F3ak (nono nome su un binding): **PNT-0053** (Accettata).
Sottoinsieme F3al (nono nome su due binding): **PNT-0054** (Accettata).
Sottoinsieme F3am (nono nome su tre binding): **PNT-0055** (Accettata).
Sottoinsieme F3an (catena a dieci letterali): **PNT-0056** (Accettata).
Sottoinsieme F3ao (decimo nome su un binding): **PNT-0057** (Accettata).
Sottoinsieme F3ap (decimo nome su due binding): **PNT-0058** (Accettata).
Sottoinsieme F3aq (decimo nome su tre binding): **PNT-0059** (Accettata).
Sottoinsieme F3ar (catena a undici letterali): **PNT-0060** (Accettata).
Sottoinsieme F3as (undicesimo nome su un binding): **PNT-0061** (Accettata).
Sottoinsieme F3at (undicesimo nome su due binding): **PNT-0062** (Accettata).
Sottoinsieme F3au (undicesimo nome su tre binding): **PNT-0063** (Accettata).
Sottoinsieme F3av (catena a dodici letterali): **PNT-0064** (Accettata).
Sottoinsieme F3aw (dodicesimo nome su un binding): **PNT-0065** (Accettata).
Sottoinsieme F3ax (dodicesimo nome su due binding): **PNT-0066** (Accettata).
Sottoinsieme F3ay (dodicesimo nome su tre binding): **PNT-0067** (Accettata).
Sottoinsieme F3az (catena a tredici letterali): **PNT-0068** (Accettata).
Sottoinsieme F3ba (tredicesimo nome su un binding): **PNT-0069** (Accettata).
Sottoinsieme F3bb (tredicesimo nome su due binding): **PNT-0070** (Accettata).
Sottoinsieme F3bc (tredicesimo nome su tre binding): **PNT-0071** (Accettata).
Sottoinsieme F3bd (catena a quattordici letterali): **PNT-0072** (Accettata).
Sottoinsieme F3be (quattordicesimo nome su un binding): **PNT-0073** (Accettata).
Sottoinsieme F3bf (quattordicesimo nome su due binding): **PNT-0074** (Accettata).
Sottoinsieme F3bg (quattordicesimo nome su tre binding): **PNT-0075** (Accettata).
Sottoinsieme F3bh (catena a quindici letterali): **PNT-0076** (Accettata).
Sottoinsieme F3bi (quindicesimo nome su un binding): **PNT-0077** (Accettata).
Sottoinsieme F3bj (quindicesimo nome su due binding): **PNT-0078** (Accettata).
Sottoinsieme F3bk (quindicesimo nome su tre binding): **PNT-0079** (Accettata).
Sottoinsieme F3bl (catena a sedici letterali): **PNT-0080** (Accettata).
Sottoinsieme F3bm (sedicesimo nome su un binding): **PNT-0081** (Accettata).
Sottoinsieme F3bn (sedicesimo nome su due binding): **PNT-0082** (Accettata).
Sottoinsieme F3bo (sedicesimo nome su tre binding): **PNT-0083** (Accettata).
Sottoinsieme F3bp (catena a diciassette letterali): **PNT-0084** (Accettata).
Sottoinsieme F3bq (diciassettesimo nome su un binding): **PNT-0085** (Accettata).
Sottoinsieme F3br (diciassettesimo nome su due binding): **PNT-0086** (Accettata).
Sottoinsieme F3bs (diciassettesimo nome su tre binding): **PNT-0087** (Accettata).
Sottoinsieme F3bt (catena a diciotto letterali): **PNT-0088** (Accettata).
Sottoinsieme F3bu (diciottesimo nome su un binding): **PNT-0089** (Accettata).
Sottoinsieme F3bv (diciottesimo nome su due binding): **PNT-0090** (Accettata).
Sottoinsieme F3bw (diciottesimo nome su tre binding): **PNT-0091** (Accettata).
Sottoinsieme F3bx (catena a diciannove letterali): **PNT-0092** (Accettata).
Sottoinsieme F3by (diciannovesimo nome su un binding): **PNT-0093** (Accettata).
Sottoinsieme F3bz (diciannovesimo nome su due binding): **PNT-0094** (Accettata).
Sottoinsieme F3ca (diciannovesimo nome su tre binding): **PNT-0095** (Accettata).
Sottoinsieme F3cb (catena a venti letterali): **PNT-0096** (Accettata).
Sottoinsieme F3cc (ventesimo nome su un binding): **PNT-0097** (Accettata).
Sottoinsieme F3cd (ventesimo nome su due binding): **PNT-0098** (Accettata).
Sottoinsieme F3ce (ventesimo nome su tre binding): **PNT-0099** (Accettata).
Sottoinsieme F3cf (catena a ventuno letterali): **PNT-0100** (Accettata).
Sottoinsieme F3cg (ventunesimo nome su un binding): **PNT-0101** (Accettata).
Sottoinsieme F3ch (ventunesimo nome su due binding): **PNT-0102** (Accettata).
Sottoinsieme F3ci (ventunesimo nome su tre binding): **PNT-0103** (Accettata).
Sottoinsieme F3cj (catena a ventidue letterali): **PNT-0104** (Accettata).
Sottoinsieme F3ck (ventiduesimo nome su un binding): **PNT-0105** (Accettata).
Sottoinsieme F3cl (ventiduesimo nome su due binding): **PNT-0106** (Accettata).
Sottoinsieme F3cm (ventiduesimo nome su tre binding): **PNT-0107** (Accettata).
Sottoinsieme F3cn (catena a ventitré letterali): **PNT-0108** (Accettata).
Sottoinsieme F3co (ventitreesimo nome su un binding): **PNT-0109** (Accettata).
Sottoinsieme F3cp (ventitreesimo nome su due binding): **PNT-0110** (Accettata).
Sottoinsieme F3cq (ventitreesimo nome su tre binding): **PNT-0111** (Accettata).
Sottoinsieme F3cr (catena a ventiquattro letterali): **PNT-0112** (Accettata).
Sottoinsieme F3cs (ventiquattresimo nome su un binding): **PNT-0113** (Accettata).
Sottoinsieme F3ct (ventiquattresimo nome su due binding): **PNT-0114** (Accettata).
Sottoinsieme F3cu (ventiquattresimo nome su tre binding): **PNT-0115** (Accettata).
Sottoinsieme F3cv (catena a venticinque letterali): **PNT-0116** (Accettata).
Sottoinsieme F3cw (venticinquesimo nome su un binding): **PNT-0117** (Accettata).
Sottoinsieme F3cx (venticinquesimo nome su due binding): **PNT-0118** (Accettata).
Sottoinsieme F3cy (venticinquesimo nome su tre binding): **PNT-0119** (Accettata).
Sottoinsieme F3cz (catena a ventisei letterali): **PNT-0120** (Accettata).
Sottoinsieme F3da (ventiseiesimo nome su un binding): **PNT-0121** (Accettata).
Sottoinsieme F3db (ventiseiesimo nome su due binding): **PNT-0122** (Accettata).
Sottoinsieme F3dc (ventiseiesimo nome su tre binding): **PNT-0123** (Accettata).
Sottoinsieme F3dd (catena a ventisette letterali): **PNT-0124** (Accettata).
Sottoinsieme F3de (ventisettesimo nome su un binding): **PNT-0125** (Accettata).
Sottoinsieme F3df (ventisettesimo nome su due binding): **PNT-0126** (Accettata).
Sottoinsieme F3dg (ventisettesimo nome su tre binding): **PNT-0127** (Accettata).
Sottoinsieme F3dh (catena a ventotto letterali): **PNT-0128** (Accettata).
Sottoinsieme F3di (ventottesimo nome su un binding): **PNT-0129** (Accettata).
Sottoinsieme F3dj (ventottesimo nome su due binding): **PNT-0130** (Accettata).
Sottoinsieme F3dk (ventottesimo nome su tre binding): **PNT-0131** (Accettata).
Sottoinsieme F3dl (catena a ventinove letterali): **PNT-0132** (Accettata).
Sottoinsieme F3dm (ventinovesimo nome su un binding): **PNT-0133** (Accettata).
Sottoinsieme F3dn (ventinovesimo nome su due binding): **PNT-0134** (Accettata).
Sottoinsieme F3do (ventinovesimo nome su tre binding): **PNT-0135** (Accettata).
Sottoinsieme F3dp (catena a trenta letterali): **PNT-0136** (Accettata).
Sottoinsieme F3dq (trentesimo nome su un binding): **PNT-0137** (Accettata).
Sottoinsieme F3dr (trentesimo nome su due binding): **PNT-0138** (Accettata).
Sottoinsieme F3ds (trentesimo nome su tre binding): **PNT-0139** (Accettata).
Sottoinsieme F3dt (catena a trentuno letterali): **PNT-0140** (Accettata).
Sottoinsieme F3du (trentunesimo nome su un binding): **PNT-0141** (Accettata).
Sottoinsieme F3dv (trentunesimo nome su due binding): **PNT-0142** (Accettata).
Sottoinsieme F3dw (trentunesimo nome su tre binding): **PNT-0143** (Accettata).
Sottoinsieme F3dx (catena a trentadue letterali): **PNT-0144** (Accettata).
Sottoinsieme F3dy (trentaduesimo nome su un binding): **PNT-0145** (Accettata).
Sottoinsieme F3dz (trentaduesimo nome su due binding): **PNT-0146** (Accettata).
Sottoinsieme F3ea (trentaduesimo nome su tre binding): **PNT-0147** (Accettata).
Sottoinsieme F3eb (catena a trentatré letterali): **PNT-0148** (Accettata).
Sottoinsieme F3ec (trentatreesimo nome su un binding): **PNT-0149** (Accettata).
Sottoinsieme F3ed (trentatreesimo nome su due binding): **PNT-0150** (Accettata).
Sottoinsieme F3ee (trentatreesimo nome su tre binding): **PNT-0151** (Accettata).
Sottoinsieme F3ef (catena a trentaquattro letterali): **PNT-0152** (Accettata).
Sottoinsieme F3eg (trentaquattresimo nome su un binding): **PNT-0153** (Accettata).
Sottoinsieme F3eh (trentaquattresimo nome su due binding): **PNT-0154** (Accettata).
Sottoinsieme F3ei (trentaquattresimo nome su tre binding): **PNT-0155** (Accettata).
Sottoinsieme F3ej (catena a trentacinque letterali): **PNT-0156** (Accettata).
Sottoinsieme F3ek (trentacinquesimo nome su un binding): **PNT-0157** (Accettata).
Sottoinsieme F3el (trentacinquesimo nome su due binding): **PNT-0158** (Accettata).
Sottoinsieme F3em (trentacinquesimo nome su tre binding): **PNT-0159** (Accettata).
Sottoinsieme F3en (catena a trentasei letterali): **PNT-0160** (Accettata).
Sottoinsieme F3eo (trentaseiesimo nome su un binding): **PNT-0161** (Accettata).
Sottoinsieme F3ep (trentaseiesimo nome su due binding): **PNT-0162** (Accettata).
Sottoinsieme F3eq (trentaseiesimo nome su tre binding): **PNT-0163** (Accettata).
Sottoinsieme F3er (catena a trentasette letterali): **PNT-0164** (Accettata).
Sottoinsieme F3es (trentasettesimo nome su un binding): **PNT-0165** (Accettata).
Sottoinsieme F3et (trentasettesimo nome su due binding): **PNT-0166** (Accettata).
Sottoinsieme F3eu (trentasettesimo nome su tre binding): **PNT-0167** (Accettata).
Sottoinsieme F3ev (catena a trentotto letterali): **PNT-0168** (Accettata).
Sottoinsieme F3ew (trentottesimo nome su un binding): **PNT-0169** (Accettata).
Sottoinsieme F3ex (trentottesimo nome su due binding): **PNT-0170** (Accettata).
Sottoinsieme F3ey (trentottesimo nome su tre binding): **PNT-0171** (Accettata).
Sottoinsieme F3ga (quarantacinquesimo nome, tre binding): **PNT-0199** (Accettata).
Sottoinsieme F3gb (catena quarantasei letterali): **PNT-0200** (Accettata).
Sottoinsieme F3gc (quarantaseiesimo nome, un binding): **PNT-0201** (Accettata).
Sottoinsieme F3gd (quarantaseiesimo nome, due binding): **PNT-0202** (Accettata).
Sottoinsieme F3ge (quarantaseiesimo nome, tre binding): **PNT-0203** (Accettata).
Sottoinsieme F3gf (catena quarantasette letterali): **PNT-0204** (Accettata).
Sottoinsieme F3gg (quarantasettesimo nome, un binding): **PNT-0205** (Accettata).
Sottoinsieme F3gh (quarantasettesimo nome, due binding): **PNT-0206** (Accettata).
Sottoinsieme F3gi (quarantasettesimo nome, tre binding): **PNT-0207** (Accettata).
Sottoinsieme F3gj (catena quarantotto letterali): **PNT-0208** (Accettata).
Sottoinsieme F3gk (quarantottesimo nome, un binding): **PNT-0209** (Accettata).
Sottoinsieme F3gl (quarantottesimo nome, due binding): **PNT-0210** (Accettata).
Sottoinsieme F3gm (quarantottesimo nome, tre binding): **PNT-0211** (Accettata).
Sottoinsieme F3gn (catena quarantanove letterali): **PNT-0212** (Accettata).
Sottoinsieme F3go (quarantanovesimo nome, un binding): **PNT-0213** (Accettata).
Sottoinsieme F3gp (quarantanovesimo nome, due binding): **PNT-0214** (Accettata).
Sottoinsieme F3gq (quarantanovesimo nome, tre binding): **PNT-0215** (Accettata).
Sottoinsieme F3gr (catena cinquanta letterali): **PNT-0216** (Accettata).
Sottoinsieme F3gs (cinquantesimo nome, un binding): **PNT-0217** (Accettata).
Sottoinsieme F3gt (cinquantesimo nome, due binding): **PNT-0218** (Accettata).
Sottoinsieme F3gu (cinquantesimo nome, tre binding): **PNT-0219** (Accettata).
Sottoinsieme F3gv (catena cinquantuno letterali): **PNT-0220** (Accettata).
Sottoinsieme F3gw (cinquantunesimo nome, un binding): **PNT-0221** (Accettata).
Sottoinsieme F3gx (cinquantunesimo nome, due binding): **PNT-0222** (Accettata).
Sottoinsieme F3gy (cinquantunesimo nome, tre binding): **PNT-0223** (Accettata).
Sottoinsieme F3gz (catena cinquantadue letterali): **PNT-0224** (Accettata).
Sottoinsieme F3ha (cinquantaduesimo nome, un binding): **PNT-0225** (Accettata).
Sottoinsieme F3hb (cinquantaduesimo nome, due binding): **PNT-0226** (Accettata).
Sottoinsieme F3hc (cinquantaduesimo nome, tre binding): **PNT-0227** (Accettata).
Sottoinsieme F3hd (catena cinquantatre letterali): **PNT-0228** (Accettata).
Sottoinsieme F3he (cinquantatresimo nome, un binding): **PNT-0229** (Accettata).
Sottoinsieme F3hf (cinquantatresimo nome, due binding): **PNT-0230** (Accettata).
Sottoinsieme F3hg (cinquantatresimo nome, tre binding): **PNT-0231** (Accettata).
Sottoinsieme F3hh (catena cinquantaquattro letterali): **PNT-0232** (Accettata).
Sottoinsieme F3hi (cinquantaquattresimo nome, un binding): **PNT-0233** (Accettata).
Sottoinsieme F3hj (cinquantaquattresimo nome, due binding): **PNT-0234** (Accettata).
Sottoinsieme F3hk (cinquantaquattresimo nome, tre binding): **PNT-0235** (Accettata).
Sottoinsieme F3hl (catena cinquantacinque letterali): **PNT-0236** (Accettata).
Sottoinsieme F3hm (cinquantacinquesimo nome, un binding): **PNT-0237** (Accettata).
Sottoinsieme F3hn (cinquantacinquesimo nome, due binding): **PNT-0238** (Accettata).
Sottoinsieme F3ho (cinquantacinquesimo nome, tre binding): **PNT-0239** (Accettata).
Sottoinsieme F3hp (catena cinquantasei letterali): **PNT-0240** (Accettata).
Sottoinsieme F3hq (cinquantaseiesimo nome, un binding): **PNT-0241** (Accettata).
Sottoinsieme F3hr (cinquantaseiesimo nome, due binding): **PNT-0242** (Accettata).
Sottoinsieme F3hs (cinquantaseiesimo nome, tre binding): **PNT-0243** (Accettata).
Sottoinsieme F3ht (catena cinquantasette letterali): **PNT-0244** (Accettata).
Sottoinsieme F3hu (cinquantasettesimo nome, un binding): **PNT-0245** (Accettata).
Sottoinsieme F3hv (cinquantasettesimo nome, due binding): **PNT-0246** (Accettata).
Sottoinsieme F3hw (cinquantasettesimo nome, tre binding): **PNT-0247** (Accettata).
Sottoinsieme F3hx (catena cinquantotto letterali): **PNT-0248** (Accettata).
Sottoinsieme F3hy (cinquantottesimo nome, un binding): **PNT-0249** (Accettata).
Sottoinsieme F3hz (cinquantottesimo nome, due binding): **PNT-0250** (Accettata).
Sottoinsieme F3ia (cinquantottesimo nome, tre binding): **PNT-0251** (Accettata).
Sottoinsieme F3ib (catena cinquantanove letterali): **PNT-0252** (Accettata).
Sottoinsieme F3ic (cinquantanovesimo nome, un binding): **PNT-0253** (Accettata).
Sottoinsieme F3id (cinquantanovesimo nome, due binding): **PNT-0254** (Accettata).
Sottoinsieme F3ie (cinquantanovesimo nome, tre binding): **PNT-0255** (Accettata).
Sottoinsieme F3if (catena sessanta letterali): **PNT-0256** (Accettata).
Sottoinsieme F3ig (sessantesimo nome, un binding): **PNT-0257** (Accettata).
Sottoinsieme F3ih (sessantesimo nome, due binding): **PNT-0258** (Accettata).
Sottoinsieme F3ii (sessantesimo nome, tre binding): **PNT-0259** (Accettata).
Sottoinsieme F3ij (catena sessantuno letterali): **PNT-0260** (Accettata).
Sottoinsieme F3ik (sessantunesimo nome, un binding): **PNT-0261** (Accettata).
Sottoinsieme F3il (sessantunesimo nome, due binding): **PNT-0262** (Accettata).
Sottoinsieme F3im (sessantunesimo nome, tre binding): **PNT-0263** (Accettata).
Sottoinsieme F3in (catena sessantadue letterali): **PNT-0264** (Accettata).
Sottoinsieme F3io (sessantaduesimo nome, un binding): **PNT-0265** (Accettata).
Sottoinsieme F3ip (sessantaduesimo nome, due binding): **PNT-0266** (Accettata).
Sottoinsieme F3iq (sessantaduesimo nome, tre binding): **PNT-0267** (Accettata).
Sottoinsieme F3ir (catena sessantatre letterali): **PNT-0268** (Accettata).
Sottoinsieme F3is (sessantatresimo nome, un binding): **PNT-0269** (Accettata).
Sottoinsieme F3it (sessantatresimo nome, due binding): **PNT-0270** (Accettata).
Sottoinsieme F3iu (sessantatresimo nome, tre binding): **PNT-0271** (Accettata).
Sottoinsieme F3iv (catena sessantaquattro letterali): **PNT-0272** (Accettata).
Sottoinsieme F3iw (sessantaquattresimo nome, un binding): **PNT-0273** (Accettata).
Sottoinsieme F3ix (sessantaquattresimo nome, due binding): **PNT-0274** (Accettata).
Sottoinsieme F3iy (sessantaquattresimo nome, tre binding): **PNT-0275** (Accettata).
Sottoinsieme F3iz (catena sessantacinque letterali): **PNT-0276** (Accettata).
Sottoinsieme F3ja (sessantacinquesimo nome, un binding): **PNT-0277** (Accettata).
Sottoinsieme F3jb (sessantacinquesimo nome, due binding): **PNT-0278** (Accettata).
Sottoinsieme F3jc (sessantacinquesimo nome, tre binding): **PNT-0279** (Accettata).
Sottoinsieme F3jd (catena sessantasei letterali): **PNT-0280** (Accettata).
Sottoinsieme F3je (sessantaseiesimo nome, un binding): **PNT-0281** (Accettata).
Sottoinsieme F3jf (sessantaseiesimo nome, due binding): **PNT-0282** (Accettata).
Sottoinsieme F3jg (sessantaseiesimo nome, tre binding): **PNT-0283** (Accettata).
Sottoinsieme F3jh (catena sessantasette letterali): **PNT-0284** (Accettata).
Sottoinsieme F3ji (sessantasettesimo nome, un binding): **PNT-0285** (Accettata).
Sottoinsieme F3jj (sessantasettesimo nome, due binding): **PNT-0286** (Accettata).
Sottoinsieme F3jk (sessantasettesimo nome, tre binding): **PNT-0287** (Accettata).
Sottoinsieme F3jl (catena sessantotto letterali): **PNT-0288** (Accettata).
Sottoinsieme F3jm (sessantottesimo nome, un binding): **PNT-0289** (Accettata).
Sottoinsieme F3jn (sessantottesimo nome, due binding): **PNT-0290** (Accettata).
Sottoinsieme F3jo (sessantottesimo nome, tre binding): **PNT-0291** (Accettata).
Sottoinsieme F3jp (catena sessantanove letterali): **PNT-0292** (Accettata).
Sottoinsieme F3jq (sessantanovesimo nome, un binding): **PNT-0293** (Accettata).
Sottoinsieme F3jr (sessantanovesimo nome, due binding): **PNT-0294** (Accettata).
Sottoinsieme F3js (sessantanovesimo nome, tre binding): **PNT-0295** (Accettata).
Sottoinsieme F3jt (catena settanta letterali): **PNT-0296** (Accettata).
Sottoinsieme F3ju (settantesimo nome, un binding): **PNT-0297** (Accettata).
Sottoinsieme F3jv (settantesimo nome, due binding): **PNT-0298** (Accettata).
Sottoinsieme F3jw (settantesimo nome, tre binding): **PNT-0299** (Accettata).
Sottoinsieme F3jx (catena settantuno letterali): **PNT-0300** (Accettata).
Sottoinsieme F3jy (settantunesimo nome, un binding): **PNT-0301** (Accettata).
Sottoinsieme F3jz (settantunesimo nome, due binding): **PNT-0302** (Accettata).
Sottoinsieme F3ka (settantunesimo nome, tre binding): **PNT-0303** (Accettata).
Sottoinsieme F3kb (catena settantadue letterali): **PNT-0304** (Accettata).
Sottoinsieme F3kc (settantaduesimo nome, un binding): **PNT-0305** (Accettata).
Sottoinsieme F3kd (settantaduesimo nome, due binding): **PNT-0306** (Accettata).
Sottoinsieme F3ke (settantaduesimo nome, tre binding): **PNT-0307** (Accettata).
Sottoinsieme F3kf (catena settantatre letterali): **PNT-0308** (Accettata).
Sottoinsieme F3kg (settantatresimo nome, un binding): **PNT-0309** (Accettata).
Sottoinsieme F3kh (settantatresimo nome, due binding): **PNT-0310** (Accettata).
Sottoinsieme F3ki (settantatresimo nome, tre binding): **PNT-0311** (Accettata).
Sottoinsieme F3kj (catena settantaquattro letterali): **PNT-0312** (Accettata).
Sottoinsieme F3kk (settantaquattresimo nome, un binding): **PNT-0313** (Accettata).
Sottoinsieme F3kl (settantaquattresimo nome, due binding): **PNT-0314** (Accettata).
Sottoinsieme F3km (settantaquattresimo nome, tre binding): **PNT-0315** (Accettata).
Governo PNT incrementale: **PNT-0015** (Accettata; non sostituisce 0000).
Ottimizzazione su intero ISA di piattaforma: **PNT-0014** (Bozza — non canone).
