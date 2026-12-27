// Midnight Line. Original, dependency-free 3D renderer. Pipe rgb24 frames into ffmpeg.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <string>
#include <vector>
using namespace std;
using F=float;
F sat(F x){return min(1.f,max(x,0.f));}
F ease(F x){x=sat(x);return x*x*(3-2*x);}
F sq(F x){return x*x;}
F rnd(unsigned n){n=1664525u*n+1013904223u;n=(n^(n>>15))*2246822519u;return (n>>8)/16777216.f;}
struct V{
 F x=0,y=0,z=0;
 V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
 V operator*(F s)const{return {x*s,y*s,z*s};}
 F dot(V b)const{return x*b.x+y*b.y+z*b.z;}
 V cross(V b)const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
 V unit()const{return *this*(1.f/sqrtf(dot(*this)+1e-14f));}
};
V mix(V a,V b,F k){return a+(b-a)*sat(k);}
V col(int c){return {(F)((c>>16)&255),(F)((c>>8)&255),(F)(c&255)};}
struct M{
 V p={},x={1,0,0},y={0,1,0},z={0,0,1};
 V at(V a)const{return p+x*a.x+y*a.y+z*a.z;}
 M move(F a,F b,F c)const{return {at({a,b,c}),x,y,z};}
 M rx(F a)const{F u=cosf(a),v=sinf(a);return {p,x,y*u+z*v,z*u-y*v};}
 M ry(F a)const{F u=cosf(a),v=sinf(a);return {p,x*u-z*v,y,z*u+x*v};}
 M rz(F a)const{F u=cosf(a),v=sinf(a);return {p,x*u+y*v,y*u-x*v,z};}
};
int W,H; F t,focal; M camera; int style; V mist,sky1,sky2,rim;
vector<F> depth,vign;vector<unsigned char> img;
void init(int w){
 W=w;H=w*16/9;img.resize(W*H*3);depth.resize(W*H);vign.resize(W*H);
 for(int y=0;y<H;y++)for(int x=0;x<W;x++)vign[x+y*W]=1.06f-.27f*sq(2.f*x/W-1)-.32f*sq(2.f*y/H-1);
}
unsigned char bytec(F f){return (unsigned char)min(255.f,max(f,0.f));}
void pixel(int n,V color){
 img[3*n]=bytec(color.x);img[3*n+1]=bytec(color.y);img[3*n+2]=bytec(color.z);
}
void view(V pos,V aim,F lens=1.16,F tilt=0){
 V z=(aim-pos).unit(),x=z.cross({0,1,0}).unit();camera=M{pos,x,x.cross(z),z}.rz(tilt);focal=W*lens;
}
V local(V a){a=a-camera.p;return {a.dot(camera.x),a.dot(camera.y),a.dot(camera.z)};}
V project(V a){F iz=1/a.z;return {W*.5f+focal*a.x*iz,H*.5f-focal*a.y*iz,iz};}
void sky(){
 int a[]={0x523584,0x166484,0x8d345b,0x356a66,0x47409e};
 int b[]={0xfc9965,0x68ddff,0xffcd6f,0x7affdc,0xef88ff};
 rim=col(b[style%5]);sky1=col(0x080c28);sky2=col(a[style%5]);mist=mix(sky2,sky1,.33);
 fill(depth.begin(),depth.end(),0);
 for(int y=0;y<H;y++){
  V c=mix(sky1,sky2,ease((F)y/H*1.52f));
  for(int n=y*W;n<(y+1)*W;n++)pixel(n,c);
 }
 for(int i=1;i<1300;i++){
  V q=local(camera.p+V{rnd(i)-.5f,rnd(i+1300)-.5f,rnd(i+2600)-.5f}.unit()*70);
  if(q.z<=1)continue;V v=project(q);int x=v.x,y=v.y;
  if(x>1&&x<W-2&&y>1&&y<H-2){
   F f=.73f+.23f*sinf(t*2+i);V c=col(0xc9f7ff)*f;
   pixel(x+y*W,c);if(i%3==0){pixel(x+y*W-1,c*.76);pixel(x+y*W+1,c*.76);pixel(x+y*W-W,c*.76);pixel(x+y*W+W,c*.76);}
  }
 }
}
// Scanline convex faces with near clipping and inverse depth.
void quad(V a,V b,V c,V d,V shade){
 V q[4]={a,b,c,d},p[8];int count=0;
 F ymin=H,ymax=0,xmin=W,xmax=0;
 for(int i=0;i<4;i++){V s=q[i],e=q[(i+1)%4];
  if(s.z>.08f)p[count++]=project(s);
  if((s.z>.08f)!=(e.z>.08f)){V h=s+(e-s)*((.08f-s.z)/(e.z-s.z));h.z=.08f;p[count++]=project(h);}
 }
 if(count<3)return;
 for(int i=0;i<count;i++){V v=p[i];ymin=min(ymin,v.y);ymax=max(ymax,v.y);xmin=min(xmin,v.x);xmax=max(xmax,v.x);}
 if(ymin>=H||ymax<=0||xmax<=0||xmin>=W)return;
 int first=max(0,(int)ceilf(ymin-.5f)),last=min(H,(int)ceilf(ymax-.5f));
 for(int y=first;y<last;y++){
  F l=1e9,r=-1e9,zl=0,zr=0;
  for(int i=0;i<count;i++){V s=p[i],e=p[(i+1)%count];if((s.y>y+.5f)==(e.y>y+.5f))continue;
   F k=(y+.5f-s.y)/(e.y-s.y),x=s.x+k*(e.x-s.x),z=s.z+k*(e.z-s.z);
   if(x<l){l=x;zl=z;}if(x>r){r=x;zr=z;}
  }
  if(l>=r||l>=W||r<=0)continue;
  int i=max(0,(int)ceilf(l-.5f)),j=min(W,(int)ceilf(r-.5f));
  F dz=(zr-zl)/(r-l),z=zl+dz*(i+.5f-l);
  for(int n=y*W+i;n<y*W+j;n++,z+=dz)if(z>depth[n]){depth[n]=z;pixel(n,shade);}
 }
}

// Model-space fabric, denim, and set-surface textures. Repeat over each face in
// world units rather than screen space, so grain moves with the character.
F surfaceTex[4][128*128];
bool textureReady=false;
void initTextures(){
 if(textureReady)return;textureReady=true;
 for(int y=0;y<128;y++)for(int x=0;x<128;x++){
  int i=x+y*128;F h=rnd(i+92),grain=rnd((x/3)+((y/2)*43)+289);
  surfaceTex[1][i]=.91f+.10f*h+.05f*((x+y)%2)+.04f*grain; // woven hoodie
  surfaceTex[2][i]=.82f+.15f*h+.10f*rnd(x/2+321)+.04f*((x+y)%3); // denim
  surfaceTex[3][i]=.93f+.10f*h+.04f*rnd(x/7+(y/7)*19+197); // painted/metal surface
 }
}
void quadTex(V a,V b,V c,V d,V shade,int tex,F width,F height){
 struct T{V a;F u,v;}; struct P{V a;F u,v;};
 T q[4]={{a,0,0},{b,width,0},{c,width,height},{d,0,height}};P p[8];int count=0;
 auto add=[&](T v){V z=project(v.a);p[count++]={z,v.u*z.z,v.v*z.z};};
 for(int i=0;i<4;i++){T x=q[i],y=q[(i+1)%4];if(x.a.z>.08f)add(x);
  if((x.a.z>.08f)!=(y.a.z>.08f)){F k=(.08f-x.a.z)/(y.a.z-x.a.z);
    T h={x.a+(y.a-x.a)*k,x.u+(y.u-x.u)*k,x.v+(y.v-x.v)*k};h.a.z=.08f;add(h);}}
 if(count<3)return;F ymin=H,ymax=0,xmin=W,xmax=0;
 for(int i=0;i<count;i++){V z=p[i].a;ymin=min(ymin,z.y);ymax=max(ymax,z.y);xmin=min(xmin,z.x);xmax=max(xmax,z.x);}
 if(ymin>=H||ymax<=0||xmax<=0||xmin>=W)return;
 int first=max(0,(int)ceilf(ymin-.5f)),last=min(H,(int)ceilf(ymax-.5f));
 for(int y=first;y<last;y++){
  F l=1e9,r=-1e9,zl=0,zr=0,ul=0,ur=0,vl=0,vr=0;
  for(int i=0;i<count;i++){P a=p[i],b=p[(i+1)%count];if((a.a.y>y+.5f)==(b.a.y>y+.5f))continue;
    F k=(y+.5f-a.a.y)/(b.a.y-a.a.y),x=a.a.x+k*(b.a.x-a.a.x),z=a.a.z+k*(b.a.z-a.a.z),u=a.u+k*(b.u-a.u),v=a.v+k*(b.v-a.v);
    if(x<l){l=x;zl=z;ul=u;vl=v;}if(x>r){r=x;zr=z;ur=u;vr=v;}}
  if(l>=r||l>=W||r<=0)continue;
  int i=max(0,(int)ceilf(l-.5f)),j=min(W,(int)ceilf(r-.5f));
  F inv=1.f/(r-l),dz=(zr-zl)*inv,du=(ur-ul)*inv,dv=(vr-vl)*inv;
  F z=zl+dz*(i+.5f-l),u=ul+du*(i+.5f-l),v=vl+dv*(i+.5f-l);
  for(int n=y*W+i;n<y*W+j;n++,z+=dz,u+=du,v+=dv)if(z>depth[n]){
    depth[n]=z;F scale=tex==3?48.f:150.f;F m=scale/z;
    int x=(int)(u*m)&127,yy=(int)(v*m)&127;
    pixel(n,shade*surfaceTex[tex][x+128*yy]);}
 }
}
int surfaceMaterial(int c,F w,F h,F d,F light){
 if(light>.2f||min(w,min(h,d))<.035f)return 0;
 switch(c){
  case 0x1e4946:case 0x112f30:case 0x895273:case 0x463041:case 0xff6131:case 0xb42b30:return 1;
  case 0x242532:return 2;
  default:return max(w,max(h,d))>=.55f&&((c>>16)&255)<175?3:0;
 }
}
void box(const M &m,F x,F y,F z,F w,F h,F d,int color,F light=0){
 V a=m.at({x,y,z}),c=local(a);F r=(w+h+d)*.5f;
 if(c.z+r<.08f||fabsf(c.x)-r>(c.z+r)*W*.5f/focal||fabsf(c.y)-r>(c.z+r)*H*.5f/focal)return;
 initTextures();int tex=surfaceMaterial(color,w,h,d,light);
 V raw=col(color),toEye=camera.p-a;F fog=min(.86f,max(0.f,(c.z-6)*.022f));
 auto face=[&](V n,V u,V v,F s){
  F dp=n.dot(toEye);if(fabsf(dp)<=s)return;
  n=n*(dp>0?1:-1);V p=a+n*s;
  F k=.69f+.39f*max(0.f,n.dot(V{-.55f,.71f,.44f}))+.13f*n.y;
  F edge=1.f-max(0.f,n.dot(toEye.unit()));
  V base=raw*k+col(0x2545a0)*(.15f*(1.f-k)+.23f*max(0.f,n.x))+rim*(edge*edge*.17f*max(.15f,-n.x+n.y));
  base=mix(base,raw,light)+raw*max(light-1.f,0.f);
  V a1=local(p-u-v),b1=local(p+u-v),c1=local(p+u+v),d1=local(p-u+v),sh=mix(base,mist,fog);
  if(tex)quadTex(a1,b1,c1,d1,sh,tex,2*sqrtf(u.dot(u)),2*sqrtf(v.dot(v)));else quad(a1,b1,c1,d1,sh);};
 face(m.x,m.y*(h*.5f),m.z*(d*.5f),w*.5f);
 face(m.y,m.x*(w*.5f),m.z*(d*.5f),h*.5f);
 face(m.z,m.x*(w*.5f),m.y*(h*.5f),d*.5f);
}
void glow(){
 const int k=8;int w=W/k,h=H/k;vector<V> l(w*h),tmp(l);
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){
  V bright={};
  for(int j=1;j<k;j+=2)for(int i=1;i<k;i+=2){
   auto p=&img[3*((y*k+j)*W+x*k+i)];F lum=max(p[0],max(p[1],p[2]));
   if(lum>205)bright=bright+V{(F)p[0],(F)p[1],(F)p[2]}*((lum-205)/800);
  }l[y*w+x]=bright;
 }
 for(int j=0;j<2;j++)for(int stride:{1,w}){
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){
   int n=y*w+x;V s={};for(int i=-2;i<=2;i++){int q=n+i*stride;if(q>=0&&q<w*h&&(stride!=1||(x+i>=0&&x+i<w)))s=s+l[q];}
   tmp[n]=s*.2f;
  }l.swap(tmp);
 }
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
  int n=y*W+x,i=min(w-2,x/k),j=min(h-2,y/k),q=i+j*w;
  F u=(x%k)*.125f,v=(y%k)*.125f;
  V b=mix(mix(l[q],l[q+1],u),mix(l[q+w],l[q+w+1],u),v)*.37f;
  auto p=&img[n*3];F g=vign[n];
  pixel(n,V{p[0]+b.x,p[1]+b.y,p[2]+b.z}*g);
 }
}
const int cyan=0x70eeff,amber=0xffac48,ink=0x170f2b,red=0xff4865;
void label(M m,string str,F s,int color){
 static const string chars="0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ-:?!";
 static const int letters[]={31599,11415,29671,29647,23497,31183,31215,29257,31727,31695,
  23530,27566,31015,27502,31207,31204,31087,23533,29847,4687,23213,18727,24557,24557,31599,31716,31723,31725,31183,29842,23407,23402,23551,23213,23186,29351,448,1040,29314,9362};
 for(int i=0;i<(int)str.size();i++){auto index=chars.find(str[i]);if(index==string::npos)continue;
  for(int j=0;j<15;j++)if(letters[index]&(1<<(14-j)))box(m,(4*i+j%3-2*(int)str.size()+1)*s,(2-j/3)*s,0,s*.92f,s*.92f,s*.16f,color,1.08f);}
}

// Character rig. Arms and legs rotate around the shoulder, elbow and hip.
void astroHead(M m,int role,F emotion){
 bool twin=role==2;
 int dark=0x171317;
 const F pi=3.14159265;
 auto ball=[&](M a,V scale,int color,F power,int N){
   auto bend=[&](F x){return copysignf(powf(fabsf(x),power),x);};
   auto at=[&](int i,int j){F b=pi*(F(j)/N-.5f),q=pi*i/N;
    return a.at({scale.x*bend(cosf(b)*sinf(q)),scale.y*bend(sinf(b)),scale.z*bend(cosf(b)*cosf(q))});};
   for(int i=0;i<2*N;i++)for(int j=0;j<N;j++){
    V p=at(i,j),b=at(i+1,j),c=at(i+1,j+1),d=at(i,j+1);
    V n=(c-p).cross(d-b).unit();
    if(n.dot(p-a.p)<0)n=n*(-1);
    if(n.dot(camera.p-p)<-.01)continue;
    F L=.79+.29*max(0.f,n.dot({-.51,.65,.56}))+n.y*.07;
    quad(local(p),local(b),local(c),local(d),col(color)*L+col(0x9ca8d1)*(.035*max(0.f,n.x)));
   }
 };
 ball(m,{.477,.447,.42},twin?0xdc9965:0xdfa76d,.38,22);
 F blink=fmod(t+.375f*role+.42f,3.54f)<.116f?.1f:1;
 for(int i:{-1,1}){
  ball(m.move(.141*i,-.041,.422),{.042f,.093f*blink,.018f},dark,1,6);
  for(int j=0;j<7;j++){
   F k=j/6.f;
   ball(m.move(i*(.074f+.152f*k),.105f+.05f*emotion*(1-k)+.017f*sinf(pi*k),.422),{.022,.013,.011},dark,1,3);
  }
 }
 if(emotion>.21){
  auto mouth=m.move(.004,-.234,.423).rz(.07);
  ball(mouth,{.126,.064,.019},dark,.71,7);
  ball(mouth.move(0,.001,.012),{.107,.046,.014},0xffeddf,.78,7);
 }else for(int i=-7;i<=7;i++)ball(m.move(.016*i,-.245f-.00082f*i*i*emotion,.422),{.018,.012,.014},dark,1,3);
 ball(m.move(0,.297,-.085),{.54,.309,.46},twin?0x201828:0x3e201b,.67,10);
 auto lock=[&](V a,V b,V c,F width,int id){
    V stripe=col(twin?0x302339:0x633122)*(.69+.43*rnd(id+164));
    V prev[11];
    for(int j=0;j<=16;j++){
      F f=j/16.f,g=1-f;
      V mid=a*(g*g)+b*(2*g*f)+c*(f*f);
      V tangent=((b-a)*g+(c-b)*f).unit();
      V normal={mid.x*.78f,.21f,mid.z+.04f};normal=normal.unit();
      V side=tangent.cross(normal).unit();normal=side.cross(tangent).unit();
      F r=width*(.032f+.96f*sqrtf(max(0.f,1-f))*powf(.17f+f,.26f));
      V curr[11];
      for(int q=0;q<11;q++){
        F angle=q*pi/5;
        curr[q]=local(m.at(mid+side*(r*cosf(angle))+normal*(.64f*r*sinf(angle))));
        if(q&&j)quad(prev[q-1],prev[q],curr[q],curr[q-1],stripe*((.55f+.72f*max(0.f,sinf(angle-.17f)))*(.79f+.22f*sinf(pi*f))));
      }
      copy(curr,curr+11,prev);
    }
 };
 for(int side:{-1,1}){
    for(int j=0;j<8;j++){
       F z=-.43+.115*j,x=side*(.42+.1*rnd(j));
       lock({.1f*side,.52f,z*.72f},{.65f*side,.53f,z},{x,-.185f+.15f*rnd(3*j),z},.18f,j+side);
    }
    for(int j=0;j<4;j++){
      F z=.268f+j*.059f;
      lock({.11f,.575f,z-.19f},{.47f*side,.475f,z+.038f},{side*(.67f-.038f*j),.091f+.08f*j,z},.167,j+side+6);
    }
 }
 for(int j=0;j<5;j++){
   F x=-.54+.116*j;
   lock({.145f,.591f,.268f},{x+.15f,.46f+.06f*rnd(j),.614f},{x,.151f+.117f*sinf(j*3.58f),.468f},.171f,j+61);
 }
 lock({.133,.54,.212},{.47,.454,.6},{.33,-.011,.434},.16,22);
 lock({.111,.56,.25},{-.12,.67,.545},{-.626,.329,.51},.111,32);
 lock({.11,.563,.11},{-.135,.791,.259},{-.428,.558,.316},.099,33);
 M pin=m.move(.322,.29,.557).rz(.36);
 box(pin,0,0,0,.215,.079,.027,twin?0xff94aa:0xffce68,1);
 box(pin,0,0,.018,.174,.039,.013,0x38211b);
}

void actor(M root,int role,F yaw=0,F nod=0,F lift=0,F other=0,F bend=0,F walk=0,F emotion=0,bool far=false){
 bool bro=role==1; int skin=role==2?0xdc9965:0xdfa76d;
 int coat=bro?0xff6131:role==2?0x895273:0x1e4946, cuff=bro?0xb42b30:role==2?0x463041:0x112f30;
 int accent=bro?0xffcf55:0xeaddcf;
 int hair=bro?0x63253c:role==2?0x36213a:0x261939,part=bro?0xad3f37:role==2?0x552c48:0x493060;
 F h=bro?.24f:0,bob=.019f*sinf(t*3+role)+fabsf(walk)*.08f;
 M m=root.move(0,bob,0).rz(.018f*sinf(t*2+role)+walk*.034f);
 box(root,0,.005,0,1.05,.01,.58,0x15122c);
 box(m,0,1.07+h,0,.92,.82,.59,coat);
 box(m,0,.717+h,0,.94,.13,.61,cuff);
 box(m,0,1.07+h,.31,.033,.6,.018,cuff);
 box(m,0,.94+h,.31,.60,.19,.037,cuff);
 box(m,0,1.49+h,-.121,1,.28,.8,cuff);
 box(m,0,1.48+h,.046,.99,.14,.71,coat);
 if(!bro){
    for(int j=0;j<19;j++)box(m,.006*(j%2),.778+j*.033,.34,.024,.021,.017,0xbaa99a);
    box(m,0,1.321,.342,.038,.071,.018,0xdaceb7);
    for(int i:{-1,1}){
      box(m.move(i*.177,1.444,.342).rz(i*.47),0,0,0,.37,.139,.111,coat);
      box(m.move(i*.225,.97,.343).rz(i*.54),0,0,0,.022,.217,.021,coat);
    }
 }
 for(int i:{-1,1}){
  box(m,.126*i,1.29+h,.368,.039,.30,.041,0xffedda);
  box(m,.126*i,1.147+h,.368,.049,.09,.05,accent);
  M leg=m.move(.232f*i,.71f+h,0).rx(i*walk*.78f);
  box(leg,0,-.294f-h*.5f,0,.43,.608+h,.47,0x242532);
  box(leg,0,-.55f-h,.079,.428,.21,.65,cuff);
  box(leg,0,-.665f-h,.079,.447,.088,.665,0xe9f8ff);
  box(leg,0,-.58f-h,.407,.25,.056,.01,accent);
  F angle=(i>0?lift:other)+walk*i*.64f;
  M arm=m.move(.601*i,1.366+h,0).rz(i*(.069+.06*sinf(t*2.7+role)+angle*.065)).rx(-angle);
  box(arm,0,-.114,0,.417,.47,.497,coat);
  arm=arm.move(0,-.326,0).rx(-bend);
  box(arm,0,-.15,0,.409,.36,.486,coat);
  box(arm,0,-.271,0,.42,.129,.505,cuff);
  if(bro)box(arm,0,-.217,0,.382,.045,.51,accent,1);
  box(arm,0,-.481,0,.326,.313,.403,skin);
  box(arm,-.157*i,-.445,.171,.113,.17,.138,skin);
  if(bro){
   for(int j:{-1,0,1}){
    box(arm,.099*j,-.577,0,.09,.157,.427,0xfff0d7);
    box(arm,.099*j,-.574,.215,.089,.033,.009,0xd3b2b4);
   }
   box(arm,0,-.422,0,.343,.079,.411,0xffeddf);
  }
 }
 M head=m.move(0,1.98f+h,0).ry(yaw+.045*sinf(t*2.1)).rx(nod+.024f*sinf(t*2.36+1));
 if(!bro){astroHead(head,role,emotion);return;}
 box(head,0,0,0,1.047,.941,.92,skin);
 box(head,0,.388,0,1.15,.312,1.052,hair);
 box(head,0,.541,-.037,1.035,.162,.92,part);
 box(head,0,.19,-.411,1.105,.65,.297,hair);
 for(int i:{-1,1}){
  box(head,.518*i,.219,.06,.105,.369,.748,hair);
  box(head,.54*i,-.075,.055,.084,.173,.205,skin);
  if(role==0){
   box(head,.578*i,.128,-.038,.133,.62,.162,cuff);
   box(head,.603*i,-.048,-.015,.203,.393,.388,0x161537);
   box(head,.715*i,-.035,-.015,.056,.288,.308,accent,1);
   box(head,.749*i,-.035,-.015,.021,.185,.192,cuff);
  }
 }
 if(role==0)box(head,0,.635,-.039,1.207,.085,.179,coat);
 F blink=(fmod(t+.375f*role+.42f,3.54f)<.116f)?.12f:1;
 for(int i:{-1,1}){
  F ex=.226*i;
  box(head,ex,-.041,.471,.131,.189*blink,.031,ink);
  if(blink>.5){
   box(head,ex+.024,.011,.49,.044,.047,.009,0xfffdef,1);
   box(head,ex-.02,-.102,.49,.056,.028,.009,bro?amber:0x7972ca,.86);
  }
  box(head.rz(i*(.088f-.33f*emotion)),ex,.129+.07*emotion,.474,.211,.046,.025,hair);
  box(head,i*.353,-.154,.467,.126,.044,.013,0xf17c64);
  if(bro)for(int j=0;j<3;j++)box(head,i*(.29+j*.065),-.12-(j%2)*.05,.479,.023,.023,.013,0xa44031);
 }
 box(head,0,-.264,.471,.136+.077*fabsf(emotion),.032+.068*max(emotion,0.f),.018,0x7d322f);
 if(emotion<-.18)for(int i:{-1,1})box(head,.103*i,-.241,.471,.04,.05,.024,0x7d322f);
 for(int i=-2;i<=2;i++){
  F l=bro?.061f*(2-i):.072f*(2-abs(i+1));
  M bang=head.move(.202*i,.384,.487).rz(-.14+(bro?.22:0));
  box(bang,0,-.25*l,0,.236,.272+l,.115,(i==0||i==-1)?part:hair);
  box(bang,0,.158,.004,.225,.084,.124,part);
 }
 if(bro){
  box(head,0,.522,-.015,1.186,.33,1.088,0xf35827);
  box(head,0,.692,-.02,1.021,.151,.93,0xff7338);
  box(head,0,.376,0,1.217,.169,1.149,0xff913c);
  box(head,.16,.431,.58,.21,.199,.037,ink);
  box(head,.16,.431,.603,.095,.089,.015,amber,1);
 }else if(role==2){
  for(int j:{-1,1}){
    box(head,.601*j,.379,-.211,.405,.424,.448,hair);
    box(head,.573*j,.483,.015,.201,.217,.078,0x43fadc,1);
    box(head,.516*j,-.121,-.178,.188,.727,.316,hair);
  }
  box(head,-.319,.428,.513,.173,.077,.124,amber,1);
 }else{
  box(head,-.207,.525,.294,.491,.221,.353,hair);
  box(head,-.298,.62,.287,.249,.174,.35,part);
 }
}
void town(F offset=0){
 for(int i=-12;i<=12;i++){
  F x=3.12*i+offset,z=-10-6*rnd(i+92),y=-2+6*rnd(i+23);
  M m=M{}.move(x,y,z);
  box(m,0,-7,0,2.7,14,2.7,0x181736);
  box(m,.35,.31,-.23,1,.62,1,0x17142e);
  box(m,.35,1.13,-.23,.063,1.8,.063,0x222456);
  box(m,.35,2.02,-.23,.088,.09,.085,red,.8+.4*sinf(t*4+i));
  for(int a=-2;a<=2;a++)for(int b=1;b<=16;b++)if(rnd(22*a+b+91*i)>.31)
   box(m,a*.46,-.656*b,1.357,.21,.329,.027,(b+a)%3?0xffb357:0x869bff,.89);
 }
}
void train(M m,F open,int passenger=-1){
 box(m,0,1.88,-1.13,32,3.94,1.62,0x172046);
 box(m,0,.05,.006,32,.11,1.274,0x6373ae);
 box(m,0,3.14,.017,32,.992,1.274,0x252948);
 box(m,0,3.39,.67,32,.055,.04,cyan,1.14);
 box(m,0,3.63,.042,32,.186,1.079,0x6171a7);
 box(m,0,-.122,-.012,32,.28,1.268,0x131232);
 box(m,0,-.061,.638,32,.094,.069,amber,1);
 box(m,0,1.429,-.298,3.3,2.69,.06,0x668ac3,.82);
 for(int i=-6;i<=6;i++){
  if(!i)continue;
  F x=2.21*i+.53*(i>0?1:-1);
  box(m,x,1.46,.35,2.21,2.921,.51,0x42477a);
  box(m,x,.827,.62,2.214,.274,.072,0x806aff);
  box(m,x,.655,.622,2.215,.047,.077,cyan,1.2);
  box(m,x,1.922,.629,1.874,1.506,.096,0x0d152f);
  box(m,x,1.922,.678,1.73,1.376,.043,i%2?0x1675ae:0x35418c,.75);
  box(m,x,2.51,.715,1.689,.102,.018,i%2?cyan:0xf9bd93,1);
  box(m,x,1.502,.717,.061,1.005,.037,0x9be0ff);
  box(m,x+.37,1.377,.729,.574,.433,.051,0x36437e);
  box(m,x-.449,1.377,.729,.578,.433,.051,0x36437e);
 }
 for(int i:{-1,1}){
  M d=m.move(i*(.768+open*1.63),0,.87);
  box(d,0,.291,0,1.498,.593,.128,0x393e76);
  box(d,0,2.718,0,1.507,.146,.128,0x393e76);
  for(int a:{-1,1})box(d,.698*a,1.50,0,.108,2.36,.129,0x464e83);
  box(d,-i*.657,1.316,.076,.031,2.52,.022,cyan,1);
  box(d,0,.352,.077,1.501,.097,.022,0x886dfa,1);
  box(m,i*1.542,1.447,.466,.083,2.788,.219,cyan,1.02);
  box(m,i*1.067,1.387,-.178,.082,2.648,.095,amber,.86);
 }
 box(m,0,3.03,.698,2.775,.601,.062,ink);
 label(m.move(0,3.037,.739),"03:00",.087,amber);
 if(passenger>=0)actor(m.move(0,.1,.132),passenger,0,.04,.14,.12,.02,0,.57);
}
void cabin(F speed=1){
 M m={};
 box(m,0,-.123,0,18,.24,7,0x333767);
 box(m,0,3.87,0,18,.24,7,0x414571);
 box(m,0,1.91,-2.61,18,3.86,.36,0x535e97);
 for(int i=-4;i<=4;i++){
  F x=2.5*i;
  box(m,x,1.968,-2.396,2.14,1.68,.112,ink);
  box(m,x,1.968,-2.326,1.97,1.51,.042,0x22205c);
  for(int j=1;j<=6;j++){
   F u=fmodf(.383*j+.65*i+90+t*speed*(j%3+.88f),1.f);
   box(m,x+(u-.5)*1.57,1.36+.19*j,-2.295,.24,.018,.022,j%2?cyan:0xffb5c3,.84);
  }
  for(int j:{-1,1}){
   box(m,x+j*.594,.456,-1.877,1.149,.261,.941,0x4946b4);
   box(m,x+j*.594,.915,-2.179,1.127,.864,.24,0x3c43aa);
   box(m,x+j*.594,1.297,-2.048,1.127,.099,.063,0x916eff);
   box(m,x+j*.594,.361,-1.387,1.127,.049,.046,cyan,1);
  }
  box(m,x+1.23,1.841,-1.156,.063,3.69,.065,amber,1);
  box(m,x+1.23,.009,-.058,.026,.015,6,0x8286b2);
  box(m,x,3.64,-.51,2.3,.062,.293,0xb0f9ff,1);
 }
 box(m,0,3.085,-1.135,20,.075,.075,amber,.83);
 box(m,0,3.495,-2.378,20,.086,.091,cyan,1);
 box(m,0,.019,-1.006,20,.01,.034,0x727dbe);
}
void chamber(M m,int who,bool distant=false){
 int hue=(int)(rnd((int)(m.p.x*366+m.p.y*212)+172)*4);
 int colors[]={0xff8457,0x9888fe,0x39deee,0xfe638c};
 int color=who<0?amber:colors[hue];
 box(m,0,-.177,-1.25,4.59,.353,3.407,0x2d2043);
 box(m,0,3.48,-1.25,4.59,.294,3.407,0x2d2043);
 box(m,0,1.71,-2.858,4.59,3.61,.186,0x743663);
 box(m,0,-.232,.482,4.528,.061,.071,color,1);
 for(int i:{1,-1}){
  box(m,i*2.2,1.65,-1.282,.19,3.63,3.3,0x402051);
  box(m,i*2.111,1.735,.365,.061,3.389,.091,color,1);
  box(m,i*1.84,1.956,.264,.431,2.87,.166,0x7a3d8e);
  box(m,i*1.704,1.973,.34,.125,2.9,.127,0x512769);
  box(m,i*1.792,1.226,.415,.436,.154,.094,amber,.84);
 }
 box(m,0,3.286,-1.8,3.642,.111,.144,color,1);
 box(m,1.34,.34,-1.349,1.35,.64,2.467,0xe89984);
 box(m,1.34,.68,-1.349,1.36,.27,2.456,0xffdeac);
 box(m,1.34,.87,-2.24,1.186,.237,.461,0xfff0db);
 box(m,1.34,.78,-1.012,1.4,.175,1.713,0x554db0);
 box(m,-1.35,.432,-2,.984,.844,.988,0xa03d4f);
 box(m,-1.35,1.207,-2,.101,.869,.101,amber);
 box(m,-1.35,1.579,-2,.651,.538,.64,0xffb352,1.05);
 if(!distant){
  for(int i=-2;i<=2;i++)box(m,.767*i,.015,-.937,.018,.02,2.678,0x090d30);
  box(m,0,.03,-.943,1.182,.035,1.871,0xb44862);
  box(m,-.34,2.23,-2.728,1.208,1.468,.108,ink);
  box(m,-.34,2.23,-2.651,1,1.264,.104,0x492c88);
  box(m,-.358,2.358,-2.589,.58,.58,.024,0xf68f77,1);
  for(int i=-2;i<=2;i++)box(m,-.334+.203*i,1.843+.036*i,-2.54,.192,.421+.07*i,.032,0x251d50);
 }
 if(who>=0){
  if(!distant)actor(m.move(.09,.048,-.165),who,.04*sinf(t),-.03,.21,.026,.11,0,.71);
  else{
   box(m,0,1.063,-.436,.91,1.953,.531,0x292244);
   box(m,0,2.086,-.429,1.041,.949,.91,0xf7a481);
   box(m,0,2.453,-.414,1.116,.445,1,ink);
   for(int i:{-1,1})box(m,.217*i,2,.053,.141,.174,.046,ink);
  }
 }
}

struct Shot{F start;int scene;string sign;};
vector<Shot> shots;
F hit(F a){return expf(-sq((t-a)*17));}
void frame(F seconds){
 t=seconds;int i=0;while(i+1<(int)shots.size()-1&&t>=shots[i+1].start)i++;
 Shot shot=shots[i];F dt=t-shot.start,u=sat(dt/max(.01f,shots[i+1].start-shot.start)),k=ease(u),wave=sinf(t*2.7),d=.08f*wave;
 M o={};
 switch(shot.scene){
  case 0:{ // Sky train arriving in the window
   view({.79f-.96f*u,1.97f+.27f*u,4.2f-.87f*u},{.021f,1.96f,-1},.91f,-.062f+.075f*u);sky();town();
   train(o.move(-8.1f*sq(1-ease(u*.71f+.29f)),.052f,-1.49f),.31,1);
   for(int a:{1,-1}){
    box(o,1.721*a,1.5,.05,.38,5.3,.44,0x231834);
    box(o,1.472*a,1.5,.33,.079,4.7,.11,0xac6aec);
   }
   box(o,0,.048,1,6,.1,3,0x342456);
   box(o,0,3.717,.161,6,.396,.346,0x32224b);
   actor(o.move(-.877,.1,.964).ry(2.94+.49*k),0,.131-k*.48,-.17,0,.1,.18);
   break;}
  case 1:{
   view({-1.11f+1.24f*u,2.4f+1.31f*k,4.6f+2.67f*k},{-.19f,1.69f-.68f*k,0},1.04,-.064-.1*u);sky();town();
   chamber(o,0);box(o,0,-6.29,-1.39,4.54,12,3.19,0x24204c);
   for(int a=1;a<6;a++)for(int j:{-1,1})box(o,.99*j,-1.67*a,.241,1.49,1.18,.094,0x67579d);
   box(o,0,-.285,.593,1.446,.664,.15,ink);label(o.move(0,-.285,.693),shot.sign,.103,amber);
   break;}
  case 2:{
   view({.39f-.61f*u,1.7f+.46f*u,3.996f-1.53f*u},{0,1.77f+.21f*u,0},1.1);sky();
   train(o,.34f);actor(o.move(0,.1,.148),1,.21-.31*k,.16*(1-k),.12,.1,.044,0,.21-k*.7);break;}
  case 3:case 14:case 23:{
   bool a=shot.scene==14;
   view({-.95f+1.28f*u,2.33f-.53f*u,2.71f-.42f*u},{0,1.79f,0},1.17,.071-.061*u);sky();
   if(a)cabin(2.3);else{town();box(o,0,.041,-1.3,9,.204,1,0x5c477d);for(int j:{-1,1})box(o,1.2*j,2,-1.524,.139,5,.24,0x5aa5ff,1);}
   actor(o,0,.12-.27*k,a?-.56f+.21f*k:-.11f-.1f*wave,.062f+.6f*k,.06f,.55f*k,0,shot.scene==23?-.68:.6+.4*k);
   break;}
  case 4:case 5:case 19:{
   bool last=shot.scene==19;
   F p=(last||shot.scene==5?max({hit(17.43),hit(17.63),hit(19.9),hit(69.92),hit(70.12),hit(71.22)}):0.f);
   if(style&&shot.scene==5)p=max(hit(shot.start+.43),hit(shot.start+.74));
   F lift=shot.scene==4?ease(dt*.89):last?ease(dt*.62):1;
   F y=last?1.694:1.946;
   view({1.55f-.668f*u,y+.324f-.229f*u,shot.scene==5?2.19f-.19f*u:3.71f-.97f*u},{.208f+.205f*lift,y-.123f, .514f},1.03,-.076+.067*u+p*.012);
   sky();train(o,.846f);actor(o.move(-.154,.1,.091),last?0:1,.158,-.07,1.247f*lift+.268*p,.14,.917f*lift-.636f*p,0,-.31);
   if(p>.04f)for(int j=0;j<8;j++){
    M r=o.move(.643,y,.977).rz(.7854*j);
    box(r,0,.31+.29*(1-p),0,.025*p,.175*p,.025,0xffedb5,1.1);
   }break;}
  case 6:{
   view({1.62f-1.3f*u,1.02f+.62f*u,4.25f-1.114f*u},{0,1.32f,-.216f},.91);sky();
   train(o,ease(u*2.1));box(o,0,-.049,2.52,4.8,.22,4.46,0x514b85);
   actor(o.move(-.16,.104,2.47-1.994*k).ry(3.21),0,.46*(1-u),-.18,0,.05,.16,sinf(12*u),0);break;}
  case 7:case 16:case 8:{
   bool point=shot.scene==8;
   view({.78f-1.667f*u,shot.scene==7?.543f+1.102f*u:1.91f+.25f*u,4.128f-.371f*u},{0,1.392f+(point?.799f*k:.13f*k),0},1.075,.031*sinf(t));sky();cabin();
   F arm=point?ease(2*u):0;
   actor(o.move(-.741,.021,.118).ry(.799),0,.359f*k,-.243f-.44f*arm,.236,.009,.22,0,.519);
   actor(o.move(.774,.021,-.228).ry(-.789+arm*.29),1,-.369f+.61f*arm,.19f-.629f*arm,2.507f*arm+.041f,.12,.17,0,shot.scene==7?-.478:.42);
   break;}
  case 9:case 10:{
   bool face=shot.scene==10;
   view({.42f-.7f*u,face?2.48f:1.162f+1.42f*u,face?3.13f-.397f*u:4.091f-.621f*u},{0,face?2.16f:2.537f,0},1.1f,face?0:.05f-.045f*u);
   sky();M board=o.move(0,2.319,-.28);
   box(board,0,0,-.432,9,7,.356,0x40386a);
   box(board,0,0,0,2.61,2.584,.532,ink);
   for(int a:{-1,1}){
    box(board,0,a*1.182,.271,2.464,.066,.094,red,1+.32*wave);
    box(board,1.185*a,0,.271,.036,2.35,.094,red,1);
    box(board,1.646*a,.4,.106,.129,6,.116,cyan,1);
   }
   label(board.move(0,.851,.35),shot.sign,min(.075f,.556f/shot.sign.size()),red);
   if(face)actor(o.move(0,-.033,.504).ry(.11*wave),0,.22f*(1-k),-.09,0,0,0,0,.71);
   else label(board.move(0,-.065,.36),"?",.189,0xffdf8f);
   box(board,0,-1.439,.876,3.6,.59,1.296,0x221f48);
   box(board,0,-1.176,.798,2.418,.077,1.469,red,1);
   break;}
  case 11:{
   view({1.732f-.73f*k,2.177f+.079f*u,3.071f-.861f*k},{.254f,1.749f,0},1.07,-.12f+.088f*u);
   sky();cabin(.48+1.58*k);actor(o,0,-.322+.866*k,-.029-.24*(1-k),.65,.114,.5,0,.548);break;}
  case 12:{
   view({1.291f-.744f*u,1.992f,4.52f+.22f*u},{0,1.532f,0},1.14,-.024f);sky();
   train(o,.34f);actor(o.move(-.111,.12,.003).ry(.063+.637*k),0,.12f+.081f*wave,-.07,.91+.527*k,.034,.17,0,.9);
   for(int j=0;j<=4;j++){F p=fmodf(u*2.79f+.2f*j,1);box(o,9*(p-.5),1.843,1.15,.269,8,.236,0x1e1a3e);}
   break;}
  case 13:case 15:case 20:{
   bool many=shot.scene==15,waiting=shot.scene==20;
   F z=many?11+11*u:waiting?9-4.89f*k:4.93f+6.164f*k;
   view({many?2.36f+7*u:waiting?-3.12f+2.87f*u:-1.372f+3.69f*k,2.741f-1.97f*u,z},{many?2.56f*k:0,1.649f,0},1.067f,.087f-.156f*u);sky();
   chamber(o,waiting?2:-1);
   if(many||waiting)for(int j=-4;j<=4;j++)for(int q=-5;q<=5;q++){
    if(!j&&!q)continue;
    F x=6.474f*j+.91f*sinf(t*.674+q),y=5.632f*q+.374f*sinf(t*1.47+j);
    F f=rnd(q+48*j+172);
    if(many||abs(j)<3)chamber(o.move(x,y,-4.42f-f*12.23f-(many?12*(1-k):0)).ry(f*.57f-.292f),abs(q+j)%3,true);
   }break;}
  case 17:case 18:{
   F l=shot.scene==17?ease(u*1.46):1;
   view({.537f-.871f*u,shot.scene==18?2.34f+.38f*u:2.47f-l*.14f,shot.scene==18?2.859f-.244f*u:3.234f-.345f*u},{0,2.041f-.422f*l,.67},1.015,-.054f+.104f*u);
   sky();cabin(1.9);actor(o,1,.047f,.094+.24*l,1.02f*l,.998f*l,.975f*l+.17f*d,0,.08+.29*l);
   break;}
  case 21:{
   view({-.31f+.594f*u,1.681f+.573f*k,3.197f-.857f*k},{0,1.844f,0},1.044f);
   sky();chamber(o,2);break;}
  case 24:{
   view({1.35f-2.27f*u,.841f+1.241f*u,3.98f-2.461f*k},{0,1.139f,-1.416f},1.06f,-.076f+.061f*u);
   sky();cabin(2.4);
   for(int a:{-1,1}){
    actor(o.move(a*1.52,0,-.806).ry(-a*.612),a>0?0:1,0,.12,.038,.06,.174);
   }
   box(o,0,.639,-1.807,1.893,.072,.804,0xf49054,1);
   box(o,0,1.948,-2.208,1.754,.949,.073,ink);
   label(o.move(0,1.948,-2.152),"01",.147,amber);
   break;}
  case 25:case 26:case 27:{
   bool two=shot.scene==25,speak=shot.scene==27;
   if(two)view({-.882f+1.7f*u,2.7f-.799f*k,4.416f-.2f*u},{0,1.534f,-.22f},.951f,-.032f);
   else view({.754f-1.11f*u,1.81f+.419f*k,3.04f-.481f*k},{.08f,1.71f,0},1.092,.038f);
   sky();town();box(o,0,-.13,0,20,.26,6,0x444079);
   box(o,0,.013,-1.81,30,.022,.28,amber,1);
   for(int j:{-1,1}){
    box(o,1.89*j,1.941,-1.74,.224,3.906,.296,0x27264b);
    box(o,1.77*j,1.941,-1.58,.065,3.906,.029,cyan,1);
   }
   if(two)actor(o.move(-.877,.026,.173).ry(.991),0,.113,-.06,.07,.18,.13,0,.541);
   actor(o.move(two?.877:0,.026,-.058).ry(two?-1.039:-.036),2,two?-.104f:.26f-.48f*k,speak?sinf(6.28*u)*.221f:.04f,speak?1.13f-.67f*k:.074f,.01,.17,0,speak?-.52f:.19f-.92f*k);
   break;}
  case 28:case 29:case 30:{
   bool end=shot.scene==30,close=shot.scene==29;
   view({close?.201f-.377f*u:-.922f+1.127f*u,close?2.379f:1.961f+.361f*u,close?2.983f-.381f*u:end?4.637f+.213f*u:7.016f-2.918f*k},{0,close?1.344f:1.522f,close?.541f:0},1.109f,close?.046f:.122f-.14f*u);sky();
   M pic=o.rz(.027);
   box(pic,0,1.83,-.984,11,8,.117,0x963c60);
   for(int i=1;i<=38;i++){
    box(pic.rz(.041*sinf(i)),5*(rnd(i)-.5),4.3*rnd(i+5),-.855,.078,.164,.035,i%2?amber:cyan,1);
   }
   for(int j:{-1,1}){
    box(pic,1.87*j,1.431,1.22,.184,3.677,.126,0xffdba5);
    box(pic,0,1.45+1.756*j,1.22,3.76,.216,.126,0xffdba5);
   }
   actor(pic.move(-.653,0,-.126).rz(-.061).ry(.18),0,.036,.07,.07,.08,.2,0,-.61);
   actor(pic.move(.676,0,-.192).rz(.063).ry(-.199),2,-.067,.042,.28,.04,.18,0,-.684);
   box(pic,0,.299,.614,3.81,.626,1.096,0xdf774e);
   box(pic,0,.679,.651,1.979,.137,1.033,0x8e416c);
   box(pic,0,.936,.629,1.632,.494,.931,0xf0ac86);
   box(pic,0,1.135,.632,1.674,.143,.967,0xffe6c1);
   for(int j=-4;j<=4;j++)box(pic,j*.171,1.077,1.12,.116,.156,.064,0xffe6c1);
   for(int j:{-1,1}){
    box(pic,j*.37,1.39,.704,.123,.381,.13,j<0?cyan:red,1);
    box(pic,j*.37+.018*wave,1.662,.704,.095,.154+d*.38,.076,amber,1.28);
   }
   break;}

  default:{
   view({.64f-.616f*u,2.4f,3.43f-.352f*u},{0,1.682f,0},1.07f);
   sky();cabin();actor(o,1,.28-.52*k,.295-.429*k,.079,.239,.279,0,-.49);break;}
 }
 glow();
}
int main(int argc,char** argv){
 if(argc<5)return 2;
 init(atoi(argv[1]));int fps=atoi(argv[2]);style=atoi(argv[3]);ifstream in(argv[4]);Shot s;
 while(in>>s.start>>s.scene>>s.sign)shots.push_back(s);
 if(shots.size()<2||fps<1||W<72||W>2160)return 3;
 int first=argc>5?atoi(argv[5]):0,n=argc>6?atoi(argv[6]):(int)round(shots.back().start*fps);
 for(int j=first;j<first+n;j++){
  frame((F)j/fps);if(fwrite(img.data(),1,img.size(),stdout)!=img.size())return 4;
 }
}


