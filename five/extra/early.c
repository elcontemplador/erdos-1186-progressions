/* Recheck David Rosa's early minima with the interval completion engine.
   Search for violations at lengths 178,179,180,181,183,185, through d=44. */
#include "../verify/cover.c"
#include "../verify/merge.c"

enum { SMALL_COUNT=12, SMALLEST=89, LARGEST=93 };
typedef struct {
    Walk w;
    Geometry hosts[SMALL_COUNT];
    U *log;
    int bad;
} Small;

static void inspect_short(Small *s, int n, Wide x, int q) {
    if (!choose(&s->w,n,x,q,0)) return;
    int last;
    if (count_fixed(x,n,&last)!=q) { s->bad=1; return; }
    for (int id=0;id<SMALL_COUNT;id++) {
        const Geometry *p=&s->hosts[id];
        if (p->nf!=n || 2*q+p->strict>p->goal) continue;
        Job t={.F=x,.reversed=reverse(x,n),.q=q};
        solve(&t,p);
        /* With zero capacity, any leaf sets saved to UINT64_MAX. */
        s->log[4*id+q]++;
        s->log[4*id+3]+=t.visits;
        if (t.saved) { s->bad=1; return; }
    }
}

/* Any desired fixed class has <=2 hits. The centre prices are
   nondecreasing in the final length. Use the shortest possible width
   throughout, and select the best reading at each actual stopping length. */
static void grow_short(Small *s,int i,Wide x,int q,int left) {
    for (;;) {
        s->log[48+i]++;
        if (i>=SMALLEST) {
            inspect_short(s,i,x,q);
            if (i==LARGEST || s->bad) return;
        }
        Mask a,b;
        choices(&s->w,i,x,&a,&b);
        if (q==2 || left<s->w.minimum[i]) {
            if (a && b) return;
            if (!(a|b)) grow_short(s,i+1,2*x,q,left);
            x=2*x+(b==0);
        } else {
            int v=q+__builtin_popcount(a), w=q+__builtin_popcount(b);
            int l=v<=2 ? left-cost(s->w.charge[i],a) : -1;
            int r=w<=2 ? left-cost(s->w.charge[i],b) : -1;
            if (r<0) {
                if (l<0) return;
                q=v; left=l; x*=2;
            } else {
                if (l>=0) grow_short(s,i+1,2*x,v,l);
                q=w; left=r; x=2*x+1;
            }
        }
        i++;
    }
}

API int early(int prefix,U start,U stop,U *log,int span) {
    const int sizes[]={178,179,180,181,183,185};
    const int goals[]={0,1,2,3,4,5};
    if (prefix<1 || prefix>30 || start>=stop || stop>((U)1<<(prefix-1)) ||
        span<1 || span>SMALLEST) return -1;
    Small s={.log=log};
    for (int id=0;id<SMALL_COUNT;id++) {
        int n=sizes[id/2], f=id%2;
        Geometry *p=&s.hosts[id];
        geometry(p,n,f,goals[id/2],(n&1) && !f,span);
        /* Odd step 45 has index 22. Remove it from all mixed rules. */
        Bits keep=((Bits)1<<22)-1;
        for (int k=0;k<p->nr;k++) {
            Shape *z=&p->stage[k];
            z->pair&=keep; z->triple&=keep;
            z->forward&=keep; z->centre&=keep;
            z->across&=keep; z->far&=keep;
        }
    }
    Walk *w=&s.w;
    w->width=96; /* force choose() to recompute the actual price */
    w->radius=18;
    w->cut=22;
    masks(w,w->cut);
    for (int i=0;i<LARGEST;i++) {
        w->minimum[i]=INT_MAX;
        for (int d=1;d<=22 && 4*d<=i;d++) {
            int a=value(w,SMALLEST,i-2*d);
            w->charge[i][d-1]=(unsigned char)a;
            if (a<w->minimum[i]) w->minimum[i]=a;
            w->allowed[i]|=(Mask)1<<(d-1);
        }
    }
    for (U root=start;root<stop;root++) {
        int q=0,left=2*w->radius;
        Wide x=0;
        for (int i=0;i<prefix;i++) {
            Mask a,b;
            choices(w,i,x,&a,&b);
            unsigned v=(root>>(prefix-1-i))&1;
            q+=__builtin_popcount(v?b:a);
            left-=cost(w->charge[i],v?b:a);
            x=2*x+v;
        }
        if (q<=2 && left>=0) grow_short(&s,prefix,x,q,left);
        if (s.bad) return 1;
    }
    return 0;
}
