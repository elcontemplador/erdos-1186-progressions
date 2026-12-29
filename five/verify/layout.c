/* Record the supports of the elementary tests in merge.c before the
   popcounts and the union of obligations. Compile this file alone. */
#include "cover.c"
#include "merge.c"

enum { TYPES=7, SLOTS=23 };

static int destination(const Shape *s,int k,int v,int which,Bits bit) {
    Rule r={0};
    if (which==3) r.forward=bit;
    if (which==4) r.centre=bit;
    if (which==5) r.across=bit;
    if (which==6) r.far=bit;
    Due a=advance((Due){{0,0},{0,0}},&r,~(Bits)0,v,k);
    if (a.a[1-v] || a.b[1-v] || __builtin_popcountll(a.a[v])+
        __builtin_popcountll(a.b[v])!=1) return -1;
    int offset=a.a[v] ? 1+__builtin_ctzll(a.a[v]) :
                       -1-k-__builtin_ctzll(a.b[v]);
    return s->j+s->dir*offset;
}

/* Probe 0 uses one colour. Probe i+1 changes just physical site i.
   The new site is held at the tested colour, so is not among the old
   bits. The caller inserts it when reconstructing the incidences. */
API int probe(int n,int f,int span,int v,Bits *raw,int *order,int *targets) {
    if (n<2 || n>2*LEN || f<0 || f>1 || span<1 || span>LEN ||
        v<0 || v>1) return 0;
    Geometry g;
    geometry(&g,n,f,0,0,span);
    for (int probe_id=0;probe_id<=n;probe_id++) {
        Job t={.geom=&g};
        for (int j=0;j<g.nf;j++)
            if (v!=(probe_id==2*j+f+1)) t.F|=(Wide)1<<j;
        t.reversed=reverse(t.F,g.nf);
        Wide x=0,y=0;
        for (int k=0;k<g.nr;k++) {
            Shape *s=&g.stage[k];
            prepare(&t,k);
            Rule *r=&t.row[k].colour[v];
            Past prev=preceding(x,s->internal);
            Bits a=prev.near[v],b=prev.extra[v];
            Bits *q=raw+(probe_id*g.nr+k)*TYPES;
            q[0]=prev.own[v];
            q[1]=r->pair & a;
            q[2]=r->triple & a & b;
            q[3]=r->forward;
            q[4]=r->centre & a;
            q[5]=r->across;
            q[6]=r->far & a;
            if (mixed(r,a,b)!=__builtin_popcount(q[1])+__builtin_popcount(q[2]))
                return -1;
            order[k]=s->j;
            Wide actual=0;
            for (int j=3;j<TYPES;j++) {
                for (Bits z=q[j];z;z&=z-1) {
                    int h=__builtin_ctz(z);
                    if (h>=SLOTS) return -2;
                    int index=(k*TYPES+j)*SLOTS+h;
                    if (!probe_id) targets[index]=destination(s,k,v,j,1u<<h);
                    int dst=targets[index];
                    if (dst<0 || dst>=g.nr) return -3;
                    actual|=(Wide)1<<dst;
                }
            }
            Due u=advance((Due){{0,0},{0,0}},r,a,v,k);
            Wide combined=0;
            if (u.a[1-v] || u.b[1-v]) return -4;
            for (int j=0;j<64;j++) {
                for (int side=0;side<2;side++) {
                    if (!(((side ? u.b[v] : u.a[v])>>j)&1)) continue;
                    int dst=s->j+s->dir*(side ? -1-k-j : 1+j);
                    if (dst<0 || dst>=g.nr) return -5;
                    combined|=(Wide)1<<dst;
                }
            }
            if (combined!=actual) return -6;
            int installed=v!=(probe_id==2*s->j+2-f);
            x=2*x+installed;
            y|=(Wide)installed<<k;
            if (k+1<g.nr && s[1].dir!=s->dir) {
                Wide a0=x;
                x=y;
                y=a0;
            }
        }
    }
    return g.nr;
}
