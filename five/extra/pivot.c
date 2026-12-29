/* For a fixed 118-letter class, use only forbidden five-term progressions.
   Vertex j is between fixed sites j and j+1. See HORIZON.md. */
#include <stdint.h>
#if defined(_WIN32)
#define API __declspec(dllexport)
#else
#define API
#endif
typedef uint64_t U;
typedef __uint128_t Bits;
enum { W=118, BETWEEN=117, BORDER=19 };

typedef struct { Bits nb[2][BETWEEN]; } Graph;

static int first(Bits a) {
    return (U)a ? __builtin_ctzll((U)a) : 64+__builtin_ctzll((U)(a>>64));
}

/* An odd step d gives fixed indices i,i+d,i+2d. The other two are
   between-site vertices i+(d-1)/2 and i+(3d-1)/2. */
static void graph(Graph *g,Bits x) {
    for(int d=1;d<=45;d+=2){
        int n=W-2*d;
        Bits fits=((Bits)1<<n)-1;
        Bits outside=((Bits)1<<BORDER)-1;
        outside|=outside<<(n-BORDER);
        for(int c=0;c<2;c++){
            Bits a=c ? x : ~x;
            Bits starts=a&(a>>d)&(a>>(2*d))&fits&outside;
            while(starts){
                int j=first(starts)+(d-1)/2;
                int k=j+d;
                g->nb[c][j]|=(Bits)1<<k;
                g->nb[c][k]|=(Bits)1<<j;
                starts&=starts-1;
            }
        }
    }
}

/* Bit 0 in the result rules out the placement with the fixed class
   first, bit 1 the placement with the fixed class second. */
static int conflict(Bits a){
    int mask=0;
    for(int d=1;d<=22;d++){
        Bits p=a&(a>>d);
        Bits z=p&(p>>(2*d))&(a>>(4*d));
        if(!z)continue;
        if((z&(((Bits)1<<19)-1)) || (z>>(99-4*d)))mask|=1;
        if((z&(((Bits)1<<18)-1)) || (z>>(98-4*d)))mask|=2;
        if(mask==3)break;
    }
    return mask;
}

static int force(const Graph *g, int start, int c){
    Bits bound[2]={0,0}, todo[2]={0,0};
    bound[c]=todo[c]=(Bits)1<<start;
    while(todo[0] || todo[1]){
        int b=todo[0]?0:1;
        int j=first(todo[b]);
        todo[b]&=todo[b]-1;
        Bits nbr=g->nb[b][j];
        if(nbr&bound[b])return 3;
        todo[1-b]|=nbr&~bound[1-b];
        bound[1-b]|=nbr;
    }
    int a=conflict(bound[0]);
    return a==3?3:(a|conflict(bound[1]));
}

API int pivot(U lo,U hi,int *found){
    Bits word=((Bits)hi<<64)|lo;
    if(word>>118)return -1;
    Graph g={0};
    graph(&g,word);
    int known=0;
    found[0]=found[1]=-1;
    for(int i=0;i<BETWEEN && known!=3;i++){
        int j=(i+39)%BETWEEN;
        int a=force(&g,j,0);
        if((a|known)==known)continue;
        int m=a&force(&g,j,1);
        for(int f=0;f<=1;f++)if((m>>f)&1)found[f]=j;
        known|=m;
    }
    return known;
}
