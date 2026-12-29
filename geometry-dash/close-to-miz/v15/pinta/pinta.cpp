// pinta: aproxima una imagen (con silueta) por N piezas sencillas: rectangulos girados, triangulos, elipses y manchas suaves.
// 1) busca pieza por pieza la que mas error quita  2) ajusta todas a la vez (descenso con bordes de un pixel)  3) quita las que no aportan y repite.
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <vector>
#include <string>
#include <random>
#include <algorithm>
#include <omp.h>
using namespace std;
typedef float F;
struct S{int t;F p[6];F c[3];F a;int al;};                    // t 0 rect(cx,cy,hx,hy,th) 1 tri(x1..y3) 2 elipse(cx,cy,rx,ry,th) 3 mancha(igual) 4 degradado(rect, fuerte en +v)
static int W,H;static vector<F> T[3],M,Wt,C[3],A;static F bg[3];static F lamA=0,lamF=2.5f;static vector<F> LM;static bool usaM=false;static vector<F> lut;static const int NL=256;
static inline F sat(F x){return x<0?0:x>1?1:x;}
static F minh=.33f;
struct Box{int x0,y0,x1,y1;};
static Box caja(const S&s,F e=1.f){F x0,y0,x1,y1;if(s.t==1){x0=min({s.p[0],s.p[2],s.p[4]});x1=max({s.p[0],s.p[2],s.p[4]});y0=min({s.p[1],s.p[3],s.p[5]});y1=max({s.p[1],s.p[3],s.p[5]});}
  else{F c=fabs(cos(s.p[4])),d=fabs(sin(s.p[4])),ex,ey;if(s.t==2||s.t==3){ex=sqrt(c*c*s.p[2]*s.p[2]+d*d*s.p[3]*s.p[3]);ey=sqrt(d*d*s.p[2]*s.p[2]+c*c*s.p[3]*s.p[3]);}else{ex=c*s.p[2]+d*s.p[3];ey=d*s.p[2]+c*s.p[3];}x0=s.p[0]-ex;x1=s.p[0]+ex;y0=s.p[1]-ey;y1=s.p[1]+ey;}
  Box b;b.x0=max(0,(int)floor(x0-e));b.y0=max(0,(int)floor(y0-e));b.x1=min(W-1,(int)ceil(x1+e));b.y1=min(H-1,(int)ceil(y1+e));return b;}
// cobertura de una fila (paso st) -> m[]
static inline void fila(const S&s,F y,int x0,int n,int st,F iw,F*__restrict m){
  if(s.t==1){F ax=s.p[0],ay=s.p[1],bx=s.p[2],by=s.p[3],cx=s.p[4],cy=s.p[5];F ar=(bx-ax)*(cy-ay)-(by-ay)*(cx-ax);F sg=ar<0?-1:1;F q[3][3];F P[3][4]={{ax,ay,bx,by},{bx,by,cx,cy},{cx,cy,ax,ay}};
    for(int k=0;k<3;k++){F dx=P[k][2]-P[k][0],dy=P[k][3]-P[k][1],L=sqrt(dx*dx+dy*dy)+1e-6f;q[k][0]=-dy/L*sg;q[k][1]=dx/L*sg;q[k][2]=-(q[k][0]*P[k][0]+q[k][1]*P[k][1]);}
    F e0=q[0][1]*y+q[0][2],e1=q[1][1]*y+q[1][2],e2=q[2][1]*y+q[2][2];
    #pragma omp simd
    for(int i=0;i<n;i++){F x=x0+i*st;F a=(q[0][0]*x+e0)*iw+.5f,b=(q[1][0]*x+e1)*iw+.5f,c=(q[2][0]*x+e2)*iw+.5f;a=a<0?0:a>1?1:a;b=b<0?0:b>1?1:b;c=c<0?0:c>1?1:c;m[i]=a*b*c;}
    return;}
  F co=cos(s.p[4]),si=sin(s.p[4]);F dy=y-s.p[1];F hx=s.p[2],hy=s.p[3];F u0=(x0-s.p[0])*co+dy*si,v0=-(x0-s.p[0])*si+dy*co;F du=co*st,dv=-si*st;
  if(s.t==0){F gx=min(1.f,2*hx*iw),gy=min(1.f,2*hy*iw);
    #pragma omp simd
    for(int i=0;i<n;i++){F u=u0+i*du,v=v0+i*dv;F a=(hx-fabsf(u))*iw+.5f,b=(hy-fabsf(v))*iw+.5f;a=a<0?0:a>gx?gx:a;b=b<0?0:b>gy?gy:b;m[i]=a*b;}
  }else if(s.t==4){F gx=min(1.f,2*hx*iw),gy=min(1.f,2*hy*iw),ih=.5f/hy;
    #pragma omp simd
    for(int i=0;i<n;i++){F u=u0+i*du,v=v0+i*dv;F a=(hx-fabsf(u))*iw+.5f,b=(hy-fabsf(v))*iw+.5f,r=v*ih+.5f;a=a<0?0:a>gx?gx:a;b=b<0?0:b>gy?gy:b;r=r<0?0:r>1?1:r;m[i]=a*b*r;}
  }else if(s.t==2){F a2=1/(hx*hx),b2=1/(hy*hy);
    #pragma omp simd
    for(int i=0;i<n;i++){F u=u0+i*du,v=v0+i*dv;F U=u*a2,V=v*b2;F f=u*U+v*V-1;F g=2*sqrtf(U*U+V*V)+1e-6f;F d=-f/g*iw+.5f;m[i]=d<0?0:d>1?1:d;}
  }else{F a2=1/(hx*hx),b2=1/(hy*hy);const F*L=lut.data();
    for(int i=0;i<n;i++){F u=u0+i*du,v=v0+i*dv;F f=sqrtf(u*u*a2+v*v*b2);if(f>=1){m[i]=0;continue;}F q=f*(NL-1);int k=(int)q;F r=q-k;m[i]=L[k]*(1-r)+L[k+1]*r;}
  }}
// ganancia de poner la pieza encima de lo que hay (color optimo)
static double gana(S&s,bool fin=false){Box b=caja(s);if(b.x1<b.x0||b.y1<b.y0)return -1;int w=b.x1-b.x0+1,h=b.y1-b.y0+1;int st=1;if(!fin){double ar=(double)w*h;if(ar>900)st=(int)ceil(sqrt(ar/900));}
  int n=(w+st-1)/st;static thread_local vector<F> mb;if((int)mb.size()<n+8)mb.resize(n+64);F*m=mb.data();double Q=0,D2=0,R2=0,s1[3]={0,0,0},am=0;double e0=0,e1=0;F al=s.a;
  for(int y=b.y0;y<=b.y1;y+=st){fila(s,y,b.x0,n,st,1.f,m);const F*w_=&Wt[(size_t)y*W+b.x0];F q2=0,d2=0,r2=0,a0=0,a1=0,a2=0,cv=0,x0=0,x1=0;const F*t0=&T[0][(size_t)y*W+b.x0],*t1=&T[1][(size_t)y*W+b.x0],*t2=&T[2][(size_t)y*W+b.x0],*c0=&C[0][(size_t)y*W+b.x0],*c1=&C[1][(size_t)y*W+b.x0],*c2=&C[2][(size_t)y*W+b.x0];
    const F*lm=usaM?&LM[(size_t)y*W+b.x0]:nullptr,*mm=usaM?&M[(size_t)y*W+b.x0]:nullptr,*aa=usaM?&A[(size_t)y*W+b.x0]:nullptr;
    #pragma omp simd reduction(+:q2,d2,r2,a0,a1,a2,cv)
    for(int i=0;i<n;i++){int j=i*st;F q=al*m[i],ww=w_[j];F r0=t0[j]-c0[j],r1=t1[j]-c1[j],r3=t2[j]-c2[j];F d0=r0+q*c0[j],d1=r1+q*c1[j],d3=r3+q*c2[j];q2+=ww*q*q;d2+=ww*(d0*d0+d1*d1+d3*d3);r2+=ww*(r0*r0+r1*r1+r3*r3);a0+=ww*q*d0;a1+=ww*q*d1;a2+=ww*q*d3;cv+=m[i];}
    if(usaM){
      #pragma omp simd reduction(+:x0,x1)
      for(int i=0;i<n;i++){int j=i*st;F q=al*m[i];F o=mm[j]-aa[j],nn=mm[j]-(aa[j]+q*(1-aa[j]));x0+=lm[j]*o*o;x1+=lm[j]*nn*nn;}
      e0+=x0;e1+=x1;}
    Q+=q2;D2+=d2;R2+=r2;s1[0]+=a0;s1[1]+=a1;s1[2]+=a2;am+=cv;}
  if(Q<1e-9||am*st*st<.15)return -1;double g=R2-D2;for(int k=0;k<3;k++){double c=s1[k]/Q;c=c<0?0:c>1?1:c;s.c[k]=c;g+=2*c*s1[k]-c*c*Q;}
  g+=e0-e1;return g*st*st;}
static void pinta1(const S&s,F iw=1.f){Box b=caja(s);int n=b.x1-b.x0+1;if(n<=0)return;static thread_local vector<F> mb;if((int)mb.size()<n+8)mb.resize(n+64);F*m=mb.data();
  for(int y=b.y0;y<=b.y1;y++){fila(s,y,b.x0,n,1,iw,m);for(int k=0;k<3;k++){F*c=&C[k][(size_t)y*W+b.x0];F q=s.c[k];for(int i=0;i<n;i++){c[i]+=s.a*m[i]*(q-c[i]);}}if(usaM){F*a=&A[(size_t)y*W+b.x0];for(int i=0;i<n;i++)a[i]+=s.a*m[i]*(1-a[i]);}}}
static void repinta(const vector<S>&V,F iw=1.f){size_t N=(size_t)W*H;for(int k=0;k<3;k++)fill(C[k].begin(),C[k].end(),bg[k]);if(usaM)fill(A.begin(),A.end(),0.f);(void)N;
  // por franjas en paralelo
  int nb=max(1,H/16);
  #pragma omp parallel for schedule(dynamic,1)
  for(int q=0;q<nb;q++){int Y0=(long)H*q/nb,Y1=(long)H*(q+1)/nb;vector<F> m(W+64);for(auto&s:V){Box b=caja(s,iw<1?1/iw:1);int ya=max(b.y0,Y0),yb=min(b.y1,Y1-1);int n=b.x1-b.x0+1;if(n<=0)continue;for(int y=ya;y<=yb;y++){fila(s,y,b.x0,n,1,iw,m.data());for(int k=0;k<3;k++){F*c=&C[k][(size_t)y*W+b.x0];F v=s.c[k];for(int i=0;i<n;i++)c[i]+=s.a*m[i]*(v-c[i]);}if(usaM){F*a=&A[(size_t)y*W+b.x0];for(int i=0;i<n;i++)a[i]+=s.a*m[i]*(1-a[i]);}}}}}
static double error(){double e=0;
  #pragma omp parallel for reduction(+:e)
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){size_t i=(size_t)y*W+x;double q=0;for(int k=0;k<3;k++){F d=T[k][i]-C[k][i];q+=d*d;}e+=Wt[i]*q;if(usaM){F d=M[i]-A[i];e+=LM[i]*d*d;}}return e;}
static double psnr(){double e=0,n=0;for(size_t i=0;i<(size_t)W*H;i++){F w=usaM?M[i]:1;if(w<.5)continue;n+=3;for(int k=0;k<3;k++){F d=T[k][i]-C[k][i];e+=d*d;}}return 10*log10(n/max(e,1e-12));}
// orientacion local de los bordes
static vector<F> OX,OY;static void orienta(){OX.assign((size_t)W*H,0);OY.assign((size_t)W*H,0);vector<F> a(OX),b(OX);
  for(int y=1;y<H-1;y++)for(int x=1;x<W-1;x++){size_t i=(size_t)y*W+x;F gx=0,gy=0;for(int k=0;k<3;k++){gx+=T[k][i+1]-T[k][i-1];gy+=T[k][i+W]-T[k][i-W];}a[i]=gx*gx-gy*gy;b[i]=2*gx*gy;}
  auto bl=[&](vector<F>&v,int r){vector<F> t(v);for(int y=0;y<H;y++){double s=0;for(int x=-r;x<W;x++){if(x+r<W)s+=v[(size_t)y*W+x+r];if(x-r-1>=0)s-=v[(size_t)y*W+x-r-1];if(x>=0)t[(size_t)y*W+x]=s;}}for(int x=0;x<W;x++){double s=0;for(int y=-r;y<H;y++){if(y+r<H)s+=t[(size_t)(y+r)*W+x];if(y-r-1>=0)s-=t[(size_t)(y-r-1)*W+x];if(y>=0)v[(size_t)y*W+x]=s;}}};
  bl(a,3);bl(b,3);OX=a;OY=b;}
struct Op{int n=4000,rondas=5,its=150,cand=60,sube=6,pasos=90,seed=1;F mxs=90;bool tp[5]={true,true,true,false,false};vector<F> al{1.f};int serie=60;F lr=1;F malla=0;};
typedef mt19937 G;static inline F U(G&g){return (g()>>8)*(1.f/16777216.f);}static inline F N01(G&g){static thread_local normal_distribution<F> d;return d(g);}
static F ang(G&g,F x,F y){int X=min(W-1,max(0,(int)x)),Y=min(H-1,max(0,(int)y));size_t i=(size_t)Y*W+X;F r=U(g);if(r<.68f&&fabsf(OX[i])+fabsf(OY[i])>1e-6f)return .5f*atan2f(OY[i],OX[i])+(U(g)<.5f?0:1.5707963f);if(r<.86f)return U(g)<.5f?0:1.5707963f;return U(g)*3.1415927f;}
static S azar(G&g,const Op&o,F x,F y,F mx){S s;do s.t=(int)(U(g)*5)%5;while(!o.tp[s.t]);int k=(int)(U(g)*o.al.size())%o.al.size();s.a=o.al[k];s.al=k;F th=ang(g,x,y);F r=exp(log(.6f)+U(g)*(log(mx)-log(.6f)));F as=exp(fabsf(N01(g))*.95f);F hx=min(mx,r*sqrtf(as)),hy=max(minh,r/sqrtf(as));if(s.t>=3){hx*=1.6f;hy=max(1.f,hy*1.6f);}
  F X=x+N01(g)*r*.35f,Y=y+N01(g)*r*.35f;if(s.t==1){F c=cos(th),d=sin(th);F q[3][2];if(U(g)<.5f){q[0][0]=-hx;q[0][1]=-hy;q[1][0]=hx;q[1][1]=-hy;q[2][0]=(U(g)*2-1)*hx;q[2][1]=hy;}else{q[0][0]=-hx;q[0][1]=-hy;q[1][0]=hx;q[1][1]=-hy*U(g);q[2][0]=-hx*U(g);q[2][1]=hy;}if(U(g)<.5f)for(auto&z:q){z[1]=-z[1];}for(int i=0;i<3;i++){s.p[2*i]=X+q[i][0]*c-q[i][1]*d;s.p[2*i+1]=Y+q[i][0]*d+q[i][1]*c;}}
  else{s.p[0]=X;s.p[1]=Y;s.p[2]=max(minh,hx);s.p[3]=hy;s.p[4]=th;s.p[5]=0;}return s;}
static bool vale(const S&s,F mx,const Box*lim){if(s.t==1){F ar=fabsf((s.p[2]-s.p[0])*(s.p[5]-s.p[1])-(s.p[3]-s.p[1])*(s.p[4]-s.p[0]))/2;if(ar<.6f)return false;F L=0;for(int i=0;i<3;i++){int j=(i+1)%3;L=max(L,hypotf(s.p[2*i]-s.p[2*j],s.p[2*i+1]-s.p[2*j+1]));}if(2*ar/L<.6f)return false;if(L>3*mx)return false;}else{if(s.p[2]<minh||s.p[3]<minh||s.p[2]>mx*2||s.p[3]>mx*2)return false;if(s.t>=3&&(s.p[2]<1||s.p[3]<1))return false;}
  if(lim){Box b=caja(s);if(b.x0<lim->x0||b.y0<lim->y0||b.x1>lim->x1||b.y1>lim->y1)return false;}return true;}
static S mejor(G&g,const Op&o,F x,F y,F mx,const Box*lim,double&bg_){const int K=24;vector<pair<double,S>> P;P.reserve(o.cand);for(int i=0;i<o.cand;i++){S s=azar(g,o,x,y,mx);if(!vale(s,mx,lim))continue;double e=gana(s);if(e>0)P.push_back({e,s});}(void)K;bg_=0;S B{};if(P.empty())return B;int n=min<int>(o.sube,P.size());partial_sort(P.begin(),P.begin()+n,P.end(),[](const pair<double,S>&a,const pair<double,S>&b){return a.first>b.first;});
  for(int i=0;i<n;i++){S s=P[i].second;double e=P[i].first;F st=1.f;int seco=0;for(int k=0;k<o.pasos;k++){S q=s;F r=U(g);if(q.t==1){if(r<.75f){int v=(int)(U(g)*3)%3;F e_=max(.5f,.18f*hypotf(q.p[0]-q.p[2],q.p[1]-q.p[3]))*st;q.p[2*v]+=N01(g)*e_;q.p[2*v+1]+=N01(g)*e_;}else{F dx=N01(g)*2*st,dy=N01(g)*2*st;for(int v=0;v<3;v++){q.p[2*v]+=dx;q.p[2*v+1]+=dy;}}}
      else{F sz=max(q.p[2],q.p[3]);if(r<.3f){q.p[0]+=N01(g)*max(.4f,.25f*sz)*st;q.p[1]+=N01(g)*max(.4f,.25f*sz)*st;}else if(r<.6f){int j=U(g)<.5f?2:3;q.p[j]*=exp(N01(g)*.35f*st);}else if(r<.8f){// mueve un lado
          int j=U(g)<.5f?0:1;F d=N01(g)*max(.4f,.3f*q.p[2+j])*st;F sg=U(g)<.5f?1:-1;F c=cos(q.p[4]),z=sin(q.p[4]);q.p[2+j]+=d/2;if(j==0){q.p[0]+=sg*d/2*c;q.p[1]+=sg*d/2*z;}else{q.p[0]-=sg*d/2*z;q.p[1]+=sg*d/2*c;}}
        else q.p[4]+=N01(g)*min(.5f,2.f/sz+.03f)*st;}
      if(o.al.size()>1&&U(g)<.08f){int kk=(int)(U(g)*o.al.size())%o.al.size();q.al=kk;q.a=o.al[kk];}
      if(!vale(q,mx,lim))continue;double e2=gana(q);if(e2>e){e=e2;s=q;seco=0;}else if(++seco>14){st*=.6f;seco=0;if(st<.05f)break;}}
    if(e>bg_){bg_=e;B=s;}}
  return B;}
static void agrega(vector<S>&V,int n,const Op&o,int ronda){ // n piezas nuevas segun donde hay mas error
  int B=64;G g0(o.seed*7919+ronda*104729);int nx=max(1,(W+B-1)/B),ny=max(1,(H+B-1)/B);int puestas=0;int vueltas=ronda==0?10:4;
  if(ronda==0){int m=min(n/6,o.serie);for(int i=0;i<m;i++){double t=0;F mx=o.mxs*(1.f-.6f*i/m);S b{};for(int z=0;z<3;z++){F x=U(g0)*W,y=U(g0)*H;if(usaM&&M[(size_t)min(H-1,(int)y)*W+min(W-1,(int)x)]<.5f)continue;double e;S s=mejor(g0,o,x,y,mx,nullptr,e);if(e>t){t=e;b=s;}}if(t>0){gana(b,true);pinta1(b);V.push_back(b);puestas++;}}}
  for(int v=0;v<vueltas&&puestas<n;v++){vector<double> E(nx*ny,0);double tot=0;
    #pragma omp parallel for collapse(2) schedule(dynamic,8)
    for(int j=0;j<ny;j++)for(int i=0;i<nx;i++){double e=0;for(int y=j*B;y<min(H,(j+1)*B);y++)for(int x=i*B;x<min(W,(i+1)*B);x++){size_t q=(size_t)y*W+x;F d=0;for(int k=0;k<3;k++){F r=T[k][q]-C[k][q];d+=r*r;}e+=Wt[q]*d;if(usaM){F r=M[q]-A[q];e+=LM[q]*r*r;}}E[j*nx+i]=e;}
    for(double e:E)tot+=e;int meta=(n-puestas)/(vueltas-v);F mx=max(3.f,min((F)B*.8f,o.mxs*powf(.62f,(ronda?ronda*1.4f+1.5f:0)+v*.45f)));
    for(int cf=0;cf<9;cf++){vector<pair<int,int>> L;for(int j=0;j<ny;j++)for(int i=0;i<nx;i++)if((j%3)*3+(i%3)==cf)L.push_back({i,j});vector<vector<S>> R(L.size());
      #pragma omp parallel for schedule(dynamic,1)
      for(size_t q=0;q<L.size();q++){int i=L[q].first,j=L[q].second;double cu=meta*E[j*nx+i]/max(tot,1e-12);G g(o.seed*31+ronda*1009+v*9176+(j*nx+i)*131);int k=(int)cu+(U(g)<cu-(int)cu);if(!k)continue;Box lim{max(0,i*B-B),max(0,j*B-B),min(W-1,(i+2)*B-1),min(H-1,(j+2)*B-1)};int x0=i*B,y0=j*B,x1=min(W,x0+B),y1=min(H,y0+B);vector<double> cum((size_t)(x1-x0)*(y1-y0));
        for(int z=0;z<k;z++){if(z%4==0){double s=0;size_t c=0;for(int y=y0;y<y1;y++)for(int x=x0;x<x1;x++){size_t p=(size_t)y*W+x;F d=0;for(int h=0;h<3;h++){F r=T[h][p]-C[h][p];d+=r*r;}d*=Wt[p];if(usaM){F r=M[p]-A[p];d+=LM[p]*r*r;}s+=d;cum[c++]=s;}}
          double r=U(g)*cum.back();size_t c=lower_bound(cum.begin(),cum.end(),r)-cum.begin();if(c>=cum.size())c=cum.size()-1;F x=x0+c%(x1-x0),y=y0+c/(x1-x0);double e;S s=mejor(g,o,x,y,mx,&lim,e);if(e<=0)continue;if(gana(s,true)<=0)continue;pinta1(s);R[q].push_back(s);}}
      for(auto&r:R){puestas+=r.size();V.insert(V.end(),r.begin(),r.end());}}}}
// ajuste conjunto
struct Ad{vector<F> m,v;int t=0;};
static void ajusta(vector<S>&V,int its,F lr,F w0,F w1,vector<F>*aporte=nullptr,bool geo=true){int N=V.size();const int P=9;vector<F> m((size_t)N*P,0),v((size_t)N*P,0);int B=48;int nx=(W+B-1)/B,ny=(H+B-1)/B;int nt=omp_get_max_threads();vector<vector<F>> Gt(nt,vector<F>((size_t)N*P,0));vector<vector<int>> L(nx*ny);if(aporte)aporte->assign(N,0);vector<vector<F>> Ap(aporte?nt:0,vector<F>(aporte?N:0,0));
  for(int it=0;it<its;it++){F fr=its>1?(F)it/(its-1):1;F ww=w0+(w1-w0)*min(1.f,fr*1.6f);F iw=1/ww;F L_=lr*(it<its*.6f?1.f:max(.08f,1-(fr-.6f)/.4f));
    if(it%4==0||aporte){for(auto&l:L)l.clear();for(int i=0;i<N;i++){Box b=caja(V[i],ww+1.2f);if(b.x1<b.x0||b.y1<b.y0)continue;for(int j=b.y0/B;j<=b.y1/B;j++)for(int k=b.x0/B;k<=b.x1/B;k++)L[j*nx+k].push_back(i);}}
    #pragma omp parallel
    {int id=omp_get_thread_num();vector<F>&G_=Gt[id];fill(G_.begin(),G_.end(),0.f);vector<F> cov,pre;vector<Box> bx;vector<size_t> of;F c[4][48*48],g[4][48*48],tr[48*48];
      #pragma omp for schedule(dynamic,2)
      for(int q=0;q<nx*ny;q++){auto&l=L[q];int X0=(q%nx)*B,Y0=(q/nx)*B,X1=min(W,X0+B),Y1=min(H,Y0+B);int n=l.size();if(!n)continue;int tw=X1-X0,th=Y1-Y0;for(int k=0;k<3;k++)for(int i=0;i<tw*th;i++)c[k][i]=bg[k];int nc=usaM?4:3;if(usaM)for(int i=0;i<tw*th;i++)c[3][i]=0;bx.resize(n);of.resize(n);size_t tot=0;
        for(int i=0;i<n;i++){Box b=caja(V[l[i]],ww);b.x0=max(b.x0,X0);b.y0=max(b.y0,Y0);b.x1=min(b.x1,X1-1);b.y1=min(b.y1,Y1-1);bx[i]=b;of[i]=tot;if(b.x1>=b.x0&&b.y1>=b.y0)tot+=(size_t)(b.x1-b.x0+1)*(b.y1-b.y0+1);}
        if(cov.size()<tot+16){cov.resize(tot+4096);pre.resize((tot+4096)*4);}
        for(int i=0;i<n;i++){Box&b=bx[i];if(b.x1<b.x0||b.y1<b.y0)continue;const S&s=V[l[i]];int w=b.x1-b.x0+1;F*m_=&cov[of[i]];F*pp=&pre[of[i]*4];for(int y=b.y0;y<=b.y1;y++,m_+=w,pp+=4*w){fila(s,y,b.x0,w,1,iw,m_);for(int k=0;k<nc;k++){F col=k<3?s.c[k]:1.f;F*cc=&c[k][(y-Y0)*tw+b.x0-X0];F*sv=pp+k*w;F a=s.a;
            #pragma omp simd
            for(int x=0;x<w;x++){F o=cc[x];sv[x]=o;cc[x]=o+a*m_[x]*(col-o);}}}}
        for(int y=0;y<th;y++)for(int x=0;x<tw;x++){size_t p=(size_t)(Y0+y)*W+X0+x;int i=y*tw+x;for(int k=0;k<3;k++)g[k][i]=2*Wt[p]*(c[k][i]-T[k][p]);if(usaM)g[3][i]=2*LM[p]*(c[3][i]-M[p]);tr[i]=1;}
        for(int i=n-1;i>=0;i--){Box&b=bx[i];if(b.x1<b.x0||b.y1<b.y0)continue;const S&s=V[l[i]];int w=b.x1-b.x0+1;F*gr=&G_[(size_t)l[i]*P];F al=s.a;F gc[3]={0,0,0},gp[6]={0,0,0,0,0,0};double ap=0;F co=0,si=0;F q[3][3],Pt[3][4],Ln[3],sg=1;if(s.t==1){F ar=(s.p[2]-s.p[0])*(s.p[5]-s.p[1])-(s.p[3]-s.p[1])*(s.p[4]-s.p[0]);sg=ar<0?-1:1;for(int k=0;k<3;k++){int a=k,b_=(k+1)%3;Pt[k][0]=s.p[2*a];Pt[k][1]=s.p[2*a+1];Pt[k][2]=s.p[2*b_];Pt[k][3]=s.p[2*b_+1];F dx=Pt[k][2]-Pt[k][0],dy=Pt[k][3]-Pt[k][1];Ln[k]=sqrtf(dx*dx+dy*dy)+1e-6f;q[k][0]=-dy/Ln[k]*sg;q[k][1]=dx/Ln[k]*sg;q[k][2]=-(q[k][0]*Pt[k][0]+q[k][1]*Pt[k][1]);}}else{co=cos(s.p[4]);si=sin(s.p[4]);}
          for(int y=b.y0;y<=b.y1;y++){size_t o=of[i]+(size_t)(y-b.y0)*w;F*m_=&cov[o];F*pp=&pre[of[i]*4+(size_t)(y-b.y0)*w*4];int r0=(y-Y0)*tw+b.x0-X0;F gm[48];for(int x=0;x<w;x++)gm[x]=0;
            for(int k=0;k<nc;k++){F col=k<3?s.c[k]:1.f;F*gg=&g[k][r0];F*sv=pp+k*w;F acc=0;
              #pragma omp simd reduction(+:acc)
              for(int x=0;x<w;x++){F a=al*m_[x];gm[x]+=gg[x]*al*(col-sv[x]);acc+=gg[x]*a;gg[x]*=1-a;}
              if(k<3)gc[k]+=acc;}
            if(aporte){for(int x=0;x<w;x++){F a=al*m_[x];F z=0;for(int k=0;k<nc;k++){F col=k<3?s.c[k]:1.f;F d=col-pp[k*w+x];z+=(k<3?Wt[(size_t)y*W+b.x0+x]:LM[(size_t)y*W+b.x0+x])*d*d;}ap+=a*a*tr[r0+x]*tr[r0+x]*z;tr[r0+x]*=1-a;}}
            if(!geo)continue;
            if(s.t==1){for(int x=0;x<w;x++){if(gm[x]==0)continue;F X=b.x0+x,Yy=y;F e[3],r[3];for(int k=0;k<3;k++){e[k]=(q[k][0]*X+q[k][1]*Yy+q[k][2])*iw+.5f;r[k]=sat(e[k]);}for(int k=0;k<3;k++){if(e[k]<=0||e[k]>=1)continue;F d=gm[x]*iw*r[(k+1)%3]*r[(k+2)%3];if(d==0)continue;// distancia a la recta P0-P1: mover P0 pesa (1-t), P1 pesa t
                  F t=((X-Pt[k][0])*(Pt[k][2]-Pt[k][0])+(Yy-Pt[k][1])*(Pt[k][3]-Pt[k][1]))/(Ln[k]*Ln[k]);t=t<-.2f?-.2f:t>1.2f?1.2f:t;int a=k,b_=(k+1)%3;gp[2*a]-=d*(1-t)*q[k][0];gp[2*a+1]-=d*(1-t)*q[k][1];gp[2*b_]-=d*t*q[k][0];gp[2*b_+1]-=d*t*q[k][1];}}}
            else{F dy=y-s.p[1],hx=s.p[2],hy=s.p[3];F u0=(b.x0-s.p[0])*co+dy*si,v0=-(b.x0-s.p[0])*si+dy*co;F g0=0,g1=0,g2=0,g3=0,g4=0;
              if(s.t==0||s.t==4){F gx=min(1.f,2*hx*iw),gy=min(1.f,2*hy*iw);bool dg=s.t==4;for(int x=0;x<w;x++){F u=u0+x*co,vv=v0-x*si;F ra=(hx-fabsf(u))*iw+.5f,rb=(hy-fabsf(vv))*iw+.5f;F a=ra<0?0:ra>gx?gx:ra,b2=rb<0?0:rb>gy?gy:rb;F rr=1,drv=0,drh=0;if(dg){rr=vv/(2*hy)+.5f;if(rr<=0||rr>=1){rr=sat(rr);}else{drv=1/(2*hy);drh=-vv/(2*hy*hy);}}
                  F du=0,dv=0,dhx=0,dhy=0;if(ra>0&&ra<gx){F z=iw*b2*rr;du=u>0?-z:z;dhx=z;}else if(gx<1&&ra>=gx){dhx=2*iw*b2*rr;}if(rb>0&&rb<gy){F z=iw*a*rr;dv=vv>0?-z:z;dhy=z;}else if(gy<1&&rb>=gy){dhy=2*iw*a*rr;}if(dg){dv+=a*b2*drv;dhy+=a*b2*drh;}
                  F G1=gm[x];g0+=G1*(du*-co+dv*si);g1+=G1*(du*-si+dv*-co);g2+=G1*dhx;g3+=G1*dhy;g4+=G1*(du*vv-dv*u);}}
              else if(s.t==2){F a2=1/(hx*hx),b2=1/(hy*hy);for(int x=0;x<w;x++){F u=u0+x*co,vv=v0-x*si;F U_=u*a2,V_=vv*b2;F f=u*U_+vv*V_-1,gd=2*sqrtf(U_*U_+V_*V_)+1e-6f;F d=-f/gd*iw+.5f;if(d<=0||d>=1)continue;F z=gm[x]*-iw/gd;F du=2*U_,dv=2*V_;g0+=z*(du*-co+dv*si);g1+=z*(du*-si+dv*-co);g2+=z*(-2*u*U_/hx);g3+=z*(-2*vv*V_/hy);g4+=z*(du*vv-dv*u);}}
              else{F a2=1/(hx*hx),b2=1/(hy*hy);for(int x=0;x<w;x++){F u=u0+x*co,vv=v0-x*si;F f=sqrtf(u*u*a2+vv*vv*b2);if(f>=1||f<1e-4f)continue;int k=min(NL-2,(int)(f*(NL-1)));F dl=(lut[k+1]-lut[k])*(NL-1);F z=gm[x]*dl/f;F du=u*a2,dv=vv*b2;g0+=z*(du*-co+dv*si);g1+=z*(du*-si+dv*-co);g2+=z*(-u*du/hx);g3+=z*(-vv*dv/hy);g4+=z*(du*vv-dv*u);}}
              gp[0]+=g0;gp[1]+=g1;gp[2]+=g2;gp[3]+=g3;gp[4]+=g4;}}
          for(int k=0;k<6;k++)gr[k]+=gp[k];for(int k=0;k<3;k++)gr[6+k]+=gc[k];if(aporte)Ap[id][l[i]]+=ap;}}}
    if(aporte){for(int t=0;t<nt;t++)for(int i=0;i<N;i++)(*aporte)[i]+=Ap[t][i];return;}
    F b1=.9f,b2=.99f;F k1=1-powf(b1,it+1),k2=1-powf(b2,it+1);
    #pragma omp parallel for schedule(static)
    for(int i=0;i<N;i++){S&s=V[i];F sz=s.t==1?1:max(s.p[2],s.p[3]);for(int k=0;k<P;k++){size_t j=(size_t)i*P+k;F g=0;for(int t=0;t<nt;t++)g+=Gt[t][j];m[j]=b1*m[j]+(1-b1)*g;v[j]=b2*v[j]+(1-b2)*g*g;F d=m[j]/k1/(sqrtf(v[j]/k2)+1e-9f);if(k>=6){s.c[k-6]=sat(s.c[k-6]-d*.006f*L_);}else if(geo){F e=s.t==1?.10f:k==4?min(.03f,.35f/sz):.10f;s.p[k]-=d*e*L_;}}if(s.t!=1){s.p[2]=max(s.t>=3?1.f:minh,s.p[2]);s.p[3]=max(s.t>=3?1.f:minh,s.p[3]);}}}}
static void poda(vector<S>&V,F frac){if(V.empty())return;vector<F> ap;ajusta(V,1,0,1,1,&ap);vector<int> o(V.size());for(size_t i=0;i<o.size();i++)o[i]=i;size_t k=(size_t)(V.size()*frac);nth_element(o.begin(),o.begin()+min(k,o.size()-1),o.end(),[&](int a,int b){return ap[a]<ap[b];});vector<char> q(V.size(),0);for(size_t i=0;i<k;i++)q[o[i]]=1;for(size_t i=0;i<V.size();i++)if(ap[i]<1e-5f)q[i]=1;vector<S> R;for(size_t i=0;i<V.size();i++)if(!q[i])R.push_back(V[i]);V.swap(R);}
int main(int c,char**v){Op o;string in,out,vis;lut.resize(NL+1);for(int i=0;i<=NL;i++){F f=min(1.f,(F)i/(NL-1));lut[i]=1-f;}
  for(int i=1;i<c;i++){string a=v[i];auto nx=[&]{return string(v[++i]);};if(a=="-i")in=nx();else if(a=="-o")out=nx();else if(a=="-v")vis=nx();else if(a=="-n")o.n=atoi(v[++i]);else if(a=="-r")o.rondas=atoi(v[++i]);else if(a=="-its")o.its=atoi(v[++i]);else if(a=="-cand")o.cand=atoi(v[++i]);else if(a=="-sube")o.sube=atoi(v[++i]);else if(a=="-pasos")o.pasos=atoi(v[++i]);else if(a=="-mx")o.mxs=atof(v[++i]);else if(a=="-lama")lamA=atof(v[++i]);else if(a=="-lamf")lamF=atof(v[++i]);else if(a=="-seed")o.seed=atoi(v[++i]);else if(a=="-minh")minh=atof(v[++i]);else if(a=="-serie")o.serie=atoi(v[++i]);
    else if(a=="-tipos"){string s=nx();for(int k=0;k<5;k++)o.tp[k]=s.find("rtemd"[k])!=string::npos;}else if(a=="-al"){o.al.clear();string s=nx();char*p=&s[0];while(*p){o.al.push_back(strtof(p,&p));if(*p==',')p++;}}else if(a=="-lut"){FILE*f=fopen(v[++i],"r");for(int k=0;k<NL;k++)if(fscanf(f,"%f",&lut[k])!=1)break;lut[NL]=0;fclose(f);}}
  FILE*f=fopen(in.c_str(),"rb");int hd[4];if(!f||fread(hd,4,4,f)!=4){fprintf(stderr,"no abre\n");return 1;}W=hd[0];H=hd[1];usaM=hd[2];size_t N=(size_t)W*H;if(fread(bg,4,3,f)!=3)return 1;for(int k=0;k<3;k++){T[k].resize(N);if(fread(T[k].data(),4,N,f)!=N)return 1;}Wt.resize(N);if(fread(Wt.data(),4,N,f)!=N)return 1;if(usaM){M.resize(N);if(fread(M.data(),4,N,f)!=N)return 1;A.assign(N,0);if(lamA<=0)lamA=.35f;LM.assign(N,lamA);const int R=2;for(int y=0;y<H;y++)for(int x=0;x<W;x++){bool c=false;for(int j=-R;j<=R&&!c;j++)for(int i=-R;i<=R;i++){int X=x+i,Y=y+j;if(X>=0&&Y>=0&&X<W&&Y<H&&M[(size_t)Y*W+X]>.02f){c=true;break;}}if(!c)LM[(size_t)y*W+x]=lamF;if(M[(size_t)y*W+x]<=.02f)Wt[(size_t)y*W+x]=0;}}fclose(f);
  for(int k=0;k<3;k++)C[k].assign(N,bg[k]);orienta();vector<S> V;double e0=error();double t0=omp_get_wtime();
  for(int r=0;r<o.rondas;r++){F meta=o.n*(o.rondas==1?1.f:(.40f+.60f*r/(o.rondas-1)));int falta=(int)(meta*1.06f)-(int)V.size();repinta(V);if(falta>0)agrega(V,falta,o,r);bool ult=r==o.rondas-1;ajusta(V,ult?o.its*2:o.its,1.f,r?1.3f:1.8f,1.f);if(!ult)poda(V,.06f);else if((int)V.size()>o.n){poda(V,1-(F)o.n/V.size());ajusta(V,o.its/2,.5f,1.f,1.f);}repinta(V);double e=error();fprintf(stderr,"ronda %d piezas %d error %.4f psnr %.2f t %.1f\n",r,(int)V.size(),e/e0,psnr(),omp_get_wtime()-t0);}
  vector<F> ap(V.size(),0);if(!V.empty())ajusta(V,1,0,1,1,&ap);FILE*g=fopen(out.c_str(),"wb");int n=V.size();fwrite(&n,4,1,g);for(size_t i=0;i<V.size();i++){auto&s=V[i];F q[13]={(F)s.t,s.p[0],s.p[1],s.p[2],s.p[3],s.p[4],s.t==1?s.p[5]:0,s.c[0],s.c[1],s.c[2],s.a,(F)s.al,ap[i]};fwrite(q,4,13,g);}fclose(g);
  if(!vis.empty()){FILE*h=fopen(vis.c_str(),"wb");for(int k=0;k<3;k++)fwrite(C[k].data(),4,N,h);if(usaM)fwrite(A.data(),4,N,h);fclose(h);}}
