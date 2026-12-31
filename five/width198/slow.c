/* Scalar comparator for a fixed 99-site parity class. Compile alone. */
#include <stdint.h>
#ifdef _WIN32
#define EX __declspec(dllexport)
#else
#define EX
#endif

typedef uint64_t Count;
typedef struct {
    Count *levels, limit, saved, steps;
    int a[99], n, cut, bound, edge, scale, prefix;
    unsigned char *dst;
} Simple;

static void place(Simple *t,int k,int hits,int bias) {
    if(t->steps>300000000)return;
    if(k>=t->prefix){t->levels[10+k]++;t->steps++;}
    if(k==t->n){
        if(bias>0)return;
        t->levels[hits]++;
        if(t->saved<t->limit){
            for(int j=0;j<t->n;j++)t->dst[t->saved*t->n+j]=(unsigned char)(48+t->a[j]);
        }
        t->saved++;
        return;
    }
    int fixed=k<t->prefix;
    int first=fixed?t->a[k]:0,last=fixed?t->a[k]:1;
    for(int col=first;col<=last;col++){
        t->a[k]=col;
        int q=hits,r=bias;
        for(int start=k-4;start>=0;start-=4){
            int d=(k-start)/4;
            if(d>t->cut)break;
            if(t->a[start]!=col || t->a[start+d]!=col || t->a[start+2*d]!=col ||
               t->a[start+3*d]!=col)continue;
            if(start<t->edge || k>=t->n-t->edge){
                q=t->bound+1;
                break;
            }
            q++;
            int diff=t->n-1-(start+k);
            if(diff>t->scale)diff=t->scale;
            if(diff< -t->scale)diff= -t->scale;
            r+=diff;
        }
        if(q<=t->bound && r<=t->scale*(t->bound-q))place(t,k+1,q,r);
    }
}

EX Count slow_rim(int n,int cut,int bound,int scale,int edge,int prefix,const char *head,
                  unsigned char *words,Count limit,Count *levels) {
    if(n<1||n>99||cut<1||cut>24||bound<0||bound>9||scale<1||scale>100||
       edge<0||edge>n/2||prefix<1||prefix>n)return UINT64_MAX;
    Simple t={.n=n,.cut=cut,.bound=bound,.scale=scale,.edge=edge,.prefix=prefix,
              .levels=levels,.limit=limit,.dst=words};
    for(int i=0;i<prefix;i++){
        if(head[i]!='0'&&head[i]!='1')return UINT64_MAX;
        t.a[i]=head[i]-48;
    }
    place(&t,0,0,0);
    return t.steps>300000000?UINT64_MAX:t.saved;
}
