/* Independent completion of a binary interval, growing a block of one
   parity. Bit i of each word describes position i within its parity. */
#include <stdint.h>
#include <limits.h>
#if defined(__BMI2__)
#include <immintrin.h>
#endif
#ifdef _WIN32
#define API __declspec(dllexport)
#else
#define API
#endif

typedef __uint128_t Wide;
typedef uint64_t U;
typedef uint32_t Bits;
enum { LEN = 96, MAX_D = 45, CASES = 8 };
#define EVEN 0x5555555555555555ULL
#define ODD  0xaaaaaaaaaaaaaaaaULL
#define EACH3 0x9249249249249249ULL
#define EACH4 0x2222222222222222ULL

static inline Bits select_bits(U a, U mask) {
#if defined(__BMI2__)
    return (Bits)_pext_u64(a,mask);
#else
    Bits out = 0, bit = 1;
    while (mask) {
        if (a & (mask & -mask)) out |= bit;
        mask &= mask-1;
        bit <<= 1;
    }
    return out;
#endif
}

static inline U scatter(Bits a, U mask) {
#if defined(__BMI2__)
    return _pdep_u64(a,mask);
#else
    U out = 0;
    while (a && mask) {
        if (a & 1) out |= mask & -mask;
        mask &= mask-1;
        a >>= 1;
    }
    return out;
#endif
}

static inline U flip(U a) {
    a = __builtin_bswap64(a);
    a = ((a & 0x0f0f0f0f0f0f0f0fULL) << 4) | ((a >> 4) & 0x0f0f0f0f0f0f0f0fULL);
    a = ((a & 0x3333333333333333ULL) << 2) | ((a >> 2) & 0x3333333333333333ULL);
    return ((a & EVEN) << 1) | ((a >> 1) & EVEN);
}

static inline Wide reverse(Wide x, int length) {
    Wide r = ((Wide)flip((U)x) << 64) | flip((U)(x >> 64));
    return r >> (128-length);
}

/* At stage k, add site j to the old interval of k free sites, on the side
   indicated by dir. Bit g denotes odd step d=2g+1 in the full interval.
   A pair / triple is a mixed progression with 2 / 3 free sites. */
typedef struct {
    int j, dir, pivot;
    Bits pair, triple, forward, centre, across, far, internal;
} Shape;

typedef struct {
    int n, fixed, nf, nr, goal, strict;
    Shape stage[LEN];
} Geometry;

static void geometry(Geometry *p, int n, int f, int goal, int strict, int span) {
    p->n = n;
    p->fixed = f;
    p->nf = (n+1-f)/2;
    p->nr = n-p->nf;
    p->goal = goal;
    p->strict = strict;
    int left = (p->nr-1)/2;
    int right = left-1;
    for (int k = 0; k < p->nr; k++) {
        int dir = (k/span)%2 ? -1 : 1;
        if (right == p->nr-1) dir = -1;
        if (!left) dir = 1;
        int j = dir == 1 ? ++right : --left;
        int pos = 2*j+1-f;
        int inside = dir > 0 ? pos : n-1-pos;
        int outside = n-1-inside;
        Shape s = {.j=j, .dir=dir, .pivot=j+1-f};
        for (int d = 1; d <= MAX_D; d += 2) {
            Bits bit = (Bits)1 << (d/2);
            if (inside >= 3*d && outside >= d) {
                if (d <= k) s.pair |= bit;
                else s.across |= bit;
            }
            if (inside >= 4*d) {
                if (2*d <= k) s.triple |= bit;
                else if (d <= k) s.far |= bit;
            }
            if (inside >= d && outside >= 3*d) s.forward |= bit;
            if (d <= k && outside >= 2*d) s.centre |= bit;
        }
        int count = k/4 < MAX_D/2 ? k/4 : MAX_D/2;
        s.internal = ((Bits)1 << count)-1;
        p->stage[k] = s;
    }
}

typedef struct {
    Bits pair, triple, forward, centre, across, far;
} Rule;
typedef struct { Rule colour[2]; } Rules;
typedef struct { U a[2], b[2]; } Due;

typedef struct {
    U *out, limit, saved, index;
    U visits;
    int q, prepared;
    Wide F, reversed;
    const Geometry *geom;
    Rules row[LEN];
} Job;

/* Among fixed sites on either side of j the sites at distances d and
   3d are bits g and 3g+1. The last of the latter is bit 67. */
static inline Bits thirds(Wide x) {
    return select_bits((U)(x >> 1),EACH3) | (((Bits)(x >> 67) & 1) << 22);
}

static void prepare(Job *t, int k) {
    const Shape *s = &t->geom->stage[k];
    Wide l = t->reversed >> (t->geom->nf-s->pivot);
    Wide r = t->F >> s->pivot;
    Wide in = s->dir == 1 ? l : r;
    Wide out = s->dir == 1 ? r : l;
    Bits i1=(Bits)in, i3=thirds(in), o1=(Bits)out, o3=thirds(out);
    for (int v = 1; v >= 0; v--) {
        Rule *z=&t->row[k].colour[v];
        z->pair = s->pair & i1 & i3 & o1;
        z->triple = s->triple & i1 & i3;
        z->forward = s->forward & i1 & o1 & o3;
        z->centre = s->centre & i1 & o1;
        z->across = s->across & i1 & i3 & o1;
        z->far = s->far & i1 & i3;
        i1=~i1; i3=~i3; o1=~o1; o3=~o3;
    }
    t->prepared++;
}

/* Index zero of x touches the new site. For mixed hits we need previous
   free sites at offsets d and 2d. For internal hits we need h,2h,3h,4h. */
typedef struct { Bits near[2], extra[2], own[2]; } Past;

static inline Past preceding(Wide x, Bits active) {
    U low=(U)x, high=(U)(x >> 64);
    Bits a=(Bits)low, b=select_bits(low,ODD);
    Bits c=select_bits((U)(x >> 2),EACH3);
    U twice = b | ((U)select_bits(high,ODD) << 32);
    Bits four=select_bits(twice,ODD);
    Bits at_d=select_bits(low,EVEN), at_2d=select_bits(twice,EVEN);
    Past p = {{~at_d,at_d},{~at_2d,at_2d},
              {active & ~(a|b|c|four), active & a & b & c & four}};
    return p;
}

static inline int mixed(const Rule *z, Bits near, Bits extra) {
    return __builtin_popcount(z->pair & near) +
           __builtin_popcount(z->triple & near & extra);
}

/* Bit i of a[v] says that choosing v at distance i+1 beyond the active
   end will complete at least one mixed hit. b refers to the other end.
   A conflict certifies at least one hit, even when many clauses coalesce. */
static inline Due advance(Due old, const Rule *z, Bits near, int v, int k) {
    Due u = {{old.a[0] >> 1,old.a[1] >> 1},{old.b[0],old.b[1]}};
    u.a[v] |= scatter(z->forward | (z->centre & near), EVEN);
    if (z->across) u.b[v] |= scatter(z->across,EVEN) >> k;
    Bits far = z->far & near;
    if (far) {
        Wide mask = scatter(far,EACH4) | ((Wide)scatter(far >> 16,EACH4) << 64);
        u.b[v] |= (U)(mask >> k);
    }
    return u;
}

static inline int conflicts(Due u) {
    return __builtin_popcountll(u.a[0] & u.a[1]) +
           __builtin_popcountll(u.b[0] & u.b[1]);
}

static void save(Job *t, Wide freeword, int remaining, int allowance) {
    if (t->saved >= t->limit) {
        t->saved=UINT64_MAX;
        return;
    }
    const Geometry *p=t->geom;
    int m=p->goal-2*t->q-p->strict-allowance;
    int total=p->goal-remaining;
    U *out=t->out+5*t->saved++;
    out[0]=(U)t->F; out[1]=(U)(t->F >> 64);
    out[2]=(U)freeword; out[3]=(U)(freeword >> 64);
    out[4]=(t->index << 32) | (U)p->n | ((U)p->fixed << 8) | ((U)t->q << 9)
          | ((U)m << 16) | ((U)total << 24);
}

static void expand(Job *t, int k, Wide x, Wide y, Due due, int remaining, int allowance) {
    const Shape *s = &t->geom->stage[k];
    t->visits++;
    if (k == t->prepared) prepare(t,k);
    Past prev = preceding(x,s->internal);
    for (int v=0; v<2; v++) {
        const Rule *z = &t->row[k].colour[v];
        int m = mixed(z,prev.near[v],prev.extra[v]);
        int left = remaining-m-__builtin_popcount(prev.own[v]);
        int credit = allowance-m;
        if (left < 0 || credit < 0) continue;
        Wide end = 2*x+v;
        Wide other = y | ((Wide)v << k);
        if (k+1 == t->geom->nr) {
            save(t,s->dir>0 ? other : end,left,credit);
            continue;
        }
        Due u = advance(due,z,prev.near[v],v,k);
        int forced = conflicts(u);
        if (forced > left || forced > credit) continue;
        if (s[1].dir == s->dir)
            expand(t,k+1,end,other,u,left,credit);
        else {
            Due swapped={{u.b[0],u.b[1]},{u.a[0],u.a[1]}};
            expand(t,k+1,other,end,swapped,left,credit);
        }
    }
}

static void solve(Job *t, const Geometry *p) {
    t->geom=p;
    t->prepared=0;
    Due start={{0,0},{0,0}};
    int m=p->goal-2*t->q-p->strict;
    if (m >= 0) expand(t,0,0,0,start,p->goal-t->q,m);
}


/* Test entry. Trace one prescribed word with unrestricted budgets. Return
   the newly closed hits and all outstanding masks after each placement,
   expressed in absolute free-site coordinates. */
API int trace_line(int n, int f, int span, U flo, U fhi, U rlo, U rhi, U *log) {
    if (n<2 || n>2*LEN || f<0 || f>1 || span<1 || span>LEN) return 0;
    Geometry p;
    geometry(&p,n,f,0,0,span);
    Job t = {.geom=&p,.F=((Wide)fhi<<64)|flo};
    Wide word=((Wide)rhi<<64)|rlo;
    if (t.F >> p.nf || word >> p.nr) return 0;
    t.reversed=reverse(t.F,p.nf);
    Wide x=0, y=0;
    Due due={{0,0},{0,0}};
    for (int k=0; k<p.nr; k++) {
        const Shape *s=&p.stage[k];
        prepare(&t,k);
        Past prev=preceding(x,s->internal);
        int v=(word >> s->j) & 1;
        const Rule *z=&t.row[k].colour[v];
        due=advance(due,z,prev.near[v],v,k);
        U *row=log+7*k;
        row[0]=(U)s->j;
        row[1]=mixed(z,prev.near[v],prev.extra[v]);
        row[2]=__builtin_popcount(prev.own[v]);
        for (int c=0; c<2; c++) {
            Wide mask=0;
            for (int i=0; i<64; i++) {
                int a=s->j+s->dir*(i+1);
                int b=s->j-s->dir*(k+i+1);
                if ((due.a[c]>>i)&1) {
                    if (a<0 || a>=p.nr) return 0;
                    mask |= (Wide)1 << a;
                }
                if ((due.b[c]>>i)&1) {
                    if (b<0 || b>=p.nr) return 0;
                    mask |= (Wide)1 << b;
                }
            }
            row[3+2*c]=(U)mask;
            row[4+2*c]=(U)(mask >> 64);
        }
        x=2*x+v;
        y |= (Wide)v << k;
        if (k+1<p.nr && s[1].dir!=s->dir) {
            Wide tmp=x;
            x=y;
            y=tmp;
            Due swapped={{due.b[0],due.b[1]},{due.a[0],due.a[1]}};
            due=swapped;
        }
    }
    return p.nr;
}

/* Five equal bits require the four adjacent comparisons to agree. */
static int count_fixed(Wide word, int n, int *last) {
    int q=0;
    *last=0;
    for (int d=1; d<=MAX_D/2 && 4*d<n; d++) {
        Wide v=word ^ (word >> d);
        Wide w=v | (v >> (2*d));
        Wide same=~(w | (w >> d)) & (((Wide)1 << (n-4*d))-1);
        int a=__builtin_popcountll((U)same)+__builtin_popcountll((U)(same >> 64));
        q+=a;
        if (d==MAX_D/2) *last=a;
    }
    return q;
}

API U one(int n, int f, int goal, int strict, int span, U lo, U hi,
          U *out, U capacity, U *stats) {
    if (n<2 || n>2*LEN || f<0 || f>1 || goal<0 || goal>63 ||
        strict<0 || strict>1 || span<1 || span>LEN) return UINT64_MAX;
    Geometry p;
    geometry(&p,n,f,goal,strict,span);
    Job t = {.out=out,.limit=capacity,.F=((Wide)hi<<64)|lo};
    if (t.F >> p.nf) return UINT64_MAX;
    int last;
    t.q=count_fixed(t.F,p.nf,&last);
    t.reversed=reverse(t.F,p.nf);
    solve(&t,&p);
    stats[0]=t.visits;
    stats[1]=t.q;
    stats[2]=last;
    return t.saved;
}

/* Case number is 2*row+f for rows 186,187,188,192.
   Return UINT64_MAX for insufficient room, UINT64_MAX-1 for bad input. */
API U complete(const U *data, U count, U *out, U capacity, U *stats, int span) {
    if (count > UINT32_MAX || span<1 || span>LEN) return UINT64_MAX-1;
    Geometry cases[CASES];
    for (int f=0; f<2; f++) {
        geometry(&cases[f],186,f,7,0,span);
        geometry(&cases[2+f],187,f,8,1-f,span);
        geometry(&cases[4+f],188,f,11,0,span);
        geometry(&cases[6+f],192,f,14,0,span);
    }
    Job t = {.out=out,.limit=capacity};
    for (U i=0; i<count; i++) {
        U top=data[2*i+1];
        int length=(top>>32)&255;
        int q=(top>>40)&255;
        Wide w=((Wide)(Bits)top<<64)|data[2*i];
        if (top>>48 || !((length==93 && q<=4) || (length==94 && q<=5)
            || (length==96 && q<=7)) || w>>(length-1)) return UINT64_MAX-1;
        int last;
        if (count_fixed(w,length,&last)!=q || (q==7 && last)) return UINT64_MAX-1;
        t.q=q;
        t.index=i;
        t.F=w;
        t.reversed=reverse(w,length);
        int a=length==93 ? (q<=3 ? 0 : 3) : length==94 ? (q<=3 ? 2 : 4) : 6;
        int b=length==93 ? 3 : length==94 ? 5 : 7;
        for (int id=a; id<=b; id++) {
            if ((id==2 && length==93) || (id==3 && length==94)) continue;
            if (cases[id].nf!=length) return UINT64_MAX-1;
            t.visits=0;
            U start=t.saved;
            solve(&t,&cases[id]);
            if (t.saved==UINT64_MAX) return t.saved;
            stats[3*id]++;
            stats[3*id+1]+=t.visits;
            stats[3*id+2]+=t.saved-start;
        }
    }
    return t.saved;
}
