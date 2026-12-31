/* Fixed parity enumeration at width 99. Index zero of x is newest.
   Symbol reversal is allowed. Report both readings on a tie. */
#include "pair.c"

typedef struct {
    U *dst, limit, saved, *hist;
    int width, cut, budget, radius, border;
    Bits allowed[99], block[99];
    unsigned char charge[99][24];
    int minimum[99];
} First;
static inline int price(const unsigned char *rate,Bits hits) {
    int a=0;
    while(hits){
        a+=rate[__builtin_ctz(hits)];
        hits&=hits-1;
    }
    return a;
}
static inline void edge_sites(First *s,int i,Wide x,Bits *z,Bits *o) {
    Bits a=(Bits)x, b=select_bits((U)x,ODD);
    Bits c=select_bits((U)(x>>2),EACH3);
    Bits d=select_bits((U)x,UINT64_C(0x8888888888888888));
    if(i>=68)d|=select_bits((U)(x>>64),UINT64_C(0x88888888))<<16;
    if(i>=92)c|=select_bits((U)(x>>68),9)<<22;
    *z=s->allowed[i]&~(a|b|c|d);
    *o=s->allowed[i]&a&b&c&d;
}

static void walk(First *s,int i,Wide x,int used,int spare){
    for(;;i++){
        s->hist[10+i]++;
        if(i==s->width){
            if(spare<(s->budget-used)*s->radius)return;
            if(s->saved<s->limit){
                s->dst[2*s->saved]=(U)x;
                s->dst[2*s->saved+1]=(U)(x>>64)|((U)used<<56);
            }
            s->hist[used]++;
            s->saved++;
            return;
        }
        Bits z,o;
        edge_sites(s,i,x,&z,&o);
        if(used==s->budget || spare<s->minimum[i]){
            if(z&&o)return;
            if(!(z|o))walk(s,i+1,2*x,used,spare);
            x=2*x+(o==0);
        }else{
            int a=used+__builtin_popcount(z), b=used+__builtin_popcount(o);
            int za=(a>s->budget || (z&s->block[i]))?-1:spare-price(s->charge[i],z);
            int ob=(b>s->budget || (o&s->block[i]))?-1:spare-price(s->charge[i],o);
            if(ob<0){
                if(za<0)return;
                x*=2;
                used=a;
                spare=za;
            }else{
                if(za>=0)walk(s,i+1,2*x,a,za);
                x=2*x+1;
                used=b;
                spare=ob;
            }
        }
    }
}

API U parity(int width,int cut,int budget,int radius,int border,int prefix,U head,
          U *dst,U limit,U *hist) {
    if(width<8 || width>99 || cut<1 || cut>24 || budget<0 || budget>9 ||
       radius<1 || radius>100 || border<0 || 2*border>=width ||
       prefix<1 || prefix>width || prefix>60 || head>>(prefix-1))return UINT64_MAX;
    First s={.dst=dst,.limit=limit,.hist=hist,.width=width,.cut=cut,.budget=budget,
             .radius=radius,.border=border};
    int used=0,spare=budget*radius;
    for(int i=0;i<width;i++){
        s.minimum[i]=INT_MAX;
        for(int h=1;h<=cut && 4*h<=i;h++){
            Bits t=1u<<(h-1);
            s.allowed[i]|=t;
            int blocked=(i-4*h<border || i+border>=width);
            int a=width-1-2*(i-2*h);
            a=radius+(a<-radius?-radius:a>radius?radius:a);
            if(blocked)s.block[i]|=t;
            else if(a<s.minimum[i])s.minimum[i]=a;
            s.charge[i][h-1]=(unsigned char)a;
            if(i<prefix){
                int j=prefix-1-i;
                U diff=0;
                for(int r=1;r<=4;r++)diff|=(head>>j)^(head>>(j+r*h));
                if(!(diff&1)){
                    if(blocked)return 0;
                    used++;
                    spare-=a;
                }
            }
        }
    }
    if(used<=budget && spare>=0)walk(&s,prefix,head,used,spare);
    return s.saved;
}

API U correct(const U *data,U count,U *out,U capacity,U *stats,int span,int goal){
    if(span<1 || span>99 || goal<0 || goal>63 || count>UINT32_MAX)return UINT64_MAX-1;
    Geometry cases[2];
    for(int f=0;f<2;f++)geometry(&cases[f],198,f,goal,0,span);
    Job t={.out=out,.limit=capacity};
    for(U i=0;i<count;i++){
        U top=data[2*i+1];
        int q=(int)(top>>56);
        Wide x=((Wide)(top&UINT64_C(0x00ffffffffffffff))<<64)|data[2*i];
        if((x>>98) || q>9 || 2*q>goal)return UINT64_MAX-1;
        t.q=q;
        t.index=i;
        t.F=x;
        t.reversed=reverse(t.F,99);
        int last;
        if(count_fixed(t.F,99,&last)!=q)return UINT64_MAX-1;
        for(int f=0;f<2;f++){
            U a=t.saved;
            t.visits=0;
            solve(&t,&cases[f]);
            if(t.saved==UINT64_MAX)return UINT64_MAX;
            U *h=stats+3*(2*q+f);
            h[0]++;
            h[1]+=t.visits;
            h[2]+=t.saved-a;
        }
    }
    return t.saved;
}
