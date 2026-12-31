// Independent ordinary C++ arithmetic hierarchy; no OS, device, SDK or headers.
struct Left {
    virtual unsigned left(unsigned);
    long double unused;
    unsigned base;
};
struct Right {
    virtual unsigned right(unsigned);
    unsigned tag;
};
struct Derived : Left, Right {
    unsigned extra;
    unsigned left(unsigned) override;
    unsigned right(unsigned) override;
};
unsigned Left::left(unsigned x){return x+base;}
unsigned Right::right(unsigned x){return x^tag;}
unsigned Derived::left(unsigned x){return x+base+extra;}
unsigned Derived::right(unsigned x){return (x^tag)+extra;}
__attribute__((noinline)) unsigned dispatch_left(Left *p,unsigned x){return p->left(x);}
__attribute__((noinline)) unsigned dispatch_right(Right *p,unsigned x){return p->right(x);}
extern "C" unsigned calculate_classes(unsigned x,unsigned a,unsigned b,unsigned c){
    Derived v;v.unused=0;v.base=a;v.tag=b;v.extra=c;
    return dispatch_left(&v,x)+dispatch_right(&v,x);
}
extern "C" const unsigned class_layout[]={
    sizeof(Left),alignof(Left),sizeof(Right),alignof(Right),sizeof(Derived),alignof(Derived)
};
