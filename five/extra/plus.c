/* Supplement to the main check. Compile this file alone.
   New fixed words have seven hits and at least one of the last step. */
#include "../verify/cover.c"
#include "../verify/merge.c"

typedef struct {
    Walk w;
    int checkpoint[3];
    Wide starts;
} Special;

/* In a prefix of length k*cut+gap, all possible starts of a hit at
   the cutoff have k+1 assigned bits. Reject if every such column
   contains a mismatch. The low 'gap' bits index the possible starts. */
static inline int alive(const Special *s, int k, Wide x) {
    int h = s->w.cut;
    Wide disagree = x ^ (x >> h);
    Wide bad = disagree;
    for (int i=1; i<k; i++) bad |= disagree >> (i*h);
    return (~bad & s->starts) != 0;
}

/* Hits at the last step have price radius. Reserve the first one
   in advance. A nonnegative budget then works at all earlier sites. */
static void grow(Special *s, int n, Wide x, int used, int required, int spare) {
    Walk *w=&s->w;
    for (;;) {
        w->totals[32+n]++;
        if (n==w->width) {
            if (used==7 && !required)
                record(w,n,x,used,7*w->radius-spare);
            return;
        }
        if (n==s->checkpoint[1] && !alive(s,2,x)) return;
        if (n==s->checkpoint[2] && !alive(s,3,x)) return;

        Mask z,o;
        choices(w,n,x,&z,&o);
        /* Below 4*cut there cannot yet be a hit of the required step. */
        if (n<4*w->cut && (used==6 || spare<w->minimum[n])) {
            if (z && o) return;
            if (!(z|o)) grow(s,n+1,2*x,used,required,spare);
            x=2*x+(o==0);
        } else {
            for (int v=0; v<=1; v++) {
                Mask hits=v ? o : z;
                int paid=required && (hits>>(w->cut-1));
                int must=required-paid;
                int q=used+__builtin_popcount(hits);
                if (q+must>7) continue;
                int rest=spare+paid*w->radius-cost(w->charge[n],hits);
                if (rest>=0) grow(s,n+1,2*x+v,q,must,rest);
            }
            return;
        }
        n++;
    }
}

/* width-4*cut is in [1,cut] and prefix<=cut. This ensures the three
   or four assigned letters in each column are a whole short prefix. */
API U special(int width, int cut, int radius, int prefix, U head,
              U *out, U cap, U *stats) {
    if (width<9 || width>96 || cut<1 || cut>22 ||
        width<=4*cut || width>5*cut || radius<5 || radius>100 ||
        prefix<1 || prefix>cut || head>>(prefix-1)) return UINT64_MAX;
    Special s={0};
    Walk *w=&s.w;
    int gap=width-4*cut;
    s.starts=((Wide)1<<gap)-1;
    s.checkpoint[1]=2*cut+gap;
    s.checkpoint[2]=3*cut+gap;
    w->width=width;
    w->cut=cut;
    w->radius=radius;
    w->totals=stats;
    w->data=out;
    w->capacity=cap;
    masks(w,cut);
    for (int i=0; i<width; i++) {
        w->minimum[i]=INT_MAX;
        for (int h=1; h<=cut && 4*h<=i; h++) {
            int a=h==cut ? radius : value(w,width,i-2*h);
            w->charge[i][h-1]=(unsigned char)a;
            if (a<w->minimum[i]) w->minimum[i]=a;
            w->allowed[i]|=(Mask)1<<(h-1);
        }
    }
    int used=0, spare=6*radius;
    Wide x=0;
    for (int n=0; n<prefix; n++) {
        Mask z,o;
        choices(w,n,x,&z,&o);
        unsigned v=(head>>(prefix-1-n))&1;
        Mask hits=v ? o : z;
        x=2*x+v;
        used+=__builtin_popcount(hits);
        spare-=cost(w->charge[n],hits);
    }
    if (spare>=0 && used<=6) grow(&s,prefix,x,used,1,spare);
    return w->filled;
}

/* Try both placements of each fixed word on 96 sites. In the main
   groups skip the shorter records intended only for 186,187,188. */
API U fifteen(const U *data, U count, U *out, U capacity, U *stats,
              int span, int supplementary) {
    if (count>UINT32_MAX || span<1 || span>96 ||
        supplementary<0 || supplementary>1) return UINT64_MAX-1;
    Geometry cases[2];
    for (int f=0; f<2; f++) geometry(&cases[f],192,f,15,0,span);
    Job t = {.out=out,.limit=capacity};
    for (U i=0; i<count; i++) {
        U top=data[2*i+1];
        int length=(top>>32)&255;
        int q=(top>>40)&255;
        Wide w=((Wide)(Bits)top<<64)|data[2*i];
        if (!supplementary && (length==93 || length==94)) continue;
        if (length!=96 || q>7 || w>>95 || top>>48) return UINT64_MAX-1;
        int last;
        if (count_fixed(w,length,&last)!=q || (q==7 && last)!=supplementary)
            return UINT64_MAX-1;
        t.q=q;
        t.index=i;
        t.F=w;
        t.reversed=reverse(w,length);
        for (int f=0; f<2; f++) {
            t.visits=0;
            U base=t.saved;
            solve(&t,&cases[f]);
            if (t.saved==UINT64_MAX) return t.saved;
            U *a=stats+3*(2*q+f);
            a[0]++;
            a[1]+=t.visits;
            a[2]+=t.saved-base;
        }
    }
    return t.saved;
}
