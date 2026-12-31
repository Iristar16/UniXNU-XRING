/* Ordinary arithmetic fixture with a clearly optional self-created symbol. */
extern unsigned required_add(unsigned);
extern unsigned optional_add(unsigned) __attribute__((weak));
unsigned calculate(unsigned x){
    unsigned step=required_add(x);
    return optional_add ? optional_add(step) : step+1u;
}
