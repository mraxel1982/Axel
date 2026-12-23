// pincel: ajusta una imagen con pinceladas suaves de Geometry Dash (cono lineal 1-r), ordenadas por profundidad.
// uso: pincel target.f32 W H N iters add|nor salida.txt [--ch 3|4] [--bin bins.f32] [--w pesos.f32] [--bg fondo.f32] [--lam L] [--rmin] [--rmax] [--asp A] [--seed] [--nt]
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <vector>
#include <string>
#include <thread>
#include <algorithm>
#include <random>
#include <atomic>
#include <functional>
#include <numeric>
using namespace std;
struct P{float x,y,lx,ly,th,c[4];int b;};
static int W,H,NT=4,NC=3; static bool ADD=true; typedef vector<float> V;
static void par(int n,function<void(int)>f){if(NT<2){for(int j=0;j<n;j++)f(j);return;}vector<thread>t;atomic<int>k{0};for(int i=0;i<NT;i++)t.emplace_back([&]{int j;while((j=k++)<n)f(j);});for(auto&x:t)x.join();}
static V rd(const char*f,size_t n){V v(n);FILE*p=fopen(f,"rb");if(!p||fread(v.data(),4,n,p)!=n){fprintf(stderr,"no pude leer %s\n",f);exit(1);}fclose(p);return v;}
struct Bx{int x0,y0,x1,y1;float cs,sn,ix,iy;};
static Bx bx(const P&p){float rx=expf(p.lx),ry=expf(p.ly);Bx b;b.cs=cosf(p.th);b.sn=sinf(p.th);b.ix=1/rx;b.iy=1/ry;float ex=sqrtf(rx*rx*b.cs*b.cs+ry*ry*b.sn*b.sn),ey=sqrtf(rx*rx*b.sn*b.sn+ry*ry*b.cs*b.cs);
  b.x0=max(0,(int)floorf(p.x-ex));b.x1=min(W-1,(int)ceilf(p.x+ex));b.y0=max(0,(int)floorf(p.y-ey));b.y1=min(H-1,(int)ceilf(p.y+ey));return b;}
int main(int a,char**v){
  if(a<8)return 1;W=atoi(v[2]);H=atoi(v[3]);int N=atoi(v[4]),IT=atoi(v[5]);ADD=!strcmp(v[6],"add");const char*out=v[7];float hp=0,piso=0,vert=0,lam=0,rmin=2,rmax=400,asp=3.2f,lr=1;unsigned seed=1;const char*wf=0,*bf=0,*zf=0,*init=0;
  for(int i=8;i<a;i++){string s=v[i];auto n=[&]{return v[++i];};if(s=="--vert")vert=atof(n());else if(s=="--hp")hp=atof(n());else if(s=="--piso")piso=atof(n());else if(s=="--lam")lam=atof(n());else if(s=="--rmin")rmin=atof(n());else if(s=="--rmax")rmax=atof(n());else if(s=="--seed")seed=atoi(n());else if(s=="--w")wf=n();else if(s=="--bg")bf=n();else if(s=="--bin")zf=n();else if(s=="--nt")NT=atoi(n());else if(s=="--ch")NC=atoi(n());else if(s=="--asp")asp=logf(atof(n()));else if(s=="--lr")lr=atof(n());else if(s=="--init")init=n();}
  size_t M=(size_t)W*H;V T0=rd(v[1],M*NC),WG=wf?rd(wf,M):V(M,1.f),B0=bf?rd(bf,M*3):V(M*3,0.f),Z=zf?rd(zf,M):V(M,0.f);
  vector<V>T(NC,V(M)),BG(NC,V(M,0.f)),C(NC,V(M)),D(NC,V(M));for(size_t i=0;i<M;i++){for(int c=0;c<NC;c++)T[c][i]=T0[i*NC+c];for(int c=0;c<3;c++)BG[c][i]=B0[i*3+c];}
  mt19937 rg(seed);auto U=[&]{return uniform_real_distribution<float>(0,1)(rg);};
  vector<P>S;V m1,m2,cont;const int NB=NT*5;vector<V>store;
  auto ker=[&](const P&p,const Bx&q,int y,float*k,float*e1,float*e2){int n=q.x1-q.x0+1;float dy=y-p.y;float a1=q.cs*q.ix,a2=-q.sn*q.iy,b1=q.sn*dy*q.ix-p.x*a1,b2=q.cs*dy*q.iy-p.x*a2;for(int i=0;i<n;i++){float x=q.x0+i;e1[i]=x*a1+b1;e2[i]=x*a2+b2;float r=sqrtf(e1[i]*e1[i]+e2[i]*e2[i]);k[i]=max(0.f,1-r);}};
  auto forward=[&](bool keep){par(NB,[&](int b){int Y0=b*(size_t)H/NB,Y1=(b+1)*(size_t)H/NB;for(int c=0;c<NC;c++)memcpy(&C[c][(size_t)Y0*W],&BG[c][(size_t)Y0*W],(size_t)(Y1-Y0)*W*4);V k(W),e1(W),e2(W);
      for(size_t i=0;i<S.size();i++){const P&p=S[i];Bx q=bx(p);int y0=max(q.y0,Y0),y1=min(q.y1,Y1-1),n=q.x1-q.x0+1;if(y0>y1||n<=0)continue;
        for(int y=y0;y<=y1;y++){ker(p,q,y,k.data(),e1.data(),e2.data());float*K=k.data();
          if(ADD){for(int c=0;c<NC;c++){float*o=&C[c][(size_t)y*W+q.x0],g=p.c[c];for(int j=0;j<n;j++)o[j]+=g*K[j]*K[j];}}
          else{float*st=keep?&store[i][(size_t)(y-q.y0)*n*NC]:nullptr;for(int c=0;c<NC;c++){float*o=&C[c][(size_t)y*W+q.x0],g=p.c[c];if(st)memcpy(st+c*n,o,n*4);for(int j=0;j<n;j++)o[j]+=(g-o[j])*K[j];}}}}});};
  auto err=[&](double&L){vector<double>s(NB,0);par(NB,[&](int b){int Y0=b*(size_t)H/NB,Y1=(b+1)*(size_t)H/NB;double q=0;for(int c=0;c<NC;c++)for(size_t i=(size_t)Y0*W;i<(size_t)Y1*W;i++){float e=C[c][i]-T[c][i];if(ADD&&T[c][i]>=.97f&&e>0)e=0;D[c][i]=2*e*WG[i];q+=e*e*WG[i];}s[b]=q;});L=0;for(double x:s)L+=x;L/=M*(double)NC;};
  // paso alto: desenfoque de caja doble (radio 6); la mascara vale 1 donde el original es liso
  auto blur=[&](const V&s,V&d){const int r=6;V t(M);const float k=1.f/(2*r+1);const V*src=&s;for(int pas=0;pas<2;pas++){const V&q=*src;
      par(NB,[&](int b){int Y0=b*(size_t)H/NB,Y1=(b+1)*(size_t)H/NB;for(int y=Y0;y<Y1;y++){const float*i=&q[(size_t)y*W];float*o=&t[(size_t)y*W];float a=0;for(int j=-r;j<=r;j++)a+=i[min(W-1,max(0,j))];for(int x=0;x<W;x++){o[x]=a*k;a+=i[min(W-1,x+r+1)]-i[max(0,x-r)];}}});
      if(d.size()!=M)d.resize(M);
      par(NB,[&](int b){int X0=b*(size_t)W/NB,X1=(b+1)*(size_t)W/NB;V a(X1-X0,0.f);for(int j=-r;j<=r;j++){const float*i=&t[(size_t)min(H-1,max(0,j))*W];for(int x=X0;x<X1;x++)a[x-X0]+=i[x];}
        for(int y=0;y<H;y++){float*o=&d[(size_t)y*W];const float*p1=&t[(size_t)min(H-1,y+r+1)*W],*p0=&t[(size_t)max(0,y-r)*W];for(int x=X0;x<X1;x++){o[x]=a[x-X0]*k;a[x-X0]+=p1[x]-p0[x];}}});
      src=&d;}};
  V MS;if(hp>0){V E(M,0.f),bl,e2(M);for(int c=0;c<NC;c++){blur(T[c],bl);for(size_t i=0;i<M;i++){float h=T[c][i]-bl[i];e2[i]=h*h;}V b2;blur(e2,b2);for(size_t i=0;i<M;i++)E[i]+=b2[i];}MS.resize(M);const float t2=.012f*.012f;for(size_t i=0;i<M;i++)MS[i]=1/(1+E[i]/t2);}
  auto alto=[&]{if(hp<=0)return;V bl,h(M),b2;for(int c=0;c<NC;c++){for(size_t i=0;i<M;i++)h[i]=D[c][i];blur(h,bl);for(size_t i=0;i<M;i++)h[i]=(h[i]-bl[i])*MS[i];blur(h,b2);for(size_t i=0;i<M;i++)D[c][i]+=hp*(h[i]-b2[i]);}};
  auto binof=[&](const P&p){int x=min(W-1,max(0,(int)p.x)),y=min(H-1,max(0,(int)p.y));return(int)(Z[(size_t)y*W+x]+.5f);};
  auto resort=[&]{if(!zf)return;size_t n=S.size();for(auto&p:S)p.b=binof(p);if(ADD)return;vector<int>id(n);iota(id.begin(),id.end(),0);stable_sort(id.begin(),id.end(),[&](int i,int j){return S[i].b<S[j].b;});vector<P>s2(n);V a1(n*9),a2(n*9);for(size_t i=0;i<n;i++){s2[i]=S[id[i]];memcpy(&a1[i*9],&m1[(size_t)id[i]*9],36);memcpy(&a2[i*9],&m2[(size_t)id[i]*9],36);}S=s2;m1=a1;m2=a2;};
  auto seedN=[&](int n,float rs){double L;err(L);int bs=max(2,(int)(rs*.5f)),gw=W/bs+1,gh=H/bs+1;vector<double>E(gw*gh,0);V A(gw*gh*NC,0);vector<int>cn(gw*gh,0);
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){int g=(y/bs)*gw+x/bs;size_t i=(size_t)y*W+x;float e=0;for(int c=0;c<NC;c++){float d=T[c][i]-C[c][i];if(ADD)d=max(d,-.5f*fabsf(d));e+=d*d;A[g*NC+c]+=ADD?max(0.f,T[c][i]-C[c][i]):T[c][i];}E[g]+=e*WG[i];cn[g]++;}
    if(piso>0)for(size_t i=0;i<E.size();i++)E[i]=max(1e-9,E[i]-(double)piso*piso*cn[i]);
    vector<double>cum(gw*gh);double s=0;for(size_t i=0;i<E.size();i++){s+=E[i];cum[i]=s;}
    for(int k=0;k<n;k++){double u=U()*s;int g=min<int>(lower_bound(cum.begin(),cum.end(),u)-cum.begin(),gw*gh-1);P p;p.b=0;p.x=(g%gw+U())*bs;p.y=(g/gw+U())*bs;p.lx=logf(rs*(.7f+.6f*U()));p.ly=logf(rs*(.7f+.6f*U()));p.th=U()*3.14159f;if(vert>0){p.lx-=vert*.5f;p.ly+=vert*.5f;p.th=(U()-.5f)*.25f;}p.c[3]=0;float al=NC==4?max(.05f,A[g*NC+3]/max(1,cn[g])):1;for(int c=0;c<3;c++)p.c[c]=min(1.f,max(.002f,A[g*NC+c]/max(1,cn[g])/al*(ADD?.8f:1.f)));if(NC==4)p.c[3]=1;S.push_back(p);}
    m1.resize(S.size()*9,0);m2.resize(S.size()*9,0);};
  int ST=7,nx=0;float R0=min(rmax,(float)max(W,H)*.14f),R1=max(rmin*1.5f,sqrtf((float)W*H/N)*.72f);double L=0;
  if(init){FILE*p=fopen(init,"r");float q[9];int b;while(fscanf(p,"%f %f %f %f %f %f %f %f %f %d",q,q+1,q+2,q+3,q+4,q+5,q+6,q+7,q+8,&b)==10){P s;s.x=q[0];s.y=q[1];s.lx=logf(q[2]);s.ly=logf(q[3]);s.th=q[4];for(int c=0;c<3;c++)s.c[c]=q[5+c];s.c[3]=NC==4;s.b=b;S.push_back(s);}fclose(p);m1.assign(S.size()*9,0);m2.assign(S.size()*9,0);nx=ST;}
  for(int it=0;it<IT;it++){
    if(nx<ST&&it>=(int)(IT*.55*nx/ST)){float u=nx/(float)(ST-1),rs=R0*powf(R1/R0,u);double ws=0;for(int k=0;k<ST;k++)ws+=powf(2.1f,k);int want=nx==ST-1?N-(int)S.size():(int)(N*powf(2.1f,nx)/ws);forward(false);if(want>0)seedN(want,rs);resort();nx++;}
    if(it>IT*.58&&it<IT*.82&&it%50==0){vector<int>dead;for(size_t i=0;i<S.size();i++){P&p=S[i];float A=expf(p.lx+p.ly);if(ADD?(p.c[0]+p.c[1]+p.c[2])*A<.05f*rmin*rmin:(cont.size()==S.size()&&cont[i]<.6f))dead.push_back(i);}
      if(!dead.empty()){forward(false);size_t n0=S.size();seedN(dead.size(),R1);for(size_t k=0;k<dead.size();k++){S[dead[k]]=S[n0+k];for(int j=0;j<9;j++)m1[(size_t)dead[k]*9+j]=m2[(size_t)dead[k]*9+j]=0;}S.resize(n0);m1.resize(n0*9);m2.resize(n0*9);resort();}}
    size_t n=S.size();if(!ADD){store.resize(n);for(size_t i=0;i<n;i++){Bx q=bx(S[i]);store[i].resize((size_t)max(0,q.x1-q.x0+1)*max(0,q.y1-q.y0+1)*NC);}}
    forward(!ADD);err(L);alto();vector<V>G(NB),CT(NB);
    par(NB,[&](int b){auto&g=G[b];g.assign(n*9,0);if(!ADD)CT[b].assign(n,0);int Y0=b*(size_t)H/NB,Y1=(b+1)*(size_t)H/NB;V k(W),e1(W),e2(W),dg(W);
      for(size_t ii=0;ii<n;ii++){size_t i=ADD?ii:n-1-ii;const P&p=S[i];Bx q=bx(p);int y0=max(q.y0,Y0),y1=min(q.y1,Y1-1),w=q.x1-q.x0+1;if(y0>y1||w<=0)continue;float ryx=q.ix/q.iy,rxy=q.iy/q.ix;float s0=0,s1=0,s2=0,s3=0,s4=0,sc[4]={0},ct=0;
        for(int y=y0;y<=y1;y++){ker(p,q,y,k.data(),e1.data(),e2.data());float*K=k.data(),*E1=e1.data(),*E2=e2.data(),*G0=dg.data();for(int j=0;j<w;j++)G0[j]=0;
          if(ADD){for(int c=0;c<NC;c++){float*d=&D[c][(size_t)y*W+q.x0],g0=p.c[c],s=0;for(int j=0;j<w;j++){G0[j]+=d[j]*g0;s+=d[j]*K[j]*K[j];}sc[c]+=s;}for(int j=0;j<w;j++)G0[j]*=-2*K[j];}
          else{const float*st=&store[i][(size_t)(y-q.y0)*w*NC];for(int c=0;c<NC;c++){float*d=&D[c][(size_t)y*W+q.x0],g0=p.c[c],s=0;const float*o=st+c*w;for(int j=0;j<w;j++){G0[j]+=d[j]*(g0-o[j]);s+=d[j]*K[j];d[j]*=1-K[j];}sc[c]+=s;}float s=0;for(int j=0;j<w;j++){G0[j]=K[j]>0?-G0[j]:0;s+=K[j];}ct+=s;}
          float a0=0,a1=0,a2=0,a3=0,a4=0;for(int j=0;j<w;j++){float ir=G0[j]/(sqrtf(E1[j]*E1[j]+E2[j]*E2[j])+1e-4f);float x1=E1[j]*ir,x2=E2[j]*ir;a0+=x1;a1+=x2;a2+=x1*E1[j];a3+=x2*E2[j];a4+=x1*E2[j];}
          s0+=-(a0*q.cs*q.ix-a1*q.sn*q.iy);s1+=-(a0*q.sn*q.ix+a1*q.cs*q.iy);s2-=a2;s3-=a3;s4+=a4*(ryx-rxy);}
        float*gg=&g[i*9];gg[0]+=s0;gg[1]+=s1;gg[2]+=s2;gg[3]+=s3;gg[4]+=s4;for(int c=0;c<3;c++)gg[5+c]+=sc[c];if(!ADD)CT[b][i]+=ct;}});
    V g(n*9,0);for(auto&q:G)for(size_t i=0;i<n*9;i++)g[i]+=q[i];if(!ADD){cont.assign(n,0);for(auto&q:CT)for(size_t i=0;i<n;i++)cont[i]+=q[i];}
    float dec=it<IT*.68f?1.f:powf(.08f,(it-IT*.68f)/(IT*.32f));const float b1=.9f,b2=.99f,LR[8]={.55f,.55f,.024f,.024f,.03f,.012f,.012f,.012f};
    for(size_t i=0;i<n;i++){P&p=S[i];float rx=expf(p.lx),ry=expf(p.ly);float*gg=&g[i*9];if(lam>0){gg[2]+=lam*rx*ry;gg[3]+=lam*rx*ry;}float*q[8]={&p.x,&p.y,&p.lx,&p.ly,&p.th,&p.c[0],&p.c[1],&p.c[2]};float sc=min(rx,ry);
      for(int j=0;j<8;j++){float&a1=m1[i*9+j],&a2=m2[i*9+j];a1=b1*a1+(1-b1)*gg[j];a2=b2*a2+(1-b2)*gg[j]*gg[j];float u=a1/(sqrtf(a2)+1e-9f)*LR[j]*lr*dec;if(j<2)u*=min(1.5f,max(.15f,sc*.10f));*q[j]-=u;}
      p.lx=min(logf(rmax),max(logf(rmin),p.lx));p.ly=min(logf(rmax),max(logf(rmin),p.ly));if(p.lx-p.ly>asp)p.ly=p.lx-asp;if(p.ly-p.lx>asp)p.lx=p.ly-asp;for(int c=0;c<3;c++)p.c[c]=min(1.f,max(0.f,p.c[c]));p.x=min(W+30.f,max(-30.f,p.x));p.y=min(H+30.f,max(-30.f,p.y));}
    if(it%200==0||it==IT-1)fprintf(stderr,"it %d n %zu psnr %.2f\n",it,S.size(),-10*log10(max(1e-12,L)));
  }
  FILE*f=fopen(out,"w");double ar=0;for(auto&p:S){fprintf(f,"%.2f %.2f %.3f %.3f %.4f %.4f %.4f %.4f 1 %d\n",p.x,p.y,expf(p.lx),expf(p.ly),p.th,p.c[0],p.c[1],p.c[2],zf?binof(p):0);ar+=4*expf(p.lx+p.ly);}fclose(f);fprintf(stderr,"%s: n %zu psnr %.2f sobredibujo %.2f\n",out,S.size(),-10*log10(max(1e-12,L)),ar/((double)W*H));
  forward(false);V O(M*NC);for(size_t i=0;i<M;i++)for(int c=0;c<NC;c++)O[i*NC+c]=C[c][i];string o=string(out)+".f32";FILE*g=fopen(o.c_str(),"wb");fwrite(O.data(),4,M*NC,g);fclose(g);
}
