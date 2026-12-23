// ras.cpp: dibuja una malla de triangulos en un G-buffer (profundidad, normal, posicion, material). Se usa desde Python con ctypes.
#include <vector>
#include <cmath>
#include <algorithm>
extern "C" void ras(int nv,const float*P,const float*N,int nt,const int*T,const unsigned char*M,const float*cam,int W,int H,float near_,float*Z,float*NO,float*PO,unsigned char*MA,int*ID){
  // cam: px py pz | r(3) u(3) d(3) | f cx cy ortho
  std::vector<float> S(nv*3); float f=cam[12],cx=cam[13],cy=cam[14]; bool ort=cam[15]!=0;
  for(int i=0;i<nv;i++){ float q[3]={P[i*3]-cam[0],P[i*3+1]-cam[1],P[i*3+2]-cam[2]}; float x=q[0]*cam[3]+q[1]*cam[4]+q[2]*cam[5], y=q[0]*cam[6]+q[1]*cam[7]+q[2]*cam[8], z=q[0]*cam[9]+q[1]*cam[10]+q[2]*cam[11]; S[i*3]=x;S[i*3+1]=y;S[i*3+2]=z; }
  for(int t=0;t<nt;t++){
    int I[3]={T[t*3],T[t*3+1],T[t*3+2]}; struct Q{float x,y,z,w[3];}; Q v[4]; int n=0; Q a[3];
    for(int k=0;k<3;k++){ a[k].x=S[I[k]*3];a[k].y=S[I[k]*3+1];a[k].z=S[I[k]*3+2]; for(int j=0;j<3;j++)a[k].w[j]=j==k; }
    if(ort){ for(int k=0;k<3;k++)v[n++]=a[k]; }
    else for(int k=0;k<3;k++){ Q&A=a[k],&B=a[(k+1)%3]; bool ia=A.z>=near_, ib=B.z>=near_; if(ia)v[n++]=A; if(ia!=ib){ float s=(near_-A.z)/(B.z-A.z); Q C; C.x=A.x+(B.x-A.x)*s;C.y=A.y+(B.y-A.y)*s;C.z=near_; for(int j=0;j<3;j++)C.w[j]=A.w[j]+(B.w[j]-A.w[j])*s; v[n++]=C; } }
    for(int q=1;q+1<n;q++){ Q*V[3]={&v[0],&v[q],&v[q+1]}; float X[3],Y[3],iz[3];
      for(int k=0;k<3;k++){ iz[k]=ort?1:1/V[k]->z; float s=ort?f:f*iz[k]; X[k]=cx+V[k]->x*s; Y[k]=cy-V[k]->y*s; }
      float ar=(X[1]-X[0])*(Y[2]-Y[0])-(X[2]-X[0])*(Y[1]-Y[0]); if(std::fabs(ar)<1e-9)continue;
      int x0=std::max(0,(int)std::floor(std::min({X[0],X[1],X[2]})-.5f)),x1=std::min(W-1,(int)std::ceil(std::max({X[0],X[1],X[2]})-.5f)),y0=std::max(0,(int)std::floor(std::min({Y[0],Y[1],Y[2]})-.5f)),y1=std::min(H-1,(int)std::ceil(std::max({Y[0],Y[1],Y[2]})-.5f));
      for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){ float px=x+.5f,py=y+.5f; float b0=((X[1]-px)*(Y[2]-py)-(X[2]-px)*(Y[1]-py))/ar,b1=((X[2]-px)*(Y[0]-py)-(X[0]-px)*(Y[2]-py))/ar,b2=1-b0-b1; if(b0<-1e-5||b1<-1e-5||b2<-1e-5)continue;
        float z; float c[3]; if(ort){ z=b0*V[0]->z+b1*V[1]->z+b2*V[2]->z; c[0]=b0;c[1]=b1;c[2]=b2; } else { float w=b0*iz[0]+b1*iz[1]+b2*iz[2]; z=1/w; c[0]=b0*iz[0]*z;c[1]=b1*iz[1]*z;c[2]=b2*iz[2]*z; }
        int o=y*W+x; if(z>=Z[o])continue; Z[o]=z; MA[o]=M[t]; ID[o]=t; float w3[3]; for(int j=0;j<3;j++)w3[j]=c[0]*V[0]->w[j]+c[1]*V[1]->w[j]+c[2]*V[2]->w[j];
        for(int j=0;j<3;j++){ NO[o*3+j]=w3[0]*N[I[0]*3+j]+w3[1]*N[I[1]*3+j]+w3[2]*N[I[2]*3+j]; PO[o*3+j]=w3[0]*P[I[0]*3+j]+w3[1]*P[I[1]*3+j]+w3[2]*P[I[2]*3+j]; } }
    }
  }
}
