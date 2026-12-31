/* Independent ordinary C data layout, no target headers or platform APIs. */
struct sample { char tag; long double value; unsigned id; void *ptr; };
struct small { char tag; unsigned long count; short tail; };
struct packed { unsigned first:3; unsigned second:5; };
enum example { ZERO, LARGE=300 };
const unsigned layout[] = {
  sizeof(char),sizeof(short),sizeof(int),sizeof(long),sizeof(long long),sizeof(void *),
  sizeof(float),sizeof(double),sizeof(long double),_Alignof(long double),__LDBL_MANT_DIG__,
  __LDBL_MAX_EXP__,sizeof(__int128),_Alignof(__int128),sizeof(enum example),
  sizeof(struct sample),_Alignof(struct sample),__builtin_offsetof(struct sample,value),
  __builtin_offsetof(struct sample,id),__builtin_offsetof(struct sample,ptr),
  sizeof(struct small),_Alignof(struct small),__builtin_offsetof(struct small,count),
  __builtin_offsetof(struct small,tail),sizeof(struct packed),_Alignof(struct packed),
  __BIGGEST_ALIGNMENT__
};
unsigned long long ordinary_add(unsigned long long a,unsigned long long b){return a+b;}
