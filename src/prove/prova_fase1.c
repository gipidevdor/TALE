#include <stdio.h>
#include <string.h>
#include <stdint.h>

#include "../fondazione/binario.h"
#include "../aarch64/codifica.h"
#include "../talo/intestazione.h"
#include "../macho/stub.h"

static int fallimenti;

static void verifica(int cond, const char *msg)
{
    if (!cond) {
        fprintf(stderr, "FALLITO: %s\n", msg);
        fallimenti++;
    }
}

static void prova_binario(void)
{
    uint8_t buf[16];
    uint16_t u16;
    uint32_t u32;
    uint64_t u64;
    size_t acc;

    memset(buf, 0, sizeof buf);
    verifica(tale_scrive_u16_le(buf, sizeof buf, 0, 0xBEEFu), "scrive u16");
    verifica(tale_legge_u16_le(buf, sizeof buf, 0, &u16) && u16 == 0xBEEFu, "legge u16");
    verifica(tale_scrive_u32_le(buf, sizeof buf, 2, 0xDEADBEEFu), "scrive u32");
    verifica(tale_legge_u32_le(buf, sizeof buf, 2, &u32) && u32 == 0xDEADBEEFu, "legge u32");
    verifica(tale_scrive_u64_le(buf, sizeof buf, 0, 0x0123456789ABCDEFull), "scrive u64");
    verifica(tale_legge_u64_le(buf, sizeof buf, 0, &u64) && u64 == 0x0123456789ABCDEFull, "legge u64");
    verifica(!tale_legge_u32_le(buf, 3, 0, &u32), "u32 fuori limiti");
    acc = SIZE_MAX;
    verifica(!tale_somma_size(&acc, 1), "overflow size_t");
    acc = 10;
    verifica(tale_somma_size(&acc, 5) && acc == 15, "somma size");
}

static void prova_roundtrip_a64(void)
{
    static const struct {
        tale_a64_istr in;
        uint32_t atteso;
    } casi[] = {
        {{TALE_A64_MOVZ64, 0, 0, 42}, 0xD2800540u},
        {{TALE_A64_MOVZ64, 16, 0, 1}, 0xD2800030u},
        {{TALE_A64_SVC, 0, 0, 0x80}, 0xD4001001u},
        {{TALE_A64_RET, 30, 0, 0}, 0xD65F03C0u},
        {{TALE_A64_MOVK64, 0, 1, 0x1234}, 0xF2A24680u},
    };
    size_t i;
    uint32_t word, word2;
    tale_a64_istr dec;
    uint32_t prog[3];
    static const uint8_t payload_le[12] = {
        0x40, 0x05, 0x80, 0xD2,
        0x30, 0x00, 0x80, 0xD2,
        0x01, 0x10, 0x00, 0xD4
    };

    for (i = 0; i < sizeof casi / sizeof casi[0]; i++) {
        verifica(tale_a64_codifica(&casi[i].in, &word), "codifica");
        verifica(word == casi[i].atteso, "word attesa");
        verifica(tale_a64_decodifica(word, &dec), "decodifica");
        verifica(dec.forma == casi[i].in.forma, "forma");
        if (casi[i].in.forma == TALE_A64_MOVZ64 || casi[i].in.forma == TALE_A64_MOVK64) {
            verifica(dec.rd == casi[i].in.rd && dec.hw == casi[i].in.hw
                     && dec.imm16 == casi[i].in.imm16, "campi mov");
        } else if (casi[i].in.forma == TALE_A64_SVC) {
            verifica(dec.imm16 == casi[i].in.imm16, "imm svc");
        } else if (casi[i].in.forma == TALE_A64_RET) {
            verifica(dec.rd == casi[i].in.rd, "xn ret");
        }
        verifica(tale_a64_codifica(&dec, &word2) && word2 == word, "round-trip");
    }

    verifica(tale_a64_programma_exit42(prog), "programma exit42");
    verifica(prog[0] == 0xD2800540u && prog[1] == 0xD2800030u && prog[2] == 0xD4001001u,
             "word exit42");
    for (i = 0; i < 3; i++) {
        uint8_t *p = (uint8_t *)&prog[i];
        /* su host LE (Apple Silicon) i byte coincidono col payload normativo */
        verifica(p[0] == payload_le[i * 4 + 0] && p[1] == payload_le[i * 4 + 1]
                 && p[2] == payload_le[i * 4 + 2] && p[3] == payload_le[i * 4 + 3],
                 "payload LE exit42");
    }
    verifica(!tale_a64_decodifica(0x00000000u, &dec), "word sconosciuta");
}

static void prova_talo(void)
{
    uint8_t buf[64];
    tale_talo_intestazione w, r;

    memset(buf, 0, sizeof buf);
    w.versione_formato = TALE_TALO_VERSIONE_FORMATO;
    w.architettura = TALE_TALO_ARCH_AARCH64;
    w.ordine_byte = TALE_TALO_LE;
    w.conteggio_sezioni = 1;
    w.dimensione_file = 64;
    w.impronta = 0;
    verifica(tale_talo_scrive_intestazione(buf, sizeof buf, &w), "scrive talo");
    verifica(tale_talo_legge_intestazione(buf, 64, &r), "legge talo");
    verifica(r.conteggio_sezioni == 1 && r.dimensione_file == 64, "campi talo");
    buf[0] = 'X';
    verifica(!tale_talo_legge_intestazione(buf, 64, &r), "magia invalida");
}

static void prova_macho_stub(void)
{
    tale_macho_minimo m;
    verifica(tale_macho_intestazione_minima(&m), "macho stub");
    verifica(m.magic == TALE_MH_MAGIC_64, "magic macho");
    verifica(m.cputype == TALE_CPU_TYPE_ARM64, "cputype");
    verifica(m.filetype == TALE_MH_EXECUTE, "filetype");
}

int main(void)
{
    fallimenti = 0;
    prova_binario();
    prova_roundtrip_a64();
    prova_talo();
    prova_macho_stub();
    if (fallimenti != 0) {
        fprintf(stderr, "%d verifiche fallite\n", fallimenti);
        return 1;
    }
    puts("prove Fase 1: OK");
    return 0;
}
