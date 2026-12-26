/* Search only. A 12-sign dynamic program returns a minimizing path and
   the linear statistics needed for cutting planes. Called by a single thread. */
#include <stdint.h>
#include <stddef.h>
#include <stdlib.h>
#include <math.h>
#ifdef _WIN32
#define API __declspec(dllexport)
#else
#define API
#endif
enum { B=2048, MASK=2047, LIM=2048 };
typedef struct {
  double a[B], b[B], pair[4096];
  unsigned char choice[LIM][B];
  int x[LIM];
} Workspace;

static const int nh[7]={1,1,1,2,2,3,3};
static const int spans[7]={3,4,6,3,6,3,4};
static const int prefix[8]={30,38,54,118,126,190,198,214};
static int code(int s,int ix){
    int k=nh[ix],a=0;
    for(int j=1;j<=spans[ix];j++)a|=((s>>(j*k-1))&1)<<(j-1);
    return a;
}
static unsigned char masks[7][4096],done;
static double oracle(int take,int n,const double *w,int *out,Workspace *ws) {
    double *a=ws->a,*b=ws->b,*pair=ws->pair;
    a[0]=0; pair[0]=0;
    for(int h=1;h<=12;h++){
        int r=1<<(h-1);
        for(int s=0;s<r;s++)pair[s+r]=pair[s];
        if(h==3||h==6||h==12) {
            int k=h/3,m=h==3?0:h==6?10:20;
            for(int s=0;s<2*r;s++){
                int x=s>>(k-1)&1,y=s>>(2*k-1)&1,z=s>>(3*k-1)&1;
                pair[s]+=w[m+x+2*y+4*z];
            }
        }
        for(int a=1;a<=2;a++) if(h==a||h==2*a||h==4*a) {
            int m=h==a?0:h==2*a?10:20;
            for(int s=0;s<2*r;s++)pair[s]+=(s&r?-1:1)*w[m+7+a];
        }
        for(int ix=0;ix<7;ix++)if((take&(1<<ix)) && h==spans[ix]*nh[ix]) {
            const double *c=w+prefix[ix];
            for(int s=0;s<2*r;s++)pair[s]+=c[masks[ix][s]];
        }
        if(h>=n)break;
        if(h<12){
            for(int s=0;s<2*r;s++)b[s]=a[(s>>1)^((s&1)?r-1:0)]+pair[s];
            double *t=a;a=b;b=t;
        }
    }
    for(int j=12;j<n;j++){
        for(int s=0;s<B;s++) {
            int p=(s>>1)^((s&1)?MASK:0);
            double c=a[p]+pair[s],d=a[p^1024]+pair[s+B];
            b[s]=c<d?c:d;
            ws->choice[j][s]=(unsigned char)(d<=c);
        }
        double *t=a;a=b;b=t;
    }
    int s=0, stop=n>=12?B:1<<(n-1);
    for(int i=1;i<stop;i++)if(a[i]<a[s])s=i;
    double v=a[s];
    int *x=ws->x;
    x[n-1]=1;
    for(int i=n-1;i>0;i--){
        x[i-1]=x[i]*((s&1)?-1:1);
        s=((s>>1) | (i>=12?ws->choice[i][s]<<10:0))^((s&1)?MASK:0);
    }
    for(int j=0;j<214;j++)out[j]=0;
    for(int h=1;h<=4;h*=2) {
        int m=h==1?0:h==2?10:20;
        for(int i=3*h;i<n;i++){
            int b=x[i]!=x[i-h],c=x[i]!=x[i-2*h],d=x[i]!=x[i-3*h];
            out[m+b+2*c+4*d]++;
        }
        for(int a=1;a<=2;a++)for(int j=h*a;j<n;j++)
            out[m+7+a]+=x[j]*x[j-h*a];
    }
    for(int q=0;q<7;q++)if(take&(1<<q)) {
        int k=nh[q];
        for(int i=spans[q]*k;i<n;i++) {
            int ind=0;
            for(int j=1;j<=spans[q];j++)ind|=(x[i]!=x[i-j*k])<<(j-1);
            out[prefix[q]+ind]++;
        }
    }
    return v;
}

API int sweep(const int *take,int m,const int *lengths,const double *w,int *out,double *values) {
    if(!done){
        for(int ix=0;ix<7;ix++)for(int s=0;s<4096;s++)masks[ix][s]=code(s,ix);
        done=1;
    }
    Workspace *ws=malloc(sizeof(*ws)); if(!ws)return -1;
    for(int i=0;i<m;i++){
        int n=lengths[i]; if(n<1||n>LIM){free(ws);return -2;}
        values[i]=oracle(take[i],n,w+214*i,out+214*i,ws);
        double check=0;
        for(int h=0;h<214;h++)check+=out[214*i+h]*w[214*i+h];
        if(fabs(values[i]-check)>1e-6){free(ws);return -3;}
    }
    free(ws);return 0;
}
