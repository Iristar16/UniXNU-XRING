#include <stdio.h>
static int evaluate(int x) {
    if (x < 0) return -x;
    if (x == 0) return 17;
    if (x % 2 == 0) return x / 2;
    return x * 3;
}
int main(void) {
    static const int values[] = {-5, -2, 0, 2, 4, 5, 7};
    int sum = 0;
    for (unsigned i = 0; i < sizeof(values)/sizeof(values[0]); ++i)
        sum += evaluate(values[i]);
    printf("%d\n", sum);
    return sum == 63 ? 0 : 1;
}
