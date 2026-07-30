/* SPDX-License-Identifier: BSD-3-Clause */
#include <stddef.h>
#include "encode.h"

int tale_a64_encode(const tale_a64_istr *istr, uint32_t *word)
{
    uint32_t w;
    if (istr == NULL || word == NULL)
        return TALE_A64_ERR_CAMPO;
    switch (istr->forma) {
    case TALE_A64_MOVZ:
        if (istr->rd > 31 || istr->hw > 3)
            return TALE_A64_ERR_CAMPO;
        w = 0xD2800000u | ((uint32_t)istr->hw << 21) | ((uint32_t)istr->imm16 << 5)
          | (uint32_t)istr->rd;
        break;
    case TALE_A64_MOVK:
        if (istr->rd > 31 || istr->hw > 3)
            return TALE_A64_ERR_CAMPO;
        w = 0xF2800000u | ((uint32_t)istr->hw << 21) | ((uint32_t)istr->imm16 << 5)
          | (uint32_t)istr->rd;
        break;
    case TALE_A64_SVC:
        w = 0xD4000001u | ((uint32_t)istr->imm16 << 5);
        break;
    case TALE_A64_RET:
        if (istr->rd > 30)
            return TALE_A64_ERR_CAMPO;
        w = 0xD65F0000u | ((uint32_t)istr->rd << 5);
        break;
    default:
        return TALE_A64_ERR_FORMA;
    }
    *word = w;
    return TALE_A64_OK;
}

int tale_a64_decode(uint32_t word, tale_a64_istr *istr)
{
    if (istr == NULL)
        return TALE_A64_ERR_CAMPO;
    if ((word & 0xFF800000u) == 0xD2800000u) {
        istr->forma = TALE_A64_MOVZ;
        istr->hw = (uint8_t)((word >> 21) & 3u);
        istr->imm16 = (uint16_t)((word >> 5) & 0xFFFFu);
        istr->rd = (uint8_t)(word & 0x1Fu);
        return TALE_A64_OK;
    }
    if ((word & 0xFF800000u) == 0xF2800000u) {
        istr->forma = TALE_A64_MOVK;
        istr->hw = (uint8_t)((word >> 21) & 3u);
        istr->imm16 = (uint16_t)((word >> 5) & 0xFFFFu);
        istr->rd = (uint8_t)(word & 0x1Fu);
        return TALE_A64_OK;
    }
    if ((word & 0xFFE0001Fu) == 0xD4000001u) {
        istr->forma = TALE_A64_SVC;
        istr->imm16 = (uint16_t)((word >> 5) & 0xFFFFu);
        istr->hw = 0;
        istr->rd = 0;
        return TALE_A64_OK;
    }
    if ((word & 0xFFFFFC1Fu) == 0xD65F0000u) {
        uint8_t xn = (uint8_t)((word >> 5) & 0x1Fu);
        if (xn > 30)
            return TALE_A64_ERR_CAMPO;
        istr->forma = TALE_A64_RET;
        istr->rd = xn;
        istr->hw = 0;
        istr->imm16 = 0;
        return TALE_A64_OK;
    }
    return TALE_A64_ERR_FORMA;
}
