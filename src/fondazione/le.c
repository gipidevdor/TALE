/* SPDX-License-Identifier: BSD-3-Clause */
#include "le.h"

int tale_overflow_add_size(size_t a, size_t b, size_t *somma)
{
    if (somma == NULL)
        return 1;
    if (a > (size_t)-1 - b)
        return 1;
    *somma = a + b;
    return 0;
}

int tale_overflow_add_u32(uint32_t a, uint32_t b, uint32_t *somma)
{
    if (somma == NULL)
        return 1;
    if (a > UINT32_MAX - b)
        return 1;
    *somma = a + b;
    return 0;
}

int tale_overflow_add_u64(uint64_t a, uint64_t b, uint64_t *somma)
{
    if (somma == NULL)
        return 1;
    if (a > UINT64_MAX - b)
        return 1;
    *somma = a + b;
    return 0;
}

int tale_le_u16_leggi(const uint8_t *buf, size_t len, size_t off, uint16_t *out)
{
    size_t fine;
    if (out == NULL || buf == NULL)
        return -1;
    if (tale_overflow_add_size(off, 2, &fine) != 0 || fine > len)
        return -1;
    *out = (uint16_t)buf[off] | ((uint16_t)buf[off + 1] << 8);
    return 0;
}

int tale_le_u32_leggi(const uint8_t *buf, size_t len, size_t off, uint32_t *out)
{
    size_t fine;
    if (out == NULL || buf == NULL)
        return -1;
    if (tale_overflow_add_size(off, 4, &fine) != 0 || fine > len)
        return -1;
    *out = (uint32_t)buf[off] | ((uint32_t)buf[off + 1] << 8)
         | ((uint32_t)buf[off + 2] << 16) | ((uint32_t)buf[off + 3] << 24);
    return 0;
}

int tale_le_u64_leggi(const uint8_t *buf, size_t len, size_t off, uint64_t *out)
{
    uint32_t lo, hi;
    if (out == NULL)
        return -1;
    if (tale_le_u32_leggi(buf, len, off, &lo) != 0)
        return -1;
    if (tale_le_u32_leggi(buf, len, off + 4, &hi) != 0)
        return -1;
    *out = (uint64_t)lo | ((uint64_t)hi << 32);
    return 0;
}

int tale_le_u16_scrivi(uint8_t *buf, size_t len, size_t off, uint16_t v)
{
    size_t fine;
    if (buf == NULL)
        return -1;
    if (tale_overflow_add_size(off, 2, &fine) != 0 || fine > len)
        return -1;
    buf[off] = (uint8_t)(v & 0xFFu);
    buf[off + 1] = (uint8_t)((v >> 8) & 0xFFu);
    return 0;
}

int tale_le_u32_scrivi(uint8_t *buf, size_t len, size_t off, uint32_t v)
{
    size_t fine;
    if (buf == NULL)
        return -1;
    if (tale_overflow_add_size(off, 4, &fine) != 0 || fine > len)
        return -1;
    buf[off] = (uint8_t)(v & 0xFFu);
    buf[off + 1] = (uint8_t)((v >> 8) & 0xFFu);
    buf[off + 2] = (uint8_t)((v >> 16) & 0xFFu);
    buf[off + 3] = (uint8_t)((v >> 24) & 0xFFu);
    return 0;
}

int tale_le_u64_scrivi(uint8_t *buf, size_t len, size_t off, uint64_t v)
{
    if (tale_le_u32_scrivi(buf, len, off, (uint32_t)(v & 0xFFFFFFFFu)) != 0)
        return -1;
    return tale_le_u32_scrivi(buf, len, off + 4, (uint32_t)((v >> 32) & 0xFFFFFFFFu));
}
