#include "codifica.h"

bool tale_a64_codifica(const tale_a64_istr *in, uint32_t *word_out)
{
    uint32_t w;
    if (in == NULL || word_out == NULL)
        return false;
    if (in->hw > 3)
        return false;

    switch (in->forma) {
    case TALE_A64_MOVZ64:
        if (in->rd > 31)
            return false;
        w = 0xD2800000u
          | ((uint32_t)in->hw << 21)
          | ((uint32_t)in->imm16 << 5)
          | (uint32_t)in->rd;
        break;
    case TALE_A64_MOVK64:
        if (in->rd > 31)
            return false;
        w = 0xF2800000u
          | ((uint32_t)in->hw << 21)
          | ((uint32_t)in->imm16 << 5)
          | (uint32_t)in->rd;
        break;
    case TALE_A64_SVC:
        w = 0xD4000001u | ((uint32_t)in->imm16 << 5);
        break;
    case TALE_A64_RET:
        if (in->rd > 30)
            return false;
        w = 0xD65F0000u | ((uint32_t)in->rd << 5);
        break;
    default:
        return false;
    }
    *word_out = w;
    return true;
}

bool tale_a64_decodifica(uint32_t word, tale_a64_istr *out)
{
    if (out == NULL)
        return false;

    /* MOVZ 64: mask 0xFF800000 == 0xD2800000 */
    if ((word & 0xFF800000u) == 0xD2800000u) {
        out->forma = TALE_A64_MOVZ64;
        out->hw = (uint8_t)((word >> 21) & 0x3u);
        out->imm16 = (uint16_t)((word >> 5) & 0xFFFFu);
        out->rd = (uint8_t)(word & 0x1Fu);
        return true;
    }
    /* MOVK 64 */
    if ((word & 0xFF800000u) == 0xF2800000u) {
        out->forma = TALE_A64_MOVK64;
        out->hw = (uint8_t)((word >> 21) & 0x3u);
        out->imm16 = (uint16_t)((word >> 5) & 0xFFFFu);
        out->rd = (uint8_t)(word & 0x1Fu);
        return true;
    }
    /* SVC: top bits 0xD4000000 and low 5 bits == 1 */
    if ((word & 0xFFE0001Fu) == 0xD4000001u) {
        out->forma = TALE_A64_SVC;
        out->hw = 0;
        out->imm16 = (uint16_t)((word >> 5) & 0xFFFFu);
        out->rd = 0;
        return true;
    }
    /* RET Xn: 0xD65F0000 | (Xn<<5), bits 4-0 = 0 */
    if ((word & 0xFFFFFC1Fu) == 0xD65F0000u) {
        uint8_t xn = (uint8_t)((word >> 5) & 0x1Fu);
        if (xn > 30)
            return false;
        out->forma = TALE_A64_RET;
        out->hw = 0;
        out->imm16 = 0;
        out->rd = xn;
        return true;
    }

    out->forma = TALE_A64_SCONOSCIUTA;
    return false;
}

bool tale_a64_programma_exit42(uint32_t out[3])
{
    tale_a64_istr i0, i1, i2;
    if (out == NULL)
        return false;

    i0.forma = TALE_A64_MOVZ64;
    i0.rd = 0;
    i0.hw = 0;
    i0.imm16 = 42;
    i1.forma = TALE_A64_MOVZ64;
    i1.rd = 16;
    i1.hw = 0;
    i1.imm16 = 1;
    i2.forma = TALE_A64_SVC;
    i2.rd = 0;
    i2.hw = 0;
    i2.imm16 = 0x80;

    if (!tale_a64_codifica(&i0, &out[0]))
        return false;
    if (!tale_a64_codifica(&i1, &out[1]))
        return false;
    if (!tale_a64_codifica(&i2, &out[2]))
        return false;
    return true;
}
