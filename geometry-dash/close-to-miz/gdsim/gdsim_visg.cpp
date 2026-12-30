// gdsim: simulador + renderizador por software de niveles de Geometry Dash 2.2 (solo para verificar)
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <vector>
#include <string>
#include <map>
#include <unordered_map>
#include <algorithm>
#include <thread>
#include <atomic>
#include <functional>
#include <fstream>
#include <sstream>
#include <iostream>
using namespace std;
static int W=1280,H=720; static float TEXEL=0.25f; static const float PI=3.14159265358979f;
struct HSVm{float h=0,s=1,v=1;bool sa=false,va=false,on=false;};
struct RGB{float r=0,g=0,b=0;};
static HSVm parseHSV(const string&s){HSVm q;float a[5]={0,1,1,0,0};int n=0;const char*p=s.c_str();char*e;while(n<5){a[n++]=strtof(p,&e);if(*e!='a')break;p=e+1;}
  q.h=a[0];q.s=a[1];q.v=a[2];q.sa=a[3]!=0;q.va=a[4]!=0;q.on=true;return q;}
static RGB applyHSV(RGB c,const HSVm&m){float mx=max(c.r,max(c.g,c.b)),mn=min(c.r,min(c.g,c.b)),d=mx-mn,h=0,s=mx>0?d/mx:0,v=mx;
  if(d>1e-6f){if(mx==c.r)h=60*fmodf((c.g-c.b)/d,6);else if(mx==c.g)h=60*((c.b-c.r)/d+2);else h=60*((c.r-c.g)/d+4);}
  h+=m.h; h=fmodf(h,360); if(h<0)h+=360; s=m.sa?s+m.s:s*m.s; v=m.va?v+m.v:v*m.v; s=min(1.f,max(0.f,s)); v=min(1.f,max(0.f,v));
  float C=v*s,X=C*(1-fabsf(fmodf(h/60,2)-1)),M=v-C;RGB o;int k=(int)(h/60)%6;
  switch(k){case 0:o={C,X,0};break;case 1:o={X,C,0};break;case 2:o={0,C,X};break;case 3:o={0,X,C};break;case 4:o={X,0,C};break;default:o={C,0,X};}
  o.r+=M;o.g+=M;o.b+=M;return o;}
// ---------- formas
enum Kind{K_NONE,K_SOLID,K_TRI,K_DISC,K_TEX,K_GRAD,K_ICON};
struct Tex{int n;vector<vector<float>>m;vector<vector<float>>l;bool lum=false;}; // mips alfa (y luminancia)
static vector<Tex> texs;
struct Shape{int id=0;string frame;float w=30,h=30;int zl=5,zo=0,mc=1004;bool trig=false;Kind k=K_NONE;int tex=-1;bool tint=true;RGB fix;};
static unordered_map<int,Shape> shapes;
static float clamp01(float x){return x<0?0:x>1?1:x;}
static float sstep(float a,float b,float x){float t=clamp01((x-a)/(b-a));return t*t*(3-2*t);}
static float hsh(int x,int y){unsigned n=x*374761393u+y*668265263u;n=(n^(n>>13))*1274126177u;return ((n^(n>>16))&0xffffff)/16777215.f;}
static float vnoise(float x,float y){int ix=floorf(x),iy=floorf(y);float fx=x-ix,fy=y-iy;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);
  return (hsh(ix,iy)*(1-fx)+hsh(ix+1,iy)*fx)*(1-fy)+(hsh(ix,iy+1)*(1-fx)+hsh(ix+1,iy+1)*fx)*fy;}
static float fbm(float x,float y,int o=5){float s=0,a=.5,n=0;for(int i=0;i<o;i++){s+=a*vnoise(x,y);n+=a;a*=.5;x*=2.03;y*=2.03;}return s/n;}
static int mkTex(function<float(float,float)>f,function<float(float,float)>lum=nullptr,int n=256){Tex t;t.n=n;vector<float>a(n*n),l;if(lum){l.resize(n*n);t.lum=true;}
  const int SS=3;for(int y=0;y<n;y++)for(int x=0;x<n;x++){float s=0,q=0;for(int j=0;j<SS;j++)for(int i=0;i<SS;i++){float u=(x+(i+.5f)/SS)/n,v=(y+(j+.5f)/SS)/n;s+=clamp01(f(u,v));if(lum)q+=lum(u,v);}a[y*n+x]=s/(SS*SS);if(lum)l[y*n+x]=q/(SS*SS);}
  t.m.push_back(a);if(lum)t.l.push_back(l);int k=n;while(k>1){int h=k/2;vector<float>b(h*h),c;auto&p=t.m.back();for(int y=0;y<h;y++)for(int x=0;x<h;x++)b[y*h+x]=.25f*(p[2*y*k+2*x]+p[2*y*k+2*x+1]+p[(2*y+1)*k+2*x]+p[(2*y+1)*k+2*x+1]);
    if(lum){c.resize(h*h);auto&p2=t.l.back();for(int y=0;y<h;y++)for(int x=0;x<h;x++)c[y*h+x]=.25f*(p2[2*y*k+2*x]+p2[2*y*k+2*x+1]+p2[(2*y+1)*k+2*x]+p2[(2*y+1)*k+2*x+1]);t.l.push_back(c);}
    t.m.push_back(b);k=h;}
  texs.push_back(t);return texs.size()-1;}
static map<string,int> T;
static bool inPoly(const vector<pair<float,float>>&p,float x,float y){bool c=false;for(size_t i=0,j=p.size()-1;i<p.size();j=i++)if((p[i].second>y)!=(p[j].second>y)&&x<(p[j].first-p[i].first)*(y-p[i].second)/(p[j].second-p[i].second)+p[i].first)c=!c;return c;}
static void buildTex(){
  auto rad=[](float u,float v){return hypotf(u-.5f,v-.5f)*2;};
  T["glow"]=mkTex([=](float u,float v){float r=rad(u,v);return clamp01(1-r);});
  T["glowq"]=mkTex([](float u,float v){float r=hypotf(1-u,v);return clamp01(1-r);});
  T["glowqi"]=mkTex([](float u,float v){return clamp01(max(u<1?u*0+1-hypotf(0,0)*0-(u):0.f,0.f))*0+clamp01(1-min(1.f,max(0.f,min(u,1-v))));});
  T["lin"]=mkTex([](float u,float v){return clamp01(1-v);});
  T["ringq30"]=mkTex([](float u,float v){float r=hypotf(1-u,v)*30;return (r<30&&r>27.0f)?1.f:0.f;});
  T["ringq15"]=mkTex([](float u,float v){float r=hypotf(1-u,v)*15;return (r<15&&r>12.0f)?1.f:0.f;});
  T["ringqthin"]=mkTex([](float u,float v){float r=hypotf(1-u,v)*30;return (r<30&&r>28.8f)?1.f:0.f;});
  T["discq"]=mkTex([](float u,float v){return hypotf(1-u,v)<1?1.f:0.f;});
  T["ring50"]=mkTex([=](float u,float v){float r=rad(u,v)*25;return r<25&&r>22.4f?1.f:0.f;});
  T["ring30"]=mkTex([=](float u,float v){float r=rad(u,v)*15;return r<15&&r>12.4f?1.f:0.f;});
  T["heart"]=mkTex([](float u,float v){float x=(u-.5f)*2.35f,y=(v-.5f)*2.2f+.12f;float a=x*x+y*y-1;return a*a*a-x*x*y*y*y<0?1.f:0.f;});
  auto poly=[](vector<pair<float,float>>p){return mkTex([=](float u,float v){return inPoly(p,u,v)?1.f:0.f;});};
  T["diamond"]=poly({{.5,0},{1,.5},{.5,1},{0,.5}});
  {vector<pair<float,float>>p;for(int i=0;i<10;i++){float a=PI/2+i*PI/5,r=i%2?.21f:.5f;p.push_back({.5f+r*cosf(a),.5f+r*sinf(a)});}T["star"]=poly(p);}
  T["triangle"]=poly({{0,0},{1,0},{.5,1}});
  {vector<pair<float,float>>p;for(int i=0;i<6;i++){float a=i*PI/3;p.push_back({.5f+.5f*cosf(a),.5f+.5f*sinf(a)});}T["hex"]=poly(p);}
  {vector<pair<float,float>>p;for(int i=0;i<5;i++){float a=PI/2+i*2*PI/5;p.push_back({.5f+.5f*cosf(a),.5f+.5f*sinf(a)});}T["pent"]=poly(p);}
  T["hollowsq"]=mkTex([](float u,float v){float d=min(min(u,1-u),min(v,1-v))*40;return d<2.6f?1.f:0.f;});
  T["glowp1"]=mkTex([=](float u,float v){float r=rad(u,v);return powf(clamp01(1-r),1.6f);});
  T["glowp2"]=mkTex([=](float u,float v){float r=rad(u,v);return sstep(1,0.15f,r);});
  T["glowp3"]=mkTex([=](float u,float v){float r=rad(u,v);return sstep(1,0.55f,r);});
  T["corona"]=mkTex([=](float u,float v){float r=rad(u,v),a=atan2f(v-.5f,u-.5f);float k=.55f+.45f*vnoise(a*9+40,3.3f);return clamp01((r>.45f?1:0.f)*sstep(k,.45f,r));});
  T["star4g"]=mkTex([=](float u,float v){float x=fabsf(u-.5f)*2,y=fabsf(v-.5f)*2;float s=clamp01(1-x)*expf(-y*22)+clamp01(1-y)*expf(-x*22);float r=hypotf(x,y);return clamp01(s+.8f*powf(clamp01(1-r*1.6f),2));});
  T["star4"]=mkTex([=](float u,float v){float x=fabsf(u-.5f)*2,y=fabsf(v-.5f)*2;return powf(x,.5f)+powf(y,.5f)<1?1.f:0.f;});
  T["star8g"]=mkTex([=](float u,float v){float x=u*2-1,y=v*2-1,s=0;for(int k=0;k<4;k++){float a=k*PI/4,c=cosf(a),d=sinf(a),p=fabsf(x*c+y*d),q=fabsf(-x*d+y*c);float L=k%2?.6f:1.f;s+=clamp01(1-p/L)*expf(-q*24);}float r=hypotf(x,y);return clamp01(s+.8f*powf(clamp01(1-r*1.7f),2));});
  T["smoke1"]=mkTex([=](float u,float v){float r=rad(u,v);return clamp01(sstep(1,.2f,r)*(fbm(u*5+3,v*5+8)*1.7f-.35f));});
  T["smoke2"]=mkTex([=](float u,float v){float r=rad(u,v);return clamp01(sstep(1,.25f,r)*(fbm(u*4+13,v*4+18)*1.8f-.4f));});
  T["smoke3"]=mkTex([=](float u,float v){float r=rad(u,v);return clamp01(sstep(1,.3f,r)*(fbm(u*6+23,v*6+38)*1.9f-.45f));});
  T["bidiline"]=mkTex([=](float u,float v){float x=fabsf(u-.5f)*2,y=fabsf(v-.5f)*2;return clamp01(1-x)*sstep(.28f,0,y);});
  T["gradline"]=mkTex([=](float u,float v){float y=fabsf(v-.5f)*2;return clamp01(u)*sstep(.3f,.1f,y);});
  T["glowline"]=mkTex([=](float u,float v){float y=fabsf(v-.5f)*2;return sstep(1,0,y);});
  T["hollowglow"]=mkTex([=](float u,float v){float r=rad(u,v);return sstep(.55f,.9f,r)*sstep(1,.92f,r);});
  T["bubble"]=mkTex([=](float u,float v){float r=rad(u,v);return clamp01(.25f*(r<.95f)+sstep(.6f,.95f,r)*(r<.97f));});
  T["ringp"]=mkTex([=](float u,float v){float r=rad(u,v);return r<.95f&&r>.72f?1.f:0.f;});
  T["droplet"]=mkTex([](float u,float v){float x=(u-.5f)*2,y=v*2-1;float w=y<-.2f?sqrtf(max(0.f,.3f-(y+.35f)*(y+.35f))):.5f*(1-(y+.2f)/1.2f);return fabsf(x)<w?1.f:0.f;});
  T["block"]=mkTex([](float u,float v){return 1.f;},[](float u,float v){float d=min(min(u,1-u),min(v,1-v))*30;return d<1.2f?1.f:.18f*(1-v)+.02f;});
  T["spike"]=mkTex([](float u,float v){return inPoly({{0,0},{1,0},{.5,1}},u,v)?1.f:0.f;},[](float u,float v){return inPoly({{.07,.045},{.93,.045},{.5,.9}},u,v)?.12f:1.f;});
  T["orb"]=mkTex([=](float u,float v){float r=rad(u,v);return (r<.62f||(r<.98f&&r>.84f))?1.f:0.f;},[=](float u,float v){float r=rad(u,v);return r<.45f?1.f:.85f;});
  T["coin"]=mkTex([=](float u,float v){float r=rad(u,v);return r<.98f?1.f:0.f;},[=](float u,float v){float r=rad(u,v);return r>.82f?1.f:(r>.5f?.55f:.95f);});
  T["portal"]=mkTex([](float u,float v){float r=hypotf((u-.5f)/.5f,(v-.5f)/.5f);return r<1&&r>.72f?1.f:0.f;});
  T["arrow"]=poly({{0,0},{.45,0},{1,.5},{.45,1},{0,1},{.5,.5}});
}
static void loadShapes(const char*fn){ifstream f(fn);string ln;while(getline(f,ln)){istringstream s(ln);Shape q;int tr;s>>q.id>>q.frame>>q.w>>q.h>>q.zl>>q.zo>>q.mc>>tr;q.trig=tr;shapes[q.id]=q;}
  auto S=[&](int id,Kind k,const char*t=nullptr,float w=0,float h=0){auto&q=shapes[id];q.id=id;q.k=k;if(t)q.tex=T.at(t);if(w){q.w=w;q.h=h;}};
  auto C=[&](int id,RGB c){shapes[id].tint=false;shapes[id].fix=c;};
  S(211,K_SOLID);S(916,K_SOLID);S(917,K_SOLID);S(3627,K_SOLID);S(3638,K_SOLID);S(1753,K_SOLID);S(1757,K_SOLID);S(1767,K_SOLID);S(1592,K_SOLID);S(1053,K_SOLID);S(1054,K_SOLID);S(3833,K_SOLID,0,16,2);S(90,K_SOLID);
  S(693,K_TRI);S(694,K_TRI);S(3621,K_DISC);S(3637,K_DISC);S(1764,K_DISC);S(3802,K_DISC);
  S(1835,K_TEX,"ringq30");S(1836,K_TEX,"ringq15");S(1830,K_TEX,"ringqthin");S(1837,K_TEX,"discq");S(1838,K_TEX,"discq");
  S(1888,K_TEX,"glow",60,60);S(1886,K_TEX,"glow",40,40);S(1887,K_TEX,"glow",20,20);
  S(503,K_TEX,"lin");S(1011,K_TEX,"lin");S(1292,K_TEX,"lin");S(1291,K_TEX,"lin");S(1293,K_TEX,"lin");S(504,K_TEX,"glowq");S(1012,K_TEX,"glowq");S(1009,K_TEX,"glowq");
  S(3636,K_TEX,"ring50");S(3622,K_TEX,"ring30");S(3639,K_TEX,"hollowsq");S(3623,K_TEX,"heart");S(3624,K_TEX,"diamond");S(3625,K_TEX,"star");S(3628,K_TEX,"triangle");S(3629,K_TEX,"hex");
  S(3958,K_TEX,"glowp1");S(3959,K_TEX,"glowp2");S(3960,K_TEX,"glowp3");S(3964,K_TEX,"corona");S(3969,K_TEX,"star4g");S(3966,K_TEX,"star4");S(3967,K_TEX,"star4");S(3973,K_TEX,"star8g");
  S(3981,K_TEX,"smoke1");S(3982,K_TEX,"smoke2");S(3983,K_TEX,"smoke3");S(3984,K_TEX,"smoke1");S(3992,K_TEX,"smoke2");S(3829,K_TEX,"glowp1");S(3825,K_TEX,"glowp2");S(3828,K_TEX,"glowp1");
  S(3832,K_TEX,"bidiline");S(3831,K_TEX,"gradline");S(1754,K_TEX,"glowline");S(3961,K_TEX,"hollowglow");S(3962,K_TEX,"hollowglow");S(3965,K_TEX,"bubble");S(3807,K_TEX,"ringp");S(3896,K_TEX,"droplet");
  S(3882,K_TEX,"star4");S(3883,K_TEX,"star4");S(3884,K_TEX,"star4");
  S(1,K_TEX,"block");S(8,K_TEX,"spike");S(39,K_TEX,"spike");S(103,K_TEX,"spike");
  struct{int id;RGB c;}orbs[]={{36,{1,.9f,.1f}},{84,{.15f,.8f,1}},{141,{1,.35f,1}},{1022,{.3f,1,.2f}},{1330,{.25f,.25f,.3f}},{1333,{1,.2f,.15f}},{1704,{.3f,1,.2f}},{1751,{1,.35f,1}},{3004,{.7f,.3f,1}}};
  for(auto&o:orbs){S(o.id,K_TEX,"orb");C(o.id,o.c);}
  S(1329,K_TEX,"coin");C(1329,{1,.85f,.35f});S(142,K_TEX,"coin");C(142,{1,.85f,.2f});
  struct{int id;RGB c;}por[]={{10,{.2f,.6f,1}},{11,{1,.9f,.1f}},{12,{.2f,1,.2f}},{13,{1,.3f,1}},{47,{1,.3f,.1f}},{660,{.2f,1,1}},{111,{1,.6f,.1f}},{745,{.9f,.9f,.9f}},{1331,{.6f,.2f,1}},{1933,{1,1,.2f}},{99,{.3f,1,.3f}},{101,{1,.4f,1}},{286,{1,.6f,.1f}},{287,{.3f,.6f,1}}};
  for(auto&o:por){S(o.id,K_TEX,"portal");C(o.id,o.c);}
  for(int i:{200,201,202,203,1334}){S(i,K_TEX,"arrow");C(i,{.3f,.8f,1});}
  S(35,K_SOLID);C(35,{1,.9f,.1f});S(140,K_SOLID);C(140,{1,.35f,1});S(67,K_SOLID);C(67,{.15f,.8f,1});S(1332,K_SOLID);C(1332,{1,.2f,.15f});
}
// ---------- nivel
struct Obj{int key=0;int id=0;double x=0,y=0;float rx=0,ry=0,sx=1,sy=1;bool fx=false,fy=false,hide=false;int c1=0,c2=0;HSVm h1,h2;int zl=0,zo=0,idx=0;vector<int>g;const Shape*s=nullptr;bool high=false;bool parent=false;};
typedef unordered_map<int,string> KV;
struct Trig{double x,y;int id;int idx;int ord;KV k;vector<int>g;bool spawn=false,touch=false,multi=false,done=false;
  float F_(int a,float d=0)const{auto i=k.find(a);return i==k.end()?d:strtof(i->second.c_str(),nullptr);} int I(int a,int d=0)const{auto i=k.find(a);return i==k.end()?d:atoi(i->second.c_str());} bool has(int a)const{return k.count(a);}};
struct Chan{RGB base,cur;float op=1,curop=1;bool blend=false;int copy=0;HSVm hsv;bool copyop=false;};
static vector<Obj> O;static vector<Trig> TR;static vector<int> trOrder;static vector<Chan> CH(1200);
static vector<vector<int>> G(10001);static vector<vector<int>> GT(10001);static vector<float> gAlpha(10001,1.f);static vector<char> gOff(10001,0);
struct Speed{double x;float v;};static vector<Speed> speeds;static float v0=311.58f;
static vector<pair<double,double>> pathXY; // trayectoria opcional del jugador (x,y)
static map<int,string> HD;
// claves de color: como PlayLayer al crear objetos y en updateVisibility
struct Clave{bool lio=false;RGB c;float op=1;bool on=false;vector<pair<int,int>> m;map<string,int> s;};static vector<Clave> KY(1);static map<string,int> kDic;static int kSig=1;
static int claveDe(const string&k155,const string&k156,const string&cs){int q=atoi(k155.c_str());if(q>0){kSig=max(kSig,q);kSig=max(kSig,atoi(k156.c_str()));}else{auto it=kDic.find(cs);if(it!=kDic.end())q=it->second;else{q=kSig++;kDic[cs]=q;}}if((int)KY.size()<=q)KY.resize(q+1);KY[q].s[cs]++;return q;}
static string claveTxt(int c,const HSVm&h){string s=to_string(c);if(h.on){char b[64];snprintf(b,64,".%.2f %.2f %.2f%d%d",h.h,h.s,h.v,h.sa,h.va);s+=b;}return s;}
static float spd(int id){switch(id){case 200:return 251.16008f;case 201:return 311.58f;case 202:return 387.42014f;case 203:return 468.f;case 1334:return 576.0002f;}return 0;}
static void loadLevel(const char*fn){ifstream f(fn);string s((istreambuf_iterator<char>(f)),{});size_t p=0;int n=0;int idx=0;
  while(p<s.size()){size_t e=s.find(';',p);if(e==string::npos)e=s.size();string o=s.substr(p,e-p);p=e+1;if(o.empty())continue;
    vector<string>v;size_t a=0;while(a<=o.size()){size_t b=o.find(',',a);if(b==string::npos)b=o.size();v.push_back(o.substr(a,b-a));a=b+1;}
    if(n++==0){for(size_t i=0;i+1<v.size();i+=2){if(v[i]=="kS38"){istringstream ss(v[i+1]);string c;while(getline(ss,c,'|')){if(c.empty())continue;vector<string>q;string t;istringstream cs(c);while(getline(cs,t,'_'))q.push_back(t);Chan ch;int id=0;for(size_t j=0;j+1<q.size();j+=2){int k=atoi(q[j].c_str());float x=strtof(q[j+1].c_str(),0);if(k==1)ch.base.r=x/255;else if(k==2)ch.base.g=x/255;else if(k==3)ch.base.b=x/255;else if(k==5)ch.blend=x!=0;else if(k==6)id=x;else if(k==7)ch.op=x;else if(k==9)ch.copy=x;else if(k==10)ch.hsv=parseHSV(q[j+1]);else if(k==17)ch.copyop=x!=0;}
          if(id>0&&id<1200)CH[id]=ch;}}
        else if(v[i]=="kA4"){int k=atoi(v[i+1].c_str());float t[]={311.58f,251.16008f,387.42014f,468.f,576.0002f};v0=t[k];}}
      continue;}
    KV k;for(size_t i=0;i+1<v.size();i+=2)k[atoi(v[i].c_str())]=v[i+1];
    int id=atoi(k[1].c_str());auto sh=shapes.find(id);bool trig=sh!=shapes.end()&&sh->second.trig;
    vector<int>g;if(k.count(57)){istringstream gs(k[57]);string t;while(getline(gs,t,'.')){int q=atoi(t.c_str());if(q>0&&q<=10000)g.push_back(q);}}
    double x=k.count(2)?strtod(k[2].c_str(),0):0,y=k.count(3)?strtod(k[3].c_str(),0):0;
    if(spd(id)>0){double hw=id==200?17.5:id==201?16.5:id==202?25.5:id==203?32.5:34.5;speeds.push_back({x-hw+15,spd(id)});}
    if(trig){Trig t;t.x=x;t.y=y;t.id=id;t.idx=idx++;t.ord=k.count(115)?atoi(k[115].c_str()):0;t.g=g;t.spawn=k.count(62)&&k[62]=="1";t.touch=k.count(11)&&k[11]=="1";t.multi=k.count(87)&&k[87]=="1";t.k=k;for(int q:g)GT[q].push_back(TR.size());{int q=claveDe(k.count(155)?k[155]:"",k.count(156)?k[156]:"",to_string(sh->second.mc));KY[q].m.push_back({-1-(int)TR.size(),t.idx});}TR.push_back(t);continue;}
    Obj b;b.id=id;b.x=x;b.y=y;float r=k.count(6)?strtof(k[6].c_str(),0):0;b.rx=k.count(131)?strtof(k[131].c_str(),0):r;b.ry=k.count(132)?strtof(k[132].c_str(),0):r;
    float s0=k.count(32)?strtof(k[32].c_str(),0):1;b.sx=k.count(128)?strtof(k[128].c_str(),0):s0;b.sy=k.count(129)?strtof(k[129].c_str(),0):s0;
    b.fx=k.count(4)&&k[4]=="1";b.fy=k.count(5)&&k[5]=="1";b.hide=k.count(135)&&k[135]=="1";b.high=k.count(103)&&k[103]=="1";
    const Shape*S=sh==shapes.end()?nullptr:&sh->second;b.s=S;
    b.c1=k.count(21)?atoi(k[21].c_str()):(S?S->mc:1004);b.c2=k.count(22)?atoi(k[22].c_str()):1;
    if(k.count(41)&&k[41]=="1"&&k.count(43))b.h1=parseHSV(k[43]);if(k.count(42)&&k[42]=="1"&&k.count(44))b.h2=parseHSV(k[44]);
    b.zl=k.count(24)?atoi(k[24].c_str()):0;if(b.zl==0)b.zl=S?S->zl:5;b.zo=k.count(25)?atoi(k[25].c_str()):(S?S->zo:0);
    b.g=g;b.idx=idx++;int oi=O.size();b.key=claveDe(k.count(155)?k[155]:"",k.count(156)?k[156]:"",claveTxt(b.c1,b.h1));KY[b.key].m.push_back({oi,b.idx});O.push_back(b);for(int q:g)G[q].push_back(oi);
  }
  for(auto&q:KY){q.lio=q.s.size()>1;if(!q.lio)q.m.clear();q.s.clear();}
  CH[1010].base={0,0,0};CH[1011].base={1,1,1};CH[1005].base={.1f,.85f,1};CH[1006].base={1,1,1};CH[1007].base={1,1,1};CH[1007].blend=true;if(CH[1004].base.r+CH[1004].base.g+CH[1004].base.b==0)CH[1004].base={1,1,1};
  for(auto&c:CH){c.cur=c.base;c.curop=c.op;}
  sort(speeds.begin(),speeds.end(),[](const Speed&a,const Speed&b){return a.x<b.x;});
  trOrder.resize(TR.size());for(size_t i=0;i<TR.size();i++)trOrder[i]=i;stable_sort(trOrder.begin(),trOrder.end(),[](int a,int b){if(TR[a].x!=TR[b].x)return TR[a].x<TR[b].x;if(TR[a].ord!=TR[b].ord)return TR[a].ord<TR[b].ord;return a<b;});
}
// ---------- easing
static float ease(int e,float rate,float t){if(t<=0)return 0;if(t>=1)return 1;auto bo=[](float t){if(t<1/2.75f)return 7.5625f*t*t;if(t<2/2.75f){t-=1.5f/2.75f;return 7.5625f*t*t+.75f;}if(t<2.5f/2.75f){t-=2.25f/2.75f;return 7.5625f*t*t+.9375f;}t-=2.625f/2.75f;return 7.5625f*t*t+.984375f;};
  if(rate<=0)rate=2;
  switch(e){case 1:t*=2;return t<1?.5f*powf(t,rate):1-.5f*powf(2-t,rate);case 2:return powf(t,rate);case 3:return powf(t,1/rate);
   case 4:{t*=2;float p=rate>0&&rate<2?rate:.45f;float s=p/4;t-=1;if(t<0)return -.5f*powf(2,10*t)*sinf((t-s)*2*PI/p);return powf(2,-10*t)*sinf((t-s)*2*PI/p)*.5f+1;}
   case 5:{float p=rate,s=p/4;t-=1;return -powf(2,10*t)*sinf((t-s)*2*PI/p);}case 6:{float p=rate,s=p/4;return powf(2,-10*t)*sinf((t-s)*2*PI/p)+1;}
   case 7:return t<.5f?(1-bo(1-t*2))*.5f:bo(t*2-1)*.5f+.5f;case 8:return 1-bo(1-t);case 9:return bo(t);
   case 10:t*=2;return t<1?.5f*powf(2,10*(t-1)):.5f*(2-powf(2,-10*(t-1)));case 11:return powf(2,10*(t-1))-.001f;case 12:return 1-powf(2,-10*t);
   case 13:return -.5f*(cosf(PI*t)-1);case 14:return 1-cosf(t*PI/2);case 15:return sinf(t*PI/2);
   case 16:{float o=1.70158f*1.525f;t*=2;if(t<1)return t*t*((o+1)*t-o)/2;t-=2;return t*t*((o+1)*t+o)/2+1;}case 17:{float o=1.70158f;return t*t*((o+1)*t-o);}case 18:{float o=1.70158f;t-=1;return t*t*((o+1)*t+o)+1;}}
  return t;}
// ---------- comandos
struct Cmd{int type;int tgt=0,ref=0;float a=0,b=0,dur=0,el=0,rate=2,prev=0;int ez=0;bool lx=false,ly=false,lcx=false,lcy=false,lockrot=false,onlymove=false;float mx=1,my=1;int uid=0;bool dead=false;int vivo=0;double sx0=0,sy0=0;};
static float fase=0;static int tarde=0;static bool viejo=false;static bool quieto=false;
static vector<Cmd> cm; // 1 move,2 rotate,3 scale,4 follow
struct ACmd{int g;float from,to,dur,el;};static vector<ACmd> ac;
struct CCmd{int c;RGB from,to;float ofrom,oto,dur,el;int copy;HSVm hsv;};static vector<CCmd> cc;
struct Pulse{int tgt;bool grp;float fi,ho,fo,el;RGB c;bool useHSV;HSVm h;int copy;bool mainOnly,detOnly;};static vector<Pulse> pu;
struct Grad{int id;int layer;int blend;int g[4];int c1,c2;HSVm h1,h2;int zo;vector<int>gr;int ord;};static vector<Grad> grads;static int gradOrd=0;
struct Cam{double x=0,y=0;float zoom=1,rot=0,ox=0,oy=0;bool st=false;int stg=0;bool follow=true;double fx,fy;float sdur=0,sel=0;int sez=0;float srate=2;bool exiting=false;double cx,cy;} cam;
struct Tw{bool on=false;float from=0,to=0,dur=0,el=0;int ez=0;float rate=2;float step(float dt){el+=dt;float t=dur>0?el/dur:1;if(t>=1){on=false;return to;}return from+(to-from)*ease(ez,rate,t);}void start(float f,float t,float d,int e,float r){from=f;to=t;dur=d;ez=e;rate=r;el=0;on=true;}};
static Tw twZoom,twRot,twOx,twOy;struct Shake{float s=0,iv=0,dur=0,el=0,acc=0;float dx=0,dy=0;}shake;
struct Sh{Tw chrX,chrY,rbI,inv,pixX,pixY,gray,sep,hue,mbX,mbY,bul,pin,lens;float vchrX=0,vchrY=0,vrbI=0,vinv=0,vpixX=0,vpixY=0,vgray=0,vsep=0,vhue=0,vmbX=0,vmbY=0,vbul=0,vpin=0,vlens=0;float rbSize=.6f,rbFade=.2f;
  struct SW{float el,dur,speed,str,width,thick,fi,fo;float cx,cy;bool on;float inner,outer;};vector<SW>sw;float gl=0,glDur=0,glEl=0,glSp=1,glH=.1f;float cg=0,cgDur=0,cgEl=0;float ec[6]={0,0,0,1,1,1};float rbx=.5f,rby=.5f;}shd;
static double px=0,ppx=0;static double tnow=0;static size_t trp=0,spp=0;static float vel;
static const Obj* refObj(int g){if(g<=0||g>10000||G[g].empty())return nullptr;return &O[G[g][0]];}
struct Sp{int g;float t;};static vector<Sp> spq;static void fire(const Trig&t);
static bool grpOff(const vector<int>&g){for(int q:g)if(gOff[q])return true;return false;}
static RGB chanCol(int c){if(c<=0||c>=1200)return {1,1,1};return CH[c].cur;}
static void setRGB(const Trig&t,RGB&c){c.r=t.F_(7,255)/255;c.g=t.F_(8,255)/255;c.b=t.F_(9,255)/255;}
static map<int,int> unhandled;
static void fire(const Trig&t){if(grpOff(t.g))return;float dur=max(0.f,t.F_(10,0));int ez=t.I(30);float rate=t.F_(85,2);int tg=t.I(51);
  switch(t.id){
   case 901:{Cmd c;c.type=1;c.tgt=tg;c.a=t.F_(28);c.b=t.F_(29);c.dur=dur;c.ez=ez;c.rate=rate;c.lx=t.I(58);c.ly=t.I(59);c.lcx=t.I(141);c.lcy=t.I(142);if(t.has(143))c.mx=t.F_(143);if(t.has(144))c.my=t.F_(144);
     if(t.I(100)){const Obj*p=refObj(t.I(395)?t.I(395):tg),*q=refObj(t.I(71));double qx,qy;bool ok=p;if(t.I(138)){qx=px;qy=cam.y;}else if(q){qx=q->x;qy=q->y;}else ok=false;if(!ok)return;int ax=t.I(101);c.a=ax==2?0:qx-p->x;c.b=ax==1?0:qy-p->y;c.lx=c.ly=false;}
     cm.push_back(c);break;}
   case 1346:{Cmd c;c.type=2;c.tgt=tg;c.ref=t.I(71);c.a=t.F_(68)+360*t.F_(69);c.dur=dur;c.ez=ez;c.rate=rate;c.lockrot=t.I(70);if(t.I(100))return;cm.push_back(c);break;}
   case 2067:{Cmd c;c.type=3;c.tgt=tg;c.ref=t.I(71);c.a=t.F_(150,1);c.b=t.F_(151,1);if(t.I(153)&&c.a!=0)c.a=1/c.a;if(t.I(154)&&c.b!=0)c.b=1/c.b;c.dur=dur;c.ez=ez;c.rate=rate;c.onlymove=t.I(133);cm.push_back(c);break;}
   case 1347:{Cmd c;c.type=4;c.tgt=tg;c.ref=t.I(71);c.mx=t.F_(72,1);c.my=t.F_(73,1);if(!t.has(72))c.mx=0;if(!t.has(73))c.my=0;c.dur=dur;const Obj*r=refObj(c.ref);if(!r)return;c.sx0=r->x;c.sy0=r->y;c.a=0;cm.push_back(c);break;}
   case 1007:{float to=t.F_(35,1);if(!t.has(35))to=1;for(auto&a:ac)if(a.g==tg)a.dur=-1;if(dur<=0){gAlpha[tg]=to;}else ac.push_back({tg,gAlpha[tg],to,dur,0});break;}
   case 1049:{gOff[tg]=t.I(56)?0:1;break;}
   case 899:case 29:case 30:case 105:case 744:case 900:case 915:{int c=t.I(23);if(t.id!=899){c=t.id==29?1000:t.id==30?1001:t.id==105?1004:t.id==744?1003:t.id==900?1009:1002;}if(c<=0)c=1;if(c>=1200)break;CCmd q;q.c=c;setRGB(t,q.to);q.oto=t.F_(35,1);if(!t.has(35))q.oto=1;q.dur=dur;q.el=0;q.copy=t.I(50);if(t.has(49))q.hsv=parseHSV(t.k.at(49));
     CH[c].blend=t.I(17);for(auto&z:cc)if(z.c==c)z.dur=-1;q.from=CH[c].base;q.ofrom=CH[c].op;if(q.copy>0){CH[c].copy=0;}else CH[c].copy=0;cc.push_back(q);break;}
   case 1006:{Pulse p;p.tgt=tg;p.grp=t.I(52)==1;p.fi=t.F_(45);p.ho=t.F_(46);p.fo=t.F_(47);p.el=0;setRGB(t,p.c);p.useHSV=t.I(48)==1;if(t.has(49))p.h=parseHSV(t.k.at(49));p.copy=t.I(50);p.mainOnly=t.I(65);p.detOnly=t.I(66);if(t.I(86)){for(auto&z:pu)if(z.tgt==tg&&z.grp==p.grp)z.fi=z.ho=z.fo=0;}pu.push_back(p);break;}
   case 2903:{int id=t.I(209);if(t.I(508)){grads.clear();break;}grads.erase(remove_if(grads.begin(),grads.end(),[&](const Grad&g){return g.id==id;}),grads.end());if(t.I(208))break;
     Grad g;g.id=id;g.layer=t.I(202);g.blend=t.I(174);g.g[0]=t.I(203);g.g[1]=t.I(204);g.g[2]=t.I(205);g.g[3]=t.I(206);g.c1=t.I(21,1);g.c2=t.I(22,1);if(t.I(41)&&t.has(43))g.h1=parseHSV(t.k.at(43));if(t.I(42)&&t.has(44))g.h2=parseHSV(t.k.at(44));g.zo=t.I(25);g.gr=t.g;g.ord=gradOrd++;if(t.I(207))grads.push_back(g);break;}
   case 1913:twZoom.start(cam.zoom,t.F_(371,1)<=0?1:t.F_(371,1),dur,ez,rate);break;
   case 1914:{if(t.I(110)){cam.exiting=true;cam.st=false;break;}cam.st=true;cam.stg=t.I(71);cam.fx=cam.x;cam.fy=cam.y;cam.sdur=dur;cam.sel=0;cam.sez=ez;cam.srate=rate;cam.follow=t.I(212);const Obj*r=refObj(cam.stg);if(r){cam.cx=r->x;cam.cy=r->y;}break;}
   case 1916:{int ax=t.I(101);if(ax!=2)twOx.start(cam.ox,t.F_(28),dur,ez,rate);if(ax!=1)twOy.start(cam.oy,t.F_(29),dur,ez,rate);break;}
   case 2015:twRot.start(cam.rot,t.F_(68),dur,ez,rate);break;
   case 1520:if(quieto)break;shake.s=t.F_(75);shake.iv=t.F_(84);shake.dur=dur;shake.el=0;shake.acc=1e9;break;
   case 1616:{for(auto&c:cm)if(c.tgt==tg)c.dead=true;for(auto&a:ac)if(a.g==tg)a.dur=-1;break;}
   case 1268:{int g=t.I(51);float d=t.F_(63);if(t.has(556))d+=0;if(d<=0){auto L=GT[g];for(int i:L)if(TR[i].spawn||true)fire(TR[i]);}else spq.push_back({g,d});break;}
   case 2904:if(t.I(192)){Sh n;n.sw.clear();shd=n;}break;
   case 2905:{Sh::SW s;s.el=0;s.dur=dur;s.speed=t.F_(175,1);s.str=t.F_(176);s.width=t.F_(179,1);s.thick=t.F_(180,.3f);s.fi=t.F_(181);s.fo=t.F_(182);s.inner=t.F_(183);s.outer=t.F_(191);s.on=true;shd.sw.push_back(s);break;}
   case 2910:if(t.I(188))shd.chrX.start(shd.vchrX,t.F_(180),dur,ez,rate);if(t.I(190))shd.chrY.start(shd.vchrY,t.F_(189),dur,ez,rate);break;
   case 2914:shd.rbI.start(shd.vrbI,t.F_(176),dur,ez,rate);shd.rbSize=t.F_(179);shd.rbFade=t.F_(181);break;
   case 2921:shd.inv.start(shd.vinv,t.F_(176),dur,ez,rate);break;
   case 2912:if(t.I(188))shd.pixX.start(shd.vpixX,t.F_(180),dur,ez,rate);if(t.I(190))shd.pixY.start(shd.vpixY,t.F_(189),dur,ez,rate);break;
   case 2919:shd.gray.start(shd.vgray,t.F_(176),dur,ez,rate);break;case 2920:shd.sep.start(shd.vsep,t.F_(176),dur,ez,rate);break;case 2922:shd.hue.start(shd.vhue,t.F_(176),dur,ez,rate);break;
   case 2915:shd.mbX.start(shd.vmbX,t.I(188)?t.F_(180):0,dur,ez,rate);shd.mbY.start(shd.vmbY,t.I(190)?t.F_(189):0,dur,ez,rate);break;
   case 2916:shd.bul.start(shd.vbul,t.F_(176),dur,ez,rate);break;case 2917:shd.pin.start(shd.vpin,t.F_(179)*0+t.F_(180),dur,ez,rate);break;case 2913:shd.lens.start(shd.vlens,t.F_(176),dur,ez,rate);break;
   case 2909:shd.gl=t.F_(176);shd.glSp=t.F_(175,1);shd.glH=t.F_(179,.1f);shd.glDur=dur;shd.glEl=0;break;
   default:unhandled[t.id]++;}
}
static long movedObjs=0;static void moveG(int g,double dx,double dy){if(dx!=0||dy!=0)movedObjs+=G[g].size();for(int i:G[g]){O[i].x+=dx;O[i].y+=dy;}}
// estirar con centro deforma cada pieza de verdad (tambien las giradas), no solo su ancho y su alto
static void afin(Obj&o,double kx,double ky){double rx=o.rx*PI/180,ry=o.ry*PI/180;double ax=o.sx*cos(ry)*kx,ay=-o.sx*sin(ry)*ky,bx=o.sy*sin(rx)*kx,by=o.sy*cos(rx)*ky;
  if(fabs(ry)>1e-7||kx<0||ky<0){double n=atan2(-ay,ax)*180/PI;o.sx=hypot(ax,ay);o.ry+=remainder(n-o.ry,360.0);}else o.sx*=kx;
  if(fabs(rx)>1e-7||kx<0||ky<0){double n=atan2(bx,by)*180/PI;o.sy=hypot(bx,by);o.rx+=remainder(n-o.rx,360.0);}else o.sy*=ky;}
static vector<pair<double,double>> PY;static size_t pyi=0;static double pyA=0;static double pyEn(double t){while(pyi+1<PY.size()&&PY[pyi+1].first<=t)pyi++;if(PY.empty())return 0;auto&a=PY[pyi];if(pyi+1>=PY.size()||t<=a.first)return a.second;auto&b=PY[pyi+1];return a.second+(b.second-a.second)*(t-a.first)/max(1e-9,b.first-a.first);}
static void step(float dt){ppx=px;double adv=vel*dt;px+=adv;while(spp<speeds.size()&&px+15>=speeds[spp].x-15){vel=speeds[spp].v;spp++;}tnow+=dt;
  while(trp<trOrder.size()&&TR[trOrder[trp]].x<=px){auto&t=TR[trOrder[trp]];trp++;if(t.spawn||t.touch)continue;fire(t);}
  for(size_t i=0;i<spq.size();){spq[i].t-=dt;if(spq[i].t<=0){int g=spq[i].g;spq.erase(spq.begin()+i);auto L=GT[g];for(int j:L)fire(TR[j]);}else i++;}
  double dpx=px-ppx;double pyN=pyEn(tnow),dpy=pyN-pyA;pyA=pyN;
  static const int ORD[3]={3,2,1};for(int ty:ORD)for(size_t i=0;i<cm.size();i++){auto&c=cm[i];if(c.dead||c.type!=ty)continue;if(!viejo&&c.vivo<=tarde){c.vivo++;continue;}c.el+=dt;  // en cada paso el juego hace primero las escalas, luego los giros, luego los movimientos y al final los que siguen
float u=c.dur>0?c.el/c.dur:1;float f=u>=1?1:ease(c.ez,c.rate,u);
    if(c.type==1){double dx=c.a*(f-c.prev),dy=c.b*(f-c.prev);if(c.lx){dx=dpx*c.mx;}if(c.ly){dy=dpy*c.my;}moveG(c.tgt,dx,dy);}
    else if(c.type==2){float d=c.a*(f-c.prev);const Obj*r=refObj(c.ref);if(d!=0){double cx=0,cy=0;if(r){cx=r->x;cy=r->y;}double a=-d*PI/180,cs=cos(a),sn=sin(a);for(int j:G[c.tgt]){Obj&o=O[j];if(r){double ax=o.x-cx,ay=o.y-cy;o.x=cx+ax*cs-ay*sn;o.y=cy+ax*sn+ay*cs;}if(!c.lockrot){o.rx+=d;o.ry+=d;}}}}
    else if(c.type==3){float sx1=1+(c.a-1)*f,sx0=1+(c.a-1)*c.prev,sy1=1+(c.b-1)*f,sy0=1+(c.b-1)*c.prev;if(fabsf(sx0)<1e-5f)sx0=1e-5f;if(fabsf(sy0)<1e-5f)sy0=1e-5f;double kx=sx1/sx0,ky=sy1/sy0;const Obj*r=refObj(c.ref);double cx=0,cy=0;if(r){cx=r->x;cy=r->y;}for(int j:G[c.tgt]){Obj&o=O[j];if(r){o.x=cx+(o.x-cx)*kx;o.y=cy+(o.y-cy)*ky;}if(!c.onlymove){if(r)afin(o,kx,ky);else{o.sx*=kx;o.sy*=ky;}}}}
    c.prev=f;if(u>=1)c.dead=true;}
  for(size_t i=0;i<cm.size();i++){auto&c=cm[i];if(c.dead||c.type!=4)continue;c.el+=dt;const Obj*r=refObj(c.ref);if(r){double dx=(r->x-c.sx0)*c.mx,dy=(r->y-c.sy0)*c.my;c.sx0=r->x;c.sy0=r->y;moveG(c.tgt,dx,dy);}if(c.el>=c.dur+(viejo?0:dt))c.dead=true;}
  cm.erase(remove_if(cm.begin(),cm.end(),[](const Cmd&c){return c.dead;}),cm.end());
  for(auto&a:ac){if(a.dur<0)continue;a.el+=dt;float u=min(1.f,a.el/a.dur);gAlpha[a.g]=a.from+(a.to-a.from)*u;if(u>=1)a.dur=-1;}ac.erase(remove_if(ac.begin(),ac.end(),[](const ACmd&a){return a.dur<0;}),ac.end());
  for(auto&c:cc){if(c.dur<0)continue;c.el+=dt;float u=c.dur>0?min(1.f,c.el/c.dur):1;RGB to=c.to;if(c.copy>0){to=CH[c.copy].cur;if(c.hsv.on)to=applyHSV(to,c.hsv);}auto&q=CH[c.c];q.base={c.from.r+(to.r-c.from.r)*u,c.from.g+(to.g-c.from.g)*u,c.from.b+(to.b-c.from.b)*u};q.op=c.ofrom+(c.oto-c.ofrom)*u;if(u>=1){c.dur=-1;if(c.copy>0){q.copy=c.copy;q.hsv=c.hsv;}}}cc.erase(remove_if(cc.begin(),cc.end(),[](const CCmd&a){return a.dur<0;}),cc.end());
  for(auto&p:pu)p.el+=dt;pu.erase(remove_if(pu.begin(),pu.end(),[](const Pulse&p){return p.el>=p.fi+p.ho+p.fo;}),pu.end());
  if(twZoom.on)cam.zoom=twZoom.step(dt);if(twRot.on)cam.rot=twRot.step(dt);if(twOx.on)cam.ox=twOx.step(dt);if(twOy.on)cam.oy=twOy.step(dt);
  double nx,ny;if(cam.st){const Obj*r=refObj(cam.stg);if(r&&cam.follow){cam.cx=r->x;cam.cy=r->y;}cam.sel+=dt;float u=cam.sdur>0?ease(cam.sez,cam.srate,min(1.f,cam.sel/cam.sdur)):1;if(cam.sel>=cam.sdur)u=1;nx=cam.fx+(cam.cx-cam.fx)*u;ny=cam.fy+(cam.cy-cam.fy)*u;}
  else{nx=px+75;ny=max(160.0-90,cam.y);if(!pathXY.empty()){}ny=150;}
  cam.x=nx;cam.y=ny;
  if(shake.dur>0){shake.el+=dt;shake.acc+=dt;if(shake.el>=shake.dur){shake.dur=0;shake.dx=shake.dy=0;}else if(shake.acc>=max(shake.iv,1/60.f)){shake.acc=0;float k=shake.s;shake.dx=(rand()/(float)RAND_MAX*2-1)*k;shake.dy=(rand()/(float)RAND_MAX*2-1)*k;}}
  auto S=[&](Tw&t,float&v){if(t.on)v=t.step(dt);};S(shd.chrX,shd.vchrX);S(shd.chrY,shd.vchrY);S(shd.rbI,shd.vrbI);S(shd.inv,shd.vinv);S(shd.pixX,shd.vpixX);S(shd.pixY,shd.vpixY);S(shd.gray,shd.vgray);S(shd.sep,shd.vsep);S(shd.hue,shd.vhue);S(shd.mbX,shd.vmbX);S(shd.mbY,shd.vmbY);S(shd.bul,shd.vbul);S(shd.pin,shd.vpin);S(shd.lens,shd.vlens);
  for(auto&s:shd.sw)s.el+=dt;shd.sw.erase(remove_if(shd.sw.begin(),shd.sw.end(),[](const Sh::SW&s){return s.el>=s.dur;}),shd.sw.end());if(shd.glDur>0){shd.glEl+=dt;if(shd.glEl>=shd.glDur)shd.glDur=0;}
}
// ---------- render
struct Item{Kind k;int tex=-1;float a,b,c,d,e,f;/*inv: u=a*x+b*y+c, v=d*x+e*y+f*/float x0,y0,x1,y1;RGB col;float al;bool add;float ku,kv;/*px por unidad local en u,v (inverso del gradiente)*/float tu,tv;/*texel en px*/RGB c2;float al2;float P[8];int blendMode=0;int objIdx=-1;};
static vector<Item> items;static vector<float> FB;static vector<int> sorted_;
struct ViewM{double cx,cy;float k,cs,sn;}VW;
static void w2s(double x,double y,float&sx,float&sy){double dx=x-VW.cx,dy=y-VW.cy;double rx=dx*VW.cs-dy*VW.sn,ry=dx*VW.sn+dy*VW.cs;sx=W*.5f+rx*VW.k;sy=H*.5f-ry*VW.k;}
static vector<vector<Pulse*>> grpPulse(10001);static vector<int> touched;
static bool addItem(const Obj&o,float al,RGB col,bool add){const Shape&s=*o.s;float rx=o.rx*PI/180,ry=o.ry*PI/180;
  double ax=o.sx*cosf(ry),ay=-o.sx*sinf(ry),bx=o.sy*sinf(rx),by=o.sy*cosf(rx);if(o.fx){ax=-ax;ay=-ay;}if(o.fy){bx=-bx;by=-by;}
  ax*=s.w;ay*=s.w;bx*=s.h;by*=s.h; // vector por unidad de u,v
  float cx,cy;w2s(o.x,o.y,cx,cy);double k=VW.k;float ux=(ax*VW.cs-ay*VW.sn)*k,uy=-(ax*VW.sn+ay*VW.cs)*k,vx=(bx*VW.cs-by*VW.sn)*k,vy=-(bx*VW.sn+by*VW.cs)*k;
  float ex=.5f*(fabsf(ux)+fabsf(vx))+1,ey=.5f*(fabsf(uy)+fabsf(vy))+1;if(cx+ex<0||cx-ex>W||cy+ey<0||cy-ey>H)return false;float det=ux*vy-uy*vx;if(fabsf(det)<1e-7f)return false;
  Item t;t.k=s.k;t.tex=s.tex;t.a=vy/det;t.b=-vx/det;t.d=-uy/det;t.e=ux/det;t.c=-(t.a*cx+t.b*cy);t.f=-(t.d*cx+t.e*cy);t.x0=cx-ex;t.x1=cx+ex;t.y0=cy-ey;t.y1=cy+ey;t.col=col;t.al=al;t.add=add;t.ku=1/hypotf(t.a,t.b);t.kv=1/hypotf(t.d,t.e);t.tu=TEXEL/s.w*t.ku;t.tv=TEXEL/s.h*t.kv;t.objIdx=&o-&O[0];items.push_back(t);return true;}
static inline void blendPx(float*p,float r,float g,float b,float a,bool add){if(add){float q=a*a;p[0]=min(1.f,p[0]+r*q);p[1]=min(1.f,p[1]+g*q);p[2]=min(1.f,p[2]+b*q);}else{float i=1-a;p[0]=p[0]*i+r*a;p[1]=p[1]*i+g*a;p[2]=p[2]*i+b*a;}}
static void rasterItem(const Item&t,int Y0,int Y1){
  if(t.k==K_GRAD){for(int q=0;q<2;q++){const float*P=t.P;int ia=q?1:0,ib=q?2:1,ic=q?3:2;float x0=P[2*ia],y0=P[2*ia+1],x1=P[2*ib],y1=P[2*ib+1],x2=P[2*ic],y2=P[2*ic+1];int ca=ia&1,cb=ib&1,cc_=ic&1; // 0,2->c1  1,3->c2
      float det=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2);if(fabsf(det)<1e-6f)continue;int ya=max(Y0,(int)ceilf(min(y0,min(y1,y2))-.5f)),yb=min(Y1-1,(int)floorf(max(y0,max(y1,y2))-.5f));
      for(int y=ya;y<=yb;y++){float Yc=y+.5f;float xl=1e9,xr=-1e9;auto ed=[&](float ax,float ay,float bx,float by){if((ay<=Yc&&by>Yc)||(by<=Yc&&ay>Yc)){float x=ax+(Yc-ay)*(bx-ax)/(by-ay);xl=min(xl,x);xr=max(xr,x);}};ed(x0,y0,x1,y1);ed(x1,y1,x2,y2);ed(x2,y2,x0,y0);if(xr<xl)continue;int a=max(0,(int)ceilf(xl-.5f)),b=min(W-1,(int)ceilf(xr-.5f)-1);float*p=&FB[(y*W+a)*3];
        float l0=((y1-y2)*(a+.5f-x2)+(x2-x1)*(Yc-y2))/det,l1=((y2-y0)*(a+.5f-x2)+(x0-x2)*(Yc-y2))/det,d0=(y1-y2)/det,d1=(y2-y0)/det;
        for(int x=a;x<=b;x++,p+=3,l0+=d0,l1+=d1){float l2=1-l0-l1;float m=l0*ca+l1*cb+l2*cc_;m=clamp01(m);float R=t.col.r+(t.c2.r-t.col.r)*m,Gg=t.col.g+(t.c2.g-t.col.g)*m,B=t.col.b+(t.c2.b-t.col.b)*m,A=t.al+(t.al2-t.al)*m;
          if(t.blendMode==1){p[0]=min(1.f,p[0]+R*A);p[1]=min(1.f,p[1]+Gg*A);p[2]=min(1.f,p[2]+B*A);}else if(t.blendMode==2){p[0]*=R;p[1]*=Gg;p[2]*=B;}else if(t.blendMode==3){float i=A;p[0]=p[0]*(1-i)+(1-p[0])*i*R;p[1]=p[1]*(1-i)+(1-p[1])*i*Gg;p[2]=p[2]*(1-i)+(1-p[2])*i*B;}else{float i=1-A;p[0]=p[0]*i+R*A;p[1]=p[1]*i+Gg*A;p[2]=p[2]*i+B*A;}}}}return;}
  int ya=max(Y0,(int)floorf(t.y0)),yb=min(Y1-1,(int)ceilf(t.y1));
  const Tex*tx=t.k==K_TEX?&texs[t.tex]:nullptr;int lv=0,n=0;const float*tm=nullptr,*tl=nullptr;if(tx){float tpp=tx->n/max(1e-3f,min(t.ku,t.kv));lv=max(0,min((int)tx->m.size()-1,(int)floorf(log2f(max(1.f,tpp))+.35f)));n=tx->n>>lv;tm=tx->m[lv].data();if(tx->lum)tl=tx->l[lv].data();}
  float ru=max(1.f,t.tu),rv=max(1.f,t.tv);float du3=t.a-t.d,dv3=t.b-t.e;float kd=1/max(1e-9f,hypotf(du3,dv3));float rd=max(1.f,kd*TEXEL/30.f*1.0f);
  const float E=.5f;
  for(int y=ya;y<=yb;y++){float Yc=y+.5f;float bu=t.b*Yc+t.c,bv=t.e*Yc+t.f;float xl=t.x0,xr=t.x1;
    if(fabsf(t.a)>1e-9f){float p=(-E-bu)/t.a,q=(E-bu)/t.a;if(p>q)swap(p,q);xl=max(xl,p);xr=min(xr,q);}else if(fabsf(bu)>E)continue;
    if(fabsf(t.d)>1e-9f){float p=(-E-bv)/t.d,q=(E-bv)/t.d;if(p>q)swap(p,q);xl=max(xl,p);xr=min(xr,q);}else if(fabsf(bv)>E)continue;
    // margen de 1px para antialias
    int a=max(0,(int)floorf(xl-.5f)),b=min(W-1,(int)ceilf(xr-.5f));if(a>b)continue;float*p=&FB[(y*W+a)*3];
    for(int x=a;x<=b;x++,p+=3){float u=t.a*(x+.5f)+bu,v=t.d*(x+.5f)+bv;float al;float L=1;
      if(t.k==K_TEX){float fu=(u+.5f)*n-.5f,fv=(v+.5f)*n-.5f;int iu=(int)floorf(fu),iv=(int)floorf(fv);float wu=fu-iu,wv=fv-iv;auto at=[&](const float*m,int i,int j,bool z)->float{if(i<0||j<0||i>=n||j>=n){if(z)return 0;i=max(0,min(n-1,i));j=max(0,min(n-1,j));}return m[j*n+i];};
        float eu=clamp01((.5f-fabsf(u))*t.ku+.5f),ev=clamp01((.5f-fabsf(v))*t.kv+.5f);al=((at(tm,iu,iv,0)*(1-wu)+at(tm,iu+1,iv,0)*wu)*(1-wv)+(at(tm,iu,iv+1,0)*(1-wu)+at(tm,iu+1,iv+1,0)*wu)*wv)*eu*ev;if(tl)L=(at(tl,iu,iv,0)*(1-wu)+at(tl,iu+1,iv,0)*wu)*(1-wv)+(at(tl,iu,iv+1,0)*(1-wu)+at(tl,iu+1,iv+1,0)*wu)*wv;}
      else if(t.k==K_SOLID){al=clamp01((.5f-fabsf(u))*t.ku/ru+.5f)*clamp01((.5f-fabsf(v))*t.kv/rv+.5f);}
      else if(t.k==K_TRI){al=clamp01((.5f-u)*t.ku/ru+.5f)*clamp01((v+.5f)*t.kv/rv+.5f)*clamp01((u-v)*kd/rd+.5f)*(u>-.5f-1/t.ku?1:0)*(v<.5f+1/t.kv?1:0);}
      else {float r=hypotf(u,v);float gx=(u*t.a+v*t.d),gy=(u*t.b+v*t.e);float g=r>1e-6f?hypotf(gx,gy)/r:t.a;float pd=(.5f-r)/max(1e-9f,g);float rr=max(1.f,TEXEL/max(1e-9f,g)/30.f);al=clamp01(pd/rr+.5f);}
      if(al<=0.002f)continue;al*=t.al;blendPx(p,t.col.r*L,t.col.g*L,t.col.b*L,al,t.add);}}
}
#include <map>
static string podaOut,podaCan;static double podaTope=.035,podaRitmo=0;static float visMin=0,visParte=0; // --min: cuentan los cuadros en que la pieza asoma al menos ese area; --parte: o al menos esa parte de lo que mide ella entera (para las que miden menos)
static string visTie;static vector<int> visC,visD; // --tiempos: de cada pieza, la primera y la ultima vez que esta en pantalla y la primera y la ultima que asoma
static map<int,pair<float,float>> GV;static bool visMode=false;static vector<float> TB;static vector<float> visBest,visSum;static vector<int> visFr,visA,visB,visDr;static bool visDib=false; // --dib: una columna mas, en cuantos cuadros se dibujo
static int visK=0;
static void rasterVis(const Item&t,int Y0,int Y1,float&mx,double&sm){
  if(t.k==K_GRAD){if(t.blendMode!=0){mx=1;sm=1e6;return;}for(int q=0;q<2;q++){const float*P=t.P;int ia=q?1:0,ib=q?2:1,ic=q?3:2;float x0=P[2*ia],y0=P[2*ia+1],x1=P[2*ib],y1=P[2*ib+1],x2=P[2*ic],y2=P[2*ic+1];int ca=ia&1,cb=ib&1,cc_=ic&1;
      float det=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2);if(fabsf(det)<1e-6f)continue;int ya=max(Y0,(int)ceilf(min(y0,min(y1,y2))-.5f)),yb=min(Y1-1,(int)floorf(max(y0,max(y1,y2))-.5f));
      for(int y=ya;y<=yb;y++){float Yc=y+.5f;float xl=1e9,xr=-1e9;auto ed=[&](float ax,float ay,float bx,float by){if((ay<=Yc&&by>Yc)||(by<=Yc&&ay>Yc)){float x=ax+(Yc-ay)*(bx-ax)/(by-ay);xl=min(xl,x);xr=max(xr,x);}};ed(x0,y0,x1,y1);ed(x1,y1,x2,y2);ed(x2,y2,x0,y0);if(xr<xl)continue;int a=max(0,(int)ceilf(xl-.5f)),b=min(W-1,(int)ceilf(xr-.5f)-1);float*p=&TB[y*W+a];
        float l0=((y1-y2)*(a+.5f-x2)+(x2-x1)*(Yc-y2))/det,l1=((y2-y0)*(a+.5f-x2)+(x0-x2)*(Yc-y2))/det,d0=(y1-y2)/det,d1=(y2-y0)/det;
        for(int x=a;x<=b;x++,p++,l0+=d0,l1+=d1){float l2=1-l0-l1;float m=clamp01(l0*ca+l1*cb+l2*cc_);float A=t.al+(t.al2-t.al)*m;float cm2=max(max(t.col.r,max(t.col.g,t.col.b)),max(t.c2.r,max(t.c2.g,t.c2.b)));float c=*p*A*max(.35f,cm2);if(c>mx)mx=c;sm+=c;*p*=1-A;}}}return;}
  int ya=max(Y0,(int)floorf(t.y0)),yb=min(Y1-1,(int)ceilf(t.y1));
  const Tex*tx=t.k==K_TEX?&texs[t.tex]:nullptr;int lv=0,n=0;const float*tm=nullptr;if(tx){float tpp=tx->n/max(1e-3f,min(t.ku,t.kv));lv=max(0,min((int)tx->m.size()-1,(int)floorf(log2f(max(1.f,tpp))+.35f)));n=tx->n>>lv;tm=tx->m[lv].data();}
  float ru=max(1.f,t.tu),rv=max(1.f,t.tv);float du3=t.a-t.d,dv3=t.b-t.e;float kd=1/max(1e-9f,hypotf(du3,dv3));float rd=max(1.f,kd*TEXEL/30.f*1.0f);const float E=.5f;float cm=max(t.col.r,max(t.col.g,t.col.b));
  for(int y=ya;y<=yb;y++){float Yc=y+.5f;float bu=t.b*Yc+t.c,bv=t.e*Yc+t.f;float xl=t.x0,xr=t.x1;
    if(fabsf(t.a)>1e-9f){float p=(-E-bu)/t.a,q=(E-bu)/t.a;if(p>q)swap(p,q);xl=max(xl,p);xr=min(xr,q);}else if(fabsf(bu)>E)continue;
    if(fabsf(t.d)>1e-9f){float p=(-E-bv)/t.d,q=(E-bv)/t.d;if(p>q)swap(p,q);xl=max(xl,p);xr=min(xr,q);}else if(fabsf(bv)>E)continue;
    int a=max(0,(int)floorf(xl-.5f)),b=min(W-1,(int)ceilf(xr-.5f));if(a>b)continue;float*p=&TB[y*W+a];
    for(int x=a;x<=b;x++,p++){if(*p<.002f)continue;float u=t.a*(x+.5f)+bu,v=t.d*(x+.5f)+bv;float al;
      if(t.k==K_TEX){int iu=max(0,min(n-1,(int)((u+.5f)*n))),iv=max(0,min(n-1,(int)((v+.5f)*n)));float eu=clamp01((.5f-fabsf(u))*t.ku+.5f),ev=clamp01((.5f-fabsf(v))*t.kv+.5f);al=tm[iv*n+iu]*eu*ev;}
      else if(t.k==K_SOLID){al=clamp01((.5f-fabsf(u))*t.ku/ru+.5f)*clamp01((.5f-fabsf(v))*t.kv/rv+.5f);}
      else if(t.k==K_TRI){al=clamp01((.5f-u)*t.ku/ru+.5f)*clamp01((v+.5f)*t.kv/rv+.5f)*clamp01((u-v)*kd/rd+.5f)*(u>-.5f-1/t.ku?1:0)*(v<.5f+1/t.kv?1:0);}
      else {float r=hypotf(u,v);float gx=(u*t.a+v*t.d),gy=(u*t.b+v*t.e);float g=r>1e-6f?hypotf(gx,gy)/r:t.a;float pd=(.5f-r)/max(1e-9f,g);float rr=max(1.f,TEXEL/max(1e-9f,g)/30.f);al=clamp01(pd/rr+.5f);}
      if(al<=0.002f)continue;al*=t.al;float c;if(t.add)c=*p*al*al*cm;else{c=*p*al;*p*=1-al;}if(c>mx)mx=c;sm+=c;}}
}
static void visPass(){if((int)TB.size()!=W*H)TB.resize(W*H);fill(TB.begin(),TB.end(),1.f);int nb=24;atomic<int> nx{0};int N=items.size();vector<vector<float>> M(nb);vector<vector<double>> S(nb);
  auto wk=[&]{int b;while((b=nx++)<nb){M[b].assign(N,0);S[b].assign(N,0);int y0=b*H/nb,y1=(b+1)*H/nb;for(int i=N-1;i>=0;i--){auto&t=items[i];if(t.y1<y0-1||t.y0>y1+1)continue;rasterVis(t,y0,y1,M[b][i],S[b][i]);}}};vector<thread> th;int NT=max(1u,thread::hardware_concurrency());for(int i=0;i<NT;i++)th.emplace_back(wk);for(auto&t:th)t.join();
  if(visBest.size()!=O.size()){visBest.assign(O.size(),0);visSum.assign(O.size(),0);visFr.assign(O.size(),0);visDr.assign(O.size(),0);visA.assign(O.size(),-1);visB.assign(O.size(),-1);visC=visD=visA;}
  for(int i=0;i<N;i++){int k=items[i].objIdx;if(k<=-1000){float m=0;double q=0;for(int b=0;b<nb;b++){m=max(m,M[b][i]);q+=S[b][i];}auto&gv=GV[-1000-k];gv.first=max(gv.first,m);gv.second=max(gv.second,(float)q);continue;}if(k<0)continue;visDr[k]++;if(visC[k]<0)visC[k]=visK;visD[k]=visK;float m=0;double q=0;for(int b=0;b<nb;b++){m=max(m,M[b][i]);q+=S[b][i];}visBest[k]=max(visBest[k],m);visSum[k]=max(visSum[k],(float)q);float mi=visMin;if(visParte>0){auto&t=items[i];float d=fabsf(t.a*t.e-t.b*t.d);mi=min(mi,visParte*t.al*(t.add?t.al:1.f)*(t.k==K_TRI?.5f:1.f)/max(1e-6f,d));}if(visMin>0?q>=mi:m>.012f){visFr[k]++;if(visA[k]<0)visA[k]=visK;visB[k]=visK;}}visK++;}
static vector<int> layerOrd={-5,-3,-1,1,3,5,7,9,11};
static bool showCam=false;static bool stats=false;static bool showHit=false,showPlayer=true,noShader=false;static int onlyZL=0;
static void renderFrame(){items.clear();double sx=shake.dx,sy=shake.dy;VW.cx=cam.x+cam.ox+sx;VW.cy=cam.y+cam.oy+sy;VW.k=H/320.f*cam.zoom;VW.cs=cosf(-cam.rot*PI/180);VW.sn=sinf(-cam.rot*PI/180);
  // colores
  for(auto&c:CH){c.cur=c.base;c.curop=c.op;}for(int pass=0;pass<2;pass++)for(auto&c:CH)if(c.copy>0&&c.copy<1200){c.cur=CH[c.copy].cur;if(c.hsv.on)c.cur=applyHSV(c.cur,c.hsv);if(c.copyop)c.curop=CH[c.copy].curop;}
  for(int g:touched)grpPulse[g].clear();touched.clear();
  auto pint=[&](const Pulse&p){if(p.el<p.fi)return p.el/p.fi;if(p.el<p.fi+p.ho)return 1.f;return p.fo>0?1-(p.el-p.fi-p.ho)/p.fo:0.f;};
  for(auto&p:pu){if(p.grp){if(p.tgt>0&&p.tgt<=10000){if(grpPulse[p.tgt].empty())touched.push_back(p.tgt);grpPulse[p.tgt].push_back(&p);}}else if(p.tgt>0&&p.tgt<1200){auto&c=CH[p.tgt];float k=pint(p);RGB to=p.c;if(p.useHSV){RGB b=p.copy>0?CH[p.copy].cur:c.cur;to=p.h.on?applyHSV(b,p.h):b;}c.cur={c.cur.r+(to.r-c.cur.r)*k,c.cur.g+(to.g-c.cur.g)*k,c.cur.b+(to.b-c.cur.b)*k};}}
  {double hw=W*.5/VW.k,hh=H*.5/VW.k,c=fabs(VW.cs),s=fabs(VW.sn),bx=hw*c+hh*s,by=hw*s+hh*c;
   for(auto&q:KY){q.on=false;if(!q.lio)continue;long best=1L<<62;int bi=0;for(auto&e:q.m){double x,y,rx,ry;if(e.first<0){auto&t=TR[-1-e.first];x=t.x;y=t.y;rx=ry=15;}else{const Obj&o=O[e.first];bool off=false;for(int g:o.g)if(gOff[g]){off=true;break;}if(off)continue;x=o.x;y=o.y;float w=(o.s?o.s->w:30)*fabsf(o.sx)*.5f,h=(o.s?o.s->h:30)*fabsf(o.sy)*.5f,a=o.rx*PI/180;rx=w*fabsf(cosf(a))+h*fabsf(sinf(a));ry=w*fabsf(sinf(a))+h*fabsf(cosf(a));}
      if(fabs(x-VW.cx)>bx+rx||fabs(y-VW.cy)>by+ry)continue;long sx=(long)floor(max(0.,x)/100),sy=(long)floor(max(0.,y)/100);long o=((sx*2000+sy)<<24)+e.second;if(o<best){best=o;bi=e.first;}}
    if(best==1L<<62)continue;q.on=true;if(bi<0){q.c={1,1,1};q.op=1;}else{const Obj&o=O[bi];const Chan&c=CH[o.c1>0&&o.c1<1200?o.c1:1004];q.c=o.h1.on?applyHSV(c.cur,o.h1):c.cur;q.op=c.curop;}}}
  RGB bg=CH[1000].cur;for(int i=0;i<W*H;i++){FB[3*i]=bg.r;FB[3*i+1]=bg.g;FB[3*i+2]=bg.b;}
  static vector<vector<int>> buck;buck.assign(18,{});
  for(int i:sorted_){const Obj&o=O[i];if(o.hide&&!showHit)continue;if(!o.s||o.s->k==K_NONE)continue;if(onlyZL&&o.zl!=onlyZL)continue;float a=1;bool off=false;for(int g:o.g){if(gOff[g]){off=true;break;}a*=gAlpha[g];if(a<.003f){off=true;break;}}if(off)continue;const Chan&c=CH[o.c1>0&&o.c1<1200?o.c1:1004];if(a*(KY[o.key].on?KY[o.key].op:c.curop)<.003f&&!(o.hide))continue;int li=0;while(li<9&&layerOrd[li]!=o.zl)li++;if(li==9)li=5;buck[li*2+((c.blend||(o.c1>=1005&&o.c1<=1007))&&!(o.s&&!o.s->tint)?0:1)].push_back(i);}
  vector<Grad*> gs;for(auto&g:grads)gs.push_back(&g);stable_sort(gs.begin(),gs.end(),[](Grad*a,Grad*b){return a->zo!=b->zo?a->zo<b->zo:a->ord<b->ord;});
  auto emitGrad=[&](int layer){for(Grad*g:gs)if(g->layer==layer){float a=1;bool off=false;for(int q:g->gr){if(gOff[q])off=true;a*=gAlpha[q];}if(off||a<.003f)continue;Item t;t.k=K_GRAD;bool ok=true;for(int j=0;j<4;j++){const Obj*r=refObj(g->g[j]);if(!r){ok=false;break;}w2s(r->x,r->y,t.P[2*j],t.P[2*j+1]);}if(!ok)continue;const Chan&A=CH[min(1199,max(1,g->c1))],&B=CH[min(1199,max(1,g->c2))];t.col=g->h1.on?applyHSV(A.cur,g->h1):A.cur;t.c2=g->h2.on?applyHSV(B.cur,g->h2):B.cur;t.al=A.curop*a;t.al2=B.curop*a;t.blendMode=g->blend;t.add=false;t.objIdx=-1000-g->id;t.y0=min(min(t.P[1],t.P[3]),min(t.P[5],t.P[7]));t.y1=max(max(t.P[1],t.P[3]),max(t.P[5],t.P[7]));items.push_back(t);}};
  emitGrad(1);emitGrad(2);
  for(int li=0;li<9;li++){for(int b=0;b<2;b++)for(int i:buck[li*2+b]){const Obj&o=O[i];float a=1;for(int g:o.g)a*=gAlpha[g];int ci=o.c1>0&&o.c1<1200?o.c1:1004;const Chan&c=CH[ci];RGB col=o.s->tint?c.cur:o.s->fix;float al=a*(o.s->tint?c.curop:1);if(o.h1.on&&o.s->tint)col=applyHSV(col,o.h1);if(KY[o.key].on&&o.s->tint){col=KY[o.key].c;al=a*KY[o.key].op;}
      for(int g:o.g)for(Pulse*p:grpPulse[g]){if(p->detOnly)continue;float k=pint(*p);RGB to=p->c;if(p->useHSV){RGB bs=p->copy>0?CH[p->copy].cur:col;to=p->h.on?applyHSV(bs,p->h):bs;}col={col.r+(to.r-col.r)*k,col.g+(to.g-col.g)*k,col.b+(to.b-col.b)*k};}
      if(o.hide&&showHit){if(al<.02f)al=.6f;}
      addItem(o,al,col,b==0);}
    int L[]={3,4,5,6,7,9,10,11,12};emitGrad(L[li]);if(li==4&&showPlayer){emitGrad(8);if(!pathXY.empty()){auto it=lower_bound(pathXY.begin(),pathXY.end(),make_pair(px,-1e9));double y=it==pathXY.end()?pathXY.back().second:it->second;static Shape sq;sq.k=K_SOLID;sq.w=30;sq.h=30;Obj p;p.x=px;p.y=y;p.s=&sq;static vector<Obj> keep;Obj&r=O[0];const Obj sv=r;r=p;addItem(r,1,{0,0,0},false);if(!items.empty())items.back().objIdx=-3;r.sx=r.sy=.86f;addItem(r,1,{.2f,.9f,1},false);if(!items.empty())items.back().objIdx=-3;r.sx=r.sy=.45f;addItem(r,1,{1,1,1},false);if(!items.empty())items.back().objIdx=-3;r=sv;}}}
  if(!podaOut.empty())return;if(visMode){visPass();return;}int nb=24;atomic<int> nx{0};auto wk=[&]{int b;while((b=nx++)<nb){int y0=b*H/nb,y1=(b+1)*H/nb;for(auto&t:items){if(t.y1<y0-1||t.y0>y1+1)continue;rasterItem(t,y0,y1);}}};vector<thread> th;int NT=max(1u,thread::hardware_concurrency());for(int i=0;i<NT;i++)th.emplace_back(wk);for(auto&t:th)t.join();
}
static vector<float> F2;
static void sampleB(const vector<float>&S,float x,float y,float*o){x=min(max(x-.5f,0.f),W-1.001f);y=min(max(y-.5f,0.f),H-1.001f);int ix=x,iy=y;float fx=x-ix,fy=y-iy;const float*a=&S[(iy*W+ix)*3],*b=a+W*3;for(int c=0;c<3;c++)o[c]=(a[c]*(1-fx)+a[c+3]*fx)*(1-fy)+(b[c]*(1-fx)+b[c+3]*fx)*fy;}
static void par(function<void(int,int)>f){int nb=16;atomic<int>nx{0};auto wk=[&]{int b;while((b=nx++)<nb)f(b*H/nb,(b+1)*H/nb);};vector<thread>th;for(unsigned i=0;i<max(1u,thread::hardware_concurrency());i++)th.emplace_back(wk);for(auto&t:th)t.join();}
static void shaders(){if(noShader)return;float asp=(float)W/H;float pX,pY;w2s(px,cam.y,pX,pY);
  if(fabsf(shd.vbul)>.001f||fabsf(shd.vpin)>.001f){F2=FB;float bu=shd.vbul;par([&](int a,int b){for(int y=a;y<b;y++)for(int x=0;x<W;x++){float dx=(x+.5f)/W-.5f,dy=((y+.5f)/H-.5f)/asp;float r=hypotf(dx,dy)*2;float k=1-bu*.5f*clamp01(1-r)*clamp01(1-r);sampleB(F2,W*(.5f+dx*k),H*(.5f+dy*k*asp),&FB[(y*W+x)*3]);}});}
  for(auto&s:shd.sw){F2=FB;float r0=s.el*s.speed*.28f;float amp=s.str*.05f;float tot=s.dur;float fd=1;if(s.fo>0&&s.el>tot-s.fo)fd=clamp01((tot-s.el)/s.fo);if(s.fi>0)fd*=clamp01(s.el/s.fi);float wd=.06f*max(.3f,s.width*.3f);par([&](int a,int b){for(int y=a;y<b;y++)for(int x=0;x<W;x++){float dx=(x+.5f-pX)/W,dy=(y+.5f-pY)/W;float r=hypotf(dx,dy);float q=(r-r0)/wd;if(fabsf(q)>2.5f)continue;float k=amp*fd*expf(-q*q*2)*sinf(q*1.5f);sampleB(F2,x+.5f-dx/max(1e-4f,r)*k*W,y+.5f-dy/max(1e-4f,r)*k*W,&FB[(y*W+x)*3]);}});}
  if(shd.vrbI>.002f){F2=FB;float I=shd.vrbI;par([&](int a,int b){for(int y=a;y<b;y++)for(int x=0;x<W;x++){float dx=x+.5f-W*.5f,dy=y+.5f-H*.5f;float o[3]={0,0,0},q[3];const int N=14;for(int i=0;i<N;i++){float k=1-I*.18f*(i/(float)N);sampleB(F2,W*.5f+dx*k,H*.5f+dy*k,q);for(int c=0;c<3;c++)o[c]+=q[c]/N;}for(int c=0;c<3;c++)FB[(y*W+x)*3+c]=o[c];}});}
  if(fabsf(shd.vmbX)+fabsf(shd.vmbY)>.002f){F2=FB;float mx=shd.vmbX*W*.01f,my=shd.vmbY*H*.01f;par([&](int a,int b){for(int y=a;y<b;y++)for(int x=0;x<W;x++){float o[3]={0,0,0},q[3];const int N=14;for(int i=0;i<N;i++){float k=(i/(float)(N-1)-.5f);sampleB(F2,x+.5f+mx*k,y+.5f+my*k,q);for(int c=0;c<3;c++)o[c]+=q[c]/N;}for(int c=0;c<3;c++)FB[(y*W+x)*3+c]=o[c];}});}
  if(fabsf(shd.vchrX)+fabsf(shd.vchrY)>.01f){F2=FB;float ox=shd.vchrX*VW.k/cam.zoom,oy=shd.vchrY*VW.k/cam.zoom;par([&](int a,int b){for(int y=a;y<b;y++)for(int x=0;x<W;x++){float q[3],w[3];sampleB(F2,x+.5f+ox,y+.5f+oy,q);sampleB(F2,x+.5f-ox,y+.5f-oy,w);FB[(y*W+x)*3]=q[0];FB[(y*W+x)*3+2]=w[2];}});}
  if(shd.glDur>0){F2=FB;int fr=(int)(shd.glEl*30*max(.2f,shd.glSp));par([&](int a,int b){for(int y=a;y<b;y++){float hh=max(.01f,shd.glH*.2f);int sl=(int)((y/(float)H)/hh);float r=hsh(sl,fr*7+3);float off=r>.6f?(hsh(sl+91,fr)*2-1)*shd.gl*.06f*W:0;for(int x=0;x<W;x++)sampleB(F2,x+.5f+off,y+.5f,&FB[(y*W+x)*3]);}});}
  if(shd.vpixX>1||shd.vpixY>1){F2=FB;float sx=max(1.f,shd.vpixX*VW.k/cam.zoom),sy=max(1.f,shd.vpixY*VW.k/cam.zoom);par([&](int a,int b){for(int y=a;y<b;y++)for(int x=0;x<W;x++){float qx=(floorf(x/sx)+.5f)*sx,qy=(floorf(y/sy)+.5f)*sy;sampleB(F2,qx,qy,&FB[(y*W+x)*3]);}});}
  float inv=shd.vinv,gr=shd.vgray,sp=shd.vsep;if(inv>.001f||gr>.001f||sp>.001f)par([&](int a,int b){for(int i=a*W;i<b*W;i++){float*p=&FB[i*3];if(gr>.001f){float l=.299f*p[0]+.587f*p[1]+.114f*p[2];for(int c=0;c<3;c++)p[c]+=(l-p[c])*gr;}if(sp>.001f){float l=.299f*p[0]+.587f*p[1]+.114f*p[2];float q[3]={min(1.f,l*1.2f),l*.95f,l*.7f};for(int c=0;c<3;c++)p[c]+=(q[c]-p[c])*sp;}if(inv>.001f)for(int c=0;c<3;c++)p[c]+=(1-2*p[c])*inv;}});
}
static string visOut;
// ---------- --poda: que piezas se pueden quitar sin que se note. Se guardan los cuadros del tramo; en cada vuelta se calcula cuanto se alejaria la imagen de la ORIGINAL (diferencia al cuadrado,
// sumada en puntos y en los tres colores, en el peor cuadro) si faltara cada pieza, y se quitan las que menos, nunca dos encimadas en la misma vuelta. --metas: hasta que diferencia se llega en cada etapa.
static const int BLO=12; // lado de los cuadritos donde se vigila que no se junten varios cambios
struct Mues{int p;float a,r,g,b,T;};struct Cuadro{vector<Item> it;vector<int> pos;RGB bg;vector<unsigned short> R;double err=0;int vivas=0,ven=0;vector<float> bl;};
static vector<double> podaMeta;static vector<Cuadro> PC,PR;static int podaCada=1; // --cada N: se escoge mirando uno de cada N cuadros (PC); los demas (PR) son para el repaso final
static int modo(const Item&t){return t.k==K_GRAD?(t.blendMode==1?2:t.blendMode==2?3:t.blendMode==3?4:0):t.add?1:0;}
static inline void mezcla(int m,float*p,const Mues&s){float c[3]={s.r,s.g,s.b};for(int k=0;k<3;k++){if(m==0)p[k]=p[k]*(1-s.a)+c[k]*s.a;else if(m==1)p[k]=min(1.f,p[k]+c[k]*s.a*s.a);else if(m==2)p[k]=min(1.f,p[k]+c[k]*s.a);else if(m==3)p[k]*=c[k];else p[k]=p[k]*(1-s.a)+(1-p[k])*s.a*c[k];}}
template<class F> static void muestra(const Item&t,F f){
  if(t.k==K_GRAD){for(int q=0;q<2;q++){const float*P=t.P;int ia=q?1:0,ib=q?2:1,ic=q?3:2;float x0=P[2*ia],y0=P[2*ia+1],x1=P[2*ib],y1=P[2*ib+1],x2=P[2*ic],y2=P[2*ic+1];int ca=ia&1,cb=ib&1,cc_=ic&1;
      float det=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2);if(fabsf(det)<1e-6f)continue;int ya=max(0,(int)ceilf(min(y0,min(y1,y2))-.5f)),yb=min(H-1,(int)floorf(max(y0,max(y1,y2))-.5f));
      for(int y=ya;y<=yb;y++){float Yc=y+.5f;float xl=1e9,xr=-1e9;auto ed=[&](float ax,float ay,float bx,float by){if((ay<=Yc&&by>Yc)||(by<=Yc&&ay>Yc)){float x=ax+(Yc-ay)*(bx-ax)/(by-ay);xl=min(xl,x);xr=max(xr,x);}};ed(x0,y0,x1,y1);ed(x1,y1,x2,y2);ed(x2,y2,x0,y0);if(xr<xl)continue;int a=max(0,(int)ceilf(xl-.5f)),b=min(W-1,(int)ceilf(xr-.5f)-1);
        float l0=((y1-y2)*(a+.5f-x2)+(x2-x1)*(Yc-y2))/det,l1=((y2-y0)*(a+.5f-x2)+(x0-x2)*(Yc-y2))/det,d0=(y1-y2)/det,d1=(y2-y0)/det;
        for(int x=a;x<=b;x++,l0+=d0,l1+=d1){float l2=1-l0-l1;float m=clamp01(l0*ca+l1*cb+l2*cc_);f(y*W+x,t.al+(t.al2-t.al)*m,t.col.r+(t.c2.r-t.col.r)*m,t.col.g+(t.c2.g-t.col.g)*m,t.col.b+(t.c2.b-t.col.b)*m);}}}return;}
  int ya=max(0,(int)floorf(t.y0)),yb=min(H-1,(int)ceilf(t.y1));
  const Tex*tx=t.k==K_TEX?&texs[t.tex]:nullptr;int lv=0,n=0;const float*tm=nullptr,*tl=nullptr;if(tx){float tpp=tx->n/max(1e-3f,min(t.ku,t.kv));lv=max(0,min((int)tx->m.size()-1,(int)floorf(log2f(max(1.f,tpp))+.35f)));n=tx->n>>lv;tm=tx->m[lv].data();if(tx->lum)tl=tx->l[lv].data();}
  float ru=max(1.f,t.tu),rv=max(1.f,t.tv);float du3=t.a-t.d,dv3=t.b-t.e;float kd=1/max(1e-9f,hypotf(du3,dv3));float rd=max(1.f,kd*TEXEL/30.f*1.0f);const float E=.5f;
  for(int y=ya;y<=yb;y++){float Yc=y+.5f;float bu=t.b*Yc+t.c,bv=t.e*Yc+t.f;float xl=t.x0,xr=t.x1;
    if(fabsf(t.a)>1e-9f){float p=(-E-bu)/t.a,q=(E-bu)/t.a;if(p>q)swap(p,q);xl=max(xl,p);xr=min(xr,q);}else if(fabsf(bu)>E)continue;
    if(fabsf(t.d)>1e-9f){float p=(-E-bv)/t.d,q=(E-bv)/t.d;if(p>q)swap(p,q);xl=max(xl,p);xr=min(xr,q);}else if(fabsf(bv)>E)continue;
    int a=max(0,(int)floorf(xl-.5f)),b=min(W-1,(int)ceilf(xr-.5f));
    for(int x=a;x<=b;x++){float u=t.a*(x+.5f)+bu,v=t.d*(x+.5f)+bv;float al;float L=1;
      if(t.k==K_TEX){float fu=(u+.5f)*n-.5f,fv=(v+.5f)*n-.5f;int iu=(int)floorf(fu),iv=(int)floorf(fv);float wu=fu-iu,wv=fv-iv;auto at=[&](const float*m,int i,int j,bool z)->float{if(i<0||j<0||i>=n||j>=n){if(z)return 0;i=max(0,min(n-1,i));j=max(0,min(n-1,j));}return m[j*n+i];};
        float eu=clamp01((.5f-fabsf(u))*t.ku+.5f),ev=clamp01((.5f-fabsf(v))*t.kv+.5f);al=((at(tm,iu,iv,0)*(1-wu)+at(tm,iu+1,iv,0)*wu)*(1-wv)+(at(tm,iu,iv+1,0)*(1-wu)+at(tm,iu+1,iv+1,0)*wu)*wv)*eu*ev;if(tl)L=(at(tl,iu,iv,0)*(1-wu)+at(tl,iu+1,iv,0)*wu)*(1-wv)+(at(tl,iu,iv+1,0)*(1-wu)+at(tl,iu+1,iv+1,0)*wu)*wv;}
      else if(t.k==K_SOLID){al=clamp01((.5f-fabsf(u))*t.ku/ru+.5f)*clamp01((.5f-fabsf(v))*t.kv/rv+.5f);}
      else if(t.k==K_TRI){al=clamp01((.5f-u)*t.ku/ru+.5f)*clamp01((v+.5f)*t.kv/rv+.5f)*clamp01((u-v)*kd/rd+.5f)*(u>-.5f-1/t.ku?1:0)*(v<.5f+1/t.kv?1:0);}
      else {float r=hypotf(u,v);float gx=(u*t.a+v*t.d),gy=(u*t.b+v*t.e);float g=r>1e-6f?hypotf(gx,gy)/r:t.a;float pd=(.5f-r)/max(1e-9f,g);float rr=max(1.f,TEXEL/max(1e-9f,g)/30.f);al=clamp01(pd/rr+.5f);}
      if(al<=0.002f)continue;f(y*W+x,al*t.al,t.col.r*L,t.col.g*L,t.col.b*L);}}
}
static void podaCuadro(Cuadro&c,const vector<char>&fuera,const vector<char>&puede,vector<double>&cs){static thread_local vector<float> T,C,B;static thread_local vector<Mues> S;static thread_local vector<size_t> I,F;int N=c.it.size(),NP=W*H;T.assign(NP,1.f);S.clear();I.assign(N,0);F.assign(N,0);cs.assign(N,0);c.vivas=c.ven=0;
  for(int i=N-1;i>=0;i--){auto&t=c.it[i];I[i]=S.size();if(t.objIdx>=0&&fuera[t.objIdx]){F[i]=I[i];continue;}if(t.objIdx>=0)c.vivas++;int m=modo(t);muestra(t,[&](int p,float a,float r,float g,float b){float q=T[p];if(q<.002f)return;S.push_back({p,a,r,g,b,q});if(m==0)T[p]=q*(1-a);else if(m==3)T[p]=q*max(r,max(g,b));});F[i]=S.size();}
  auto fondo=[&](vector<float>&V){V.resize(NP*3);for(int i=0;i<NP;i++){V[3*i]=c.bg.r;V[3*i+1]=c.bg.g;V[3*i+2]=c.bg.b;}};fondo(C);for(int i=0;i<N;i++){int m=modo(c.it[i]);for(size_t q=I[i];q<F[i];q++)mezcla(m,&C[3*S[q].p],S[q]);}
  if(c.R.empty()){c.R.resize(NP*3);for(int i=0;i<NP*3;i++)c.R[i]=(unsigned short)(C[i]*65535+.5f);}
  int bw=W/BLO+1,bh=H/BLO+1;c.err=0;c.bl.assign(bw*bh,0);for(int i=0;i<NP*3;i++){float d=C[i]-c.R[i]/65535.f;c.err+=d*d;c.bl[(i/3/W)/BLO*bw+(i/3%W)/BLO]+=d*d;C[i]=d;}   // C pasa a ser lo que ya se alejo de la original
  fondo(B);for(int i=0;i<N;i++){auto&t=c.it[i];int m=modo(t);bool k=t.objIdx>=0&&puede[t.objIdx];double z=0,ar=0;for(size_t q=I[i];q<F[i];q++){auto&s=S[q];float*b=&B[3*s.p];ar+=s.T*s.a;if(k){float*e=&C[3*s.p];float col[3]={s.r,s.g,s.b};for(int j=0;j<3;j++){float d=m==0?s.T*s.a*(col[j]-b[j]):s.T*s.a*s.a*col[j];z+=d*(d-2*e[j]);}}mezcla(m,b,s);}cs[i]=z;if(t.objIdx>=0&&ar>=1.5)c.ven++;}}
static void poda(){int NO=O.size(),NF=PC.size();vector<char> puede(NO,0),fuera(NO,0);vector<signed char> et(NO,-1);vector<double> tope(NO,1e18);{map<int,int> de;for(int i=0;i<NO;i++)de[O[i].idx]=i;ifstream f(podaCan);string ln;while(getline(f,ln)){istringstream s(ln);int q;double m;if(!(s>>q)||!de.count(q))continue;puede[de[q]]=1;if(s>>m)tope[de[q]]=m;}}  // cada renglon: pieza [hasta cuanto se le deja cambiar la imagen, si es menos que lo general]
  for(auto&c:PC){c.pos.assign(NO,-1);for(size_t i=0;i<c.it.size();i++)if(c.it[i].objIdx>=0)c.pos[c.it[i].objIdx]=i;}
  vector<double> cost(NO);vector<int> nf(NO);auto peso=[&](int i){return podaRitmo>0?min(2.,max(.25,nf[i]/podaRitmo)):1.;};  // lo que ahorra una pieza es el tiempo que esta: la que pasa en un momento se quita solo si casi no se nota
  int w4=W/4+1,h4=H/4+1,bw=W/BLO+1;double ant=0;const float TOPE=podaTope*podaTope*3*BLO*BLO;
  auto mide=[&]{vector<vector<double>> cs(NF);atomic<int> nx{0};auto wk=[&]{int k;while((k=nx++)<NF)podaCuadro(PC[k],fuera,puede,cs[k]);};vector<thread> th;for(unsigned i=0;i<max(1u,thread::hardware_concurrency());i++)th.emplace_back(wk);for(auto&t:th)t.join();fill(cost.begin(),cost.end(),-1e18);fill(nf.begin(),nf.end(),0);for(int k=0;k<NF;k++)for(size_t i=0;i<PC[k].it.size();i++){int o=PC[k].it[i].objIdx;if(o<0||fuera[o])continue;cost[o]=max(cost[o],cs[k][i]);nf[o]++;}};
  auto dice=[&](const char*n,int q){double v=0,m=1e9,e=0,vn=0;int mx=0;float z=0;for(auto&c:PC){v+=c.vivas;vn+=c.ven;mx=max(mx,c.ven);for(float b:c.bl)z=max(z,b);double p=-10*log10(max(1e-9,c.err/(3.*W*H)));e+=p;m=min(m,p);}fprintf(stderr,"%s quitadas %d por cuadro: dibujadas %.0f se ven %.0f (la vez que mas, %d) parecido %.1f dB, el peor cuadro %.1f, el peor cuadrito %.3f\n",n,q,v/NF,vn/NF,mx,e/NF,m,sqrt(z/(3*BLO*BLO)));};
  int tot=0;mide();dice("original",0);const vector<int> nf0=nf;
  for(size_t me=0;me<podaMeta.size();me++){for(int r=0;r<12;r++){double lim=r<3?ant+(podaMeta[me]-ant)*(r+1)/3:podaMeta[me];vector<int> q;for(int i=0;i<NO;i++)if(puede[i]&&!fuera[i]&&nf[i]>=2&&cost[i]<min(lim*peso(i),tope[i]))q.push_back(i);sort(q.begin(),q.end(),[&](int a,int b){double x=cost[a]/peso(a),y=cost[b]/peso(b);return x!=y?x<y:a<b;});
      vector<vector<char>> su(NF,vector<char>(w4*h4,0));vector<int> van;for(int o:q){bool ok=true;for(int pas=0;pas<2&&ok;pas++)for(int k=0;k<NF&&ok;k++){int i=PC[k].pos[o];if(i<0)continue;auto&t=PC[k].it[i];int x0=max(0,(int)t.x0/4),x1=min(w4-1,(int)t.x1/4),y0=max(0,(int)t.y0/4),y1=min(h4-1,(int)t.y1/4);int s=0,z=0;for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){auto&b=su[k][y*w4+x];if(pas)b=1;else{z++;s+=b;}}if(!pas&&s*8>z)ok=false;}if(ok){fuera[o]=1;van.push_back(o);}}
      mide();int dev=0;   // si en un cuadrito se junto demasiado cambio, regresan las piezas de esta vuelta que lo tocan, y ya no se quitan
      for(int o:van){bool mal=false;for(int k=0;k<NF&&!mal;k++){int i=PC[k].pos[o];if(i<0)continue;auto&t=PC[k].it[i];for(int y=max(0,(int)t.y0/BLO);y<=min(H-1,(int)t.y1)/BLO&&!mal;y++)for(int x=max(0,(int)t.x0/BLO);x<=min(W-1,(int)t.x1)/BLO;x++)if(PC[k].bl[y*bw+x]>TOPE){mal=true;break;}}if(mal){fuera[o]=0;puede[o]=0;dev++;}else{et[o]=me;tot++;}}
      if(dev)mide();if((int)van.size()-dev<30&&r>=3)break;}
    ant=podaMeta[me];dice(("diferencia "+to_string(podaMeta[me])).c_str(),tot);}
  // repaso: entre un cuadro y otro de los que sirvieron para escoger puede asomar un hueco; regresan las que se veian en un cuadrito que cambio de mas
  {vector<char> no(NO,0);vector<atomic<char>> vu(NO);atomic<int> nx{0},malos{0};auto wk=[&]{int k;vector<double> cs;while((k=nx++)<(int)PR.size()){auto&c=PR[k];podaCuadro(c,no,no,cs);podaCuadro(c,fuera,no,cs);int m=0;for(float b:c.bl)m+=b>TOPE;malos+=m;if(m){vector<float> T(W*H,1.f);
        for(int i=c.it.size()-1;i>=0;i--){auto&t=c.it[i];int mo=modo(t);bool q=t.objIdx>=0&&fuera[t.objIdx];float z=0;muestra(t,[&](int p,float a,float r,float g,float b){float u=T[p];if(u<.002f)return;if(q&&c.bl[(p/W)/BLO*bw+(p%W)/BLO]>TOPE)z+=u*a;if(mo==0)T[p]=u*(1-a);else if(mo==3)T[p]=u*max(r,max(g,b));});if(z>=1)vu[t.objIdx]=1;}}c=Cuadro();}};
    vector<thread> th;for(unsigned i=0;i<max(1u,thread::hardware_concurrency());i++)th.emplace_back(wk);for(auto&t:th)t.join();int n=0;for(int i=0;i<NO;i++)if(vu[i]&&et[i]>=0){et[i]=-1;n++;}if(PR.size())fprintf(stderr,"repaso de %zu cuadros: %d cuadritos cambiaban de mas, regresan %d piezas y quedan quitadas %d\n",PR.size(),(int)malos,n,tot-n);}
  FILE*f=fopen(podaOut.c_str(),"w");for(int i=0;i<NO;i++)if(et[i]>=0)fprintf(f,"%d %d %d\n",O[i].idx,et[i],nf0[i]);fclose(f);}
int main(int argc,char**argv){string lvl,shp="shapes.txt",out="-",times,dump;float t0=0,t1=1,fps=30;for(int i=1;i<argc;i++){string a=argv[i];auto nx=[&]{return string(argv[++i]);};if(a=="--viejo")viejo=true;else if(a=="--quieto")quieto=true;else if(a=="--fase")fase=stof(nx());else if(a=="--tarde")tarde=stoi(nx());else if(a=="--dib")visDib=true;else if(a=="--py"){ifstream f(nx());double x,y;while(f>>x>>y)PY.push_back({x,y});}else if(a=="--level")lvl=nx();else if(a=="--shapes")shp=nx();else if(a=="--t0")t0=stof(nx());else if(a=="--t1")t1=stof(nx());else if(a=="--fps")fps=stof(nx());else if(a=="--w")W=stoi(nx());else if(a=="--h")H=stoi(nx());else if(a=="--out")out=nx();else if(a=="--times")times=nx();else if(a=="--hit")showHit=true;else if(a=="--stats")stats=true;else if(a=="--noshader")noShader=true;else if(a=="--path"){ifstream f(nx());double x,y;while(f>>x>>y)pathXY.push_back({x,y});}else if(a=="--texel")TEXEL=stof(nx());else if(a=="--zl")onlyZL=stoi(nx());else if(a=="--dump")dump=nx();else if(a=="--cam")showCam=true;else if(a=="--vis"){visMode=true;visOut=nx();}else if(a=="--min")visMin=stof(nx());else if(a=="--parte")visParte=stof(nx());else if(a=="--tiempos")visTie=nx();else if(a=="--poda"){visMode=true;podaOut=nx();}else if(a=="--candidatas")podaCan=nx();else if(a=="--cada")podaCada=stoi(nx());else if(a=="--tope")podaTope=stod(nx());else if(a=="--ritmo")podaRitmo=stod(nx());else if(a=="--metas"){istringstream q(nx());string z;while(getline(q,z,','))podaMeta.push_back(stod(z));}}
  buildTex();loadShapes(shp.c_str());loadLevel(lvl.c_str());FB.resize(W*H*3);vel=v0;cam.x=0;cam.y=150;
  sorted_.resize(O.size());for(size_t i=0;i<O.size();i++)sorted_[i]=i;stable_sort(sorted_.begin(),sorted_.end(),[](int a,int b){return O[a].zo<O[b].zo;});
  vector<float> ts;if(!times.empty()){istringstream s(times);string q;while(getline(s,q,','))ts.push_back(stof(q));}else for(int i=0;;i++){float t=t0+i/fps;if(t>=t1-1e-6f)break;ts.push_back(t);}
  FILE*fo=out=="-"?stdout:fopen(out.c_str(),"wb");vector<unsigned char>buf(W*H*3);const float dt=1/240.f;double st=0;size_t mxI=0;
  px=-1e-6+fase;step(1e-6f);
  for(size_t k=0;k<ts.size();k++){while(st+dt*.5f<ts[k]){step(dt);st+=dt;}if(showCam){printf("%.3f px %.2f cx %.2f cy %.2f z %.4f rot %.3f\n",ts[k],px,cam.x+cam.ox,cam.y+cam.oy,cam.zoom,cam.rot);continue;}renderFrame();mxI=max(mxI,items.size());if(!podaOut.empty()){Cuadro c;c.it=items;c.bg=CH[1000].cur;(k%podaCada?PR:PC).push_back(move(c));}if(visMode)continue;if(stats){double ar=0,aa=0;int na=0;for(auto&t:items){double w=max(0.f,min((float)W,t.x1)-max(0.f,t.x0)),h=max(0.f,min((float)H,t.y1)-max(0.f,t.y0));if(t.k==K_GRAD){w=W;h=max(0.f,min((float)H,t.y1)-max(0.f,t.y0));}double full=1/max(1e-12,fabs((double)t.a*t.e-(double)t.b*t.d));double bb=(double)(t.x1-t.x0)*(t.y1-t.y0);double z=t.k==K_GRAD?w*h:w*h*min(1.0,full/max(1.0,bb));ar+=z;if(t.add){aa+=z;na++;}}fprintf(stderr,"T %.2f items %zu add %d over %.1f addover %.1f movidos %ld\n",ts[k],items.size(),na,ar/(W*(double)H),aa/(W*(double)H),movedObjs);}movedObjs=0;if(!dump.empty()){FILE*d=fopen((dump+"_"+to_string(k)+".txt").c_str(),"w");for(auto&t:items)if(t.objIdx>=0){const Obj&o=O[t.objIdx];fprintf(d,"%d %d zl%d zo%d c%d a%.3f (%.1f,%.1f) sc(%.3f,%.3f) px[%.0f %.0f %.0f %.0f] rgb(%.2f %.2f %.2f) add%d g",t.objIdx,o.id,o.zl,o.zo,o.c1,t.al,o.x,o.y,o.sx,o.sy,t.x0,t.y0,t.x1,t.y1,t.col.r,t.col.g,t.col.b,t.add);for(int g:o.g)fprintf(d,".%d",g);fprintf(d,"\n");}fclose(d);}
    shaders();for(int i=0;i<W*H*3;i++)buf[i]=(unsigned char)(clamp01(FB[i])*255+.5f);fwrite(buf.data(),1,buf.size(),fo);}
  if(!podaOut.empty()){poda();return 0;}
  if(visMode){FILE*v=fopen(visOut.c_str(),"w");for(size_t i=0;i<O.size();i++)if(visDib)fprintf(v,"%d %d %.4f %.1f %d %d\n",O[i].idx,O[i].id,visBest[i],visSum[i],visFr[i],visDr[i]);else fprintf(v,"%d %d %.4f %.1f %d %.3f %.3f\n",O[i].idx,O[i].id,visBest[i],visSum[i],visFr[i],visA[i]<0?-1:ts[visA[i]],visB[i]<0?-1:ts[visB[i]]);fclose(v);FILE*gg=fopen((visOut+".grad").c_str(),"w");for(auto&q:GV)fprintf(gg,"%d %.4f %.1f\n",q.first,q.second.first,q.second.second);fclose(gg);
    if(!visTie.empty()){v=fopen(visTie.c_str(),"w");for(size_t i=0;i<O.size();i++)if(visDr[i])fprintf(v,"%d %.3f %.3f %.3f %.3f\n",O[i].idx,ts[visC[i]],ts[visD[i]],visA[i]<0?-1:ts[visA[i]],visB[i]<0?-1:ts[visB[i]]);fclose(v);}}
  if(fo!=stdout)fclose(fo);fprintf(stderr,"obj %zu trig %zu px %.1f max items %zu cmds %zu\n",O.size(),TR.size(),px,mxI,cm.size());for(auto&u:unhandled)fprintf(stderr,"sin manejar %d:%d ",u.first,u.second);fprintf(stderr,"\n");}
