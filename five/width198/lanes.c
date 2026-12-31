/* Eight lanes. Requires AVX-512F/BW, VBMI and VBMI2. */
#include "pair.c"
#include <stdlib.h>
#include <immintrin.h>
enum { CHUNK=1024, ROWSZ=2*CHUNK+8 };
typedef __m512i V;
typedef __mmask8 K;
typedef struct {U low[ROWSZ], high[ROWSZ];} Plane;
typedef struct {
    U price[3], ok[3];
    int size;
} Slice;
typedef struct {
    U *dst, limit, saved, *hist;
    int width, cut, budget, radius, border;
    Plane *plane;
    Slice fee[99];
    U offsets[3][4];
} Search;
#define VEC(x) _mm512_set1_epi64((long long)(x))
#define ADD(a,b) _mm512_add_epi64((a),(b))
#define AND(a,b) _mm512_and_si512((a),(b))
#define OR(a,b) _mm512_or_si512((a),(b))
#define SHIFT(a,n) _mm512_slli_epi64((a),(n))
#define TRUTH(a,b,c,k) _mm512_ternarylogic_epi64((a),(b),(c),(k))
#define ZERO _mm512_setzero_si512()

typedef struct { V hits[2], fee[2]; } Bill;

static inline void group(Bill *bill,const Search *s,const Slice *p,V x,V y,int j){
    const U *idx=s->offsets[j];
    V a=_mm512_multishift_epi64_epi8(VEC(idx[0]),x);
    V b=_mm512_multishift_epi64_epi8(VEC(idx[1]),x);
    V c=_mm512_multishift_epi64_epi8(VEC(idx[2]),j==2?_mm512_shrdi_epi64(x,y,32):x);
    V d=_mm512_multishift_epi64_epi8(VEC(idx[3]),j==2?y:x);
    V live=VEC(p->ok[j]), price=VEC(p->price[j]);
    /* The high bit of each byte is the requested old bit.
       Inactive positions have a zero live byte. */
    V z=TRUTH(TRUTH(a,b,c,0xfe),d,live,0x02);
    V o=TRUTH(TRUTH(a,b,c,0x80),d,live,0x80);
    __mmask64 flags[2]={_mm512_movepi8_mask(z),_mm512_movepi8_mask(o)};
    for(int v=0;v<=1;v++){
        V h=_mm512_maskz_mov_epi8(flags[v],_mm512_set1_epi8(1));
        V pay=_mm512_maskz_mov_epi8(flags[v],price);
        bill->hits[v]=_mm512_add_epi8(bill->hits[v],h);
        bill->fee[v]=_mm512_adds_epu8(bill->fee[v],pay);
    }
}
static inline int step(Search *s,int i,int count,int bands){
    const Slice *p=&s->fee[i];
    Plane *src=s->plane+i,*dst=src+1;
    const V meta=VEC(UINT64_C(0xffffff0000000000));
    const V signs=VEC(UINT64_C(0x8080000000000000));
    int n=0;
    for(int k=0;k<count;k+=8){
        V x=_mm512_loadu_si512(src->low+k),y=_mm512_loadu_si512(src->high+k);
        K active=(count-k>=8)?255:(K)((1u<<(count-k))-1);
        Bill bill={{ZERO,ZERO},{ZERO,ZERO}};
        group(&bill,s,p,x,y,0);
        if(bands>=2)group(&bill,s,p,x,y,1);
        if(bands>=3)group(&bill,s,p,x,y,2);
        V hi=_mm512_shldi_epi64(y,x,1);
        hi=OR(AND(y,meta),AND(hi,VEC(UINT64_C(0x000000ffffffffff))));
        for(int v=0;v<2;v++){
            V num=_mm512_sad_epu8(bill.hits[v],ZERO);
            V pay=_mm512_sad_epu8(bill.fee[v],ZERO);
            V due=OR(SHIFT(num,56),SHIFT(pay,40));
            V next=_mm512_sub_epi64(hi,due);
            K good=active&_mm512_testn_epi64_mask(next,signs);
            V lo=OR(SHIFT(x,1),VEC(v));
            _mm512_storeu_si512(dst->low+n,_mm512_maskz_compress_epi64(good,lo));
            _mm512_storeu_si512(dst->high+n,_mm512_maskz_compress_epi64(good,next));
            n+=__builtin_popcount(good);
        }
    }
    return n;
}
static void batch(Search *s,int i,int count) {
    for(;;i++){
        if(!count)return;
        s->hist[10+i]+=(U)count;
        if(i==s->width){
            const Plane *p=&s->plane[i];
            for(int j=0;j<count;j++){
                U hi=p->high[j];
                int rem=(int)(hi>>56);
                int spare=(int)(hi>>40)&65535;
                if(spare<rem*s->radius)continue;
                int q=s->budget-rem;
                if(s->saved<s->limit){
                    s->dst[2*s->saved]=p->low[j];
                    s->dst[2*s->saved+1]=(hi&UINT64_C(0xffffffffff))|((U)q<<56);
                }
                s->hist[q]++;s->saved++;
            }
            return;
        }
        int n=(i<36)?step(s,i,count,1):(i<68)?step(s,i,count,2):step(s,i,count,3);
        if(n>CHUNK){
            batch(s,i+1,CHUNK);
            Plane *p=s->plane+i+1;
            n-=CHUNK;
            for(int j=0;j<n;j++){
                p->low[j]=p->low[j+CHUNK];
                p->high[j]=p->high[j+CHUNK];
            }
        }
        count=n;
    }
}

API U parity(int width,int cut,int budget,int radius,int border,int prefix,U head,
          U *dst,U limit,U *hist) {
    if(width<8 || width>99 || cut<1 || cut>24 || budget<0 || budget>9 ||
       radius<1 || budget*radius>=255 || radius>100 || border<0 || 2*border>=width ||
       prefix<1 || prefix>width || prefix>60 || head>>(prefix-1))return UINT64_MAX;
    Search s={.dst=dst,.limit=limit,.hist=hist,.width=width,.cut=cut,.budget=budget,
             .radius=radius,.border=border};
    int used=0,spare=budget*radius;
    for(int h=1;h<=24;h++){
        int group=(h-1)/8,slot=8*((h-1)%8);
        for(int j=1;j<=4;j++){
            int off=h*j-1-7;
            if(group==2 && j==3)off-=32;
            s.offsets[group][j-1]|=(U)(off&63)<<slot;
        }
    }
    for(int i=0;i<width;i++){
        for(int h=1;h<=cut && 4*h<=i;h++){
            int blocked=(i-4*h<border || i+border>=width);
            int a=width-1-2*(i-2*h);
            a=radius+(a<-radius?-radius:a>radius?radius:a);
            int group=(h-1)/8,slot=8*((h-1)%8);
            s.fee[i].ok[group]|=(U)128<<slot;
            s.fee[i].price[group]|=(U)(blocked?255:a)<<slot;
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
    if(used<=budget && spare>=0){
        s.plane=calloc(width+1,sizeof(Plane));
        if(!s.plane)return UINT64_MAX;
        s.plane[prefix].low[0]=head;
        s.plane[prefix].high[0]=((U)(budget-used)<<56)|((U)spare<<40);
        batch(&s,prefix,1);
        free(s.plane);
    }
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
