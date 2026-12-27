#include <stdint.h>
#include <stddef.h>

// Input is little-endian, one bit per catalog entry.
size_t collect(const uint8_t *bytes, size_t length, uint32_t *ids, size_t capacity) {
    size_t count = 0;
    for (size_t i = 0; i < length && count < capacity; ++i) {
        unsigned value = bytes[i];
        while (value && count < capacity) {
            ids[count++] = (uint32_t)(8*i + __builtin_ctz(value));
            value &= value - 1;
        }
    }
    return count;
}
