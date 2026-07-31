<!--
SPDX-FileCopyrightText: 2026 Giacomo Picchiarelli
SPDX-License-Identifier: BSD-3-Clause
-->

# Onda F — primo `talec` (Fase 6)

**Stato:** F2b **dimostrato**; **F3a…F3ho chiuse** —
[PNT-0017](../../../docs/normativa/proposte/PNT-0017-sottoinsieme-talec-f3-sia.md)…
[PNT-0239](../../../docs/normativa/proposte/PNT-0239-sottoinsieme-talec-f3ho-tre-sia-cinquantacinquesimo-nome.md)
**Accettate**;
`talec.seed` analizza `sia` / due–tre `sia` / `più` / `meno` / `per`
(anche su tre binding; misto; catena fino a cinquantacinque letterali; trentaquattresimo/trentacinquesimo/trentaseiesimo/trentasettesimo/trentottesimo/trentanovesimo/quarantesimo/quarantunesimo nome su 1/2/3 binding; quarantaduesimo nome su 1/2/3 binding; quarantatresimo nome su 1/2/3 binding; quarantaquattresimo nome su 1/2/3 binding; quarantacinquesimo nome su 1/2/3 binding; quarantaseiesimo nome su 1/2/3 binding; quarantasettesimo nome su 1/2/3 binding; quarantottesimo nome su 1/2/3 binding; quarantanovesimo nome su 1/2/3 binding; cinquantesimo nome su 1/2/3 binding; cinquantunesimo nome su 1/2/3 binding; cinquantaduesimo nome su 1/2/3 binding; cinquantatresimo nome su 1/2/3 binding; cinquantaquattresimo nome su 1/2/3 binding; cinquantacinquesimo nome su 1/2/3 binding; ventinovesimo nome su uno/due/tre binding; ventottesimo nome su uno/due/tre binding; ventisettesimo nome su uno/due/tre binding; quarto nome su uno/due/tre binding;
quinto nome su uno/due/tre binding; sesto nome su uno/due/tre binding;
settimo nome su uno/due/tre binding; ottavo nome su uno/due/tre binding;
nono nome su uno/due/tre binding; decimo nome su uno/due/tre binding;
undicesimo nome su uno/due/tre binding; dodicesimo nome su uno/due/tre binding;
tredicesimo nome su uno/due/tre binding; quattordicesimo nome su uno/due/tre binding;
quindicesimo nome su uno/due/tre binding; sedicesimo nome su uno/due/tre binding;
diciassettesimo nome su uno/due/tre binding; diciottesimo nome su uno/due/tre binding;
diciannovesimo nome su uno/due/tre binding; ventesimo nome su uno/due/tre binding;
ventunesimo nome su uno/due/tre binding; ventiduesimo nome su uno/due/tre binding;
ventitreesimo nome su uno/due/tre binding;
ventiquattresimo nome su uno/due/tre binding;
venticinquesimo nome su uno/due/tre binding;
ventiseiesimo nome su uno/due/tre binding);
FILE_CAP: `talec` e `talec-talo` host-primary oltre 64 KiB;
[#40](https://github.com/gpicchiarelli/TALE/issues/40)…[#238](https://github.com/gpicchiarelli/TALE/issues/238).
PNT-0013+0016 Accettate. Issue [#39](https://github.com/gpicchiarelli/TALE/issues/39) chiusa.

## Capacità

| Procedura / target | Ruolo |
| --- | --- |
| `AnalizzaTale` | LL(1) F2–F3x (PNT-0016…0040) |
| `Talec` / `TalecExit42` | testo A64 canone (solo N=42; anche da F3a) |
| `TalecCodice` / `TalecTalo` / `TalecTaloExit42` | CODICE / TALO N∈0…255 |
| `Taleld` / `TaleldExit42` | Mach-O pre (host N∈0…255; VM canone) |
| `DiagnosticaTale` | `TALE-E-TALEC-*` (§5.7 0016…0040; 1007 SEMANTICA-003) |
| `Abbassa` profilo 1–2 | taleas / taleld C2 canone |
| `AbbassaFixtureTalec` | profilo 3 → ≡ `talec.seedbc` (host; VM skip se > FILE_CAP) |
| `AbbassaFixtureTaleldStrutturato` | profilo 4 → ≡ `taleld-strutturato` |
| `make verifica-f3a-tale` | oracolo F3a (`exit42-sia`; ≠ talec) |
| `make verifica-f3b-tale` | oracolo F3b (`exit42-due-sia`; ≠ talec) |
| `make verifica-f3c-tale` | oracolo F3c (`exit42-piu`; ≠ talec) |
| `make verifica-f3d-tale` | oracolo F3d (`exit42-meno`; ≠ talec) |
| `make verifica-f3e-tale` | oracolo F3e (`exit42-per`; ≠ talec) |
| `make verifica-f3f-tale` | oracolo F3f (`exit42-tre-sia`; ≠ talec) |
| `make verifica-f3g-tale` | oracolo F3g (`exit42-tre-sia-piu`; ≠ talec) |
| `make verifica-f3h-tale` | oracolo F3h (`exit42-sia-piu-lit`; ≠ talec) |
| `make verifica-f3i-tale` | oracolo F3i (`exit42-due-sia-piu-lit`; ≠ talec) |
| `make verifica-f3j-tale` | oracolo F3j (`exit42-tre-sia-piu-lit`; ≠ talec) |
| `make verifica-f3k-tale` | oracolo F3k (`exit42-sia-catena`; ≠ talec) |
| `make verifica-f3l-tale` | oracolo F3l (`exit42-due-sia-catena`; ≠ talec) |
| `make verifica-f3m-tale` | oracolo F3m (`exit42-tre-sia-catena`; ≠ talec) |
| `make verifica-f3n-tale` | oracolo F3n (`exit42-piu-lit`; ≠ talec) |
| `make verifica-f3o-tale` | oracolo F3o (`exit42-lit-catena`; ≠ talec) |
| `make verifica-f3p-tale` | oracolo F3p (`exit42-lit-catena4`; ≠ talec) |
| `make verifica-f3q-tale` | oracolo F3q (`exit42-lit-catena5`; ≠ talec) |
| `make verifica-f3r-tale` | oracolo F3r (`exit42-lit-catena6`; ≠ talec) |
| `make verifica-f3s-tale` | oracolo F3s (`exit42-sia-catena-nome`; ≠ talec) |
| `make verifica-f3t-tale` | oracolo F3t (`exit42-due-sia-catena-nome`; ≠ talec) |
| `make verifica-f3u-tale` | oracolo F3u (`exit42-tre-sia-catena-nome`; ≠ talec) |
| `make verifica-f3v-tale` | oracolo F3v (`exit42-sia-catena5-nome`; ≠ talec) |
| `make verifica-f3w-tale` | oracolo F3w (`exit42-due-sia-catena5-nome`; ≠ talec) |
| `make verifica-f3x-tale` | oracolo F3x (`exit42-tre-sia-catena5-nome`; ≠ talec) |
| `make verifica-f3y-tale` | oracolo F3y (`exit42-sia-catena6-nome`; ≠ talec) |
| `make verifica-f3z-tale` | oracolo F3z (`exit42-due-sia-catena6-nome`; ≠ talec) |
| `make verifica-f3aa-tale` | oracolo F3aa (`exit42-tre-sia-catena6-nome`; ≠ talec) |
| `make verifica-f3ab-tale` | oracolo F3ab (`exit42-lit-catena7`; ≠ talec) |
| `make verifica-f3ac-tale` | oracolo F3ac (`exit42-sia-catena7-nome`; ≠ talec) |
| `make verifica-f3ad-tale` | oracolo F3ad (`exit42-due-sia-catena7-nome`; ≠ talec) |
| `make verifica-f3ae-tale` | oracolo F3ae (`exit42-tre-sia-catena7-nome`; ≠ talec) |
| `make verifica-f3af-tale` | oracolo F3af (`exit42-lit-catena8`; ≠ talec) |
| `make verifica-f3ag-tale` | oracolo F3ag (`exit42-sia-catena8-nome`; ≠ talec) |
| `make verifica-f3ah-tale` | oracolo F3ah (`exit42-due-sia-catena8-nome`; ≠ talec) |
| `make verifica-f3ai-tale` | oracolo F3ai (`exit42-tre-sia-catena8-nome`; ≠ talec) |
| `make verifica-f3aj-tale` | oracolo F3aj (`exit42-lit-catena9`; ≠ talec) |
| `make verifica-f3ak-tale` | oracolo F3ak (`exit42-sia-catena9-nome`; ≠ talec) |
| `make verifica-f3al-tale` | oracolo F3al (`exit42-due-sia-catena9-nome`; ≠ talec) |
| `make verifica-f3am-tale` | oracolo F3am (`exit42-tre-sia-catena9-nome`; ≠ talec) |
| `make verifica-f3an-tale` | oracolo F3an (`exit42-lit-catena10`; ≠ talec) |
| `make verifica-f3ao-tale` | oracolo F3ao (`exit42-sia-catena10-nome`; ≠ talec) |
| `make verifica-f3ap-tale` | oracolo F3ap (`exit42-due-sia-catena10-nome`; ≠ talec) |
| `make verifica-f3aq-tale` | oracolo F3aq (`exit42-tre-sia-catena10-nome`; ≠ talec) |
| `make verifica-f3ar-tale` | oracolo F3ar (`exit42-lit-catena11`; ≠ talec) |
| `make verifica-f3as-tale` | oracolo F3as (`exit42-sia-catena11-nome`; ≠ talec) |
| `make verifica-f3at-tale` | oracolo F3at (`exit42-due-sia-catena11-nome`; ≠ talec) |
| `make verifica-f3au-tale` | oracolo F3au (`exit42-tre-sia-catena11-nome`; ≠ talec) |
| `make verifica-f3av-tale` | oracolo F3av (`exit42-lit-catena12`; ≠ talec) |
| `make verifica-f3aw-tale` | oracolo F3aw (`exit42-sia-catena12-nome`; ≠ talec) |
| `make verifica-f3ax-tale` | oracolo F3ax (`exit42-due-sia-catena12-nome`; ≠ talec) |
| `make verifica-f3ay-tale` | oracolo F3ay (`exit42-tre-sia-catena12-nome`; ≠ talec) |
| `make verifica-f3az-tale` | oracolo F3az (`exit42-lit-catena13`; ≠ talec) |
| `make verifica-f3ba-tale` | oracolo F3ba (`exit42-sia-catena13-nome`; ≠ talec) |
| `make verifica-f3bb-tale` | oracolo F3bb (`exit42-due-sia-catena13-nome`; ≠ talec) |
| `make verifica-f3bc-tale` | oracolo F3bc (`exit42-tre-sia-catena13-nome`; ≠ talec) |
| `make verifica-f3bd-tale` | oracolo F3bd (`exit42-lit-catena14`; ≠ talec) |
| `make verifica-f3be-tale` | oracolo F3be (`exit42-sia-catena14-nome`; ≠ talec) |
| `make verifica-f3bf-tale` | oracolo F3bf (`exit42-due-sia-catena14-nome`; ≠ talec) |
| `make verifica-f3bg-tale` | oracolo F3bg (`exit42-tre-sia-catena14-nome`; ≠ talec) |
| `make verifica-f3bh-tale` | oracolo F3bh (`exit42-lit-catena15`; ≠ talec) |
| `make verifica-f3bi-tale` | oracolo F3bi (`exit42-sia-catena15-nome`; ≠ talec) |
| `make verifica-f3bj-tale` | oracolo F3bj (`exit42-due-sia-catena15-nome`; ≠ talec) |
| `make verifica-f3bk-tale` | oracolo F3bk (`exit42-tre-sia-catena15-nome`; ≠ talec) |
| `make verifica-f3bl-tale` | oracolo F3bl (`exit42-lit-catena16`; ≠ talec) |
| `make verifica-f3bm-tale` | oracolo F3bm (`exit42-sia-catena16-nome`; ≠ talec) |
| `make verifica-f3bn-tale` | oracolo F3bn (`exit42-due-sia-catena16-nome`; ≠ talec) |
| `make verifica-f3bo-tale` | oracolo F3bo (`exit42-tre-sia-catena16-nome`; ≠ talec) |
| `make verifica-f3bp-tale` | oracolo F3bp (`exit42-lit-catena17`; ≠ talec) |
| `make verifica-f3bq-tale` | oracolo F3bq (`exit42-sia-catena17-nome`; ≠ talec) |
| `make verifica-f3br-tale` | oracolo F3br (`exit42-due-sia-catena17-nome`; ≠ talec) |
| `make verifica-f3bs-tale` | oracolo F3bs (`exit42-tre-sia-catena17-nome`; ≠ talec) |
| `make verifica-f3bt-tale` | oracolo F3bt (`exit42-lit-catena18`; ≠ talec) |
| `make verifica-f3bu-tale` | oracolo F3bu (`exit42-sia-catena18-nome`; ≠ talec) |
| `make verifica-f3bv-tale` | oracolo F3bv (`exit42-due-sia-catena18-nome`; ≠ talec) |
| `make verifica-f3bw-tale` | oracolo F3bw (`exit42-tre-sia-catena18-nome`; ≠ talec) |
| `make verifica-f3bx-tale` | oracolo F3bx (`exit42-lit-catena19`; ≠ talec) |
| `make verifica-f3by-tale` | oracolo F3by (`exit42-sia-catena19-nome`; ≠ talec) |
| `make verifica-f3bz-tale` | oracolo F3bz (`exit42-due-sia-catena19-nome`; ≠ talec) |
| `make verifica-f3ca-tale` | oracolo F3ca (`exit42-tre-sia-catena19-nome`; ≠ talec) |
| `make verifica-f3cb-tale` | oracolo F3cb (`exit42-lit-catena20`; ≠ talec) |
| `make verifica-f3cc-tale` | oracolo F3cc (`exit42-sia-catena20-nome`; ≠ talec) |
| `make verifica-f3cd-tale` | oracolo F3cd (`exit42-due-sia-catena20-nome`; ≠ talec) |
| `make verifica-f3ce-tale` | oracolo F3ce (`exit42-tre-sia-catena20-nome`; ≠ talec) |
| `make verifica-f3cf-tale` | oracolo F3cf (`exit42-lit-catena21`; ≠ talec) |
| `make verifica-f3cg-tale` | oracolo F3cg (`exit42-sia-catena21-nome`; ≠ talec) |
| `make verifica-f3ch-tale` | oracolo F3ch (`exit42-due-sia-catena21-nome`; ≠ talec) |
| `make verifica-f3ci-tale` | oracolo F3ci (`exit42-tre-sia-catena21-nome`; ≠ talec) |
| `make verifica-f3cj-tale` | oracolo F3cj (`exit42-lit-catena22`; ≠ talec) |
| `make verifica-f3ck-tale` | oracolo F3ck (`exit42-sia-catena22-nome`; ≠ talec) |
| `make verifica-f3cl-tale` | oracolo F3cl (`exit42-due-sia-catena22-nome`; ≠ talec) |
| `make verifica-f3cm-tale` | oracolo F3cm (`exit42-tre-sia-catena22-nome`; ≠ talec) |
| `make verifica-f3cn-tale` | oracolo F3cn (`exit42-lit-catena23`; ≠ talec) |
| `make verifica-f3co-tale` | oracolo F3co (`exit42-sia-catena23-nome`; ≠ talec) |
| `make verifica-f3cp-tale` | oracolo F3cp (`exit42-due-sia-catena23-nome`; ≠ talec) |
| `make verifica-f3cq-tale` | oracolo F3cq (`exit42-tre-sia-catena23-nome`; ≠ talec) |
| `make verifica-f3cr-tale` | oracolo F3cr (`exit42-lit-catena24`; ≠ talec) |
| `make verifica-f3cs-tale` | oracolo F3cs (`exit42-sia-catena24-nome`; ≠ talec) |
| `make verifica-f3ct-tale` | oracolo F3ct (`exit42-due-sia-catena24-nome`; ≠ talec) |
| `make verifica-f3cu-tale` | oracolo F3cu (`exit42-tre-sia-catena24-nome`; ≠ talec) |
| `make verifica-f3cv-tale` | oracolo F3cv (`exit42-lit-catena25`; ≠ talec) |
| `make verifica-f3cw-tale` | oracolo F3cw (`exit42-sia-catena25-nome`; ≠ talec) |
| `make verifica-f3cx-tale` | oracolo F3cx (`exit42-due-sia-catena25-nome`; ≠ talec) |
| `make verifica-f3cy-tale` | oracolo F3cy (`exit42-tre-sia-catena25-nome`; ≠ talec) |
| `make verifica-f3cz-tale` | oracolo F3cz (`exit42-lit-catena26`; ≠ talec) |
| `make verifica-f3da-tale` | oracolo F3da (`exit42-sia-catena26-nome`; ≠ talec) |
| `make verifica-f3db-tale` | oracolo F3db (`exit42-due-sia-catena26-nome`; ≠ talec) |
| `make verifica-f3dc-tale` | oracolo F3dc (`exit42-tre-sia-catena26-nome`; ≠ talec) |
| `make verifica-f3dd-tale` | oracolo F3dd (`exit42-lit-catena27`; ≠ talec) |
| `make verifica-f3de-tale` | oracolo F3de (`exit42-sia-catena27-nome`; ≠ talec) |
| `make verifica-f3df-tale` | oracolo F3df (`exit42-due-sia-catena27-nome`; ≠ talec) |
| `make verifica-f3dg-tale` | oracolo F3dg (`exit42-tre-sia-catena27-nome`; ≠ talec) |
| `make verifica-f3dh-tale` | oracolo F3dh (`exit42-lit-catena28`; ≠ talec) |
| `make verifica-f3di-tale` | oracolo F3di (`exit42-sia-catena28-nome`; ≠ talec) |
| `make verifica-f3dj-tale` | oracolo F3dj (`exit42-due-sia-catena28-nome`; ≠ talec) |
| `make verifica-f3dk-tale` | oracolo F3dk (`exit42-tre-sia-catena28-nome`; ≠ talec) |
| `make verifica-f3dl-tale` | oracolo F3dl (`exit42-lit-catena29`; ≠ talec) |
| `make verifica-f3dm-tale` | oracolo F3dm (`exit42-sia-catena29-nome`; ≠ talec) |
| `make verifica-f3dn-tale` | oracolo F3dn (`exit42-due-sia-catena29-nome`; ≠ talec) |
| `make verifica-f3do-tale` | oracolo F3do (`exit42-tre-sia-catena29-nome`; ≠ talec) |
| `make verifica-f3dp-tale` | oracolo F3dp (`exit42-lit-catena30`; ≠ talec) |
| `make verifica-f3dq-tale` | oracolo F3dq (`exit42-sia-catena30-nome`; ≠ talec) |
| `make verifica-f3dr-tale` | oracolo F3dr (`exit42-due-sia-catena30-nome`; ≠ talec) |
| `make verifica-f3ds-tale` | oracolo F3ds (`exit42-tre-sia-catena30-nome`; ≠ talec) |
| `make verifica-f3dt-tale` | oracolo F3dt (`exit42-lit-catena31`; ≠ talec) |
| `make verifica-f3du-tale` | oracolo F3du (`exit42-sia-catena31-nome`; ≠ talec) |
| `make verifica-f3dv-tale` | oracolo F3dv (`exit42-due-sia-catena31-nome`; ≠ talec) |
| `make verifica-f3dw-tale` | oracolo F3dw (`exit42-tre-sia-catena31-nome`; ≠ talec) |
| `make verifica-f3dx-tale` | oracolo F3dx (`exit42-lit-catena32`; ≠ talec) |
| `make verifica-f3dy-tale` | oracolo F3dy (`exit42-sia-catena32-nome`; ≠ talec) |
| `make verifica-f3dz-tale` | oracolo F3dz (`exit42-due-sia-catena32-nome`; ≠ talec) |
| `make verifica-f3ea-tale` | oracolo F3ea (`exit42-tre-sia-catena32-nome`; ≠ talec) |
| `make verifica-f3eb-tale` | oracolo F3eb (`exit42-lit-catena33`; ≠ talec) |
| `make verifica-f3ec-tale` | oracolo F3ec (`exit42-sia-catena33-nome`; ≠ talec) |
| `make verifica-f3ed-tale` | oracolo F3ed (`exit42-due-sia-catena33-nome`; ≠ talec) |
| `make verifica-f3ee-tale` | oracolo F3ee (`exit42-tre-sia-catena33-nome`; ≠ talec) |
| `make verifica-f3ef-tale` | oracolo F3ef (`exit42-lit-catena34`; ≠ talec) |
| `make verifica-f3eg-tale` | oracolo F3eg (`exit42-sia-catena34-nome`; ≠ talec) |
| `make verifica-f3eh-tale` | oracolo F3eh (`exit42-due-sia-catena34-nome`; ≠ talec) |
| `make verifica-f3ei-tale` | oracolo F3ei (`exit42-tre-sia-catena34-nome`; ≠ talec) |
| `make verifica-f3ej-tale` | oracolo F3ej (`exit42-lit-catena35`; ≠ talec) |
| `make verifica-f3ek-tale` | oracolo F3ek (`exit42-sia-catena35-nome`; ≠ talec) |
| `make verifica-f3el-tale` | oracolo F3el (`exit42-due-sia-catena35-nome`; ≠ talec) |
| `make verifica-f3em-tale` | oracolo F3em (`exit42-tre-sia-catena35-nome`; ≠ talec) |
| `make verifica-f3en-tale` | oracolo F3en (`exit42-lit-catena36`; ≠ talec) |
| `make verifica-f3eo-tale` | oracolo F3eo (`exit42-sia-catena36-nome`; ≠ talec) |
| `make verifica-f3ep-tale` | oracolo F3ep (`exit42-due-sia-catena36-nome`; ≠ talec) |
| `make verifica-f3eq-tale` | oracolo F3eq (`exit42-tre-sia-catena36-nome`; ≠ talec) |
| `make verifica-f3er-tale` | oracolo F3er (`exit42-lit-catena37`; ≠ talec) |
| `make verifica-f3es-tale` | oracolo F3es (`exit42-sia-catena37-nome`; ≠ talec) |
| `make verifica-f3et-tale` | oracolo F3et (`exit42-due-sia-catena37-nome`; ≠ talec) |
| `make verifica-f3eu-tale` | oracolo F3eu (`exit42-tre-sia-catena37-nome`; ≠ talec) |
| `make verifica-f3ev-tale` | oracolo F3ev (`exit42-lit-catena38`; ≠ talec) |
| `make verifica-f3ew-tale` | oracolo F3ew (`exit42-sia-catena38-nome`; ≠ talec) |
| `make verifica-f3ex-tale` | oracolo F3ex (`exit42-due-sia-catena38-nome`; ≠ talec) |
| `make verifica-f3ey-tale` | oracolo F3ey (`exit42-tre-sia-catena38-nome`; ≠ talec) |
| `make verifica-f3ez-tale` | oracolo F3ez (`exit42-lit-catena39`; ≠ talec) |
| `make verifica-f3fa-tale` | oracolo F3fa (`exit42-sia-catena39-nome`; ≠ talec) |
| `make verifica-f3fb-tale` | oracolo F3fb (`exit42-due-sia-catena39-nome`; ≠ talec) |
| `make verifica-f3fc-tale` | oracolo F3fc (`exit42-tre-sia-catena39-nome`; ≠ talec) |
| `make verifica-f3fd-tale` | oracolo F3fd (`exit42-lit-catena40`; ≠ talec) |
| `make verifica-f3fe-tale` | oracolo F3fe (`exit42-sia-catena40-nome`; ≠ talec) |
| `make verifica-f3ff-tale` | oracolo F3ff (`exit42-due-sia-catena40-nome`; ≠ talec) |
| `make verifica-f3fg-tale` | oracolo F3fg (`exit42-tre-sia-catena40-nome`; ≠ talec) |
| `make verifica-f3fh-tale` | oracolo F3fh (`exit42-lit-catena41`; ≠ talec) |
| `make verifica-f3fi-tale` | oracolo F3fi (`exit42-sia-catena41-nome`; ≠ talec) |
| `make verifica-f3fj-tale` | oracolo F3fj (`exit42-due-sia-catena41-nome`; ≠ talec) |
| `make verifica-f3fk-tale` | oracolo F3fk (`exit42-tre-sia-catena41-nome`; ≠ talec) |
| `make verifica-f3fl-tale` | oracolo F3fl (`exit42-lit-catena42`; ≠ talec) |
| `make verifica-f3fm-tale` | oracolo F3fm (`exit42-sia-catena42-nome`; ≠ talec) |
| `make verifica-f3fn-tale` | oracolo F3fn (`exit42-due-sia-catena42-nome`; ≠ talec) |
| `make verifica-f3fo-tale` | oracolo F3fo (`exit42-tre-sia-catena42-nome`; ≠ talec) |
| `make verifica-f3fp-tale` | oracolo F3fp (`exit42-lit-catena43`; ≠ talec) |
| `make verifica-f3fq-tale` | oracolo F3fq (`exit42-sia-catena43-nome`; ≠ talec) |
| `make verifica-f3fr-tale` | oracolo F3fr (`exit42-due-sia-catena43-nome`; ≠ talec) |
| `make verifica-f3fs-tale` | oracolo F3fs (`exit42-tre-sia-catena43-nome`; ≠ talec) |
| `make verifica-f3ft-tale` | oracolo F3ft (`exit42-lit-catena44`; ≠ talec) |
| `make verifica-f3fu-tale` | oracolo F3fu (`exit42-sia-catena44-nome`; ≠ talec) |
| `make verifica-f3fv-tale` | oracolo F3fv (`exit42-due-sia-catena44-nome`; ≠ talec) |
| `make verifica-f3fw-tale` | oracolo F3fw (`exit42-tre-sia-catena44-nome`; ≠ talec) |
| `make verifica-f3fx-tale` | oracolo F3fx (`exit42-lit-catena45`; ≠ talec) |
| `make verifica-f3fy-tale` | oracolo F3fy (`exit42-sia-catena45-nome`; ≠ talec) |
| `make verifica-f3fz-tale` | oracolo F3fz (`exit42-due-sia-catena45-nome`; ≠ talec) |
| `make verifica-f3ga-tale` | oracolo F3ga (`exit42-tre-sia-catena45-nome`; ≠ talec) |
| `make verifica-f3gb-tale` | oracolo F3gb (`exit42-lit-catena46`; ≠ talec) |
| `make verifica-f3gc-tale` | oracolo F3gc (`exit42-sia-catena46-nome`; ≠ talec) |
| `make verifica-f3gd-tale` | oracolo F3gd (`exit42-due-sia-catena46-nome`; ≠ talec) |
| `make verifica-f3ge-tale` | oracolo F3ge (`exit42-tre-sia-catena46-nome`; ≠ talec) |
| `make verifica-f3gf-tale` | oracolo F3gf (`exit42-lit-catena47`; ≠ talec) |
| `make verifica-f3gg-tale` | oracolo F3gg (`exit42-sia-catena47-nome`; ≠ talec) |
| `make verifica-f3gh-tale` | oracolo F3gh (`exit42-due-sia-catena47-nome`; ≠ talec) |
| `make verifica-f3gi-tale` | oracolo F3gi (`exit42-tre-sia-catena47-nome`; ≠ talec) |
| `make verifica-f3gj-tale` | oracolo F3gj (`exit42-lit-catena48`; ≠ talec) |
| `make verifica-f3gk-tale` | oracolo F3gk (`exit42-sia-catena48-nome`; ≠ talec) |
| `make verifica-f3gl-tale` | oracolo F3gl (`exit42-due-sia-catena48-nome`; ≠ talec) |
| `make verifica-f3gm-tale` | oracolo F3gm (`exit42-tre-sia-catena48-nome`; ≠ talec) |
| `make verifica-f3gn-tale` | oracolo F3gn (`exit42-lit-catena49`; ≠ talec) |
| `make verifica-f3go-tale` | oracolo F3go (`exit42-sia-catena49-nome`; ≠ talec) |
| `make verifica-f3gp-tale` | oracolo F3gp (`exit42-due-sia-catena49-nome`; ≠ talec) |
| `make verifica-f3gq-tale` | oracolo F3gq (`exit42-tre-sia-catena49-nome`; ≠ talec) |
| `make verifica-f3gr-tale` | oracolo F3gr (`exit42-lit-catena50`; ≠ talec) |
| `make verifica-f3gs-tale` | oracolo F3gs (`exit42-sia-catena50-nome`; ≠ talec) |
| `make verifica-f3gt-tale` | oracolo F3gt (`exit42-due-sia-catena50-nome`; ≠ talec) |
| `make verifica-f3gu-tale` | oracolo F3gu (`exit42-tre-sia-catena50-nome`; ≠ talec) |
| `make verifica-f3gv-tale` | oracolo F3gv (`exit42-lit-catena51`; ≠ talec) |
| `make verifica-f3gw-tale` | oracolo F3gw (`exit42-sia-catena51-nome`; ≠ talec) |
| `make verifica-f3gx-tale` | oracolo F3gx (`exit42-due-sia-catena51-nome`; ≠ talec) |
| `make verifica-f3gy-tale` | oracolo F3gy (`exit42-tre-sia-catena51-nome`; ≠ talec) |
| `make verifica-f3gz-tale` | oracolo F3gz (`exit42-lit-catena52`; ≠ talec) |
| `make verifica-f3ha-tale` | oracolo F3ha (`exit42-sia-catena52-nome`; ≠ talec) |
| `make verifica-f3hb-tale` | oracolo F3hb (`exit42-due-sia-catena52-nome`; ≠ talec) |
| `make verifica-f3hc-tale` | oracolo F3hc (`exit42-tre-sia-catena52-nome`; ≠ talec) |
| `make verifica-f3hd-tale` | oracolo F3hd (`exit42-lit-catena53`; ≠ talec) |
| `make verifica-f3he-tale` | oracolo F3he (`exit42-sia-catena53-nome`; ≠ talec) |
| `make verifica-f3hf-tale` | oracolo F3hf (`exit42-due-sia-catena53-nome`; ≠ talec) |
| `make verifica-f3hg-tale` | oracolo F3hg (`exit42-tre-sia-catena53-nome`; ≠ talec) |
| `make verifica-f3hh-tale` | oracolo F3hh (`exit42-lit-catena54`; ≠ talec) |
| `make verifica-f3hi-tale` | oracolo F3hi (`exit42-sia-catena54-nome`; ≠ talec) |
| `make verifica-f3hj-tale` | oracolo F3hj (`exit42-due-sia-catena54-nome`; ≠ talec) |
| `make verifica-f3hk-tale` | oracolo F3hk (`exit42-tre-sia-catena54-nome`; ≠ talec) |
| `make verifica-f3hl-tale` | oracolo F3hl (`exit42-lit-catena55`; ≠ talec) |
| `make verifica-f3hm-tale` | oracolo F3hm (`exit42-sia-catena55-nome`; ≠ talec) |
| `make verifica-f3hn-tale` | oracolo F3hn (`exit42-due-sia-catena55-nome`; ≠ talec) |
| `make verifica-f3ho-tale` | oracolo F3ho (`exit42-tre-sia-catena55-nome`; ≠ talec) |
| `make verifica-f3hp-tale` | oracolo F3hp (`exit42-lit-catena56`; ≠ talec) |
| `make verifica-f3hq-tale` | oracolo F3hq (`exit42-sia-catena56-nome`; ≠ talec) |
| `make verifica-f3hr-tale` | oracolo F3hr (`exit42-due-sia-catena56-nome`; ≠ talec) |
| `make verifica-f3hs-tale` | oracolo F3hs (`exit42-tre-sia-catena56-nome`; ≠ talec) |
| `make verifica-f3ht-tale` | oracolo F3ht (`exit42-lit-catena57`; ≠ talec) |
| `make verifica-f3hu-tale` | oracolo F3hu (`exit42-sia-catena57-nome`; ≠ talec) |
| `make verifica-f3hv-tale` | oracolo F3hv (`exit42-due-sia-catena57-nome`; ≠ talec) |
| `make verifica-f3hw-tale` | oracolo F3hw (`exit42-tre-sia-catena57-nome`; ≠ talec) |
| `make verifica-f3hx-tale` | oracolo F3hx (`exit42-lit-catena58`; ≠ talec) |
| `make verifica-f3hy-tale` | oracolo F3hy (`exit42-sia-catena58-nome`; ≠ talec) |
| `make verifica-f3hz-tale` | oracolo F3hz (`exit42-due-sia-catena58-nome`; ≠ talec) |
| `make verifica-f3ia-tale` | oracolo F3ia (`exit42-tre-sia-catena58-nome`; ≠ talec) |
| `make verifica-f3ib-tale` | oracolo F3ib (`exit42-lit-catena59`; ≠ talec) |
| `make verifica-f3ic-tale` | oracolo F3ic (`exit42-sia-catena59-nome`; ≠ talec) |
| `make verifica-f3id-tale` | oracolo F3id (`exit42-due-sia-catena59-nome`; ≠ talec) |
| `make verifica-f3ie-tale` | oracolo F3ie (`exit42-tre-sia-catena59-nome`; ≠ talec) |
| `make verifica-f3if-tale` | oracolo F3if (`exit42-lit-catena60`; ≠ talec) |
| `make verifica-f3ig-tale` | oracolo F3ig (`exit42-sia-catena60-nome`; ≠ talec) |
| `make verifica-f3ih-tale` | oracolo F3ih (`exit42-due-sia-catena60-nome`; ≠ talec) |
| `make verifica-f3ii-tale` | oracolo F3ii (`exit42-tre-sia-catena60-nome`; ≠ talec) |
| `make verifica-f3ij-tale` | oracolo F3ij (`exit42-lit-catena61`; ≠ talec) |
| `make verifica-f3ik-tale` | oracolo F3ik (`exit42-sia-catena61-nome`; ≠ talec) |
| `make verifica-f3il-tale` | oracolo F3il (`exit42-due-sia-catena61-nome`; ≠ talec) |
| `make verifica-f3im-tale` | oracolo F3im (`exit42-tre-sia-catena61-nome`; ≠ talec) |
| `make verifica-f3in-tale` | oracolo F3in (`exit42-lit-catena62`; ≠ talec) |
| `make verifica-f3io-tale` | oracolo F3io (`exit42-sia-catena62-nome`; ≠ talec) |
| `make verifica-f3ip-tale` | oracolo F3ip (`exit42-due-sia-catena62-nome`; ≠ talec) |
| `make verifica-f3iq-tale` | oracolo F3iq (`exit42-tre-sia-catena62-nome`; ≠ talec) |
| `make verifica-f3ir-tale` | oracolo F3ir (`exit42-lit-catena63`; ≠ talec) |
| `make verifica-f3is-tale` | oracolo F3is (`exit42-sia-catena63-nome`; ≠ talec) |
| `make verifica-f3it-tale` | oracolo F3it (`exit42-due-sia-catena63-nome`; ≠ talec) |
| `make verifica-f3iu-tale` | oracolo F3iu (`exit42-tre-sia-catena63-nome`; ≠ talec) |
| `make verifica-f3iv-tale` | oracolo F3iv (`exit42-lit-catena64`; ≠ talec) |
| `make verifica-f3iw-tale` | oracolo F3iw (`exit42-sia-catena64-nome`; ≠ talec) |
| `make verifica-f3ix-tale` | oracolo F3ix (`exit42-due-sia-catena64-nome`; ≠ talec) |
| `make verifica-f3iy-tale` | oracolo F3iy (`exit42-tre-sia-catena64-nome`; ≠ talec) |
| `make verifica-f3iz-tale` | oracolo F3iz (`exit42-lit-catena65`; ≠ talec) |
| `make verifica-f3ja-tale` | oracolo F3ja (`exit42-sia-catena65-nome`; ≠ talec) |
| `make verifica-f3jb-tale` | oracolo F3jb (`exit42-due-sia-catena65-nome`; ≠ talec) |
| `make verifica-f3jc-tale` | oracolo F3jc (`exit42-tre-sia-catena65-nome`; ≠ talec) |
| `make verifica-f3jd-tale` | oracolo F3jd (`exit42-lit-catena66`; ≠ talec) |
| `make verifica-f3je-tale` | oracolo F3je (`exit42-sia-catena66-nome`; ≠ talec) |
| `make verifica-f3jf-tale` | oracolo F3jf (`exit42-due-sia-catena66-nome`; ≠ talec) |
| `make verifica-f3jg-tale` | oracolo F3jg (`exit42-tre-sia-catena66-nome`; ≠ talec) |
| `make verifica-f3jh-tale` | oracolo F3jh (`exit42-lit-catena67`; ≠ talec) |
| `make verifica-f3ji-tale` | oracolo F3ji (`exit42-sia-catena67-nome`; ≠ talec) |
| `make verifica-f3jj-tale` | oracolo F3jj (`exit42-due-sia-catena67-nome`; ≠ talec) |
| `make verifica-f3jk-tale` | oracolo F3jk (`exit42-tre-sia-catena67-nome`; ≠ talec) |
| `make verifica-f3jl-tale` | oracolo F3jl (`exit42-lit-catena68`; ≠ talec) |
| `make verifica-f3jm-tale` | oracolo F3jm (`exit42-sia-catena68-nome`; ≠ talec) |
| `make verifica-f3jn-tale` | oracolo F3jn (`exit42-due-sia-catena68-nome`; ≠ talec) |
| `make verifica-f3jo-tale` | oracolo F3jo (`exit42-tre-sia-catena68-nome`; ≠ talec) |
| `make verifica-f3jp-tale` | oracolo F3jp (`exit42-lit-catena69`; ≠ talec) |
| `make verifica-f3jq-tale` | oracolo F3jq (`exit42-sia-catena69-nome`; ≠ talec) |
| `make verifica-f3jr-tale` | oracolo F3jr (`exit42-due-sia-catena69-nome`; ≠ talec) |
| `make verifica-f3js-tale` | oracolo F3js (`exit42-tre-sia-catena69-nome`; ≠ talec) |
| `make verifica-f3jt-tale` | oracolo F3jt (`exit42-lit-catena70`; ≠ talec) |
| `make verifica-f3ju-tale` | oracolo F3ju (`exit42-sia-catena70-nome`; ≠ talec) |
| `make verifica-f3jv-tale` | oracolo F3jv (`exit42-due-sia-catena70-nome`; ≠ talec) |
| `make verifica-f3jw-tale` | oracolo F3jw (`exit42-tre-sia-catena70-nome`; ≠ talec) |
| `make verifica-f3jx-tale` | oracolo F3jx (`exit42-lit-catena71`; ≠ talec) |
| `make verifica-f3jy-tale` | oracolo F3jy (`exit42-sia-catena71-nome`; ≠ talec) |
| `make verifica-f3jz-tale` | oracolo F3jz (`exit42-due-sia-catena71-nome`; ≠ talec) |
| `make verifica-f3ka-tale` | oracolo F3ka (`exit42-tre-sia-catena71-nome`; ≠ talec) |
| `make verifica-f3kb-tale` | oracolo F3kb (`exit42-lit-catena72`; ≠ talec) |
| `make verifica-f3kc-tale` | oracolo F3kc (`exit42-sia-catena72-nome`; ≠ talec) |
| `make verifica-f3kd-tale` | oracolo F3kd (`exit42-due-sia-catena72-nome`; ≠ talec) |
| `make verifica-f3ke-tale` | oracolo F3ke (`exit42-tre-sia-catena72-nome`; ≠ talec) |
| `make verifica-f3kf-tale` | oracolo F3kf (`exit42-lit-catena73`; ≠ talec) |
| `make verifica-f3kg-tale` | oracolo F3kg (`exit42-sia-catena73-nome`; ≠ talec) |
| `make verifica-f3kh-tale` | oracolo F3kh (`exit42-due-sia-catena73-nome`; ≠ talec) |
| `make verifica-f3ki-tale` | oracolo F3ki (`exit42-tre-sia-catena73-nome`; ≠ talec) |
| `make verifica-f3kj-tale` | oracolo F3kj (`exit42-lit-catena74`; ≠ talec) |
| `make verifica-f3kk-tale` | oracolo F3kk (`exit42-sia-catena74-nome`; ≠ talec) |
| `make verifica-f3kl-tale` | oracolo F3kl (`exit42-due-sia-catena74-nome`; ≠ talec) |
| `make verifica-f3km-tale` | oracolo F3km (`exit42-tre-sia-catena74-nome`; ≠ talec) |
| `make seed-run-talec` / `-talo` | VM ≡ A64 / TALO canone |
| `make seed-run-taleld-strutturato` | VM algoritmo CRC ≡ macho (≠ C2) |
| `make prova-talec-e2e-vm` | VM A64+TALO+Mach-O + run 42 (solo seed-vm) |

Emissione: `seed-emit-strutturato.py` con
`--talec|--talec-talo|--abbassa-talec|--taleld-strutturato|--abbassa-taleld-strutturato|--write`.

**Residuo:** `taleld.seedbc` C2 flattened resta regressione (affiancato);
lower algoritmico completo (emit da AST, non canone pre-cotto) fuori scope.
Profilo-4 `TaleldExit42` via `Abbassa` ≡ strutturato (fixture).
Governo: [PNT-0015](../../../docs/normativa/proposte/PNT-0015-evoluzione-governo-pnt.md) Accettata;
`make talenorma` / `docs-check`.

## Comandi

```bash
make prova-talec-e2e-vm
make verifica-onda-f-host
make verifica-onda-f-vm
```
