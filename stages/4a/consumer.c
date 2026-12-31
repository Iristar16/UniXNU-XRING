/* Ordinary independent translation unit; declarations remain unresolved here. */
extern unsigned public_value;
extern const unsigned *const public_pointer;
extern unsigned public_add(unsigned);
unsigned *external_pointer=&public_value;
static unsigned bias=3;
unsigned calc(unsigned x){return public_add(x)+public_value+*public_pointer+bias;}
unsigned *bias_address(void){return &bias;}
