/* Independent ordinary C data and arithmetic, no system APIs. */
unsigned public_value=7;
static unsigned local_value=11;
const unsigned *const public_pointer=&public_value;
unsigned public_add(unsigned x){return x+public_value+local_value;}
unsigned *local_address(void){return &local_value;}
