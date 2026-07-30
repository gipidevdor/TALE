/* SPDX-License-Identifier: BSD-3-Clause */
#include "encode.h"
#include <stddef.h>

#define MOVZ64_BASE 0xD2800000u
#define MOVK64_BASE 0xF2800000u
#define SVC_BASE    0xD4000001u
#define RET_BASE    0xD65F0000u

#define MASK_MOVZ 0xFF800000u
#define VAL_MOVZ  0xD2800000u
#define MASK_MOVK 0xFF800000u
#define VAL_MOVK  0xF2800000u
#define MASK_SVC  0xFFE0001Fu
#define VAL_SVC   0xD4000001u
#define MASK_RET  0xFFFFFC1Fu
#define VAL_RET   0xD65F0000u

int tale_a64_encode(const tale_a64_istr *istr, uint32_t *word)
{
    uint32_t w;
    if (istr == NULL || word == NULL)
        return TALE_A64_ERR_CAMPO;

    switch (istr->forma) {
    case TALE_A64_MOVZ:
        if (istr->rd > 31 || istr->hw > 3)
            return TALE_A64_ERR_CAMPO;
        w = MOVZ64_BASE
          | ((uint32_t)istr->hw << 21)
          | ((uint32_t)istr->imm16 << 5)
          | (uint32_t)istr->rd;
        break;
    case TALE_A64_MOVK:
        if (istr->rd > 31 || istr->hw > 3)
            return TALE_A64_ERR_CAMPO;
        w = MOVK64_BASE
          | ((uint32_t)istr->hw << 21)
          | ((uint32_t)istr->imm16 << 5)
          | (uint32_t)istr->rd;
        break;
    case TALE_A64_SVC:
        w = SVC_BASE | ((uint32_t)istr->imm16 << 5);
        break;
    case TALE_A64_RET:
        if (istr->rd > 30)
            return TALE_A64_ERR_CAMPO;
        w = RET_BASE | ((uint32_t)istr->rd << 5);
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

    if ((word & MASK_MOVZ) == VAL_MOVZ) {
        istr->forma = TALE_A64_MOVZ;
        istr->hw = (uint8_t)((word >> 21) & 0x3u);
        istr->imm16 = (uint16_t)((word >> 5) & 0xFFFFu);
        istr->rd = (uint8_t)(word & 0x1Fu);
        return TALE_A64_OK;
    }
    if ((word & MASK_MOVK) == VAL_MOVK) {
        istr->forma = TALE_A64_MOVK;
        istr->hw = (uint8_t)((word >> 21) & 0x3u);
        istr->imm16 = (uint16_t)((word >> 5) & 0xFFFFu);
        istr->rd = (uint8_t)(word & 0x1Fu);
        return TALE_A64_OK;
    }
    if ((word & MASK_SVC) == VAL_SVC) {
        istr->forma = TALE_A64_SVC;
        istr->imm16 = (uint16_t)((word >> 5) & 0xFFFFu);
        istr->hw = 0;
        istr->rd = 0;
        return TALE_A64_OK;
    }
    if ((word & MASK_RET) == VAL_RET) {
        istr->forma = TALE_A64_RET;
        istr->rd = (uint8_t)((word >> 5) & 0x1Fu);
        if (istr->rd > 30)
            return TALE_A64_ERR_CAMPO;
        istr->hw = 0;
        istr->imm16 = 0;
        return TALE_A64_OK;
    }
    return TALE_A64_ERR_FORMA;
}
