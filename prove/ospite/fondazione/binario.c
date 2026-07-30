#include "binario.h"

bool tale_legge_u16_le(const uint8_t *buf, size_t len, size_t off, uint16_t *out)
{
    if (out == NULL || buf == NULL)
        return false;
    if (off > len || len - off < 2)
        return false;
    *out = (uint16_t)buf[off] | ((uint16_t)buf[off + 1] << 8);
    return true;
}

bool tale_legge_u32_le(const uint8_t *buf, size_t len, size_t off, uint32_t *out)
{
    if (out == NULL || buf == NULL)
        return false;
    if (off > len || len - off < 4)
        return false;
    *out = (uint32_t)buf[off]
         | ((uint32_t)buf[off + 1] << 8)
         | ((uint32_t)buf[off + 2] << 16)
         | ((uint32_t)buf[off + 3] << 24);
    return true;
}

bool tale_legge_u64_le(const uint8_t *buf, size_t len, size_t off, uint64_t *out)
{
    uint32_t lo, hi;
    if (out == NULL || buf == NULL)
        return false;
    if (!tale_legge_u32_le(buf, len, off, &lo))
        return false;
    if (!tale_legge_u32_le(buf, len, off + 4, &hi))
        return false;
    *out = (uint64_t)lo | ((uint64_t)hi << 32);
    return true;
}

bool tale_scrive_u16_le(uint8_t *buf, size_t len, size_t off, uint16_t v)
{
    if (buf == NULL)
        return false;
    if (off > len || len - off < 2)
        return false;
    buf[off] = (uint8_t)(v & 0xFFu);
    buf[off + 1] = (uint8_t)((v >> 8) & 0xFFu);
    return true;
}

bool tale_scrive_u32_le(uint8_t *buf, size_t len, size_t off, uint32_t v)
{
    if (buf == NULL)
        return false;
    if (off > len || len - off < 4)
        return false;
    buf[off] = (uint8_t)(v & 0xFFu);
    buf[off + 1] = (uint8_t)((v >> 8) & 0xFFu);
    buf[off + 2] = (uint8_t)((v >> 16) & 0xFFu);
    buf[off + 3] = (uint8_t)((v >> 24) & 0xFFu);
    return true;
}

bool tale_scrive_u64_le(uint8_t *buf, size_t len, size_t off, uint64_t v)
{
    if (!tale_scrive_u32_le(buf, len, off, (uint32_t)(v & 0xFFFFFFFFu)))
        return false;
    return tale_scrive_u32_le(buf, len, off + 4, (uint32_t)((v >> 32) & 0xFFFFFFFFu));
}

bool tale_somma_size(size_t *acc, size_t add)
{
    size_t s;
    if (acc == NULL)
        return false;
    s = *acc + add;
    if (s < *acc)
        return false;
    *acc = s;
    return true;
}
