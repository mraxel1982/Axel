// tri: imagen -> malla de triangulos de color plano que sigue los bordes (insercion voraz + mover vertices + voltear aristas).
// uso: tri entrada.bin salida.bin N altura_min barridos semilla
// entrada: int32 W,H,C ; float32 [H*W*C] canales ; float32 [H*W] peso (0 = no importa)
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <queue>
#include <algorithm>
#include <cstring>
#include <array>
using namespace std; typedef double D;
static int W,H,C; static vector<D> S,Q,WS; // sumas por fila
static D hmin=2.0;
struct V{D x,y; int b;}; // b: 0 libre, 1 borde vertical (x fija), 2 borde horizontal (y fija), 3 esquina
struct T{int v[3],n[3]; D e; bool ok;};
static vector<V> P; static vector<T> M; static vector<int> VT; // un triangulo de cada vertice
static inline D area2(const V&a,const V&b,const V&c){return (b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x);}
struct Sum{D n; D c[8]; D q; int px;};
static void suma(const V&a,const V&b,const V&c,Sum&s){
  s.n=0;s.q=0;s.px=0;for(int k=0;k<C;k++)s.c[k]=0; const V*p[3]={&a,&b,&c}; sort(p,p+3,[](const V*x,const V*y){return x->y<y->y;});
  D y0=p[0]->y,y1=p[1]->y,y2=p[2]->y; int r0=max(0,(int)ceil(y0-.5)),r1=min(H-1,(int)ceil(y2-.5)-1); if(y2-y0<1e-9)return;
  D k02=(p[2]->x-p[0]->x)/(y2-y0),k01=y1-y0>1e-9?(p[1]->x-p[0]->x)/(y1-y0):0,k12=y2-y1>1e-9?(p[2]->x-p[1]->x)/(y2-y1):0;
  for(int r=r0;r<=r1;r++){ D y=r+.5,xa=p[0]->x+k02*(y-y0),xb=y<y1?p[0]->x+k01*(y-y0):p[1]->x+k12*(y-y1); if(xa>xb)swap(xa,xb); int i=max(0,(int)ceil(xa-.5)),j=min(W,(int)ceil(xb-.5)); if(j<=i)continue;
    size_t o=(size_t)r*(W+1); s.n+=WS[o+j]-WS[o+i]; s.q+=Q[o+j]-Q[o+i]; s.px+=j-i; const D*A=&S[(o+i)*C],*B=&S[(o+j)*C]; for(int k=0;k<C;k++)s.c[k]+=B[k]-A[k]; } }
static D sse(const V&a,const V&b,const V&c){ Sum s; suma(a,b,c,s); if(s.n<1e-9)return 0; D e=s.q; for(int k=0;k<C;k++)e-=s.c[k]*s.c[k]/s.n; return e>0?e:0; }
static D lam=0;
static D malo(const V&a,const V&b,const V&c){ // castigo por astilla; infinito si es invalido
  D A=area2(a,b,c); if(A<=1e-6)return 1e18; D l1=hypot(b.x-a.x,b.y-a.y),l2=hypot(c.x-b.x,c.y-b.y),l3=hypot(a.x-c.x,a.y-c.y),L=max(l1,max(l2,l3)),h=A/L; if(h<hmin)return 1e6*(1+(hmin-h)); return lam*L/h; }
static D costo(const V&a,const V&b,const V&c){ D m=malo(a,b,c); return m>=1e6?m:m+sse(a,b,c); }
static void ce(int t){ M[t].e=sse(P[M[t].v[0]],P[M[t].v[1]],P[M[t].v[2]]); }
static int idx(int t,int v){ for(int i=0;i<3;i++)if(M[t].v[i]==v)return i; return -1; }
static void enlaza(int t,int i,int u,int viejo){ M[t].n[i]=u; if(u>=0)for(int k=0;k<3;k++)if(M[u].n[k]==viejo){M[u].n[k]=t;break;} }
static bool voltea(int t,int i,bool fuerza=false){ // arista opuesta al vertice i
  int u=M[t].n[i]; if(u<0)return false; int a=M[t].v[i],b=M[t].v[(i+1)%3],c=M[t].v[(i+2)%3]; int j=-1; for(int k=0;k<3;k++)if(M[u].n[k]==t)j=k; int d=M[u].v[j];
  const V&A=P[a],&B=P[b],&CC=P[c],&DD=P[d]; if(area2(A,B,DD)<=1e-6||area2(A,DD,CC)<=1e-6)return false;
  D e0=costo(A,B,CC)+costo(DD,CC,B),e1=costo(A,B,DD)+costo(A,DD,CC); if(!(e1<e0*(1-1e-9)-1e-9))return false;
  int nab=M[t].n[(i+2)%3],nca=M[t].n[(i+1)%3]; int jb=idx(u,b),jc=idx(u,c); int nbd=M[u].n[jc],ndc=M[u].n[jb];
  M[t]={{a,b,d},{0,0,0},0,true}; M[u]={{a,d,c},{0,0,0},0,true};
  M[t].n[0]=nbd; if(nbd>=0)for(int k=0;k<3;k++)if(M[nbd].n[k]==u){M[nbd].n[k]=t;break;}
  M[t].n[1]=u; M[t].n[2]=nab; M[u].n[0]=ndc; M[u].n[1]=nca; if(nca>=0)for(int k=0;k<3;k++)if(M[nca].n[k]==t){M[nca].n[k]=u;break;} M[u].n[2]=t;
  VT[a]=t;VT[b]=t;VT[d]=t;VT[c]=u; ce(t);ce(u); return true; }
static void anillo(int v,vector<int>&R){ R.clear(); int t=VT[v],s=t; do{ R.push_back(t); int i=idx(t,v); t=M[t].n[(i+1)%3]; }while(t>=0&&t!=s&&R.size()<4000); if(t<0){ t=s; for(;;){ int i=idx(t,v); t=M[t].n[(i+2)%3]; if(t<0||t==s)break; R.push_back(t);} } }
static bool mueve(int v,D paso){ V&p=P[v]; if(p.b==3)return false; static vector<int> R; anillo(v,R); V o=p; auto ev=[&](){D e=0; for(int t:R)e+=costo(P[M[t].v[0]],P[M[t].v[1]],P[M[t].v[2]]); return e;}; D e0=ev(),eb=e0; V best=o; static const D dx[8]={1,0,-1,0,.7071,-.7071,-.7071,.7071},dy[8]={0,1,0,-1,.7071,.7071,-.7071,-.7071};
  for(int k=0;k<8;k++){ D nx=o.x+dx[k]*paso,ny=o.y+dy[k]*paso; if(p.b==1){nx=o.x; if(k!=1&&k!=3)continue;} if(p.b==2){ny=o.y; if(k!=0&&k!=2)continue;} if(nx<0||ny<0||nx>W||ny>H)continue; p.x=nx;p.y=ny; if(p.b==0&&(nx<=0||ny<=0||nx>=W||ny>=H)){p=o;continue;} D e=ev(); if(e<eb-1e-9){eb=e;best=p;} p=o; }
  if(eb<e0-1e-9){ p=best; for(int t:R)ce(t); return true; } return false; }
static int parte(int t,D x,D y){ // vertice nuevo dentro de t
  int a=M[t].v[0],b=M[t].v[1],c=M[t].v[2],na=M[t].n[0],nb=M[t].n[1],nc=M[t].n[2]; int v=P.size(); P.push_back({x,y,0}); VT.push_back(t); int u=M.size(),w=u+1; M.push_back(T());M.push_back(T());
  M[t]={{a,b,v},{u,w,nc},0,true}; M[u]={{b,c,v},{w,t,na},0,true}; M[w]={{c,a,v},{t,u,nb},0,true};
  if(na>=0)for(int k=0;k<3;k++)if(M[na].n[k]==t){M[na].n[k]=u;break;} if(nb>=0)for(int k=0;k<3;k++)if(M[nb].n[k]==t){M[nb].n[k]=w;break;}
  VT[a]=t;VT[b]=t;VT[c]=u; ce(t);ce(u);ce(w); return v; }
static int parteb(int t,int i,D s){ // parte la arista opuesta a i en la fraccion s
  int u=M[t].n[i],a=M[t].v[i],b=M[t].v[(i+1)%3],c=M[t].v[(i+2)%3]; V n; n.x=P[b].x+(P[c].x-P[b].x)*s; n.y=P[b].y+(P[c].y-P[b].y)*s; n.b=0; if(u<0)n.b=(fabs(P[b].x-P[c].x)<1e-9)?1:2; int v=P.size(); P.push_back(n); VT.push_back(t); int nca=M[t].n[(i+1)%3],nab=M[t].n[(i+2)%3]; int w=M.size(); M.push_back(T());
  M[t]={{a,b,v},{0,w,nab},0,true}; M[w]={{a,v,c},{0,nca,t},0,true}; if(nca>=0)for(int k=0;k<3;k++)if(M[nca].n[k]==t){M[nca].n[k]=w;break;} VT[a]=t;VT[b]=t;VT[c]=w;
  if(u>=0){ int j=-1; for(int k=0;k<3;k++)if(M[u].v[k]!=b&&M[u].v[k]!=c)j=k; int d=M[u].v[j],nbd=M[u].n[idx(u,c)],ndc=M[u].n[idx(u,b)]; int z=M.size(); M.push_back(T()); M[u]={{d,v,b},{t,nbd,z},0,true}; M[z]={{d,c,v},{w,u,ndc},0,true}; if(ndc>=0)for(int k=0;k<3;k++)if(M[ndc].n[k]==u){M[ndc].n[k]=z;break;} M[t].n[0]=u; M[w].n[0]=z; VT[d]=u; ce(u);ce(z); } else { M[t].n[0]=-1; M[w].n[0]=-1; }
  ce(t);ce(w); return v; }
static vector<float> I,PW;
static bool inserta(int t){ // elige el mejor sitio para un vertice nuevo en t
  const V A=P[M[t].v[0]],B=P[M[t].v[1]],CC=P[M[t].v[2]]; Sum s; suma(A,B,CC,s); if(s.px<6||s.n<1e-9)return false; D m[8]; for(int k=0;k<C;k++)m[k]=s.c[k]/s.n; D e0=M[t].e; D best=e0*.985; int bk=-1,bi=0; D bx=0,by=0,bs=0;
  // candidatos dentro: centroide y el pixel mas distinto (suavizado)
  vector<pair<D,D>> cd; cd.push_back({(A.x+B.x+CC.x)/3,(A.y+B.y+CC.y)/3}); { D g=-1,gx=0,gy=0; for(int i=0;i<24;i++){ D u=rand()/(D)RAND_MAX,v=rand()/(D)RAND_MAX; if(u+v>1){u=1-u;v=1-v;} u=.12+u*.64;v=.12+v*.64; if(u+v>.88)continue; D x=A.x+(B.x-A.x)*u+(CC.x-A.x)*v,y=A.y+(B.y-A.y)*u+(CC.y-A.y)*v; int px=min(W-1,(int)x),py=min(H-1,(int)y); D d=0; for(int k=0;k<C;k++){D q=I[((size_t)py*W+px)*C+k]-m[k];d+=q*q;} d*=PW[(size_t)py*W+px]; if(d>g){g=d;gx=x;gy=y;} } if(g>=0)cd.push_back({gx,gy}); for(int i=0;i<4;i++){ D u=.15+.6*rand()/(D)RAND_MAX,v=(.85-u)*rand()/(D)RAND_MAX; cd.push_back({A.x+(B.x-A.x)*u+(CC.x-A.x)*v,A.y+(B.y-A.y)*u+(CC.y-A.y)*v}); } }
  for(auto&c:cd){ V n{c.first,c.second,0}; D e=costo(A,B,n)+costo(B,CC,n)+costo(CC,A,n); if(e<best){best=e;bk=0;bx=n.x;by=n.y;} }
  for(int i=0;i<3;i++){ int u=M[t].n[i]; const V&a=P[M[t].v[i]],&b=P[M[t].v[(i+1)%3]],&c=P[M[t].v[(i+2)%3]]; D eu=0; const V*d=0; if(u>=0){ eu=M[u].e; for(int k=0;k<3;k++)if(M[u].n[k]==t)d=&P[M[u].v[k]]; }
    for(int q=1;q<6;q++){ D f=q/6.; V n{b.x+(c.x-b.x)*f,b.y+(c.y-b.y)*f,0}; D e=costo(a,b,n)+costo(a,n,c); if(d)e+=costo(*d,n,b)+costo(*d,c,n); D g=(e-eu); if(g<best){best=g;bk=1;bi=i;bs=f;} } }
  if(bk<0)return false; int v=bk==0?parte(t,bx,by):parteb(t,bi,bs); vector<int> R; for(int r=0;r<2;r++){ anillo(v,R); vector<int> R2=R; for(int q:R2){ int i=idx(q,v); if(i>=0)voltea(q,i);} for(D p=6;p>=1;p*=.5)mueve(v,p); } return true; }
int main(int c,char**a){ FILE*f=fopen(a[1],"rb"); int h[3]; if(fread(h,4,3,f)!=3)return 1; W=h[0];H=h[1];C=h[2]; I.resize((size_t)W*H*C);PW.resize((size_t)W*H); if(fread(I.data(),4,I.size(),f)!=I.size())return 1; if(fread(PW.data(),4,PW.size(),f)!=PW.size())return 1; fclose(f);
  int N=atoi(a[3]); hmin=atof(a[4]); int B=atoi(a[5]); srand(atoi(a[6])); lam=c>7?atof(a[7]):0; S.assign((size_t)(W+1)*H*C,0);Q.assign((size_t)(W+1)*H,0);WS.assign((size_t)(W+1)*H,0);
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){ size_t o=(size_t)y*(W+1)+x; D w=PW[(size_t)y*W+x],q=0; for(int k=0;k<C;k++){D v=I[((size_t)y*W+x)*C+k]; S[(o+1)*C+k]=S[o*C+k]+v*w; q+=v*v;} Q[o+1]=Q[o]+q*w; WS[o+1]=WS[o]+w; }
  int gx=max(2,(int)round(W/140.)),gy=max(2,(int)round(H/140.)); for(int j=0;j<=gy;j++)for(int i=0;i<=gx;i++){ int b=((i==0||i==gx)?1:0)|((j==0||j==gy)?2:0); P.push_back({W*(D)i/gx,H*(D)j/gy,b}); VT.push_back(-1); }
  auto id=[&](int i,int j){return j*(gx+1)+i;}; for(int j=0;j<gy;j++)for(int i=0;i<gx;i++){ int p=id(i,j),q=id(i+1,j),r=id(i+1,j+1),s=id(i,j+1); M.push_back({{p,q,r},{-1,-1,-1},0,true}); M.push_back({{p,r,s},{-1,-1,-1},0,true}); }
  { vector<array<int,4>> E; for(int t=0;t<(int)M.size();t++)for(int i=0;i<3;i++){ int u=M[t].v[(i+1)%3],v=M[t].v[(i+2)%3]; E.push_back({min(u,v),max(u,v),t,i}); VT[M[t].v[i]]=t; } sort(E.begin(),E.end()); for(size_t k=0;k+1<E.size();k++)if(E[k][0]==E[k+1][0]&&E[k][1]==E[k+1][1]){ M[E[k][2]].n[E[k][3]]=E[k+1][2]; M[E[k+1][2]].n[E[k+1][3]]=E[k][2]; } }
  for(int t=0;t<(int)M.size();t++)ce(t);
  int prox=max(200,(int)M.size()*2);
  while((int)M.size()<N){ priority_queue<pair<D,int>> pq; for(int t=0;t<(int)M.size();t++)pq.push({M[t].e,t}); int meta=min(N,prox),fall=0; while((int)M.size()<meta&&!pq.empty()){ auto q=pq.top();pq.pop(); int t=q.second; if(fabs(M[t].e-q.first)>1e-9){ if(M[t].e<q.first){pq.push({M[t].e,t});} else pq.push({M[t].e,t}); if(++fall>20*N)break; continue; } size_t n0=M.size(); if(!inserta(t)){ if(++fall>4*N)break; continue; } pq.push({M[t].e,t}); for(size_t k=n0;k<M.size();k++)pq.push({M[k].e,(int)k}); }
    for(int r=0;r<3;r++){ for(int v=0;v<(int)P.size();v++){mueve(v,r==0?5:2);mueve(v,1);} for(int t=0;t<(int)M.size();t++)for(int i=0;i<3;i++)voltea(t,i); } if((int)M.size()<meta)break; prox=max(prox+100,(int)(prox*1.5)); }
  for(int r=0;r<B;r++){ int ch=0; D ps=r%3==0?4:r%3==1?1.5:.6; for(int v=0;v<(int)P.size();v++)ch+=mueve(v,ps); for(int t=0;t<(int)M.size();t++)for(int i=0;i<3;i++)ch+=voltea(t,i); if(!ch&&r%3==2)break; }
  D E=0; for(auto&t:M)E+=t.e; fprintf(stderr,"tri %d vert %d error medio %.5f\n",(int)M.size(),(int)P.size(),sqrt(E/((D)W*H)));
  f=fopen(a[2],"wb"); int nv=P.size(),nt=M.size(); fwrite(&nv,4,1,f);fwrite(&nt,4,1,f); for(auto&p:P){float q[2]={(float)p.x,(float)p.y};fwrite(q,4,2,f);} for(auto&t:M)fwrite(t.v,4,3,f); for(auto&t:M){ Sum s; suma(P[t.v[0]],P[t.v[1]],P[t.v[2]],s); float q[9]; for(int k=0;k<8;k++)q[k]=k<C&&s.n>1e-9?s.c[k]/s.n:0; q[8]=s.px?t.e/s.px:0; fwrite(q,4,9,f);} fclose(f); return 0; }
