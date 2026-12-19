#pragma once
// Raiden Trad USA. Resolve 8-bit scroll wrap with the game's 16-bit camera.
// Always take the low byte from the PPU; RAM may already be one tick ahead.
static int rd_world_y(Ppu *p,int layer,int y){
  int a=layer?0x1d:0x17;
  int ram=(int16_t)(g_ram[a]|g_ram[a+1]<<8)+256;
  // The stage 7 camera crosses the signed 16-bit boundary on both maps.
  if((g_ram[0x1c7f]>=6&&g_ram[0x1c7f]<=8)&&ram>0)ram-=65536;
  return y+ram+(int8_t)(p->vScroll[layer]-ram);
}
typedef struct {
  SDL_Surface *image;
  int left,top,w,h;
  uint64_t hits;
} RdWorld;
static RdWorld rd_sea,rd_deck,rd_land[6],rd_city[10],rd_road[2];
static RdWorld rd_port[10],rd_flagship[2];
static RdWorld rd_ruins[10];
static RdWorld rd_airbase[10],rd_orbit[3];
static uint64_t rd_stars,rd_return8,rd_sky8;
static RdWorld rd_lunar[9];
static uint8_t rd_ripple[256];
static void rd_world_load(RdWorld *m,const char *file,int left,int top,int w,int h){
  SDL_Surface *src=SDL_LoadPNG(file);
  if(!src)return;
  SDL_Surface *dst=SDL_CreateSurface(4*w,4*h,SDL_PIXELFORMAT_ARGB8888);
  SDL_SetSurfaceBlendMode(src,SDL_BLENDMODE_NONE);
  if(dst&&SDL_BlitSurfaceScaled(src,NULL,dst,NULL,SDL_SCALEMODE_LINEAR))
    *m=(RdWorld){dst,left,top,w,h,0};
  else SDL_DestroySurface(dst);
  SDL_DestroySurface(src);
}
static inline uint32_t rd_mix_world(uint32_t a,uint32_t b,unsigned k);
#include "raiden_station.h"
static void rd_world_init(void){
  rd_station_init();
  for(int i=0;i<9;i++){
    char path[48];snprintf(path,sizeof path,"pack/lua8_%d.png",i);
    rd_world_load(rd_lunar+i,path,0,-36352-512*i,352,544);
  }
  for(int i=0;i<256;i++)rd_ripple[i]=(uint8_t)(127+126*sinf(i*.024543693f));
  rd_world_load(rd_orbit,"pack/oceano6.png",0,0,352,544);
  rd_world_load(rd_orbit+1,"pack/conves6.png",64,-24992-1792,256,669);
  rd_world_load(rd_orbit+2,"pack/orbita6.png",0,0,352,544);
  rd_world_load(&rd_sea,"pack/mar.png",0,-256,352,512);
  rd_world_load(&rd_deck,"pack/conves.png",80,-256,224,506);
  rd_world_load(&rd_road[0],"pack/via10.png",0,-6144,352,704);
  rd_world_load(&rd_road[1],"pack/via3.png",0,-9728,352,704);
  for(int i=0;i<6;i++){
    char name[40];
    snprintf(name,sizeof name,"pack/p%d.png",i+1);
    int h=i==5?528:544;
    rd_world_load(&rd_land[i],name,0,-240-512*i-h,352,h);
  }
  for(int i=0;i<10;i++){
    char name[40];
    snprintf(name,sizeof name,"pack/cidade%d.png",i+1);
    int h=i==9?528:544;
    rd_world_load(&rd_city[i],name,0,-3312-512*i-h,352,h);
    snprintf(name,sizeof name,"pack/porto%d.png",i+1);
    rd_world_load(&rd_port[i],name,0,-8432-512*i-h,352,h);
    snprintf(name,sizeof name,"pack/ruinas%d.png",i+1);
    rd_world_load(&rd_ruins[i],name,0,-13552-512*i-h,352,h);
    snprintf(name,sizeof name,"pack/base5_%d.png",i+1);
    rd_world_load(&rd_airbase[i],name,0,-18672-512*i-h,352,h);
  }
  rd_world_load(&rd_flagship[0],"pack/chefe31900.png",120,-14816,120,160);
  rd_world_load(&rd_flagship[1],"pack/chefe32200.png",120,-14816,120,134);
}
// Animate only water highlights. Non-blue pixels keep the authored coast and rocks.
static inline uint32_t rd_glint(uint32_t c,int x,int y){
  int red=c>>16&255,green=c>>8&255,blue=c&255;
  if(blue<red+30||blue<green-18||green<60)return c;
  int t=g_ram[0xae];
  int wave=rd_ripple[(x+3*y+t*2)&255]+rd_ripple[(x*2-y*5-t*3)&255];
  if(wave<394)return c;
  int gain=(wave-394)*(green-50)/256;
  return rd_mix_world(c,0xb5ffff,gain);
}
static inline uint32_t rd_mix_world(uint32_t a,uint32_t b,unsigned k){
  uint32_t mask=0xff00ff;
  return 0xff000000|((((a&mask)*(256-k)+(b&mask)*k)>>8)&mask)|
    ((((a&0xff00)*(256-k)+(b&0xff00)*k)>>8)&0xff00);
}
static inline uint32_t *rd_world_at(RdWorld *m,int x,int y){
  x-=m->left;y-=m->top;
  if(!m->image||(unsigned)x>=m->w||(unsigned)y>=m->h)return NULL;
  return (uint32_t*)((char*)m->image->pixels+4*y*m->image->pitch)+4*x;
}
#include "raiden_orbit.h"
static inline bool rd_world_pixel(Ppu *p,int x,int y0,int y1,uint32_t *dst){
  if(y0<-23808)return rd_orbit_pixel(p,x,y0,y1,dst);
  if(y0<-240){
    bool city=y0<-3328;
    bool port=y0<-8448;
    bool ruins=y0<-13568;
    bool airbase=y0<-18688;
    int index=((airbase?-18673:ruins?-13553:port?-8433:city?-3313:-241)-y0)/512;
    if(index>(city?9:5))index=city?9:5;
    RdWorld *m=airbase?&rd_airbase[index]:ruins?&rd_ruins[index]:port?&rd_port[index]:city?&rd_city[index]:&rd_land[index];
    int sx=x+p->hScroll[0];
    uint32_t *a=rd_world_at(m,sx,y0);
    if(!a)return false;
    RdWorld *other=index?m-1:&rd_sea;
    uint32_t *b=city&&!index?NULL:rd_world_at(other,sx,y0);
    RdWorld *road=&rd_road[y1<-8000];
    if(port&&!ruins&&y1>=-14816&&y1<-14656){
      // The game changes the BG2 hull tiles when it ejects the armored deck.
      // Test two rows so the upper half survives streaming off the bottom.
      const uint16_t *map=PpuRenderVram(p)+PPU_bgTilemapAdr(p,1);
      bool open=(map[13*32+21]&1023)==0x32b||(map[15*32+21]&1023)==0x327;
      if(y1<-14816+72 && (map[13*32+21]&1023)==0x203 && y0<-13056)open=true;
      road=&rd_flagship[open];
    }
    uint32_t *span_px=city?rd_world_at(road,x+p->hScroll[1],y1):NULL;
    if(span_px)road->hits++;
    int span=index?32:16;
    m->hits++;
    for(int j=0;j<4;j++){
      bool river=airbase?(index==9||index==4):ruins?(index==2||index==3||index==6||index==9):port||(city?(index!=2&&index!=6):(index==0||index==2));
      if(!river&&!b&&!span_px&&PPU_brightness(p)==15)memcpy(dst,a,16);
      else for(int i=0;i<4;i++){
        uint32_t c=a[i];
        if(b){
          int k=((y0-other->top)*4+j)*64/span;
          c=rd_mix_world(c,b[i],k);
        }
        if(river)c=rd_glint(c,sx*4+i,y0*4+j);
        if(span_px){
          uint32_t r=span_px[i];
          if(r>>24)c=(r>>24)==255?r:rd_mix_world(c,r,r>>24);
        }
        dst[i]=PPU_brightness(p)==15?c:rd_mix_world(0,c,PPU_brightness(p)*256/15);
      }
      dst+=1024;
      a+=m->image->pitch/4;
      if(b)b+=other->image->pitch/4;
      if(span_px)span_px+=road->image->pitch/4;
    }
    return true;
  }
  uint32_t *water=rd_world_at(&rd_sea,x+p->hScroll[0],y0);
  if(!water)return false;
  uint32_t *deck=rd_world_at(&rd_deck,x+p->hScroll[1],y1);
  int bright=PPU_brightness(p);
  rd_sea.hits++;
  if(deck&&deck[0]>>24)rd_deck.hits++;
  for(int j=0;j<4;j++){
    for(int i=0;i<4;i++){
      uint32_t c=rd_glint(water[i],(x+p->hScroll[0])*4+i,y0*4+j);
      if(deck){
        unsigned a=deck[i]>>24;
        if(a)c=a==255?deck[i]:rd_mix_world(c,deck[i],a);
      }
      dst[i]=bright==15?c:rd_mix_world(0,c,bright*256/15);
    }
    dst+=1024;
    water+=rd_sea.image->pitch/4;
    if(deck)deck+=rd_deck.image->pitch/4;
  }
  return true;
}
