/* A possible 196-site word in which every hit is in the middle 188 sites.
   Only internal steps <=45 are charged. Use both placements of the fixed
   class after the two outer sites at each end of the WHOLE word are removed. */
#include "../verify/cover.c"
#include "../verify/merge.c"

typedef struct {
    U *dst, limit, saved, *hist;
    int width, cut, budget, radius, border;
    Mask allowed[98], block[98];
    unsigned char charge[98][22];
    int minimum[98];
    Walk bits;
} Outer;

static inline void edge_sites(Outer *s,int i,Wide x,Mask *zero,Mask *onebit) {
    Mask b=gather((U)x,s->bits.span2);
    Mask c=gather((U)(x>>2),s->bits.span3);
    Mask d=gather((U)x,s->bits.span4)|(gather((U)(x>>64),s->bits.rest4)<<16);
    Mask v=s->allowed[i],a=(Mask)x;
    *zero=v&~(a|b|c|d);
    *onebit=v&a&b&c&d;
}

/* The alphabet is normalized at the first site. On ties of charge
   both readings may be reported, which causes harmless duplicates. */
static void outside(Outer *s,int i,Wide x,int used,int spare){
    for(;;i++){
        s->hist[9+i]++;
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
        Mask z,o;
        edge_sites(s,i,x,&z,&o);
        if(used==s->budget || spare<s->minimum[i]){
            if(z&&o)return;
            if(!(z|o))outside(s,i+1,2*x,used,spare);
            x=2*x+(o==0);
        }else{
            int a=used+__builtin_popcount(z), b=used+__builtin_popcount(o);
            int za=(a>s->budget || (z&s->block[i]))?-1:spare-cost(s->charge[i],z);
            int ob=(b>s->budget || (o&s->block[i]))?-1:spare-cost(s->charge[i],o);
            if(ob<0){
                if(za<0)return;
                x*=2;
                used=a;
                spare=za;
            }else{
                if(za>=0)outside(s,i+1,2*x,a,za);
                x=2*x+1;
                used=b;
                spare=ob;
            }
        }
    }
}

API U rim(int width,int cut,int budget,int radius,int border,int prefix,U head,
          U *dst,U limit,U *hist) {
    if(width<8 || width>98 || cut<1 || cut>22 || budget<0 || budget>8 ||
       radius<1 || radius>100 || border<0 || 2*border>=width ||
       prefix<1 || prefix>width || prefix>30 || head>>(prefix-1))return UINT64_MAX;
    Outer s={.dst=dst,.limit=limit,.hist=hist,.width=width,.cut=cut,.budget=budget,
             .radius=radius,.border=border};
    s.bits.radius=radius;
    masks(&s.bits,cut);
    int used=0,spare=budget*radius;
    for(int i=0;i<width;i++){
        s.minimum[i]=INT_MAX;
        for(int h=1;h<=cut && 4*h<=i;h++){
            Mask t=1u<<(h-1);
            s.allowed[i]|=t;
            int blocked=(i-4*h<border || i+border>=width);
            int a=value(&s.bits,width,i-2*h);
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
    if(used<=budget && spare>=0)outside(&s,prefix,head,used,spare);
    return s.saved;
}

/* Removing the extreme site of each parity at each end gives length 192.
   Rules on the four newly removed sites may be ignored for this stage. */
API U inward(const U *data,U count,U *out,U capacity,U *stats,int span,int goal){
    if(span<1 || span>96 || goal<0 || goal>63 || count>UINT32_MAX)return UINT64_MAX-1;
    Geometry cases[2];
    for(int f=0;f<2;f++)geometry(&cases[f],192,f,goal,0,span);
    Job t={.out=out,.limit=capacity};
    for(U i=0;i<count;i++){
        U top=data[2*i+1];
        int q=(int)(top>>56);
        Wide x=((Wide)(top&UINT64_C(0x00ffffffffffffff))<<64)|data[2*i];
        if((x>>97) || q>8 || 2*q>goal)return UINT64_MAX-1;
        t.q=q;
        t.index=i;
        t.F=(x>>1)&(((Wide)1<<96)-1);
        t.reversed=reverse(t.F,96);
        int last;
        if(count_fixed(t.F,96,&last)!=q)return UINT64_MAX-1;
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
