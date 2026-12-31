/* Ordinary user-space arithmetic fixture; no hardware or OS-specific calls. */
#include <stdint.h>
#include <inttypes.h>
#include <stdio.h>
int main(void) {
    uint64_t x=UINT64_C(0x123456789abcdef0);
    uint64_t y=UINT64_C(0x1122334455667788);
    printf("%016" PRIx64 "\n", (x^y)+UINT64_C(17));
    return 0;
}
