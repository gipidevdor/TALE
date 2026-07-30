/* SPDX-License-Identifier: BSD-3-Clause */
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include "../fondazione/le.h"
#include "../aarch64/encode.h"
#include "../talo/talo.h"

static int fallimenti;
static void ok(const char *n) { printf("  OK  %s\n", n); }
static void ko(const char *n) { printf("  FAIL %s\n", n); fallimenti++; }

static int roundtrip(const tale_a64_istr *in)
{
    uint32_t w, w2;
    tale_a64_istr d;
    if (tale_a64_encode(in, &w) != TALE_A64_OK)
        return -1;
    if (tale_a64_decode(w, &d) != TALE_A64_OK)
        return -1;
    if (tale_a64_encode(&d, &w2) != TALE_A64_OK || w2 != w)
        return -1;
    if (d.forma != in->forma || d.rd != in->rd || d.hw != in->hw || d.imm16 != in->imm16)
        return -1;
    return 0;
}

static void prova_le(void)
{
    uint8_t buf[16];
    uint16_t u16;
    uint32_t u32, s32;
    uint64_t u64, s64;
    size_t ss;
    memset(buf, 0, sizeof buf);
    if (tale_le_u16_scrivi(buf, sizeof buf, 0, 0xBEEF) || tale_le_u16_leggi(buf, sizeof buf, 0, &u16) || u16 != 0xBEEF)
        ko("le_u16");
    else
        ok("le_u16");
    if (tale_le_u32_scrivi(buf, sizeof buf, 2, 0xDEADBEEFu) || tale_le_u32_leggi(buf, sizeof buf, 2, &u32) || u32 != 0xDEADBEEFu)
        ko("le_u32");
    else
        ok("le_u32");
    if (tale_le_u64_scrivi(buf, sizeof buf, 0, 0x0123456789ABCDEFull) || tale_le_u64_leggi(buf, sizeof buf, 0, &u64) || u64 != 0x0123456789ABCDEFull)
        ko("le_u64");
    else
        ok("le_u64");
    if (tale_le_u16_leggi(buf, 1, 0, &u16) == 0)
        ko("le_bound");
    else
        ok("le_bound");
    if (tale_overflow_add_u32(0xFFFFFFFFu, 1, &s32) != 1)
        ko("ov_u32");
    else
        ok("ov_u32");
    if (tale_overflow_add_u64(~0ull, 1, &s64) != 1)
        ko("ov_u64");
    else
        ok("ov_u64");
    if (tale_overflow_add_size((size_t)-1, 1, &ss) != 1)
        ko("ov_sz");
    else
        ok("ov_sz");
}

static void prova_a64(void)
{
    tale_a64_istr i;
    uint32_t w;
    static const uint8_t campione[12] = {
        0x40, 0x05, 0x80, 0xD2, 0x30, 0x00, 0x80, 0xD2, 0x01, 0x10, 0x00, 0xD4
    };
    uint8_t out[12];
    i = (tale_a64_istr){TALE_A64_MOVZ, 0, 0, 42};
    if (tale_a64_encode(&i, &w) || w != 0xD2800540u || roundtrip(&i))
        ko("movz42");
    else
        ok("movz42");
    i = (tale_a64_istr){TALE_A64_MOVZ, 16, 0, 1};
    if (tale_a64_encode(&i, &w) || w != 0xD2800030u || roundtrip(&i))
        ko("movz16");
    else
        ok("movz16");
    i = (tale_a64_istr){TALE_A64_MOVK, 0, 1, 0xABCD};
    if (roundtrip(&i))
        ko("movk");
    else
        ok("movk");
    i = (tale_a64_istr){TALE_A64_SVC, 0, 0, 0x80};
    if (tale_a64_encode(&i, &w) || w != 0xD4001001u || roundtrip(&i))
        ko("svc");
    else
        ok("svc");
    i = (tale_a64_istr){TALE_A64_RET, 30, 0, 0};
    if (tale_a64_encode(&i, &w) || w != 0xD65F03C0u || roundtrip(&i))
        ko("ret");
    else
        ok("ret");
    i = (tale_a64_istr){TALE_A64_MOVZ, 0, 0, 42};
    tale_a64_encode(&i, &w);
    out[0] = (uint8_t)(w & 0xFF);
    out[1] = (uint8_t)((w >> 8) & 0xFF);
    out[2] = (uint8_t)((w >> 16) & 0xFF);
    out[3] = (uint8_t)((w >> 24) & 0xFF);
    i = (tale_a64_istr){TALE_A64_MOVZ, 16, 0, 1};
    tale_a64_encode(&i, &w);
    out[4] = (uint8_t)(w & 0xFF);
    out[5] = (uint8_t)((w >> 8) & 0xFF);
    out[6] = (uint8_t)((w >> 16) & 0xFF);
    out[7] = (uint8_t)((w >> 24) & 0xFF);
    i = (tale_a64_istr){TALE_A64_SVC, 0, 0, 0x80};
    tale_a64_encode(&i, &w);
    out[8] = (uint8_t)(w & 0xFF);
    out[9] = (uint8_t)((w >> 8) & 0xFF);
    out[10] = (uint8_t)((w >> 16) & 0xFF);
    out[11] = (uint8_t)((w >> 24) & 0xFF);
    if (memcmp(out, campione, 12))
        ko("campione42");
    else
        ok("campione42");
    if (tale_a64_decode(0, &i) == TALE_A64_OK)
        ko("bad");
    else
        ok("bad");
}

static void prova_talo(void)
{
    uint8_t buf[64];
    tale_talo_header h, h2;
    memset(buf, 0, sizeof buf);
    h = (tale_talo_header){1, 1, 1, 1, 0, 64, 0};
    if (tale_talo_header_scrivi(buf, sizeof buf, &h))
        ko("talo_w");
    else
        ok("talo_w");
    if (tale_talo_header_leggi(buf, sizeof buf, &h2) || h2.versione_formato != 1)
        ko("talo_r");
    else
        ok("talo_r");
    if (tale_talo_header_valida(&h2, 64))
        ko("talo_v");
    else
        ok("talo_v");
    buf[0] = 'X';
    if (tale_talo_header_leggi(buf, sizeof buf, &h2) != TALE_TALO_E_MAGIA)
        ko("talo_m");
    else
        ok("talo_m");
}

int main(void)
{
    fallimenti = 0;
    printf("prove fondazione\n");
    prova_le();
    printf("prove aarch64\n");
    prova_a64();
    printf("prove talo\n");
    prova_talo();
    if (fallimenti) {
        printf("%d FAIL\n", fallimenti);
        return 1;
    }
    printf("tutte le prove OK\n");
    return 0;
}
