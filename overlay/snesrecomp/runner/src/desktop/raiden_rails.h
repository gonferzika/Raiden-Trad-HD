#pragma once
// Original 16px station cells are anchors only. Material shading at 4x.
static unsigned rd_steel7(float u,int warm,int noise){
  float z=(u-31.5f)/32.f;
  float light=sqrtf(fmaxf(0,1-z*z));
  float spec=expf(-120*(z+.32f)*(z+.32f));
  float rim=expf(-280*(z-.81f)*(z-.81f));
  float band=expf(-35*(z+.52f)*(z+.52f));
  int v=18+light*(warm?145:83)-z*22+100*spec+44*rim+39*band+noise;
  int r=SDL_clamp(v+(warm?27:-22),0,255),g=SDL_clamp(v+(warm?16:0),0,255);
  int b=SDL_clamp(v+(warm?-5:27),0,255);
  return 0xff000000u|(r<<16)|(g<<8)|b;
}
static unsigned rd_joint7(int u,int v,int noise){
  if(v<3||v>60)return 0xff060c15;
  if(v<10||v>53){
    if(v>53)v=63-v;
    if(v==3||v==8)return 0xff090e1d;
    return rd_steel7(u,1,noise+(v==4?38:-34));
  }
  int f=(v-10)%9;
  return rd_steel7(u,0,noise+(f==1?42:f<1||f>6?-64:6-f*10));
}
static unsigned rd_pipe7(int kind,int x,int y){
  unsigned h=(x*71921u+y*319993u)*2654435761u;
  int grain=(int)((h^(h>>14))&7)-4;
  if(kind==0||kind==3||kind==5||kind==8){
    bool vertical=kind==0||kind==5;
    int u=vertical?x:y,v=vertical?y:x;
    if(kind==5||kind==8)return rd_joint7(u,v,grain);
    if(u<2||u>=62)return 0xff060f1a;
    if(u==4||u==52)return 0xff182334;
    if(u==5||u==53)return 0xff7996ae;
    return rd_steel7(u,0,grain);
  }
  if(kind==13){
    int t=y%32;
    if(t<4||t>=28)return 0;
    return rd_steel7((t-4)*63/23,0,grain-(x%12<3?54:5));
  }
  if(kind==20||kind==21||kind==68||kind==69||kind==70){
    // T branches point right, left, up or down. 68 connects all four sides.
    int dx=x-32,dy=y-32,rr=dx*dx+dy*dy;
    if(rr<30)return 0xff91ffff;
    if(rr<60)return 0xff1a92aa;
    if(rr<110)return 0xff091220;
    if(rr<630)return rd_steel7(y,0,grain+(rr>475?25:-22));
    int left=kind==20?64:x,right=kind==21?64:63-x;
    int top=kind==70?64:y,bottom=kind==69?64:63-y;
    int h=SDL_min(left,right),v=SDL_min(top,bottom);
    int depth=SDL_min(h,v),u=h<v?y:x;
    if(h==v||depth==6||depth==11)return 0xff081421;
    return rd_steel7(u,depth>6&&depth<11,grain-(depth>11?38:0));
  }
  if(kind==6){
    int u=x%32;
    if(u<5||u>26)return 0;
    if(u<8||u>23)return 0xff071122;
    return rd_steel7((u-8)*4,0,grain+(((u+y)%14<4)?-60:5));
  }
  if(kind>=14&&kind<=17){
    // Original map: 14/15 open downward, 16/17 upward. Odd IDs open left.
    int u=(kind&1)?x:63-x,v=kind>=16?y:63-y;
    float r=sqrtf(u*u+v*v);
    if(r>=64)return 0;
    if(r>=62||r<2)return 0xff030b15;
    float arc=atan2f(v,u)*40;
    return rd_joint7((int)r,(int)arc,grain);
  }
  int u=x+(kind%2==0&&kind<=12?64:kind>12&&(kind&1)?64:0);
  int v=y;
  if(kind==1||kind==2||kind==11||kind==12){
    if(u<4||u>=124)return 0xff071221;
    int side=u<64?u:127-u;
    if(kind==11||kind==12){
      if(y>18&&y<45){
        if(side>50&&y>25&&y<38)return 0xff52ebbb;
        return rd_joint7(16+y/2,u%64,grain);
      }
      if(y==17||y==45)return 0xff0b1120;
    }
    if(side<13)return rd_steel7(u/2,0,grain-38);
    if(side==16||side==27||side==28)return 0xff302e29;
    if(side==17||side==29)return 0xffe3dbc6;
    if(y<2||y==62)return rd_steel7(u/2,1,grain-66);
    if(y==2)return rd_steel7(u/2,1,grain+42);
    int dx=side-22,dy=(y%32)-16;
    if(dx*dx+dy*dy<10)return dy<0?0xff1d1e20:0xffa5b5ba;
    return rd_steel7(u/2,1,grain);
  }
  if(kind==24||kind==25||kind==34||kind==35)v+=64;
  if(kind==48||kind==49)v%=64;
  int side=u<64?u:127-u;
  if(v<4||v>=124)return 0xff050b17;
  if(side<11)return rd_joint7(v%64,u%64,grain);
  if(side<42){
    if(side<16||side>36)return 0xff0a1621;
    if(v%32<7)return 0xff27394a;
    if(side>20&&side<32&&(v%32)>11&&(v%32)<28)return 0xff36df99;
    return rd_steel7((side-16)*3,0,grain-30);
  }
  return rd_steel7((side-42)*2,1,grain-(v%32<4?82:0));
}
static void rd_install_rails7(SDL_Surface *s){
  SDL_Surface *raw=SDL_LoadPNG("pack/estrutura7.png");
  if(!raw)return;
  SDL_Surface *map=SDL_ConvertSurface(raw,SDL_PIXELFORMAT_ARGB8888);
  SDL_DestroySurface(raw);
  if(!map||map->w!=352||map->h!=4352){if(map)SDL_DestroySurface(map);return;}
  static const int refs[][3]={
    {0,288,3504},{1,208,3792},{2,224,3792},{3,176,3760},{5,288,3440},
    {6,208,1024},{8,192,3760},{11,208,3760},{12,224,3760},
    {14,192,2944},{15,144,2944},{16,48,3520},{17,288,3520},
    {20,48,3376},{21,288,3376},{22,240,3024},{23,256,3024},{24,240,3040},{25,256,3040},
    {32,208,3680},{33,224,3680},{34,208,3696},{35,224,3696},
    {48,208,3888},{49,224,3888},{68,192,1568},
    {13,288,3072},{69,272,1856},{70,288,1936}
  };
  uint32_t tile[64][64];
  uint32_t branch[64][64];
  for(int j=0;j<64;j++)for(int i=0;i<64;i++)branch[j][i]=rd_pipe7(21,i,j);
  for(unsigned k=0;k<sizeof refs/sizeof refs[0];k++){
    for(int j=0;j<64;j++)for(int i=0;i<64;i++)tile[j][i]=rd_pipe7(refs[k][0],i,j);
    const char *base=(const char*)map->pixels+map->pitch*refs[k][2]+4*refs[k][1];
    for(int y=0;y<map->h;y+=16)for(int x=0;x<map->w;x+=16){
      const char *pos=(const char*)map->pixels+y*map->pitch+4*x;
      int j=0;
      while(j<16&&!memcmp(base+j*map->pitch,pos+j*map->pitch,64))j++;
      if(j!=16)continue;
      // The right riser reuses a straight tile where a horizontal run ends.
      bool tee=refs[k][0]==0&&x==320&&y==1856;
      for(j=0;j<64;j++)memcpy((char*)s->pixels+(y*4+j)*s->pitch+x*16,tee?branch[j]:tile[j],256);
    }
  }
  SDL_DestroySurface(map);
}
