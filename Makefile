# Makefile — target di supporto (nessun build compilatore finché manca prodotto TALE)
.PHONY: help docs-check agent-check talenorma exit42-ref verifica-vettori verifica-decode verifica-talo verifica-negativi verifica-seed verifica-onda-c verifica-onda-f-host verifica-onda-f-vm prova-taleas-exit42 prova-taleas-catalogo prova-taleld-exit42 prova-talec-exit42 prova-talec-catena-vm prova-talec-talo-catena-vm prova-talec-e2e-vm prova-exit42-run verifica-seedbc verifica-seed-lower verifica-seed-lower-prodotto verifica-seed-lower-talec verifica-seed-lower-taleld-strutturato verifica-seed-lower-hex-e2 verifica-abbassa-host verifica-exit42-tale verifica-f3a-tale verifica-f3b-tale verifica-f3c-tale verifica-f3d-tale verifica-f3e-tale verifica-f3f-tale verifica-f3g-tale verifica-f3h-tale verifica-f3i-tale verifica-f3j-tale verifica-f3k-tale verifica-f3l-tale verifica-f3m-tale verifica-f3n-tale verifica-f3o-tale verifica-f3p-tale verifica-f3q-tale verifica-f3r-tale verifica-f3s-tale verifica-f3t-tale verifica-f3u-tale verifica-f3v-tale verifica-f3w-tale verifica-f3x-tale verifica-f3y-tale verifica-f3z-tale verifica-f3aa-tale verifica-f3ab-tale verifica-f3ac-tale verifica-f3ad-tale verifica-f3ae-tale verifica-f3af-tale verifica-f3ag-tale verifica-f3ah-tale verifica-f3ai-tale verifica-f3aj-tale verifica-f3ak-tale verifica-f3al-tale verifica-f3am-tale verifica-f3an-tale verifica-f3ao-tale verifica-f3ap-tale verifica-f3aq-tale verifica-f3ar-tale verifica-f3as-tale verifica-f3at-tale verifica-f3au-tale verifica-f3av-tale verifica-f3aw-tale verifica-f3ax-tale verifica-f3ay-tale verifica-f3az-tale verifica-f3ba-tale verifica-f3bb-tale verifica-f3bc-tale verifica-f3bd-tale verifica-f3be-tale verifica-f3bf-tale verifica-f3bg-tale verifica-f3bh-tale verifica-f3bi-tale verifica-f3bj-tale verifica-f3bk-tale verifica-f3bl-tale verifica-f3bm-tale verifica-f3bn-tale verifica-f3bo-tale verifica-f3bp-tale verifica-f3bq-tale verifica-f3br-tale verifica-f3bs-tale verifica-f3bt-tale verifica-f3bu-tale verifica-f3bv-tale verifica-f3bw-tale verifica-f3bx-tale verifica-f3by-tale verifica-f3bz-tale verifica-f3ca-tale verifica-f3cb-tale verifica-f3cc-tale verifica-f3cd-tale verifica-f3ce-tale verifica-f3cf-tale verifica-f3cg-tale verifica-f3ch-tale verifica-f3ci-tale verifica-f3cj-tale verifica-f3ck-tale verifica-f3cl-tale verifica-f3cm-tale verifica-f3cn-tale verifica-f3co-tale verifica-f3cp-tale verifica-f3cq-tale verifica-f3cr-tale verifica-f3cs-tale verifica-f3ct-tale verifica-f3cu-tale verifica-f3cv-tale verifica-f3cw-tale verifica-f3cx-tale verifica-f3cy-tale verifica-f3cz-tale verifica-f3da-tale verifica-f3db-tale verifica-f3dc-tale verifica-f3dd-tale verifica-f3de-tale verifica-f3df-tale verifica-f3dg-tale verifica-f3dh-tale verifica-f3di-tale verifica-f3dj-tale verifica-f3dk-tale verifica-f3dl-tale verifica-f3dm-tale verifica-f3dn-tale verifica-f3do-tale verifica-f3dp-tale verifica-f3dq-tale verifica-f3dr-tale verifica-f3ds-tale verifica-f3dt-tale verifica-f3du-tale verifica-f3dv-tale verifica-f3dw-tale verifica-f3dx-tale verifica-f3dy-tale verifica-f3dz-tale verifica-f3ea-tale verifica-f3eb-tale verifica-f3ec-tale verifica-f3ed-tale verifica-f3ee-tale verifica-f3ef-tale verifica-f3eg-tale verifica-f3eh-tale verifica-f3ei-tale verifica-f3ej-tale verifica-f3ek-tale verifica-f3el-tale verifica-f3em-tale verifica-f3en-tale verifica-f3eo-tale verifica-f3ep-tale verifica-f3eq-tale verifica-f3er-tale verifica-f3es-tale verifica-f3et-tale verifica-f3eu-tale verifica-f3ev-tale verifica-f3ew-tale verifica-f3ex-tale verifica-f3ey-tale verifica-f3ez-tale verifica-f3fa-tale verifica-f3fb-tale verifica-f3fc-tale verifica-f3fd-tale verifica-f3fe-tale verifica-f3ff-tale verifica-f3fg-tale verifica-f3fh-tale verifica-f3fi-tale verifica-f3fj-tale verifica-f3fk-tale verifica-f3fl-tale verifica-f3fm-tale verifica-f3fn-tale verifica-f3fo-tale verifica-f3fp-tale verifica-f3fq-tale verifica-f3fr-tale verifica-f3fs-tale verifica-f3ft-tale verifica-f3fu-tale verifica-f3fv-tale verifica-f3fw-tale verifica-f3fx-tale verifica-f3fy-tale verifica-f3fz-tale verifica-f3ga-tale verifica-f3gb-tale verifica-f3gc-tale verifica-f3gd-tale verifica-f3ge-tale verifica-f3gf-tale verifica-f3gg-tale verifica-f3gh-tale verifica-f3gi-tale verifica-f3gj-tale verifica-f3gk-tale verifica-f3gl-tale verifica-f3gm-tale verifica-f3gn-tale verifica-f3go-tale verifica-f3gp-tale verifica-f3gq-tale verifica-f3gr-tale verifica-f3gs-tale verifica-f3gt-tale verifica-f3gu-tale verifica-f3gv-tale verifica-f3gw-tale verifica-f3gx-tale verifica-f3gy-tale verifica-f3gz-tale verifica-f3ha-tale verifica-f3hb-tale verifica-f3hc-tale verifica-f3hd-tale verifica-f3he-tale verifica-f3hf-tale verifica-f3hg-tale verifica-f3hh-tale verifica-f3hi-tale verifica-f3hj-tale verifica-f3hk-tale verifica-f3hl-tale verifica-f3hm-tale verifica-f3hn-tale verifica-f3ho-tale verifica-f3hp-tale verifica-f3hq-tale verifica-f3hr-tale verifica-f3hs-tale verifica-f3ht-tale verifica-f3hu-tale verifica-f3hv-tale verifica-f3hw-tale verifica-f3hx-tale verifica-f3hy-tale verifica-f3hz-tale verifica-f3ia-tale verifica-f3ib-tale verifica-f3ic-tale verifica-f3id-tale verifica-f3ie-tale verifica-f3if-tale verifica-f3ig-tale verifica-f3ih-tale verifica-f3ii-tale verifica-f3ij-tale verifica-f3ik-tale verifica-f3il-tale verifica-f3im-tale verifica-f3in-tale verifica-f3io-tale verifica-f3ip-tale verifica-f3iq-tale verifica-f3ir-tale verifica-f3is-tale verifica-f3it-tale verifica-f3iu-tale verifica-f3iv-tale verifica-f3iw-tale verifica-f3ix-tale verifica-f3iy-tale verifica-f3iz-tale verifica-f3ja-tale verifica-f3jb-tale verifica-f3jc-tale verifica-f3jd-tale verifica-f3je-tale verifica-f3jf-tale verifica-f3jg-tale verifica-f3jh-tale verifica-f3ji-tale verifica-f3jj-tale verifica-f3jk-tale verifica-f3jl-tale verifica-f3jm-tale verifica-f3jn-tale verifica-f3jo-tale verifica-f3jp-tale verifica-f3jq-tale verifica-f3jr-tale verifica-f3js-tale verifica-f3jt-tale verifica-f3ju-tale verifica-f3jv-tale verifica-f3jw-tale verifica-f3jx-tale verifica-f3jy-tale verifica-f3jz-tale verifica-f3ka-tale verifica-f3kb-tale verifica-f3kc-tale verifica-f3kd-tale verifica-f3ke-tale verifica-f3kf-tale verifica-f3kg-tale verifica-f3kh-tale verifica-f3ki-tale verifica-f3kj-tale verifica-f3kk-tale verifica-f3kl-tale verifica-f3km-tale verifica-talec-seedbc seed-run-taleas seed-run-taleld seed-run-taleld-strutturato seed-run-talec seed-run-talec-talo

# Contratto smoke ↔ seed-vm (C3b VMmacho; stile path fissi come writer-* in nucleo):
#   VM pre-firma:  src/bootstrap/nucleo/seed-vm.macho.pre.bin
#   Seedbc ingresso (NUL path in VM): /tmp/tale-seed-vm.seedbc
#   Uscita HALT (buffer Elenco[Byte]): /tmp/tale-seed-vm.out
#   Exit status processo VM: 0 su halt OK; ≠0 su trappola
# Host (questo target): stage seedbc → path fisso; firma ad hoc; esegue; cmp vs golden.
SEED_VM_PRE      := src/bootstrap/nucleo/seed-vm.macho.pre.bin
SEEDBC_TALEAS    := src/seed/taleas.seedbc.bin
SEEDBC_TALEC     := src/seed/talec.seedbc.bin
SEEDBC_TALEC_TALO := src/seed/talec-talo.seedbc.bin
SEEDBC_TALELD_STRUTT := src/seed/taleld-strutturato.seedbc.bin
GOLDEN_TALO      := docs/normativa/vettori/exit42.talo.bin
GOLDEN_A64       := docs/normativa/vettori/exit42.a64.txt
GOLDEN_MACHO     := docs/normativa/vettori/exit42.macho.pre.bin
SEED_VM_RUN      := build/seed-vm-run
SEED_VM_SEEDBC   := /tmp/tale-seed-vm.seedbc
SEED_VM_OUT      := /tmp/tale-seed-vm.out

help:
	@echo "Target disponibili:"
	@echo "  make docs-check        — valida documentazione (include talenorma)"
	@echo "  make talenorma         — coerenza PNT ↔ INDICE (PNT-0015 §5.5; ospite)"
	@echo "  make agent-check       — completezza ambiente agentic"
	@echo "  make verifica-vettori  — coerenza golden TALO/A64"
	@echo "  make verifica-decode   — encode↔decode A64 (catalogo / exit42)"
	@echo "  make verifica-talo     — validatore TALO v1 + corpus negativo (PNT-0002)"
	@echo "  make verifica-negativi — corpus negativo A64/TALO/Mach-O"
	@echo "  make verifica-seed     — lessico TALE-Seed nei .seed (non esegue Seed)"
	@echo "  make verifica-seedbc   — formato seedbc header/opcode (non esegue VM)"
	@echo "  make verifica-seed-lower — oracolo .seed→seedbc ≡ golden (D4; non taleas/taleld)"
	@echo "  make verifica-seed-lower-prodotto — abbassa@seed-vm ≡ taleas+taleld.seedbc (E4/E5; macOS arm64)"
	@echo "  make verifica-seed-lower-talec — abbassa-talec@seed-vm ≡ talec.seedbc (F2b-7; macOS arm64)"
	@echo "  make verifica-seed-lower-taleld-strutturato — fixture@seed-vm ≡ taleld-strutturato (F2b-11)"
	@echo "  make verifica-talec-seedbc — emit strutturato ≡ golden talec/talo/fixture (F2b-7…11)"
	@echo "  make verifica-seed-lower-hex-e2 — nuclei hex E2 intermedio (deprecato; macOS arm64)"
	@echo "  make verifica-abbassa-host — ponte host: Abbassa(taleas|taleld) ≡ golden (E3; NON prodotto)"
	@echo "  make verifica-exit42-tale — oracolo PNT-0016 exit42.tale + negativi (≠ talec)"
	@echo "  make verifica-f3a-tale — oracolo PNT-0017 exit42-sia + negativi (≠ talec)"
	@echo "  make verifica-f3b-tale — oracolo PNT-0018 exit42-due-sia + negativi (≠ talec)"
	@echo "  make verifica-f3c-tale — oracolo PNT-0019 exit42-piu + negativi (≠ talec)"
	@echo "  make verifica-f3d-tale — oracolo PNT-0020 exit42-meno + negativi (≠ talec)"
	@echo "  make verifica-f3e-tale — oracolo PNT-0021 exit42-per + negativi (≠ talec)"
	@echo "  make verifica-f3f-tale — oracolo PNT-0022 exit42-tre-sia + negativi (≠ talec)"
	@echo "  make verifica-f3g-tale — oracolo PNT-0023 exit42-tre-sia-piu + negativi (≠ talec)"
	@echo "  make verifica-f3h-tale — oracolo PNT-0024 exit42-sia-piu-lit + negativi (≠ talec)"
	@echo "  make verifica-f3i-tale — oracolo PNT-0025 exit42-due-sia-piu-lit + negativi (≠ talec)"
	@echo "  make verifica-f3j-tale — oracolo PNT-0026 exit42-tre-sia-piu-lit + negativi (≠ talec)"
	@echo "  make verifica-f3k-tale — oracolo PNT-0027 exit42-sia-catena + negativi (≠ talec)"
	@echo "  make verifica-f3l-tale — oracolo PNT-0028 exit42-due-sia-catena + negativi (≠ talec)"
	@echo "  make verifica-f3m-tale — oracolo PNT-0029 exit42-tre-sia-catena + negativi (≠ talec)"
	@echo "  make verifica-f3n-tale — oracolo PNT-0030 exit42-piu-lit + negativi (≠ talec)"
	@echo "  make verifica-f3o-tale — oracolo PNT-0031 exit42-lit-catena + negativi (≠ talec)"
	@echo "  make verifica-f3p-tale — oracolo PNT-0032 exit42-lit-catena4 + negativi (≠ talec)"
	@echo "  make verifica-f3q-tale — oracolo PNT-0033 exit42-lit-catena5 + negativi (≠ talec)"
	@echo "  make verifica-f3r-tale — oracolo PNT-0034 exit42-lit-catena6 + negativi (≠ talec)"
	@echo "  make verifica-f3s-tale — oracolo PNT-0035 exit42-sia-catena-nome + negativi (≠ talec)"
	@echo "  make verifica-f3t-tale — oracolo PNT-0036 exit42-due-sia-catena-nome + negativi (≠ talec)"
	@echo "  make verifica-f3u-tale — oracolo PNT-0037 exit42-tre-sia-catena-nome + negativi (≠ talec)"
	@echo "  make verifica-f3v-tale — oracolo PNT-0038 exit42-sia-catena5-nome + negativi (≠ talec)"
	@echo "  make verifica-f3w-tale — oracolo PNT-0039 exit42-due-sia-catena5-nome + negativi (≠ talec)"
	@echo "  make verifica-f3x-tale — oracolo PNT-0040 exit42-tre-sia-catena5-nome + negativi (≠ talec)"
	@echo "  make verifica-f3y-tale — oracolo PNT-0041 exit42-sia-catena6-nome + negativi (≠ talec)"
	@echo "  make verifica-f3z-tale — oracolo PNT-0042 exit42-due-sia-catena6-nome + negativi (≠ talec)"
	@echo "  make verifica-f3aa-tale — oracolo PNT-0043 exit42-tre-sia-catena6-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ab-tale — oracolo PNT-0044 exit42-lit-catena7 + negativi (≠ talec)"
	@echo "  make verifica-f3ac-tale — oracolo PNT-0045 exit42-sia-catena7-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ad-tale — oracolo PNT-0046 exit42-due-sia-catena7-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ae-tale — oracolo PNT-0047 exit42-tre-sia-catena7-nome + negativi (≠ talec)"
	@echo "  make verifica-f3af-tale — oracolo PNT-0048 exit42-lit-catena8 + negativi (≠ talec)"
	@echo "  make verifica-f3ag-tale — oracolo PNT-0049 exit42-sia-catena8-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ah-tale — oracolo PNT-0050 exit42-due-sia-catena8-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ai-tale — oracolo PNT-0051 exit42-tre-sia-catena8-nome + negativi (≠ talec)"
	@echo "  make verifica-f3aj-tale — oracolo PNT-0052 exit42-lit-catena9 + negativi (≠ talec)"
	@echo "  make verifica-f3ak-tale — oracolo PNT-0053 exit42-sia-catena9-nome + negativi (≠ talec)"
	@echo "  make verifica-f3al-tale — oracolo PNT-0054 exit42-due-sia-catena9-nome + negativi (≠ talec)"
	@echo "  make verifica-f3am-tale — oracolo PNT-0055 exit42-tre-sia-catena9-nome + negativi (≠ talec)"
	@echo "  make verifica-f3an-tale — oracolo PNT-0056 exit42-lit-catena10 + negativi (≠ talec)"
	@echo "  make verifica-f3ao-tale — oracolo PNT-0057 exit42-sia-catena10-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ap-tale — oracolo PNT-0058 exit42-due-sia-catena10-nome + negativi (≠ talec)"
	@echo "  make verifica-f3aq-tale — oracolo PNT-0059 exit42-tre-sia-catena10-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ar-tale — oracolo PNT-0060 exit42-lit-catena11 + negativi (≠ talec)"
	@echo "  make verifica-f3as-tale — oracolo PNT-0061 exit42-sia-catena11-nome + negativi (≠ talec)"
	@echo "  make verifica-f3at-tale — oracolo PNT-0062 exit42-due-sia-catena11-nome + negativi (≠ talec)"
	@echo "  make verifica-f3au-tale — oracolo PNT-0063 exit42-tre-sia-catena11-nome + negativi (≠ talec)"
	@echo "  make verifica-f3av-tale — oracolo PNT-0064 exit42-lit-catena12 + negativi (≠ talec)"
	@echo "  make verifica-f3aw-tale — oracolo PNT-0065 exit42-sia-catena12-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ax-tale — oracolo PNT-0066 exit42-due-sia-catena12-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ay-tale — oracolo PNT-0067 exit42-tre-sia-catena12-nome + negativi (≠ talec)"
	@echo "  make verifica-f3az-tale — oracolo PNT-0068 exit42-lit-catena13 + negativi (≠ talec)"
	@echo "  make verifica-f3ba-tale — oracolo PNT-0069 exit42-sia-catena13-nome + negativi (≠ talec)"
	@echo "  make verifica-f3bb-tale — oracolo PNT-0070 exit42-due-sia-catena13-nome + negativi (≠ talec)"
	@echo "  make verifica-f3bc-tale — oracolo PNT-0071 exit42-tre-sia-catena13-nome + negativi (≠ talec)"
	@echo "  make verifica-f3bd-tale — oracolo PNT-0072 exit42-lit-catena14 + negativi (≠ talec)"
	@echo "  make verifica-f3be-tale — oracolo PNT-0073 exit42-sia-catena14-nome + negativi (≠ talec)"
	@echo "  make verifica-f3bf-tale — oracolo PNT-0074 exit42-due-sia-catena14-nome + negativi (≠ talec)"
	@echo "  make verifica-f3bg-tale — oracolo PNT-0075 exit42-tre-sia-catena14-nome + negativi (≠ talec)"
	@echo "  make verifica-f3bh-tale — oracolo PNT-0076 exit42-lit-catena15 + negativi (≠ talec)"
	@echo "  make verifica-f3bi-tale — oracolo PNT-0077 exit42-sia-catena15-nome + negativi (≠ talec)"
	@echo "  make verifica-f3bj-tale — oracolo PNT-0078 exit42-due-sia-catena15-nome + negativi (≠ talec)"
	@echo "  make verifica-f3bk-tale — oracolo PNT-0079 exit42-tre-sia-catena15-nome + negativi (≠ talec)"
	@echo "  make verifica-f3bl-tale — oracolo PNT-0080 exit42-lit-catena16 + negativi (≠ talec)"
	@echo "  make verifica-f3bm-tale — oracolo PNT-0081 exit42-sia-catena16-nome + negativi (≠ talec)"
	@echo "  make verifica-f3bn-tale — oracolo PNT-0082 exit42-due-sia-catena16-nome + negativi (≠ talec)"
	@echo "  make verifica-f3bo-tale — oracolo PNT-0083 exit42-tre-sia-catena16-nome + negativi (≠ talec)"
	@echo "  make verifica-f3bp-tale — oracolo PNT-0084 exit42-lit-catena17 + negativi (≠ talec)"
	@echo "  make verifica-f3bq-tale — oracolo PNT-0085 exit42-sia-catena17-nome + negativi (≠ talec)"
	@echo "  make verifica-f3br-tale — oracolo PNT-0086 exit42-due-sia-catena17-nome + negativi (≠ talec)"
	@echo "  make verifica-f3bs-tale — oracolo PNT-0087 exit42-tre-sia-catena17-nome + negativi (≠ talec)"
	@echo "  make verifica-f3bt-tale — oracolo PNT-0088 exit42-lit-catena18 + negativi (≠ talec)"
	@echo "  make verifica-f3bu-tale — oracolo PNT-0089 exit42-sia-catena18-nome + negativi (≠ talec)"
	@echo "  make verifica-f3bv-tale — oracolo PNT-0090 exit42-due-sia-catena18-nome + negativi (≠ talec)"
	@echo "  make verifica-f3bw-tale — oracolo PNT-0091 exit42-tre-sia-catena18-nome + negativi (≠ talec)"
	@echo "  make verifica-f3bx-tale — oracolo PNT-0092 exit42-lit-catena19 + negativi (≠ talec)"
	@echo "  make verifica-f3by-tale — oracolo PNT-0093 exit42-sia-catena19-nome + negativi (≠ talec)"
	@echo "  make verifica-f3bz-tale — oracolo PNT-0094 exit42-due-sia-catena19-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ca-tale — oracolo PNT-0095 exit42-tre-sia-catena19-nome + negativi (≠ talec)"
	@echo "  make verifica-f3cb-tale — oracolo PNT-0096 exit42-lit-catena20 + negativi (≠ talec)"
	@echo "  make verifica-f3cc-tale — oracolo PNT-0097 exit42-sia-catena20-nome + negativi (≠ talec)"
	@echo "  make verifica-f3cd-tale — oracolo PNT-0098 exit42-due-sia-catena20-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ce-tale — oracolo PNT-0099 exit42-tre-sia-catena20-nome + negativi (≠ talec)"
	@echo "  make verifica-f3cf-tale — oracolo PNT-0100 exit42-lit-catena21 + negativi (≠ talec)"
	@echo "  make verifica-f3cg-tale — oracolo PNT-0101 exit42-sia-catena21-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ch-tale — oracolo PNT-0102 exit42-due-sia-catena21-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ci-tale — oracolo PNT-0103 exit42-tre-sia-catena21-nome + negativi (≠ talec)"
	@echo "  make verifica-f3cj-tale — oracolo PNT-0104 exit42-lit-catena22 + negativi (≠ talec)"
	@echo "  make verifica-f3ck-tale — oracolo PNT-0105 exit42-sia-catena22-nome + negativi (≠ talec)"
	@echo "  make verifica-f3cl-tale — oracolo PNT-0106 exit42-due-sia-catena22-nome + negativi (≠ talec)"
	@echo "  make verifica-f3cm-tale — oracolo PNT-0107 exit42-tre-sia-catena22-nome + negativi (≠ talec)"
	@echo "  make verifica-f3cn-tale — oracolo PNT-0108 exit42-lit-catena23 + negativi (≠ talec)"
	@echo "  make verifica-f3co-tale — oracolo PNT-0109 exit42-sia-catena23-nome + negativi (≠ talec)"
	@echo "  make verifica-f3cp-tale — oracolo PNT-0110 exit42-due-sia-catena23-nome + negativi (≠ talec)"
	@echo "  make verifica-f3cq-tale — oracolo PNT-0111 exit42-tre-sia-catena23-nome + negativi (≠ talec)"
	@echo "  make verifica-f3cr-tale — oracolo PNT-0112 exit42-lit-catena24 + negativi (≠ talec)"
	@echo "  make verifica-f3cs-tale — oracolo PNT-0113 exit42-sia-catena24-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ct-tale — oracolo PNT-0114 exit42-due-sia-catena24-nome + negativi (≠ talec)"
	@echo "  make verifica-f3cu-tale — oracolo PNT-0115 exit42-tre-sia-catena24-nome + negativi (≠ talec)"
	@echo "  make verifica-f3cv-tale — oracolo PNT-0116 exit42-lit-catena25 + negativi (≠ talec)"
	@echo "  make verifica-f3cw-tale — oracolo PNT-0117 exit42-sia-catena25-nome + negativi (≠ talec)"
	@echo "  make verifica-f3cx-tale — oracolo PNT-0118 exit42-due-sia-catena25-nome + negativi (≠ talec)"
	@echo "  make verifica-f3cy-tale — oracolo PNT-0119 exit42-tre-sia-catena25-nome + negativi (≠ talec)"
	@echo "  make verifica-f3cz-tale — oracolo PNT-0120 exit42-lit-catena26 + negativi (≠ talec)"
	@echo "  make verifica-f3da-tale — oracolo PNT-0121 exit42-sia-catena26-nome + negativi (≠ talec)"
	@echo "  make verifica-f3db-tale — oracolo PNT-0122 exit42-due-sia-catena26-nome + negativi (≠ talec)"
	@echo "  make verifica-f3dc-tale — oracolo PNT-0123 exit42-tre-sia-catena26-nome + negativi (≠ talec)"
	@echo "  make verifica-f3dd-tale — oracolo PNT-0124 exit42-lit-catena27 + negativi (≠ talec)"
	@echo "  make verifica-f3de-tale — oracolo PNT-0125 exit42-sia-catena27-nome + negativi (≠ talec)"
	@echo "  make verifica-f3df-tale — oracolo PNT-0126 exit42-due-sia-catena27-nome + negativi (≠ talec)"
	@echo "  make verifica-f3dg-tale — oracolo PNT-0127 exit42-tre-sia-catena27-nome + negativi (≠ talec)"
	@echo "  make verifica-f3dh-tale — oracolo PNT-0128 exit42-lit-catena28 + negativi (≠ talec)"
	@echo "  make verifica-f3di-tale — oracolo PNT-0129 exit42-sia-catena28-nome + negativi (≠ talec)"
	@echo "  make verifica-f3dj-tale — oracolo PNT-0130 exit42-due-sia-catena28-nome + negativi (≠ talec)"
	@echo "  make verifica-f3dk-tale — oracolo PNT-0131 exit42-tre-sia-catena28-nome + negativi (≠ talec)"
	@echo "  make verifica-f3dl-tale — oracolo PNT-0132 exit42-lit-catena29 + negativi (≠ talec)"
	@echo "  make verifica-f3dm-tale — oracolo PNT-0133 exit42-sia-catena29-nome + negativi (≠ talec)"
	@echo "  make verifica-f3dn-tale — oracolo PNT-0134 exit42-due-sia-catena29-nome + negativi (≠ talec)"
	@echo "  make verifica-f3do-tale — oracolo PNT-0135 exit42-tre-sia-catena29-nome + negativi (≠ talec)"
	@echo "  make verifica-f3dp-tale — oracolo PNT-0136 exit42-lit-catena30 + negativi (≠ talec)"
	@echo "  make verifica-f3dq-tale — oracolo PNT-0137 exit42-sia-catena30-nome + negativi (≠ talec)"
	@echo "  make verifica-f3dr-tale — oracolo PNT-0138 exit42-due-sia-catena30-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ds-tale — oracolo PNT-0139 exit42-tre-sia-catena30-nome + negativi (≠ talec)"
	@echo "  make verifica-f3dt-tale — oracolo PNT-0140 exit42-lit-catena31 + negativi (≠ talec)"
	@echo "  make verifica-f3du-tale — oracolo PNT-0141 exit42-sia-catena31-nome + negativi (≠ talec)"
	@echo "  make verifica-f3dv-tale — oracolo PNT-0142 exit42-due-sia-catena31-nome + negativi (≠ talec)"
	@echo "  make verifica-f3dw-tale — oracolo PNT-0143 exit42-tre-sia-catena31-nome + negativi (≠ talec)"
	@echo "  make verifica-f3dx-tale — oracolo PNT-0144 exit42-lit-catena32 + negativi (≠ talec)"
	@echo "  make verifica-f3dy-tale — oracolo PNT-0145 exit42-sia-catena32-nome + negativi (≠ talec)"
	@echo "  make verifica-f3dz-tale — oracolo PNT-0146 exit42-due-sia-catena32-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ea-tale — oracolo PNT-0147 exit42-tre-sia-catena32-nome + negativi (≠ talec)"
	@echo "  make verifica-f3eb-tale — oracolo PNT-0148 exit42-lit-catena33 + negativi (≠ talec)"
	@echo "  make verifica-f3ec-tale — oracolo PNT-0149 exit42-sia-catena33-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ed-tale — oracolo PNT-0150 exit42-due-sia-catena33-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ee-tale — oracolo PNT-0151 exit42-tre-sia-catena33-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ef-tale — oracolo PNT-0152 exit42-lit-catena34 + negativi (≠ talec)"
	@echo "  make verifica-f3eg-tale — oracolo PNT-0153 exit42-sia-catena34-nome + negativi (≠ talec)"
	@echo "  make verifica-f3eh-tale — oracolo PNT-0154 exit42-due-sia-catena34-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ei-tale — oracolo PNT-0155 exit42-tre-sia-catena34-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ej-tale — oracolo PNT-0156 exit42-lit-catena35 + negativi (≠ talec)"
	@echo "  make verifica-f3ek-tale — oracolo PNT-0157 exit42-sia-catena35-nome + negativi (≠ talec)"
	@echo "  make verifica-f3el-tale — oracolo PNT-0158 exit42-due-sia-catena35-nome + negativi (≠ talec)"
	@echo "  make verifica-f3em-tale — oracolo PNT-0159 exit42-tre-sia-catena35-nome + negativi (≠ talec)"
	@echo "  make verifica-f3en-tale — oracolo PNT-0160 exit42-lit-catena36 + negativi (≠ talec)"
	@echo "  make verifica-f3eo-tale — oracolo PNT-0161 exit42-sia-catena36-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ep-tale — oracolo PNT-0162 exit42-due-sia-catena36-nome + negativi (≠ talec)"
	@echo "  make verifica-f3eq-tale — oracolo PNT-0163 exit42-tre-sia-catena36-nome + negativi (≠ talec)"
	@echo "  make verifica-f3er-tale — oracolo PNT-0164 exit42-lit-catena37 + negativi (≠ talec)"
	@echo "  make verifica-f3es-tale — oracolo PNT-0165 exit42-sia-catena37-nome + negativi (≠ talec)"
	@echo "  make verifica-f3et-tale — oracolo PNT-0166 exit42-due-sia-catena37-nome + negativi (≠ talec)"
	@echo "  make verifica-f3eu-tale — oracolo PNT-0167 exit42-tre-sia-catena37-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ev-tale — oracolo PNT-0168 exit42-lit-catena38 + negativi (≠ talec)"
	@echo "  make verifica-f3ew-tale — oracolo PNT-0169 exit42-sia-catena38-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ex-tale — oracolo PNT-0170 exit42-due-sia-catena38-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ey-tale — oracolo PNT-0171 exit42-tre-sia-catena38-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ez-tale — oracolo PNT-0172 exit42-lit-catena39 + negativi (≠ talec)"
	@echo "  make verifica-f3fa-tale — oracolo PNT-0173 exit42-sia-catena39-nome + negativi (≠ talec)"
	@echo "  make verifica-f3fb-tale — oracolo PNT-0174 exit42-due-sia-catena39-nome + negativi (≠ talec)"
	@echo "  make verifica-f3fc-tale — oracolo PNT-0175 exit42-tre-sia-catena39-nome + negativi (≠ talec)"
	@echo "  make verifica-f3fd-tale — oracolo PNT-0176 exit42-lit-catena40 + negativi (≠ talec)"
	@echo "  make verifica-f3fe-tale — oracolo PNT-0177 exit42-sia-catena40-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ff-tale — oracolo PNT-0178 exit42-due-sia-catena40-nome + negativi (≠ talec)"
	@echo "  make verifica-f3fg-tale — oracolo PNT-0179 exit42-tre-sia-catena40-nome + negativi (≠ talec)"
	@echo "  make verifica-f3fh-tale — oracolo PNT-0180 exit42-lit-catena41 + negativi (≠ talec)"
	@echo "  make verifica-f3fi-tale — oracolo PNT-0181 exit42-sia-catena41-nome + negativi (≠ talec)"
	@echo "  make verifica-f3fj-tale — oracolo PNT-0182 exit42-due-sia-catena41-nome + negativi (≠ talec)"
	@echo "  make verifica-f3fk-tale — oracolo PNT-0183 exit42-tre-sia-catena41-nome + negativi (≠ talec)"
	@echo "  make verifica-f3fl-tale — oracolo PNT-0184 exit42-lit-catena42 + negativi (≠ talec)"
	@echo "  make verifica-f3fm-tale — oracolo PNT-0185 exit42-sia-catena42-nome + negativi (≠ talec)"
	@echo "  make verifica-f3fn-tale — oracolo PNT-0186 exit42-due-sia-catena42-nome + negativi (≠ talec)"
	@echo "  make verifica-f3fo-tale — oracolo PNT-0187 exit42-tre-sia-catena42-nome + negativi (≠ talec)"
	@echo "  make verifica-f3fp-tale — oracolo PNT-0188 exit42-lit-catena43 + negativi (≠ talec)"
	@echo "  make verifica-f3fq-tale — oracolo PNT-0189 exit42-sia-catena43-nome + negativi (≠ talec)"
	@echo "  make verifica-f3fr-tale — oracolo PNT-0190 exit42-due-sia-catena43-nome + negativi (≠ talec)"
	@echo "  make verifica-f3fs-tale — oracolo PNT-0191 exit42-tre-sia-catena43-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ft-tale — oracolo PNT-0192 exit42-lit-catena44 + negativi (≠ talec)"
	@echo "  make verifica-f3fu-tale — oracolo PNT-0193 exit42-sia-catena44-nome + negativi (≠ talec)"
	@echo "  make verifica-f3fv-tale — oracolo PNT-0194 exit42-due-sia-catena44-nome + negativi (≠ talec)"
	@echo "  make verifica-f3fw-tale — oracolo PNT-0195 exit42-tre-sia-catena44-nome + negativi (≠ talec)"
	@echo "  make verifica-f3fx-tale — oracolo PNT-0196 exit42-lit-catena45 + negativi (≠ talec)"
	@echo "  make verifica-f3fy-tale — oracolo PNT-0197 exit42-sia-catena45-nome + negativi (≠ talec)"
	@echo "  make verifica-f3fz-tale — oracolo PNT-0198 exit42-due-sia-catena45-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ga-tale — oracolo PNT-0199 exit42-tre-sia-catena45-nome + negativi (≠ talec)"
	@echo "  make verifica-f3gb-tale — oracolo PNT-0200 exit42-lit-catena46 + negativi (≠ talec)"
	@echo "  make verifica-f3gc-tale — oracolo PNT-0201 exit42-sia-catena46-nome + negativi (≠ talec)"
	@echo "  make verifica-f3gd-tale — oracolo PNT-0202 exit42-due-sia-catena46-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ge-tale — oracolo PNT-0203 exit42-tre-sia-catena46-nome + negativi (≠ talec)"
	@echo "  make verifica-f3gf-tale — oracolo PNT-0204 exit42-lit-catena47 + negativi (≠ talec)"
	@echo "  make verifica-f3gg-tale — oracolo PNT-0205 exit42-sia-catena47-nome + negativi (≠ talec)"
	@echo "  make verifica-f3gh-tale — oracolo PNT-0206 exit42-due-sia-catena47-nome + negativi (≠ talec)"
	@echo "  make verifica-f3gi-tale — oracolo PNT-0207 exit42-tre-sia-catena47-nome + negativi (≠ talec)"
	@echo "  make verifica-f3gj-tale — oracolo PNT-0208 exit42-lit-catena48 + negativi (≠ talec)"
	@echo "  make verifica-f3gk-tale — oracolo PNT-0209 exit42-sia-catena48-nome + negativi (≠ talec)"
	@echo "  make verifica-f3gl-tale — oracolo PNT-0210 exit42-due-sia-catena48-nome + negativi (≠ talec)"
	@echo "  make verifica-f3gm-tale — oracolo PNT-0211 exit42-tre-sia-catena48-nome + negativi (≠ talec)"
	@echo "  make verifica-f3gn-tale — oracolo PNT-0212 exit42-lit-catena49 + negativi (≠ talec)"
	@echo "  make verifica-f3go-tale — oracolo PNT-0213 exit42-sia-catena49-nome + negativi (≠ talec)"
	@echo "  make verifica-f3gp-tale — oracolo PNT-0214 exit42-due-sia-catena49-nome + negativi (≠ talec)"
	@echo "  make verifica-f3gq-tale — oracolo PNT-0215 exit42-tre-sia-catena49-nome + negativi (≠ talec)"
	@echo "  make verifica-f3gr-tale — oracolo PNT-0216 exit42-lit-catena50 + negativi (≠ talec)"
	@echo "  make verifica-f3gs-tale — oracolo PNT-0217 exit42-sia-catena50-nome + negativi (≠ talec)"
	@echo "  make verifica-f3gt-tale — oracolo PNT-0218 exit42-due-sia-catena50-nome + negativi (≠ talec)"
	@echo "  make verifica-f3gu-tale — oracolo PNT-0219 exit42-tre-sia-catena50-nome + negativi (≠ talec)"
	@echo "  make verifica-f3gv-tale — oracolo PNT-0220 exit42-lit-catena51 + negativi (≠ talec)"
	@echo "  make verifica-f3gw-tale — oracolo PNT-0221 exit42-sia-catena51-nome + negativi (≠ talec)"
	@echo "  make verifica-f3gx-tale — oracolo PNT-0222 exit42-due-sia-catena51-nome + negativi (≠ talec)"
	@echo "  make verifica-f3gy-tale — oracolo PNT-0223 exit42-tre-sia-catena51-nome + negativi (≠ talec)"
	@echo "  make verifica-f3gz-tale — oracolo PNT-0224 exit42-lit-catena52 + negativi (≠ talec)"
	@echo "  make verifica-f3ha-tale — oracolo PNT-0225 exit42-sia-catena52-nome + negativi (≠ talec)"
	@echo "  make verifica-f3hb-tale — oracolo PNT-0226 exit42-due-sia-catena52-nome + negativi (≠ talec)"
	@echo "  make verifica-f3hc-tale — oracolo PNT-0227 exit42-tre-sia-catena52-nome + negativi (≠ talec)"
	@echo "  make verifica-f3hd-tale — oracolo PNT-0228 exit42-lit-catena53 + negativi (≠ talec)"
	@echo "  make verifica-f3he-tale — oracolo PNT-0229 exit42-sia-catena53-nome + negativi (≠ talec)"
	@echo "  make verifica-f3hf-tale — oracolo PNT-0230 exit42-due-sia-catena53-nome + negativi (≠ talec)"
	@echo "  make verifica-f3hg-tale — oracolo PNT-0231 exit42-tre-sia-catena53-nome + negativi (≠ talec)"
	@echo "  make verifica-f3hh-tale — oracolo PNT-0232 exit42-lit-catena54 + negativi (≠ talec)"
	@echo "  make verifica-f3hi-tale — oracolo PNT-0233 exit42-sia-catena54-nome + negativi (≠ talec)"
	@echo "  make verifica-f3hj-tale — oracolo PNT-0234 exit42-due-sia-catena54-nome + negativi (≠ talec)"
	@echo "  make verifica-f3hk-tale — oracolo PNT-0235 exit42-tre-sia-catena54-nome + negativi (≠ talec)"
	@echo "  make verifica-f3hl-tale — oracolo PNT-0236 exit42-lit-catena55 + negativi (≠ talec)"
	@echo "  make verifica-f3hm-tale — oracolo PNT-0237 exit42-sia-catena55-nome + negativi (≠ talec)"
	@echo "  make verifica-f3hn-tale — oracolo PNT-0238 exit42-due-sia-catena55-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ho-tale — oracolo PNT-0239 exit42-tre-sia-catena55-nome + negativi (≠ talec)"
	@echo "  make verifica-f3hp-tale — oracolo PNT-0240 exit42-lit-catena56 + negativi (≠ talec)"
	@echo "  make verifica-f3hq-tale — oracolo PNT-0241 exit42-sia-catena56-nome + negativi (≠ talec)"
	@echo "  make verifica-f3hr-tale — oracolo PNT-0242 exit42-due-sia-catena56-nome + negativi (≠ talec)"
	@echo "  make verifica-f3hs-tale — oracolo PNT-0243 exit42-tre-sia-catena56-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ht-tale — oracolo PNT-0244 exit42-lit-catena57 + negativi (≠ talec)"
	@echo "  make verifica-f3hu-tale — oracolo PNT-0245 exit42-sia-catena57-nome + negativi (≠ talec)"
	@echo "  make verifica-f3hv-tale — oracolo PNT-0246 exit42-due-sia-catena57-nome + negativi (≠ talec)"
	@echo "  make verifica-f3hw-tale — oracolo PNT-0247 exit42-tre-sia-catena57-nome + negativi (≠ talec)"
	@echo "  make verifica-f3hx-tale — oracolo PNT-0248 exit42-lit-catena58 + negativi (≠ talec)"
	@echo "  make verifica-f3hy-tale — oracolo PNT-0249 exit42-sia-catena58-nome + negativi (≠ talec)"
	@echo "  make verifica-f3hz-tale — oracolo PNT-0250 exit42-due-sia-catena58-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ia-tale — oracolo PNT-0251 exit42-tre-sia-catena58-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ib-tale — oracolo PNT-0252 exit42-lit-catena59 + negativi (≠ talec)"
	@echo "  make verifica-f3ic-tale — oracolo PNT-0253 exit42-sia-catena59-nome + negativi (≠ talec)"
	@echo "  make verifica-f3id-tale — oracolo PNT-0254 exit42-due-sia-catena59-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ie-tale — oracolo PNT-0255 exit42-tre-sia-catena59-nome + negativi (≠ talec)"
	@echo "  make verifica-f3if-tale — oracolo PNT-0256 exit42-lit-catena60 + negativi (≠ talec)"
	@echo "  make verifica-f3ig-tale — oracolo PNT-0257 exit42-sia-catena60-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ih-tale — oracolo PNT-0258 exit42-due-sia-catena60-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ii-tale — oracolo PNT-0259 exit42-tre-sia-catena60-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ij-tale — oracolo PNT-0260 exit42-lit-catena61 + negativi (≠ talec)"
	@echo "  make verifica-f3ik-tale — oracolo PNT-0261 exit42-sia-catena61-nome + negativi (≠ talec)"
	@echo "  make verifica-f3il-tale — oracolo PNT-0262 exit42-due-sia-catena61-nome + negativi (≠ talec)"
	@echo "  make verifica-f3im-tale — oracolo PNT-0263 exit42-tre-sia-catena61-nome + negativi (≠ talec)"
	@echo "  make verifica-f3in-tale — oracolo PNT-0264 exit42-lit-catena62 + negativi (≠ talec)"
	@echo "  make verifica-f3io-tale — oracolo PNT-0265 exit42-sia-catena62-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ip-tale — oracolo PNT-0266 exit42-due-sia-catena62-nome + negativi (≠ talec)"
	@echo "  make verifica-f3iq-tale — oracolo PNT-0267 exit42-tre-sia-catena62-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ir-tale — oracolo PNT-0268 exit42-lit-catena63 + negativi (≠ talec)"
	@echo "  make verifica-f3is-tale — oracolo PNT-0269 exit42-sia-catena63-nome + negativi (≠ talec)"
	@echo "  make verifica-f3it-tale — oracolo PNT-0270 exit42-due-sia-catena63-nome + negativi (≠ talec)"
	@echo "  make verifica-f3iu-tale — oracolo PNT-0271 exit42-tre-sia-catena63-nome + negativi (≠ talec)"
	@echo "  make verifica-f3iv-tale — oracolo PNT-0272 exit42-lit-catena64 + negativi (≠ talec)"
	@echo "  make verifica-f3iw-tale — oracolo PNT-0273 exit42-sia-catena64-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ix-tale — oracolo PNT-0274 exit42-due-sia-catena64-nome + negativi (≠ talec)"
	@echo "  make verifica-f3iy-tale — oracolo PNT-0275 exit42-tre-sia-catena64-nome + negativi (≠ talec)"
	@echo "  make verifica-f3iz-tale — oracolo PNT-0276 exit42-lit-catena65 + negativi (≠ talec)"
	@echo "  make verifica-f3ja-tale — oracolo PNT-0277 exit42-sia-catena65-nome + negativi (≠ talec)"
	@echo "  make verifica-f3jb-tale — oracolo PNT-0278 exit42-due-sia-catena65-nome + negativi (≠ talec)"
	@echo "  make verifica-f3jc-tale — oracolo PNT-0279 exit42-tre-sia-catena65-nome + negativi (≠ talec)"
	@echo "  make verifica-f3jd-tale — oracolo PNT-0280 exit42-lit-catena66 + negativi (≠ talec)"
	@echo "  make verifica-f3je-tale — oracolo PNT-0281 exit42-sia-catena66-nome + negativi (≠ talec)"
	@echo "  make verifica-f3jf-tale — oracolo PNT-0282 exit42-due-sia-catena66-nome + negativi (≠ talec)"
	@echo "  make verifica-f3jg-tale — oracolo PNT-0283 exit42-tre-sia-catena66-nome + negativi (≠ talec)"
	@echo "  make verifica-f3jh-tale — oracolo PNT-0284 exit42-lit-catena67 + negativi (≠ talec)"
	@echo "  make verifica-f3ji-tale — oracolo PNT-0285 exit42-sia-catena67-nome + negativi (≠ talec)"
	@echo "  make verifica-f3jj-tale — oracolo PNT-0286 exit42-due-sia-catena67-nome + negativi (≠ talec)"
	@echo "  make verifica-f3jk-tale — oracolo PNT-0287 exit42-tre-sia-catena67-nome + negativi (≠ talec)"
	@echo "  make verifica-f3jl-tale — oracolo PNT-0288 exit42-lit-catena68 + negativi (≠ talec)"
	@echo "  make verifica-f3jm-tale — oracolo PNT-0289 exit42-sia-catena68-nome + negativi (≠ talec)"
	@echo "  make verifica-f3jn-tale — oracolo PNT-0290 exit42-due-sia-catena68-nome + negativi (≠ talec)"
	@echo "  make verifica-f3jo-tale — oracolo PNT-0291 exit42-tre-sia-catena68-nome + negativi (≠ talec)"
	@echo "  make verifica-f3jp-tale — oracolo PNT-0292 exit42-lit-catena69 + negativi (≠ talec)"
	@echo "  make verifica-f3jq-tale — oracolo PNT-0293 exit42-sia-catena69-nome + negativi (≠ talec)"
	@echo "  make verifica-f3jr-tale — oracolo PNT-0294 exit42-due-sia-catena69-nome + negativi (≠ talec)"
	@echo "  make verifica-f3js-tale — oracolo PNT-0295 exit42-tre-sia-catena69-nome + negativi (≠ talec)"
	@echo "  make verifica-f3jt-tale — oracolo PNT-0296 exit42-lit-catena70 + negativi (≠ talec)"
	@echo "  make verifica-f3ju-tale — oracolo PNT-0297 exit42-sia-catena70-nome + negativi (≠ talec)"
	@echo "  make verifica-f3jv-tale — oracolo PNT-0298 exit42-due-sia-catena70-nome + negativi (≠ talec)"
	@echo "  make verifica-f3jw-tale — oracolo PNT-0299 exit42-tre-sia-catena70-nome + negativi (≠ talec)"
	@echo "  make verifica-f3jx-tale — oracolo PNT-0300 exit42-lit-catena71 + negativi (≠ talec)"
	@echo "  make verifica-f3jy-tale — oracolo PNT-0301 exit42-sia-catena71-nome + negativi (≠ talec)"
	@echo "  make verifica-f3jz-tale — oracolo PNT-0302 exit42-due-sia-catena71-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ka-tale — oracolo PNT-0303 exit42-tre-sia-catena71-nome + negativi (≠ talec)"
	@echo "  make verifica-f3kb-tale — oracolo PNT-0304 exit42-lit-catena72 + negativi (≠ talec)"
	@echo "  make verifica-f3kc-tale — oracolo PNT-0305 exit42-sia-catena72-nome + negativi (≠ talec)"
	@echo "  make verifica-f3kd-tale — oracolo PNT-0306 exit42-due-sia-catena72-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ke-tale — oracolo PNT-0307 exit42-tre-sia-catena72-nome + negativi (≠ talec)"
	@echo "  make verifica-f3kf-tale — oracolo PNT-0308 exit42-lit-catena73 + negativi (≠ talec)"
	@echo "  make verifica-f3kg-tale — oracolo PNT-0309 exit42-sia-catena73-nome + negativi (≠ talec)"
	@echo "  make verifica-f3kh-tale — oracolo PNT-0310 exit42-due-sia-catena73-nome + negativi (≠ talec)"
	@echo "  make verifica-f3ki-tale — oracolo PNT-0311 exit42-tre-sia-catena73-nome + negativi (≠ talec)"
	@echo "  make verifica-f3kj-tale — oracolo PNT-0312 exit42-lit-catena74 + negativi (≠ talec)"
	@echo "  make verifica-f3kk-tale — oracolo PNT-0313 exit42-sia-catena74-nome + negativi (≠ talec)"
	@echo "  make verifica-f3kl-tale — oracolo PNT-0314 exit42-due-sia-catena74-nome + negativi (≠ talec)"
	@echo "  make verifica-f3km-tale — oracolo PNT-0315 exit42-tre-sia-catena74-nome + negativi (≠ talec)"
	@echo "  make verifica-onda-c   — esegue Seed exit42 vs golden (oracolo; non taleas/taleld)"
	@echo "  make verifica-onda-f-host — F2b/F3 host: oracoli tale + talec emit + prova-talec"
	@echo "  make verifica-onda-f-vm — F2b VM (macOS arm64): seed-run-* + lower fixture + e2e"
	@echo "  make seed-run-taleas   — VM + taleas.seedbc → cmp exit42.talo.bin (macOS arm64)"
	@echo "  make seed-run-talec    — VM + talec.seedbc → cmp exit42.a64.txt (F2b-1; macOS arm64)"
	@echo "  make seed-run-talec-talo — VM + talec-talo.seedbc → cmp exit42.talo.bin (F2b-6)"
	@echo "  make seed-run-taleld   — VM + taleld.seedbc C2 → cmp macho pre + run 42 (macOS arm64)"
	@echo "  make seed-run-taleld-strutturato — VM + TaleldExit42 strutturato ≡ macho (F2b-9)"
	@echo "  make prova-taleas-exit42 — ramo taleas → exit42.talo.bin (oracolo)"
	@echo "  make prova-talec-exit42  — F2b: talec.seed .tale→A64→TALO→Mach-O (oracolo; ≠ VM)"
	@echo "  make prova-talec-catena-vm — F2b-3: VM talec → host taleas/taleld ≡ golden"
	@echo "  make prova-talec-talo-catena-vm — F2b-6: VM TalecTalo → host Taleld ≡ macho"
	@echo "  make prova-talec-e2e-vm — F2b-10: VM talec+talo+taleld-strutturato + run 42"
	@echo "  make prova-taleas-catalogo — encode MOVK/RET/MOVZ-P3 in taleas.seed (Slice 3; oracolo)"
	@echo "  make prova-taleld-exit42 — Taleld Seed su TALO golden ≡ Mach-O pre (Binario F)"
	@echo "  make prova-exit42-run  — firma ad hoc + run su Mach-O pre (golden/Seed; macOS arm64)"
	@echo "  make exit42-ref        — oracolo Mach-O genera+firma+run exit 42 (macOS arm64)"
	@echo "  make help              — mostra questo messaggio"

docs-check:
	@chmod +x strumenti/valida-docs.sh
	./strumenti/valida-docs.sh
	@if find src prove -type f \( -name '*.c' -o -name '*.h' -o -name '*.cpp' -o -name '*.rs' -o -name '*.zig' \) 2>/dev/null | grep -q .; then \
		echo "FAIL: sorgenti ospite sotto src/ o prove/ (vietati — PNT-0005)"; \
		find src prove -type f \( -name '*.c' -o -name '*.h' -o -name '*.cpp' -o -name '*.rs' -o -name '*.zig' \) 2>/dev/null; \
		exit 1; \
	fi
	@echo "OK  nessun sorgente ospite C/Zig/Rust sotto src/ o prove/"

talenorma:
	@chmod +x strumenti/talenorma.py
	python3 strumenti/talenorma.py

agent-check:
	@chmod +x strumenti/agent-check.sh
	./strumenti/agent-check.sh

verifica-vettori:
	@chmod +x strumenti/verifica-vettori.py
	python3 strumenti/verifica-vettori.py

verifica-decode:
	@chmod +x strumenti/verifica-decode.py
	python3 strumenti/verifica-decode.py

verifica-talo:
	@chmod +x strumenti/verifica-talo.py
	python3 strumenti/verifica-talo.py

verifica-negativi:
	@chmod +x strumenti/verifica-negativi.py
	python3 strumenti/verifica-negativi.py

# PNT-0016: oracolo sottoinsieme TALE F2 (≠ talec prodotto; PNT-0005).
verifica-exit42-tale:
	@chmod +x strumenti/verifica-exit42-tale.py
	python3 strumenti/verifica-exit42-tale.py

# F3-1: oracolo documentale PNT-0017 Bozza (≠ talec; Bozza ≠ canone).
verifica-f3a-tale:
	@chmod +x strumenti/verifica-f3a-tale.py
	python3 strumenti/verifica-f3a-tale.py

verifica-f3b-tale:
	@chmod +x strumenti/verifica-f3b-tale.py
	python3 strumenti/verifica-f3b-tale.py

verifica-f3c-tale:
	@chmod +x strumenti/verifica-f3c-tale.py
	python3 strumenti/verifica-f3c-tale.py

verifica-f3d-tale:
	@chmod +x strumenti/verifica-f3d-tale.py
	python3 strumenti/verifica-f3d-tale.py

verifica-f3e-tale:
	@chmod +x strumenti/verifica-f3e-tale.py
	python3 strumenti/verifica-f3e-tale.py

verifica-f3f-tale:
	@chmod +x strumenti/verifica-f3f-tale.py
	python3 strumenti/verifica-f3f-tale.py

verifica-f3g-tale:
	@chmod +x strumenti/verifica-f3g-tale.py
	python3 strumenti/verifica-f3g-tale.py

verifica-f3h-tale:
	@chmod +x strumenti/verifica-f3h-tale.py
	python3 strumenti/verifica-f3h-tale.py

verifica-f3i-tale:
	@chmod +x strumenti/verifica-f3i-tale.py
	python3 strumenti/verifica-f3i-tale.py

verifica-f3j-tale:
	@chmod +x strumenti/verifica-f3j-tale.py
	python3 strumenti/verifica-f3j-tale.py

verifica-f3k-tale:
	@chmod +x strumenti/verifica-f3k-tale.py
	python3 strumenti/verifica-f3k-tale.py

verifica-f3l-tale:
	@chmod +x strumenti/verifica-f3l-tale.py
	python3 strumenti/verifica-f3l-tale.py

verifica-f3m-tale:
	@chmod +x strumenti/verifica-f3m-tale.py
	python3 strumenti/verifica-f3m-tale.py

verifica-f3n-tale:
	@chmod +x strumenti/verifica-f3n-tale.py
	python3 strumenti/verifica-f3n-tale.py

verifica-f3o-tale:
	@chmod +x strumenti/verifica-f3o-tale.py
	python3 strumenti/verifica-f3o-tale.py

verifica-f3p-tale:
	@chmod +x strumenti/verifica-f3p-tale.py
	python3 strumenti/verifica-f3p-tale.py

verifica-f3q-tale:
	@chmod +x strumenti/verifica-f3q-tale.py
	python3 strumenti/verifica-f3q-tale.py

verifica-f3r-tale:
	@chmod +x strumenti/verifica-f3r-tale.py
	python3 strumenti/verifica-f3r-tale.py

verifica-f3s-tale:
	@chmod +x strumenti/verifica-f3s-tale.py
	python3 strumenti/verifica-f3s-tale.py

verifica-f3t-tale:
	@chmod +x strumenti/verifica-f3t-tale.py
	python3 strumenti/verifica-f3t-tale.py

verifica-f3u-tale:
	@chmod +x strumenti/verifica-f3u-tale.py
	python3 strumenti/verifica-f3u-tale.py

verifica-f3v-tale:
	@chmod +x strumenti/verifica-f3v-tale.py
	python3 strumenti/verifica-f3v-tale.py

verifica-f3w-tale:
	@chmod +x strumenti/verifica-f3w-tale.py
	python3 strumenti/verifica-f3w-tale.py

verifica-f3x-tale:
	@chmod +x strumenti/verifica-f3x-tale.py
	python3 strumenti/verifica-f3x-tale.py

verifica-f3y-tale:
	@chmod +x strumenti/verifica-f3y-tale.py
	python3 strumenti/verifica-f3y-tale.py

verifica-f3z-tale:
	@chmod +x strumenti/verifica-f3z-tale.py
	python3 strumenti/verifica-f3z-tale.py

verifica-f3aa-tale:
	@chmod +x strumenti/verifica-f3aa-tale.py
	python3 strumenti/verifica-f3aa-tale.py

verifica-f3ab-tale:
	@chmod +x strumenti/verifica-f3ab-tale.py
	python3 strumenti/verifica-f3ab-tale.py

verifica-f3ac-tale:
	@chmod +x strumenti/verifica-f3ac-tale.py
	python3 strumenti/verifica-f3ac-tale.py

verifica-f3ad-tale:
	@chmod +x strumenti/verifica-f3ad-tale.py
	python3 strumenti/verifica-f3ad-tale.py

verifica-f3ae-tale:
	@chmod +x strumenti/verifica-f3ae-tale.py
	python3 strumenti/verifica-f3ae-tale.py

verifica-f3af-tale:
	@chmod +x strumenti/verifica-f3af-tale.py
	python3 strumenti/verifica-f3af-tale.py

verifica-f3ag-tale:
	@chmod +x strumenti/verifica-f3ag-tale.py
	python3 strumenti/verifica-f3ag-tale.py

verifica-f3ah-tale:
	@chmod +x strumenti/verifica-f3ah-tale.py
	python3 strumenti/verifica-f3ah-tale.py

verifica-f3ai-tale:
	@chmod +x strumenti/verifica-f3ai-tale.py
	python3 strumenti/verifica-f3ai-tale.py

verifica-f3aj-tale:
	@chmod +x strumenti/verifica-f3aj-tale.py
	python3 strumenti/verifica-f3aj-tale.py

verifica-f3ak-tale:
	@chmod +x strumenti/verifica-f3ak-tale.py
	python3 strumenti/verifica-f3ak-tale.py

verifica-f3al-tale:
	@chmod +x strumenti/verifica-f3al-tale.py
	python3 strumenti/verifica-f3al-tale.py

verifica-f3am-tale:
	@chmod +x strumenti/verifica-f3am-tale.py
	python3 strumenti/verifica-f3am-tale.py

verifica-f3an-tale:
	@chmod +x strumenti/verifica-f3an-tale.py
	python3 strumenti/verifica-f3an-tale.py

verifica-f3ao-tale:
	@chmod +x strumenti/verifica-f3ao-tale.py
	python3 strumenti/verifica-f3ao-tale.py

verifica-f3ap-tale:
	@chmod +x strumenti/verifica-f3ap-tale.py
	python3 strumenti/verifica-f3ap-tale.py

verifica-f3aq-tale:
	@chmod +x strumenti/verifica-f3aq-tale.py
	python3 strumenti/verifica-f3aq-tale.py

verifica-f3ar-tale:
	@chmod +x strumenti/verifica-f3ar-tale.py
	python3 strumenti/verifica-f3ar-tale.py

verifica-f3as-tale:
	@chmod +x strumenti/verifica-f3as-tale.py
	python3 strumenti/verifica-f3as-tale.py

verifica-f3at-tale:
	@chmod +x strumenti/verifica-f3at-tale.py
	python3 strumenti/verifica-f3at-tale.py

verifica-f3au-tale:
	@chmod +x strumenti/verifica-f3au-tale.py
	python3 strumenti/verifica-f3au-tale.py

verifica-f3av-tale:
	@chmod +x strumenti/verifica-f3av-tale.py
	python3 strumenti/verifica-f3av-tale.py

verifica-f3aw-tale:
	@chmod +x strumenti/verifica-f3aw-tale.py
	python3 strumenti/verifica-f3aw-tale.py

verifica-f3ax-tale:
	@chmod +x strumenti/verifica-f3ax-tale.py
	python3 strumenti/verifica-f3ax-tale.py

verifica-f3ay-tale:
	@chmod +x strumenti/verifica-f3ay-tale.py
	python3 strumenti/verifica-f3ay-tale.py

verifica-f3az-tale:
	@chmod +x strumenti/verifica-f3az-tale.py
	python3 strumenti/verifica-f3az-tale.py

verifica-f3ba-tale:
	@chmod +x strumenti/verifica-f3ba-tale.py
	python3 strumenti/verifica-f3ba-tale.py

verifica-f3bb-tale:
	@chmod +x strumenti/verifica-f3bb-tale.py
	python3 strumenti/verifica-f3bb-tale.py

verifica-f3bc-tale:
	@chmod +x strumenti/verifica-f3bc-tale.py
	python3 strumenti/verifica-f3bc-tale.py

verifica-f3bd-tale:
	@chmod +x strumenti/verifica-f3bd-tale.py
	python3 strumenti/verifica-f3bd-tale.py

verifica-f3be-tale:
	@chmod +x strumenti/verifica-f3be-tale.py
	python3 strumenti/verifica-f3be-tale.py

verifica-f3bf-tale:
	@chmod +x strumenti/verifica-f3bf-tale.py
	python3 strumenti/verifica-f3bf-tale.py

verifica-f3bg-tale:
	@chmod +x strumenti/verifica-f3bg-tale.py
	python3 strumenti/verifica-f3bg-tale.py

verifica-f3bh-tale:
	@chmod +x strumenti/verifica-f3bh-tale.py
	python3 strumenti/verifica-f3bh-tale.py

verifica-f3bi-tale:
	@chmod +x strumenti/verifica-f3bi-tale.py
	python3 strumenti/verifica-f3bi-tale.py

verifica-f3bj-tale:
	@chmod +x strumenti/verifica-f3bj-tale.py
	python3 strumenti/verifica-f3bj-tale.py

verifica-f3bk-tale:
	@chmod +x strumenti/verifica-f3bk-tale.py
	python3 strumenti/verifica-f3bk-tale.py

verifica-f3bl-tale:
	@chmod +x strumenti/verifica-f3bl-tale.py
	python3 strumenti/verifica-f3bl-tale.py

verifica-f3bm-tale:
	@chmod +x strumenti/verifica-f3bm-tale.py
	python3 strumenti/verifica-f3bm-tale.py

verifica-f3bn-tale:
	@chmod +x strumenti/verifica-f3bn-tale.py
	python3 strumenti/verifica-f3bn-tale.py

verifica-f3bo-tale:
	@chmod +x strumenti/verifica-f3bo-tale.py
	python3 strumenti/verifica-f3bo-tale.py

verifica-f3bp-tale:
	@chmod +x strumenti/verifica-f3bp-tale.py
	python3 strumenti/verifica-f3bp-tale.py

verifica-f3bq-tale:
	@chmod +x strumenti/verifica-f3bq-tale.py
	python3 strumenti/verifica-f3bq-tale.py

verifica-f3br-tale:
	@chmod +x strumenti/verifica-f3br-tale.py
	python3 strumenti/verifica-f3br-tale.py

verifica-f3bs-tale:
	@chmod +x strumenti/verifica-f3bs-tale.py
	python3 strumenti/verifica-f3bs-tale.py

verifica-f3bt-tale:
	@chmod +x strumenti/verifica-f3bt-tale.py
	python3 strumenti/verifica-f3bt-tale.py

verifica-f3bu-tale:
	@chmod +x strumenti/verifica-f3bu-tale.py
	python3 strumenti/verifica-f3bu-tale.py

verifica-f3bv-tale:
	@chmod +x strumenti/verifica-f3bv-tale.py
	python3 strumenti/verifica-f3bv-tale.py

verifica-f3bw-tale:
	@chmod +x strumenti/verifica-f3bw-tale.py
	python3 strumenti/verifica-f3bw-tale.py

verifica-f3bx-tale:
	@chmod +x strumenti/verifica-f3bx-tale.py
	python3 strumenti/verifica-f3bx-tale.py

verifica-f3by-tale:
	@chmod +x strumenti/verifica-f3by-tale.py
	python3 strumenti/verifica-f3by-tale.py

verifica-f3bz-tale:
	@chmod +x strumenti/verifica-f3bz-tale.py
	python3 strumenti/verifica-f3bz-tale.py

verifica-f3ca-tale:
	@chmod +x strumenti/verifica-f3ca-tale.py
	python3 strumenti/verifica-f3ca-tale.py

verifica-f3cb-tale:
	@chmod +x strumenti/verifica-f3cb-tale.py
	python3 strumenti/verifica-f3cb-tale.py

verifica-f3cc-tale:
	@chmod +x strumenti/verifica-f3cc-tale.py
	python3 strumenti/verifica-f3cc-tale.py

verifica-f3cd-tale:
	@chmod +x strumenti/verifica-f3cd-tale.py
	python3 strumenti/verifica-f3cd-tale.py

verifica-f3ce-tale:
	@chmod +x strumenti/verifica-f3ce-tale.py
	python3 strumenti/verifica-f3ce-tale.py

verifica-f3cf-tale:
	@chmod +x strumenti/verifica-f3cf-tale.py
	python3 strumenti/verifica-f3cf-tale.py

verifica-f3cg-tale:
	@chmod +x strumenti/verifica-f3cg-tale.py
	python3 strumenti/verifica-f3cg-tale.py

verifica-f3ch-tale:
	@chmod +x strumenti/verifica-f3ch-tale.py
	python3 strumenti/verifica-f3ch-tale.py

verifica-f3ci-tale:
	@chmod +x strumenti/verifica-f3ci-tale.py
	python3 strumenti/verifica-f3ci-tale.py

verifica-f3cj-tale:
	@chmod +x strumenti/verifica-f3cj-tale.py
	python3 strumenti/verifica-f3cj-tale.py

verifica-f3ck-tale:
	@chmod +x strumenti/verifica-f3ck-tale.py
	python3 strumenti/verifica-f3ck-tale.py

verifica-f3cl-tale:
	@chmod +x strumenti/verifica-f3cl-tale.py
	python3 strumenti/verifica-f3cl-tale.py

verifica-f3cm-tale:
	@chmod +x strumenti/verifica-f3cm-tale.py
	python3 strumenti/verifica-f3cm-tale.py

verifica-f3cn-tale:
	@chmod +x strumenti/verifica-f3cn-tale.py
	python3 strumenti/verifica-f3cn-tale.py

verifica-f3co-tale:
	@chmod +x strumenti/verifica-f3co-tale.py
	python3 strumenti/verifica-f3co-tale.py

verifica-f3cp-tale:
	@chmod +x strumenti/verifica-f3cp-tale.py
	python3 strumenti/verifica-f3cp-tale.py

verifica-f3cq-tale:
	@chmod +x strumenti/verifica-f3cq-tale.py
	python3 strumenti/verifica-f3cq-tale.py

verifica-f3cr-tale:
	@chmod +x strumenti/verifica-f3cr-tale.py
	python3 strumenti/verifica-f3cr-tale.py

verifica-f3cs-tale:
	@chmod +x strumenti/verifica-f3cs-tale.py
	python3 strumenti/verifica-f3cs-tale.py

verifica-f3ct-tale:
	@chmod +x strumenti/verifica-f3ct-tale.py
	python3 strumenti/verifica-f3ct-tale.py

verifica-f3cu-tale:
	@chmod +x strumenti/verifica-f3cu-tale.py
	python3 strumenti/verifica-f3cu-tale.py

verifica-f3cv-tale:
	@chmod +x strumenti/verifica-f3cv-tale.py
	python3 strumenti/verifica-f3cv-tale.py

verifica-f3cw-tale:
	@chmod +x strumenti/verifica-f3cw-tale.py
	python3 strumenti/verifica-f3cw-tale.py

verifica-f3cx-tale:
	@chmod +x strumenti/verifica-f3cx-tale.py
	python3 strumenti/verifica-f3cx-tale.py

verifica-f3cy-tale:
	@chmod +x strumenti/verifica-f3cy-tale.py
	python3 strumenti/verifica-f3cy-tale.py

verifica-f3cz-tale:
	@chmod +x strumenti/verifica-f3cz-tale.py
	python3 strumenti/verifica-f3cz-tale.py

verifica-f3da-tale:
	@chmod +x strumenti/verifica-f3da-tale.py
	python3 strumenti/verifica-f3da-tale.py

verifica-f3db-tale:
	@chmod +x strumenti/verifica-f3db-tale.py
	python3 strumenti/verifica-f3db-tale.py

verifica-f3dc-tale:
	@chmod +x strumenti/verifica-f3dc-tale.py
	python3 strumenti/verifica-f3dc-tale.py

verifica-f3dd-tale:
	@chmod +x strumenti/verifica-f3dd-tale.py
	python3 strumenti/verifica-f3dd-tale.py

verifica-f3de-tale:
	@chmod +x strumenti/verifica-f3de-tale.py
	python3 strumenti/verifica-f3de-tale.py

verifica-f3df-tale:
	@chmod +x strumenti/verifica-f3df-tale.py
	python3 strumenti/verifica-f3df-tale.py

verifica-f3dg-tale:
	@chmod +x strumenti/verifica-f3dg-tale.py
	python3 strumenti/verifica-f3dg-tale.py

verifica-f3dh-tale:
	@chmod +x strumenti/verifica-f3dh-tale.py
	python3 strumenti/verifica-f3dh-tale.py

verifica-f3di-tale:
	@chmod +x strumenti/verifica-f3di-tale.py
	python3 strumenti/verifica-f3di-tale.py

verifica-f3dj-tale:
	@chmod +x strumenti/verifica-f3dj-tale.py
	python3 strumenti/verifica-f3dj-tale.py

verifica-f3dk-tale:
	@chmod +x strumenti/verifica-f3dk-tale.py
	python3 strumenti/verifica-f3dk-tale.py

verifica-f3dl-tale:
	@chmod +x strumenti/verifica-f3dl-tale.py
	python3 strumenti/verifica-f3dl-tale.py

verifica-f3dm-tale:
	@chmod +x strumenti/verifica-f3dm-tale.py
	python3 strumenti/verifica-f3dm-tale.py

verifica-f3dn-tale:
	@chmod +x strumenti/verifica-f3dn-tale.py
	python3 strumenti/verifica-f3dn-tale.py

verifica-f3do-tale:
	@chmod +x strumenti/verifica-f3do-tale.py
	python3 strumenti/verifica-f3do-tale.py

verifica-f3dp-tale:
	@chmod +x strumenti/verifica-f3dp-tale.py
	python3 strumenti/verifica-f3dp-tale.py

verifica-f3dq-tale:
	@chmod +x strumenti/verifica-f3dq-tale.py
	python3 strumenti/verifica-f3dq-tale.py

verifica-f3dr-tale:
	@chmod +x strumenti/verifica-f3dr-tale.py
	python3 strumenti/verifica-f3dr-tale.py

verifica-f3ds-tale:
	@chmod +x strumenti/verifica-f3ds-tale.py
	python3 strumenti/verifica-f3ds-tale.py

verifica-f3dt-tale:
	@chmod +x strumenti/verifica-f3dt-tale.py
	python3 strumenti/verifica-f3dt-tale.py

verifica-f3du-tale:
	@chmod +x strumenti/verifica-f3du-tale.py
	python3 strumenti/verifica-f3du-tale.py

verifica-f3dv-tale:
	@chmod +x strumenti/verifica-f3dv-tale.py
	python3 strumenti/verifica-f3dv-tale.py

verifica-f3dw-tale:
	@chmod +x strumenti/verifica-f3dw-tale.py
	python3 strumenti/verifica-f3dw-tale.py

verifica-f3dx-tale:
	@chmod +x strumenti/verifica-f3dx-tale.py
	python3 strumenti/verifica-f3dx-tale.py

verifica-f3dy-tale:
	@chmod +x strumenti/verifica-f3dy-tale.py
	python3 strumenti/verifica-f3dy-tale.py

verifica-f3dz-tale:
	@chmod +x strumenti/verifica-f3dz-tale.py
	python3 strumenti/verifica-f3dz-tale.py

verifica-f3ea-tale:
	@chmod +x strumenti/verifica-f3ea-tale.py
	python3 strumenti/verifica-f3ea-tale.py

verifica-f3eb-tale:
	@chmod +x strumenti/verifica-f3eb-tale.py
	python3 strumenti/verifica-f3eb-tale.py

verifica-f3ec-tale:
	@chmod +x strumenti/verifica-f3ec-tale.py
	python3 strumenti/verifica-f3ec-tale.py

verifica-f3ed-tale:
	@chmod +x strumenti/verifica-f3ed-tale.py
	python3 strumenti/verifica-f3ed-tale.py

verifica-f3ee-tale:
	@chmod +x strumenti/verifica-f3ee-tale.py
	python3 strumenti/verifica-f3ee-tale.py

verifica-f3ef-tale:
	@chmod +x strumenti/verifica-f3ef-tale.py
	python3 strumenti/verifica-f3ef-tale.py

verifica-f3eg-tale:
	@chmod +x strumenti/verifica-f3eg-tale.py
	python3 strumenti/verifica-f3eg-tale.py

verifica-f3eh-tale:
	@chmod +x strumenti/verifica-f3eh-tale.py
	python3 strumenti/verifica-f3eh-tale.py

verifica-f3ei-tale:
	@chmod +x strumenti/verifica-f3ei-tale.py
	python3 strumenti/verifica-f3ei-tale.py

verifica-f3ej-tale:
	@chmod +x strumenti/verifica-f3ej-tale.py
	python3 strumenti/verifica-f3ej-tale.py

verifica-f3ek-tale:
	@chmod +x strumenti/verifica-f3ek-tale.py
	python3 strumenti/verifica-f3ek-tale.py

verifica-f3el-tale:
	@chmod +x strumenti/verifica-f3el-tale.py
	python3 strumenti/verifica-f3el-tale.py

verifica-f3em-tale:
	@chmod +x strumenti/verifica-f3em-tale.py
	python3 strumenti/verifica-f3em-tale.py

verifica-f3en-tale:
	@chmod +x strumenti/verifica-f3en-tale.py
	python3 strumenti/verifica-f3en-tale.py

verifica-f3eo-tale:
	@chmod +x strumenti/verifica-f3eo-tale.py
	python3 strumenti/verifica-f3eo-tale.py

verifica-f3ep-tale:
	@chmod +x strumenti/verifica-f3ep-tale.py
	python3 strumenti/verifica-f3ep-tale.py

verifica-f3eq-tale:
	@chmod +x strumenti/verifica-f3eq-tale.py
	python3 strumenti/verifica-f3eq-tale.py

verifica-f3er-tale:
	@chmod +x strumenti/verifica-f3er-tale.py
	python3 strumenti/verifica-f3er-tale.py

verifica-f3es-tale:
	@chmod +x strumenti/verifica-f3es-tale.py
	python3 strumenti/verifica-f3es-tale.py

verifica-f3et-tale:
	@chmod +x strumenti/verifica-f3et-tale.py
	python3 strumenti/verifica-f3et-tale.py

verifica-f3eu-tale:
	@chmod +x strumenti/verifica-f3eu-tale.py
	python3 strumenti/verifica-f3eu-tale.py

verifica-f3ev-tale:
	@chmod +x strumenti/verifica-f3ev-tale.py
	python3 strumenti/verifica-f3ev-tale.py

verifica-f3ew-tale:
	@chmod +x strumenti/verifica-f3ew-tale.py
	python3 strumenti/verifica-f3ew-tale.py

verifica-f3ex-tale:
	@chmod +x strumenti/verifica-f3ex-tale.py
	python3 strumenti/verifica-f3ex-tale.py

verifica-f3ey-tale:
	@chmod +x strumenti/verifica-f3ey-tale.py
	python3 strumenti/verifica-f3ey-tale.py

verifica-f3ez-tale:
	@chmod +x strumenti/verifica-f3ez-tale.py
	python3 strumenti/verifica-f3ez-tale.py

verifica-f3fa-tale:
	@chmod +x strumenti/verifica-f3fa-tale.py
	python3 strumenti/verifica-f3fa-tale.py

verifica-f3fb-tale:
	@chmod +x strumenti/verifica-f3fb-tale.py
	python3 strumenti/verifica-f3fb-tale.py

verifica-f3fc-tale:
	@chmod +x strumenti/verifica-f3fc-tale.py
	python3 strumenti/verifica-f3fc-tale.py

verifica-f3fd-tale:
	@chmod +x strumenti/verifica-f3fd-tale.py
	python3 strumenti/verifica-f3fd-tale.py

verifica-f3fe-tale:
	@chmod +x strumenti/verifica-f3fe-tale.py
	python3 strumenti/verifica-f3fe-tale.py

verifica-f3ff-tale:
	@chmod +x strumenti/verifica-f3ff-tale.py
	python3 strumenti/verifica-f3ff-tale.py

verifica-f3fg-tale:
	@chmod +x strumenti/verifica-f3fg-tale.py
	python3 strumenti/verifica-f3fg-tale.py

verifica-f3fh-tale:
	@chmod +x strumenti/verifica-f3fh-tale.py
	python3 strumenti/verifica-f3fh-tale.py

verifica-f3fi-tale:
	@chmod +x strumenti/verifica-f3fi-tale.py
	python3 strumenti/verifica-f3fi-tale.py

verifica-f3fj-tale:
	@chmod +x strumenti/verifica-f3fj-tale.py
	python3 strumenti/verifica-f3fj-tale.py

verifica-f3fk-tale:
	@chmod +x strumenti/verifica-f3fk-tale.py
	python3 strumenti/verifica-f3fk-tale.py

verifica-f3fl-tale:
	@chmod +x strumenti/verifica-f3fl-tale.py
	python3 strumenti/verifica-f3fl-tale.py

verifica-f3fm-tale:
	@chmod +x strumenti/verifica-f3fm-tale.py
	python3 strumenti/verifica-f3fm-tale.py

verifica-f3fn-tale:
	@chmod +x strumenti/verifica-f3fn-tale.py
	python3 strumenti/verifica-f3fn-tale.py

verifica-f3fo-tale:
	@chmod +x strumenti/verifica-f3fo-tale.py
	python3 strumenti/verifica-f3fo-tale.py

verifica-f3fp-tale:
	@chmod +x strumenti/verifica-f3fp-tale.py
	python3 strumenti/verifica-f3fp-tale.py

verifica-f3fq-tale:
	@chmod +x strumenti/verifica-f3fq-tale.py
	python3 strumenti/verifica-f3fq-tale.py

verifica-f3fr-tale:
	@chmod +x strumenti/verifica-f3fr-tale.py
	python3 strumenti/verifica-f3fr-tale.py

verifica-f3fs-tale:
	@chmod +x strumenti/verifica-f3fs-tale.py
	python3 strumenti/verifica-f3fs-tale.py

verifica-f3ft-tale:
	@chmod +x strumenti/verifica-f3ft-tale.py
	python3 strumenti/verifica-f3ft-tale.py

verifica-f3fu-tale:
	@chmod +x strumenti/verifica-f3fu-tale.py
	python3 strumenti/verifica-f3fu-tale.py

verifica-f3fv-tale:
	@chmod +x strumenti/verifica-f3fv-tale.py
	python3 strumenti/verifica-f3fv-tale.py

verifica-f3fw-tale:
	@chmod +x strumenti/verifica-f3fw-tale.py
	python3 strumenti/verifica-f3fw-tale.py

verifica-f3fx-tale:
	@chmod +x strumenti/verifica-f3fx-tale.py
	python3 strumenti/verifica-f3fx-tale.py

verifica-f3fy-tale:
	@chmod +x strumenti/verifica-f3fy-tale.py
	python3 strumenti/verifica-f3fy-tale.py

verifica-f3fz-tale:
	@chmod +x strumenti/verifica-f3fz-tale.py
	python3 strumenti/verifica-f3fz-tale.py

verifica-f3ga-tale:
	@chmod +x strumenti/verifica-f3ga-tale.py
	python3 strumenti/verifica-f3ga-tale.py
verifica-f3gb-tale:
	@chmod +x strumenti/verifica-f3gb-tale.py
	python3 strumenti/verifica-f3gb-tale.py
verifica-f3gc-tale:
	@chmod +x strumenti/verifica-f3gc-tale.py
	python3 strumenti/verifica-f3gc-tale.py
verifica-f3gd-tale:
	@chmod +x strumenti/verifica-f3gd-tale.py
	python3 strumenti/verifica-f3gd-tale.py
verifica-f3ge-tale:
	@chmod +x strumenti/verifica-f3ge-tale.py
	python3 strumenti/verifica-f3ge-tale.py
verifica-f3gf-tale:
	@chmod +x strumenti/verifica-f3gf-tale.py
	python3 strumenti/verifica-f3gf-tale.py
verifica-f3gg-tale:
	@chmod +x strumenti/verifica-f3gg-tale.py
	python3 strumenti/verifica-f3gg-tale.py
verifica-f3gh-tale:
	@chmod +x strumenti/verifica-f3gh-tale.py
	python3 strumenti/verifica-f3gh-tale.py
verifica-f3gi-tale:
	@chmod +x strumenti/verifica-f3gi-tale.py
	python3 strumenti/verifica-f3gi-tale.py
verifica-f3gj-tale:
	@chmod +x strumenti/verifica-f3gj-tale.py
	python3 strumenti/verifica-f3gj-tale.py
verifica-f3gk-tale:
	@chmod +x strumenti/verifica-f3gk-tale.py
	python3 strumenti/verifica-f3gk-tale.py
verifica-f3gl-tale:
	@chmod +x strumenti/verifica-f3gl-tale.py
	python3 strumenti/verifica-f3gl-tale.py
verifica-f3gm-tale:
	@chmod +x strumenti/verifica-f3gm-tale.py
	python3 strumenti/verifica-f3gm-tale.py
verifica-f3gn-tale:
	@chmod +x strumenti/verifica-f3gn-tale.py
	python3 strumenti/verifica-f3gn-tale.py
verifica-f3go-tale:
	@chmod +x strumenti/verifica-f3go-tale.py
	python3 strumenti/verifica-f3go-tale.py
verifica-f3gp-tale:
	@chmod +x strumenti/verifica-f3gp-tale.py
	python3 strumenti/verifica-f3gp-tale.py
verifica-f3gq-tale:
	@chmod +x strumenti/verifica-f3gq-tale.py
	python3 strumenti/verifica-f3gq-tale.py
verifica-f3gr-tale:
	@chmod +x strumenti/verifica-f3gr-tale.py
	python3 strumenti/verifica-f3gr-tale.py
verifica-f3gs-tale:
	@chmod +x strumenti/verifica-f3gs-tale.py
	python3 strumenti/verifica-f3gs-tale.py
verifica-f3gt-tale:
	@chmod +x strumenti/verifica-f3gt-tale.py
	python3 strumenti/verifica-f3gt-tale.py
verifica-f3gu-tale:
	@chmod +x strumenti/verifica-f3gu-tale.py
	python3 strumenti/verifica-f3gu-tale.py
verifica-f3gv-tale:
	@chmod +x strumenti/verifica-f3gv-tale.py
	python3 strumenti/verifica-f3gv-tale.py
verifica-f3gw-tale:
	@chmod +x strumenti/verifica-f3gw-tale.py
	python3 strumenti/verifica-f3gw-tale.py
verifica-f3gx-tale:
	@chmod +x strumenti/verifica-f3gx-tale.py
	python3 strumenti/verifica-f3gx-tale.py
verifica-f3gy-tale:
	@chmod +x strumenti/verifica-f3gy-tale.py
	python3 strumenti/verifica-f3gy-tale.py
verifica-f3gz-tale:
	@chmod +x strumenti/verifica-f3gz-tale.py
	python3 strumenti/verifica-f3gz-tale.py
verifica-f3ha-tale:
	@chmod +x strumenti/verifica-f3ha-tale.py
	python3 strumenti/verifica-f3ha-tale.py
verifica-f3hb-tale:
	@chmod +x strumenti/verifica-f3hb-tale.py
	python3 strumenti/verifica-f3hb-tale.py
verifica-f3hc-tale:
	@chmod +x strumenti/verifica-f3hc-tale.py
	python3 strumenti/verifica-f3hc-tale.py
verifica-f3hd-tale:
	@chmod +x strumenti/verifica-f3hd-tale.py
	python3 strumenti/verifica-f3hd-tale.py
verifica-f3he-tale:
	@chmod +x strumenti/verifica-f3he-tale.py
	python3 strumenti/verifica-f3he-tale.py
verifica-f3hf-tale:
	@chmod +x strumenti/verifica-f3hf-tale.py
	python3 strumenti/verifica-f3hf-tale.py
verifica-f3hg-tale:
	@chmod +x strumenti/verifica-f3hg-tale.py
	python3 strumenti/verifica-f3hg-tale.py
verifica-f3hh-tale:
	@chmod +x strumenti/verifica-f3hh-tale.py
	python3 strumenti/verifica-f3hh-tale.py
verifica-f3hi-tale:
	@chmod +x strumenti/verifica-f3hi-tale.py
	python3 strumenti/verifica-f3hi-tale.py
verifica-f3hj-tale:
	@chmod +x strumenti/verifica-f3hj-tale.py
	python3 strumenti/verifica-f3hj-tale.py
verifica-f3hk-tale:
	@chmod +x strumenti/verifica-f3hk-tale.py
	python3 strumenti/verifica-f3hk-tale.py
verifica-f3hl-tale:
	@chmod +x strumenti/verifica-f3hl-tale.py
	python3 strumenti/verifica-f3hl-tale.py
verifica-f3hm-tale:
	@chmod +x strumenti/verifica-f3hm-tale.py
	python3 strumenti/verifica-f3hm-tale.py
verifica-f3hn-tale:
	@chmod +x strumenti/verifica-f3hn-tale.py
	python3 strumenti/verifica-f3hn-tale.py
verifica-f3ho-tale:
	@chmod +x strumenti/verifica-f3ho-tale.py
	python3 strumenti/verifica-f3ho-tale.py

verifica-f3hp-tale:
	@chmod +x strumenti/verifica-f3hp-tale.py
	python3 strumenti/verifica-f3hp-tale.py

verifica-f3hq-tale:
	@chmod +x strumenti/verifica-f3hq-tale.py
	python3 strumenti/verifica-f3hq-tale.py

verifica-f3hr-tale:
	@chmod +x strumenti/verifica-f3hr-tale.py
	python3 strumenti/verifica-f3hr-tale.py

verifica-f3hs-tale:
	@chmod +x strumenti/verifica-f3hs-tale.py
	python3 strumenti/verifica-f3hs-tale.py

verifica-f3ht-tale:
	@chmod +x strumenti/verifica-f3ht-tale.py
	python3 strumenti/verifica-f3ht-tale.py

verifica-f3hu-tale:
	@chmod +x strumenti/verifica-f3hu-tale.py
	python3 strumenti/verifica-f3hu-tale.py

verifica-f3hv-tale:
	@chmod +x strumenti/verifica-f3hv-tale.py
	python3 strumenti/verifica-f3hv-tale.py

verifica-f3hw-tale:
	@chmod +x strumenti/verifica-f3hw-tale.py
	python3 strumenti/verifica-f3hw-tale.py

verifica-f3hx-tale:
	@chmod +x strumenti/verifica-f3hx-tale.py
	python3 strumenti/verifica-f3hx-tale.py

verifica-f3hy-tale:
	@chmod +x strumenti/verifica-f3hy-tale.py
	python3 strumenti/verifica-f3hy-tale.py

verifica-f3hz-tale:
	@chmod +x strumenti/verifica-f3hz-tale.py
	python3 strumenti/verifica-f3hz-tale.py

verifica-f3ia-tale:
	@chmod +x strumenti/verifica-f3ia-tale.py
	python3 strumenti/verifica-f3ia-tale.py

verifica-f3ib-tale:
	@chmod +x strumenti/verifica-f3ib-tale.py
	python3 strumenti/verifica-f3ib-tale.py

verifica-f3ic-tale:
	@chmod +x strumenti/verifica-f3ic-tale.py
	python3 strumenti/verifica-f3ic-tale.py

verifica-f3id-tale:
	@chmod +x strumenti/verifica-f3id-tale.py
	python3 strumenti/verifica-f3id-tale.py

verifica-f3ie-tale:
	@chmod +x strumenti/verifica-f3ie-tale.py
	python3 strumenti/verifica-f3ie-tale.py

verifica-f3if-tale:
	@chmod +x strumenti/verifica-f3if-tale.py
	python3 strumenti/verifica-f3if-tale.py

verifica-f3ig-tale:
	@chmod +x strumenti/verifica-f3ig-tale.py
	python3 strumenti/verifica-f3ig-tale.py

verifica-f3ih-tale:
	@chmod +x strumenti/verifica-f3ih-tale.py
	python3 strumenti/verifica-f3ih-tale.py

verifica-f3ii-tale:
	@chmod +x strumenti/verifica-f3ii-tale.py
	python3 strumenti/verifica-f3ii-tale.py

verifica-f3ij-tale:
	@chmod +x strumenti/verifica-f3ij-tale.py
	python3 strumenti/verifica-f3ij-tale.py

verifica-f3ik-tale:
	@chmod +x strumenti/verifica-f3ik-tale.py
	python3 strumenti/verifica-f3ik-tale.py

verifica-f3il-tale:
	@chmod +x strumenti/verifica-f3il-tale.py
	python3 strumenti/verifica-f3il-tale.py

verifica-f3im-tale:
	@chmod +x strumenti/verifica-f3im-tale.py
	python3 strumenti/verifica-f3im-tale.py

verifica-f3in-tale:
	@chmod +x strumenti/verifica-f3in-tale.py
	python3 strumenti/verifica-f3in-tale.py

verifica-f3io-tale:
	@chmod +x strumenti/verifica-f3io-tale.py
	python3 strumenti/verifica-f3io-tale.py

verifica-f3ip-tale:
	@chmod +x strumenti/verifica-f3ip-tale.py
	python3 strumenti/verifica-f3ip-tale.py

verifica-f3iq-tale:
	@chmod +x strumenti/verifica-f3iq-tale.py
	python3 strumenti/verifica-f3iq-tale.py

verifica-f3ir-tale:
	@chmod +x strumenti/verifica-f3ir-tale.py
	python3 strumenti/verifica-f3ir-tale.py

verifica-f3is-tale:
	@chmod +x strumenti/verifica-f3is-tale.py
	python3 strumenti/verifica-f3is-tale.py

verifica-f3it-tale:
	@chmod +x strumenti/verifica-f3it-tale.py
	python3 strumenti/verifica-f3it-tale.py

verifica-f3iu-tale:
	@chmod +x strumenti/verifica-f3iu-tale.py
	python3 strumenti/verifica-f3iu-tale.py

verifica-f3iv-tale:
	@chmod +x strumenti/verifica-f3iv-tale.py
	python3 strumenti/verifica-f3iv-tale.py

verifica-f3iw-tale:
	@chmod +x strumenti/verifica-f3iw-tale.py
	python3 strumenti/verifica-f3iw-tale.py

verifica-f3ix-tale:
	@chmod +x strumenti/verifica-f3ix-tale.py
	python3 strumenti/verifica-f3ix-tale.py

verifica-f3iy-tale:
	@chmod +x strumenti/verifica-f3iy-tale.py
	python3 strumenti/verifica-f3iy-tale.py

verifica-f3iz-tale:
	@chmod +x strumenti/verifica-f3iz-tale.py
	python3 strumenti/verifica-f3iz-tale.py

verifica-f3ja-tale:
	@chmod +x strumenti/verifica-f3ja-tale.py
	python3 strumenti/verifica-f3ja-tale.py

verifica-f3jb-tale:
	@chmod +x strumenti/verifica-f3jb-tale.py
	python3 strumenti/verifica-f3jb-tale.py

verifica-f3jc-tale:
	@chmod +x strumenti/verifica-f3jc-tale.py
	python3 strumenti/verifica-f3jc-tale.py

verifica-f3jd-tale:
	@chmod +x strumenti/verifica-f3jd-tale.py
	python3 strumenti/verifica-f3jd-tale.py

verifica-f3je-tale:
	@chmod +x strumenti/verifica-f3je-tale.py
	python3 strumenti/verifica-f3je-tale.py

verifica-f3jf-tale:
	@chmod +x strumenti/verifica-f3jf-tale.py
	python3 strumenti/verifica-f3jf-tale.py

verifica-f3jg-tale:
	@chmod +x strumenti/verifica-f3jg-tale.py
	python3 strumenti/verifica-f3jg-tale.py

verifica-f3jh-tale:
	@chmod +x strumenti/verifica-f3jh-tale.py
	python3 strumenti/verifica-f3jh-tale.py

verifica-f3ji-tale:
	@chmod +x strumenti/verifica-f3ji-tale.py
	python3 strumenti/verifica-f3ji-tale.py

verifica-f3jj-tale:
	@chmod +x strumenti/verifica-f3jj-tale.py
	python3 strumenti/verifica-f3jj-tale.py

verifica-f3jk-tale:
	@chmod +x strumenti/verifica-f3jk-tale.py
	python3 strumenti/verifica-f3jk-tale.py

verifica-f3jl-tale:
	@chmod +x strumenti/verifica-f3jl-tale.py
	python3 strumenti/verifica-f3jl-tale.py

verifica-f3jm-tale:
	@chmod +x strumenti/verifica-f3jm-tale.py
	python3 strumenti/verifica-f3jm-tale.py

verifica-f3jn-tale:
	@chmod +x strumenti/verifica-f3jn-tale.py
	python3 strumenti/verifica-f3jn-tale.py

verifica-f3jo-tale:
	@chmod +x strumenti/verifica-f3jo-tale.py
	python3 strumenti/verifica-f3jo-tale.py

verifica-f3jp-tale:
	@chmod +x strumenti/verifica-f3jp-tale.py
	python3 strumenti/verifica-f3jp-tale.py

verifica-f3jq-tale:
	@chmod +x strumenti/verifica-f3jq-tale.py
	python3 strumenti/verifica-f3jq-tale.py

verifica-f3jr-tale:
	@chmod +x strumenti/verifica-f3jr-tale.py
	python3 strumenti/verifica-f3jr-tale.py

verifica-f3js-tale:
	@chmod +x strumenti/verifica-f3js-tale.py
	python3 strumenti/verifica-f3js-tale.py

verifica-f3jt-tale:
	@chmod +x strumenti/verifica-f3jt-tale.py
	python3 strumenti/verifica-f3jt-tale.py

verifica-f3ju-tale:
	@chmod +x strumenti/verifica-f3ju-tale.py
	python3 strumenti/verifica-f3ju-tale.py

verifica-f3jv-tale:
	@chmod +x strumenti/verifica-f3jv-tale.py
	python3 strumenti/verifica-f3jv-tale.py

verifica-f3jw-tale:
	@chmod +x strumenti/verifica-f3jw-tale.py
	python3 strumenti/verifica-f3jw-tale.py

verifica-f3jx-tale:
	@chmod +x strumenti/verifica-f3jx-tale.py
	python3 strumenti/verifica-f3jx-tale.py

verifica-f3jy-tale:
	@chmod +x strumenti/verifica-f3jy-tale.py
	python3 strumenti/verifica-f3jy-tale.py

verifica-f3jz-tale:
	@chmod +x strumenti/verifica-f3jz-tale.py
	python3 strumenti/verifica-f3jz-tale.py

verifica-f3ka-tale:
	@chmod +x strumenti/verifica-f3ka-tale.py
	python3 strumenti/verifica-f3ka-tale.py

verifica-f3kb-tale:
	@chmod +x strumenti/verifica-f3kb-tale.py
	python3 strumenti/verifica-f3kb-tale.py

verifica-f3kc-tale:
	@chmod +x strumenti/verifica-f3kc-tale.py
	python3 strumenti/verifica-f3kc-tale.py

verifica-f3kd-tale:
	@chmod +x strumenti/verifica-f3kd-tale.py
	python3 strumenti/verifica-f3kd-tale.py

verifica-f3ke-tale:
	@chmod +x strumenti/verifica-f3ke-tale.py
	python3 strumenti/verifica-f3ke-tale.py

verifica-f3kf-tale:
	@chmod +x strumenti/verifica-f3kf-tale.py
	python3 strumenti/verifica-f3kf-tale.py

verifica-f3kg-tale:
	@chmod +x strumenti/verifica-f3kg-tale.py
	python3 strumenti/verifica-f3kg-tale.py

verifica-f3kh-tale:
	@chmod +x strumenti/verifica-f3kh-tale.py
	python3 strumenti/verifica-f3kh-tale.py

verifica-f3ki-tale:
	@chmod +x strumenti/verifica-f3ki-tale.py
	python3 strumenti/verifica-f3ki-tale.py

verifica-f3kj-tale:
	@chmod +x strumenti/verifica-f3kj-tale.py
	python3 strumenti/verifica-f3kj-tale.py

verifica-f3kk-tale:
	@chmod +x strumenti/verifica-f3kk-tale.py
	python3 strumenti/verifica-f3kk-tale.py

verifica-f3kl-tale:
	@chmod +x strumenti/verifica-f3kl-tale.py
	python3 strumenti/verifica-f3kl-tale.py

verifica-f3km-tale:
	@chmod +x strumenti/verifica-f3km-tale.py
	python3 strumenti/verifica-f3km-tale.py













verifica-seed:
	@test -f strumenti/verifica-seed.py || { \
		echo "FAIL: manca strumenti/verifica-seed.py (atteso da B3 LessicoVerifica)"; \
		exit 1; \
	}
	python3 strumenti/verifica-seed.py

verifica-seedbc:
	@test -f strumenti/verifica-seedbc.py || { \
		echo "FAIL: manca strumenti/verifica-seedbc.py (atteso da C2d VerificaSeedbc)"; \
		exit 1; \
	}
	python3 strumenti/verifica-seedbc.py

# Onda D4: oracolo lower .seed → seedbc flattened ≡ golden C2 (NON prodotto; PNT-0005).
verifica-seed-lower:
	@test -f strumenti/seed-lower.py || { \
		echo "FAIL: manca strumenti/seed-lower.py (atteso da Onda D4)"; \
		exit 1; \
	}
	python3 strumenti/seed-lower.py

# Onda E4/E5: cammino primario — abbassa.seedbc strutturato su seed-vm ≡ golden taleas.
verifica-seed-lower-prodotto:
	@test -f strumenti/verifica-seed-lower-prodotto.sh || { \
		echo "FAIL: manca strumenti/verifica-seed-lower-prodotto.sh (atteso da Onda E4/E5)"; \
		exit 1; \
	}
	@test -f src/seed/abbassa.seedbc.bin || { \
		echo "FAIL: manca src/seed/abbassa.seedbc.bin — python3 strumenti/seed-emit-strutturato.py --write"; \
		exit 1; \
	}
	@chmod +x strumenti/verifica-seed-lower-prodotto.sh
	./strumenti/verifica-seed-lower-prodotto.sh

# F2b-7: abbassa-talec@seed-vm ≡ talec.seedbc.bin (fixture; ≠ C2 taleas/taleld).
verifica-seed-lower-talec:
	@test -f strumenti/verifica-seed-lower-talec.sh || { \
		echo "FAIL: manca strumenti/verifica-seed-lower-talec.sh (F2b-7)"; \
		exit 1; \
	}
	@chmod +x strumenti/verifica-seed-lower-talec.sh
	./strumenti/verifica-seed-lower-talec.sh

# F2b-11: abbassa-taleld-strutturato@seed-vm ≡ taleld-strutturato.seedbc.bin.
verifica-seed-lower-taleld-strutturato:
	@test -f strumenti/verifica-seed-lower-taleld-strutturato.sh || { \
		echo "FAIL: manca strumenti/verifica-seed-lower-taleld-strutturato.sh (F2b-11)"; \
		exit 1; \
	}
	@chmod +x strumenti/verifica-seed-lower-taleld-strutturato.sh
	./strumenti/verifica-seed-lower-taleld-strutturato.sh

verifica-talec-seedbc:
	@test -f strumenti/verifica-talec-seedbc.py || { \
		echo "FAIL: manca strumenti/verifica-talec-seedbc.py (F2b-7)"; \
		exit 1; \
	}
	@chmod +x strumenti/verifica-talec-seedbc.py
	python3 strumenti/verifica-talec-seedbc.py

# Onda E2 (intermedio, deprecato come path primario): nuclei hex ≡ golden C2.
verifica-seed-lower-hex-e2:
	@test -f strumenti/verifica-seed-lower-hex-e2.sh || { \
		echo "FAIL: manca strumenti/verifica-seed-lower-hex-e2.sh"; \
		exit 1; \
	}
	@chmod +x strumenti/verifica-seed-lower-hex-e2.sh
	./strumenti/verifica-seed-lower-hex-e2.sh

# Onda E3 traccia C: ponte host abbassa.seed via interprete ≡ golden flattened.
# NON sostituisce verifica-seed-lower-prodotto (VM). NON è seed-vm / prodotto.
verifica-abbassa-host:
	@test -f strumenti/verifica-abbassa-host.py || { \
		echo "FAIL: manca strumenti/verifica-abbassa-host.py (atteso da Onda E3 / traccia C)"; \
		exit 1; \
	}
	@test -f strumenti/seed-interprete.py || { \
		echo "FAIL: manca strumenti/seed-interprete.py (PNT-0010)"; \
		exit 1; \
	}
	@test -f src/seed/abbassa.seed || { \
		echo "FAIL: manca src/seed/abbassa.seed"; \
		exit 1; \
	}
	python3 strumenti/verifica-abbassa-host.py

# Smoke C3c: esegue la VM macchina su taleas.seedbc (non reimplementa taleas — PNT-0005).
seed-run-taleas:
	@test -f "$(SEED_VM_PRE)" || { \
		echo "FAIL: manca $(SEED_VM_PRE) (atteso da C3b VMmacho; path fisso seedbc=$(SEED_VM_SEEDBC) uscita=$(SEED_VM_OUT))"; \
		exit 1; \
	}
	@test -f "$(SEEDBC_TALEAS)" || { \
		echo "FAIL: manca $(SEEDBC_TALEAS)"; \
		exit 1; \
	}
	@test -f "$(GOLDEN_TALO)" || { \
		echo "FAIL: manca $(GOLDEN_TALO)"; \
		exit 1; \
	}
	@case "$$(uname -s)-$$(uname -m)" in \
		Darwin-arm64|Darwin-aarch64) ;; \
		*) echo "FAIL: seed-run-taleas richiede macOS Darwin arm64 (ora $$(uname -s) $$(uname -m))"; exit 1 ;; \
	esac
	@mkdir -p build
	@cp "$(SEED_VM_PRE)" "$(SEED_VM_RUN)"
	@chmod +x "$(SEED_VM_RUN)"
	@codesign -s - --force "$(SEED_VM_RUN)"
	@cp "$(SEEDBC_TALEAS)" "$(SEED_VM_SEEDBC)"
	@rm -f "$(SEED_VM_OUT)"
	@"$(SEED_VM_RUN)"
	@test -f "$(SEED_VM_OUT)" || { \
		echo "FAIL: VM non ha scritto $(SEED_VM_OUT) (contratto C3b: path uscita HALT)"; \
		exit 1; \
	}
	@cmp "$(SEED_VM_OUT)" "$(GOLDEN_TALO)"
	@echo "OK  seed-run-taleas: $(SEED_VM_OUT) ≡ $(GOLDEN_TALO)"

# F2b-1: VM + talec.seedbc (TalecExit42) → testo A64 canone (≠ bump C2).
seed-run-talec:
	@test -f "$(SEED_VM_PRE)" || { \
		echo "FAIL: manca $(SEED_VM_PRE) (atteso da C3b VMmacho)"; \
		exit 1; \
	}
	@test -f "$(SEEDBC_TALEC)" || { \
		echo "FAIL: manca $(SEEDBC_TALEC) — esegui: python3 strumenti/seed-emit-strutturato.py --talec --write"; \
		exit 1; \
	}
	@test -f "$(GOLDEN_A64)" || { \
		echo "FAIL: manca $(GOLDEN_A64)"; \
		exit 1; \
	}
	@case "$$(uname -s)-$$(uname -m)" in \
		Darwin-arm64|Darwin-aarch64) ;; \
		*) echo "FAIL: seed-run-talec richiede macOS Darwin arm64 (ora $$(uname -s) $$(uname -m))"; exit 1 ;; \
	esac
	@mkdir -p build
	@cp "$(SEED_VM_PRE)" "$(SEED_VM_RUN)"
	@chmod +x "$(SEED_VM_RUN)"
	@codesign -s - --force "$(SEED_VM_RUN)"
	@cp "$(SEEDBC_TALEC)" "$(SEED_VM_SEEDBC)"
	@rm -f "$(SEED_VM_OUT)"
	@"$(SEED_VM_RUN)"
	@test -f "$(SEED_VM_OUT)" || { \
		echo "FAIL: VM non ha scritto $(SEED_VM_OUT)"; \
		exit 1; \
	}
	@cmp "$(SEED_VM_OUT)" "$(GOLDEN_A64)"
	@echo "OK  seed-run-talec: $(SEED_VM_OUT) ≡ $(GOLDEN_A64)"

# F2b-6: VM + talec-talo.seedbc (TalecTaloExit42) → TALO canone (≠ host taleas; ≠ bump C2).
seed-run-talec-talo:
	@test -f "$(SEED_VM_PRE)" || { \
		echo "FAIL: manca $(SEED_VM_PRE) (atteso da C3b VMmacho)"; \
		exit 1; \
	}
	@test -f "$(SEEDBC_TALEC_TALO)" || { \
		echo "FAIL: manca $(SEEDBC_TALEC_TALO) — esegui: python3 strumenti/seed-emit-strutturato.py --talec-talo --write"; \
		exit 1; \
	}
	@test -f "$(GOLDEN_TALO)" || { \
		echo "FAIL: manca $(GOLDEN_TALO)"; \
		exit 1; \
	}
	@case "$$(uname -s)-$$(uname -m)" in \
		Darwin-arm64|Darwin-aarch64) ;; \
		*) echo "FAIL: seed-run-talec-talo richiede macOS Darwin arm64 (ora $$(uname -s) $$(uname -m))"; exit 1 ;; \
	esac
	@mkdir -p build
	@cp "$(SEED_VM_PRE)" "$(SEED_VM_RUN)"
	@chmod +x "$(SEED_VM_RUN)"
	@codesign -s - --force "$(SEED_VM_RUN)"
	@cp "$(SEEDBC_TALEC_TALO)" "$(SEED_VM_SEEDBC)"
	@rm -f "$(SEED_VM_OUT)"
	@"$(SEED_VM_RUN)"
	@test -f "$(SEED_VM_OUT)" || { \
		echo "FAIL: VM non ha scritto $(SEED_VM_OUT)"; \
		exit 1; \
	}
	@cmp "$(SEED_VM_OUT)" "$(GOLDEN_TALO)"
	@echo "OK  seed-run-talec-talo: $(SEED_VM_OUT) ≡ $(GOLDEN_TALO)"

# F2b-9: VM + taleld-strutturato.seedbc (TaleldExit42, algoritmo CRC) ≡ macho canone.
# Affianca seed-run-taleld (C2 flattened); nessun bump taleld.seedbc.bin.
seed-run-taleld-strutturato:
	@test -f "$(SEED_VM_PRE)" || { \
		echo "FAIL: manca $(SEED_VM_PRE) (atteso da C3b VMmacho)"; \
		exit 1; \
	}
	@test -f "$(SEEDBC_TALELD_STRUTT)" || { \
		echo "FAIL: manca $(SEEDBC_TALELD_STRUTT) — esegui: python3 strumenti/seed-emit-strutturato.py --taleld-strutturato --write"; \
		exit 1; \
	}
	@test -f "$(GOLDEN_MACHO)" || { \
		echo "FAIL: manca $(GOLDEN_MACHO)"; \
		exit 1; \
	}
	@case "$$(uname -s)-$$(uname -m)" in \
		Darwin-arm64|Darwin-aarch64) ;; \
		*) echo "FAIL: seed-run-taleld-strutturato richiede macOS Darwin arm64 (ora $$(uname -s) $$(uname -m))"; exit 1 ;; \
	esac
	@mkdir -p build
	@cp "$(SEED_VM_PRE)" "$(SEED_VM_RUN)"
	@chmod +x "$(SEED_VM_RUN)"
	@codesign -s - --force "$(SEED_VM_RUN)"
	@cp "$(SEEDBC_TALELD_STRUTT)" "$(SEED_VM_SEEDBC)"
	@rm -f "$(SEED_VM_OUT)"
	@"$(SEED_VM_RUN)"
	@test -f "$(SEED_VM_OUT)" || { \
		echo "FAIL: VM non ha scritto $(SEED_VM_OUT)"; \
		exit 1; \
	}
	@cmp "$(SEED_VM_OUT)" "$(GOLDEN_MACHO)"
	@echo "OK  seed-run-taleld-strutturato: $(SEED_VM_OUT) ≡ $(GOLDEN_MACHO)"

verifica-onda-c:
	@test -f strumenti/seed-interprete.py || { \
		echo "FAIL: manca strumenti/seed-interprete.py (PNT-0010)"; \
		exit 1; \
	}
	python3 strumenti/seed-interprete.py

prova-taleas-exit42:
	@test -f strumenti/prova-taleas-exit42.py || { \
		echo "FAIL: manca strumenti/prova-taleas-exit42.py"; \
		exit 1; \
	}
	@test -f strumenti/seed-interprete.py || { \
		echo "FAIL: manca strumenti/seed-interprete.py (PNT-0010)"; \
		exit 1; \
	}
	python3 strumenti/prova-taleas-exit42.py

# Onda F2b-0: talec.seed canone → A64 → taleas → taleld (host; ≠ seedbc/VM; ≠ bump C2).
prova-talec-exit42:
	@test -f strumenti/prova-talec-exit42.py || { \
		echo "FAIL: manca strumenti/prova-talec-exit42.py (F2b)"; \
		exit 1; \
	}
	@test -f strumenti/seed-interprete.py || { \
		echo "FAIL: manca strumenti/seed-interprete.py (PNT-0010)"; \
		exit 1; \
	}
	@chmod +x strumenti/prova-talec-exit42.py
	python3 strumenti/prova-talec-exit42.py

# F2b-3: VM(talec) → host Taleas → Taleld ≡ golden Mach-O (macOS arm64).
prova-talec-catena-vm:
	@test -f strumenti/prova-talec-catena-vm.py || { \
		echo "FAIL: manca strumenti/prova-talec-catena-vm.py (F2b-3)"; \
		exit 1; \
	}
	@chmod +x strumenti/prova-talec-catena-vm.py
	python3 strumenti/prova-talec-catena-vm.py

# F2b-6: VM(TalecTaloExit42) → host Taleld ≡ golden Mach-O (senza taleas).
prova-talec-talo-catena-vm:
	@test -f strumenti/prova-talec-talo-catena-vm.py || { \
		echo "FAIL: manca strumenti/prova-talec-talo-catena-vm.py (F2b-6)"; \
		exit 1; \
	}
	@chmod +x strumenti/prova-talec-talo-catena-vm.py
	python3 strumenti/prova-talec-talo-catena-vm.py

# F2b-10: catena exit42 solo seed-vm (A64 + TALO + Mach-O strutturato + run 42).
prova-talec-e2e-vm:
	@test -f strumenti/prova-talec-e2e-vm.py || { \
		echo "FAIL: manca strumenti/prova-talec-e2e-vm.py (F2b-10)"; \
		exit 1; \
	}
	@chmod +x strumenti/prova-talec-e2e-vm.py
	python3 strumenti/prova-talec-e2e-vm.py

# F2b-12: aggregato host (nessuna VM; OK Ubuntu CI).
verifica-onda-f-host: verifica-exit42-tale verifica-f3a-tale verifica-f3b-tale verifica-f3c-tale verifica-f3d-tale verifica-f3e-tale verifica-f3f-tale verifica-f3g-tale verifica-f3h-tale verifica-f3i-tale verifica-f3j-tale verifica-f3k-tale verifica-f3l-tale verifica-f3m-tale verifica-f3n-tale verifica-f3o-tale verifica-f3p-tale verifica-f3q-tale verifica-f3r-tale verifica-f3s-tale verifica-f3t-tale verifica-f3u-tale verifica-f3v-tale verifica-f3w-tale verifica-f3x-tale verifica-f3y-tale verifica-f3z-tale verifica-f3aa-tale verifica-f3ab-tale verifica-f3ac-tale verifica-f3ad-tale verifica-f3ae-tale verifica-f3af-tale verifica-f3ag-tale verifica-f3ah-tale verifica-f3ai-tale verifica-f3aj-tale verifica-f3ak-tale verifica-f3al-tale verifica-f3am-tale verifica-f3an-tale verifica-f3ao-tale verifica-f3ap-tale verifica-f3aq-tale verifica-f3ar-tale verifica-f3as-tale verifica-f3at-tale verifica-f3au-tale verifica-f3av-tale verifica-f3aw-tale verifica-f3ax-tale verifica-f3ay-tale verifica-f3az-tale verifica-f3ba-tale verifica-f3bb-tale verifica-f3bc-tale verifica-f3bd-tale verifica-f3be-tale verifica-f3bf-tale verifica-f3bg-tale verifica-f3bh-tale verifica-f3bi-tale verifica-f3bj-tale verifica-f3bk-tale verifica-f3bl-tale verifica-f3bm-tale verifica-f3bn-tale verifica-f3bo-tale verifica-f3bp-tale verifica-f3bq-tale verifica-f3br-tale verifica-f3bs-tale verifica-f3bt-tale verifica-f3bu-tale verifica-f3bv-tale verifica-f3bw-tale verifica-f3bx-tale verifica-f3by-tale verifica-f3bz-tale verifica-f3ca-tale verifica-f3cb-tale verifica-f3cc-tale verifica-f3cd-tale verifica-f3ce-tale verifica-f3cf-tale verifica-f3cg-tale verifica-f3ch-tale verifica-f3ci-tale verifica-f3cj-tale verifica-f3ck-tale verifica-f3cl-tale verifica-f3cm-tale verifica-f3cn-tale verifica-f3co-tale verifica-f3cp-tale verifica-f3cq-tale verifica-f3cr-tale verifica-f3cs-tale verifica-f3ct-tale verifica-f3cu-tale verifica-f3cv-tale verifica-f3cw-tale verifica-f3cx-tale verifica-f3cy-tale verifica-f3cz-tale verifica-f3da-tale verifica-f3db-tale verifica-f3dc-tale verifica-f3dd-tale verifica-f3de-tale verifica-f3df-tale verifica-f3dg-tale verifica-f3dh-tale verifica-f3di-tale verifica-f3dj-tale verifica-f3dk-tale verifica-f3dl-tale verifica-f3dm-tale verifica-f3dn-tale verifica-f3do-tale verifica-f3dp-tale verifica-f3dq-tale verifica-f3dr-tale verifica-f3ds-tale verifica-f3dt-tale verifica-f3du-tale verifica-f3dv-tale verifica-f3dw-tale verifica-f3dx-tale verifica-f3dy-tale verifica-f3dz-tale verifica-f3ea-tale verifica-f3eb-tale verifica-f3ec-tale verifica-f3ed-tale verifica-f3ee-tale verifica-f3ef-tale verifica-f3eg-tale verifica-f3eh-tale verifica-f3ei-tale verifica-f3ej-tale verifica-f3ek-tale verifica-f3el-tale verifica-f3em-tale verifica-f3en-tale verifica-f3eo-tale verifica-f3ep-tale verifica-f3eq-tale verifica-f3er-tale verifica-f3es-tale verifica-f3et-tale verifica-f3eu-tale verifica-f3ev-tale verifica-f3ew-tale verifica-f3ex-tale verifica-f3ey-tale verifica-f3ez-tale verifica-f3fa-tale verifica-f3fb-tale verifica-f3fc-tale verifica-f3fd-tale verifica-f3fe-tale verifica-f3ff-tale verifica-f3fg-tale verifica-f3fh-tale verifica-f3fi-tale verifica-f3fj-tale verifica-f3fk-tale verifica-f3fl-tale verifica-f3fm-tale verifica-f3fn-tale verifica-f3fo-tale verifica-f3fp-tale verifica-f3fq-tale verifica-f3fr-tale verifica-f3fs-tale verifica-f3ft-tale verifica-f3fu-tale verifica-f3fv-tale verifica-f3fw-tale verifica-f3fx-tale verifica-f3fy-tale verifica-f3fz-tale verifica-f3ga-tale verifica-f3gb-tale verifica-f3gc-tale verifica-f3gd-tale verifica-f3ge-tale verifica-f3gf-tale verifica-f3gg-tale verifica-f3gh-tale verifica-f3gi-tale verifica-f3gj-tale verifica-f3gk-tale verifica-f3gl-tale verifica-f3gm-tale verifica-f3gn-tale verifica-f3go-tale verifica-f3gp-tale verifica-f3gq-tale verifica-f3gr-tale verifica-f3gs-tale verifica-f3gt-tale verifica-f3gu-tale verifica-f3gv-tale verifica-f3gw-tale verifica-f3gx-tale verifica-f3gy-tale verifica-f3gz-tale verifica-f3ha-tale verifica-f3hb-tale verifica-f3hc-tale verifica-f3hd-tale verifica-f3he-tale verifica-f3hf-tale verifica-f3hg-tale verifica-f3hh-tale verifica-f3hi-tale verifica-f3hj-tale verifica-f3hk-tale verifica-f3hl-tale verifica-f3hm-tale verifica-f3hn-tale verifica-f3ho-tale verifica-f3hp-tale verifica-f3hq-tale verifica-f3hr-tale verifica-f3hs-tale verifica-f3ht-tale verifica-f3hu-tale verifica-f3hv-tale verifica-f3hw-tale verifica-f3hx-tale verifica-f3hy-tale verifica-f3hz-tale verifica-f3ia-tale verifica-f3ib-tale verifica-f3ic-tale verifica-f3id-tale verifica-f3ie-tale verifica-f3if-tale verifica-f3ig-tale verifica-f3ih-tale verifica-f3ii-tale verifica-f3ij-tale verifica-f3ik-tale verifica-f3il-tale verifica-f3im-tale verifica-f3in-tale verifica-f3io-tale verifica-f3ip-tale verifica-f3iq-tale verifica-f3ir-tale verifica-f3is-tale verifica-f3it-tale verifica-f3iu-tale verifica-f3iv-tale verifica-f3iw-tale verifica-f3ix-tale verifica-f3iy-tale verifica-f3iz-tale verifica-f3ja-tale verifica-f3jb-tale verifica-f3jc-tale verifica-f3jd-tale verifica-f3je-tale verifica-f3jf-tale verifica-f3jg-tale verifica-f3jh-tale verifica-f3ji-tale verifica-f3jj-tale verifica-f3jk-tale verifica-f3jl-tale verifica-f3jm-tale verifica-f3jn-tale verifica-f3jo-tale verifica-f3jp-tale verifica-f3jq-tale verifica-f3jr-tale verifica-f3js-tale verifica-f3jt-tale verifica-f3ju-tale verifica-f3jv-tale verifica-f3jw-tale verifica-f3jx-tale verifica-f3jy-tale verifica-f3jz-tale verifica-f3ka-tale verifica-f3kb-tale verifica-f3kc-tale verifica-f3kd-tale verifica-f3ke-tale verifica-f3kf-tale verifica-f3kg-tale verifica-f3kh-tale verifica-f3ki-tale verifica-f3kj-tale verifica-f3kk-tale verifica-f3kl-tale verifica-f3km-tale verifica-talec-seedbc prova-talec-exit42
	@echo "verifica-onda-f-host OK"

# F2b-12: aggregato seed-vm (richiede Darwin arm64).
verifica-onda-f-vm: seed-run-talec seed-run-talec-talo seed-run-taleld-strutturato \
	verifica-seed-lower-talec verifica-seed-lower-taleld-strutturato prova-talec-e2e-vm
	@echo "verifica-onda-f-vm OK"

# Encode catalogo oltre exit42 in Seed (host). NON prodotto; NON bump C2.
prova-taleas-catalogo:
	@test -f strumenti/prova-taleas-catalogo.py || { \
		echo "FAIL: manca strumenti/prova-taleas-catalogo.py (Slice 3)"; \
		exit 1; \
	}
	@test -f strumenti/seed-interprete.py || { \
		echo "FAIL: manca strumenti/seed-interprete.py (PNT-0010)"; \
		exit 1; \
	}
	python3 strumenti/prova-taleas-catalogo.py

prova-taleld-exit42:
	@test -f strumenti/prova-taleld-exit42.py || { \
		echo "FAIL: manca strumenti/prova-taleld-exit42.py (Binario F)"; \
		exit 1; \
	}
	python3 strumenti/prova-taleld-exit42.py

prova-exit42-run:
	@chmod +x strumenti/prova-exit42-run.py
	python3 strumenti/prova-exit42-run.py

# Smoke C3d: VM macchina + taleld.seedbc → cmp golden; firma+run → 42.
# Fallisce con messaggio chiaro se manca seed-vm.macho.pre.bin (C3b).
seed-run-taleld:
	@test -f strumenti/seed-run-taleld.sh || { \
		echo "FAIL: manca strumenti/seed-run-taleld.sh (smoke C3d)"; \
		exit 1; \
	}
	@chmod +x strumenti/seed-run-taleld.sh
	./strumenti/seed-run-taleld.sh

exit42-ref:
	@chmod +x strumenti/macho42-ref.py
	python3 strumenti/macho42-ref.py --run
