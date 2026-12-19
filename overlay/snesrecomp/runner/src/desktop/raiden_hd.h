/* Mode 1 PNG replacements. PPU decides coverage, layer, windows and OBJ winner.
 * The optional presentation surface holds only changed subpixels. */
#if SNESRECOMP_SDL3 && SDL_VERSION_ATLEAST(3,4,0)
#include "../snes/rd_scan.h"
#if defined(__GNUC__) && !defined(__clang__)
#pragma GCC push_options
#pragma GCC optimize ("O3")
#endif
#include <inttypes.h>
#include "raiden_wave.h"
#include "raiden_world.h"
static bool rd_def,rd_duo;
#include "raiden_hud.h"
typedef struct {
  char key[17];
  SDL_Surface *png;
  uint8_t *index;
  unsigned long long hits;
  int group;
  bool opaque;
} RdArt;
typedef struct {
  char key[16];
  uint8_t kind,x,y,flip;
  uint16_t palette[16];
  uint8_t raw[128];
} RdRecord;
_Static_assert(sizeof(RdRecord)==180,"RDHD0001");
typedef struct RdBinding {
  RdRecord rec;
  RdArt *art;
  struct RdBinding *next;
} RdBinding;
typedef struct {RdBinding *bind; int u,v,flip,pal;} RdPoint;
static RdBinding *rd_table[4096];
static RdArt *rd_art;
static int rd_count;
static uint32_t rd_screen[1024*896],rd_overlay[1024*896];
static bool rd_any,rd_used[224];
#include "raiden_front.h"
static uint64_t rd_stats[5];
// Optional per-frame audit of winning OAM slots. Includes the raw planes so
// streamed replacements at the same tile address remain distinguishable.
static FILE *rd_trace;
static uint32_t rd_frame,rd_seen[128];
#include "raiden_monitor.h"
static void rd_trace_slot(Ppu *p,RdObj o,int covered){
  unsigned s=o.slot;
  if(rd_seen[s]==rd_frame)return;
  rd_seen[s]=rd_frame;
  if(rd_log)rd_total++;
  if(!rd_trace&&covered)return;
  unsigned a=p->oam[s*2+1],t=a&255;
  int base=a&256?PPU_objTileAdr2(p):PPU_objTileAdr1(p);
  const uint16_t *v=PpuRenderVram(p);
  uint16_t header[6]={s,a,p->oam[s*2],o.size,covered,g_ram[0x1c7f]};
  uint16_t raw[64]={0};
  for(int j=0;j<o.size/8&&j<2;j++)for(int i=0;i<o.size/8&&i<2;i++){
    unsigned idx=((t+16*j)&240)|((t+i)&15);
    memcpy(raw+16*(j*2+i),v+((base+16*idx)&32767),32);
  }
  if(rd_log&&!covered){
    unsigned high=(p->highOam[s>>2]>>((s&3)*2))&1;
    rd_monitor_hit(header[5]+1,s,a,header[2]|(high<<16),o.size,p->cgram+128+((a>>9)&7)*16,raw);
  }
  if(!rd_trace)return;
  fwrite(&rd_frame,4,1,rd_trace);fwrite(header,2,6,rd_trace);
  fwrite(p->cgram+128+((a>>9)&7)*16,2,16,rd_trace);
  fwrite(raw,2,64,rd_trace);
}
static int rd_size(int k){return k==2?16:k==4||k==8?32:128;}
static unsigned rd_hash(const void *data){
  uint32_t a,b,c,d;
  const uint8_t *p=data;
  memcpy(&a,p,4);memcpy(&b,p+4,4);memcpy(&c,p+8,4);memcpy(&d,p+12,4);
  return ((a^b*31u^c*73u^d*129u)*2654435761u)>>20;
}
static int rd_expand(int n){return n*8+n/4;}
static int rd_ch(uint16_t c,int k){return rd_expand((c>>(k*5))&31);}
static uint32_t rd_tex(SDL_Surface *s,int x,int y){
  return ((uint32_t*)((char*)s->pixels+y*s->pitch))[x];
}
#include "raiden_units.h"
static int rd_dist(uint32_t rgb,uint16_t c){
  int r=((rgb>>16)&255)-rd_ch(c,0),g=((rgb>>8)&255)-rd_ch(c,1),b=(rgb&255)-rd_ch(c,2);
  return r*r+g*g+b*b;
}
static void rd_report(void){
  rd_monitor_flush(true);
  fprintf(stderr,"[F05] duplicate_hulls=%u\n",rd_multiple_hulls);
  for(int i=0;i<10;i++)fprintf(stderr,"[F05] base%d=%llu\n",i+1,(unsigned long long)rd_airbase[i].hits);
  for(int i=0;i<3;i++)fprintf(stderr,"[F06] layer%d=%llu\n",i,(unsigned long long)rd_orbit[i].hits);
  fprintf(stderr,"[F06] stars=%llu\n",(unsigned long long)rd_stars);
  fprintf(stderr,"[F07] layer0=%llu\n[F07] layer1=%llu\n[F07] layer2=%llu\n[F07] stars=%llu\n",
    (unsigned long long)rd_space7,(unsigned long long)rd_station.hits,
    (unsigned long long)rd_fortress.hits,(unsigned long long)rd_stars7);
  for(int i=0;i<9;i++)fprintf(stderr,"[F08] layer%d=%llu\n",i,(unsigned long long)rd_lunar[i].hits);
  fprintf(stderr,"[F08] return=%llu\n[F08] sky=%llu\n",(unsigned long long)rd_return8,(unsigned long long)rd_sky8);
  for(int i=1;i<=NOZZLE8;i++)fprintf(stderr,"[UNIT] %d=%llu\n",i,(unsigned long long)rd_units[i]);
  if(rd_trace)fclose(rd_trace);
  for(int i=0;i<6;i++)fprintf(stderr,"[F01] p%d=%llu\n",i+1,(unsigned long long)rd_land[i].hits);
  for(int i=0;i<10;i++)fprintf(stderr,"[F02] cidade%d=%llu\n",i+1,(unsigned long long)rd_city[i].hits);
  for(int i=0;i<2;i++)fprintf(stderr,"[F02] via%d=%llu\n",i?3:10,(unsigned long long)rd_road[i].hits);
  for(int i=0;i<10;i++)fprintf(stderr,"[F03] porto%d=%llu\n",i+1,(unsigned long long)rd_port[i].hits);
  for(int i=0;i<2;i++)fprintf(stderr,"[F03] chefe%d=%llu\n",i,(unsigned long long)rd_flagship[i].hits);
  fprintf(stderr,"[F01] mar=%llu conves=%llu\n",(unsigned long long)rd_sea.hits,(unsigned long long)rd_deck.hits);
  for(int i=0;i<rd_count;i++)
    fprintf(stderr,"[RD-PPU] %s pixels=%llu\n",rd_art[i].key,rd_art[i].hits);
  fprintf(stderr,"[RD-PPU] BG=%llu OBJ=%llu H=%llu V=%llu palette=%llu\n",
    (unsigned long long)rd_stats[0],(unsigned long long)rd_stats[1],
    (unsigned long long)rd_stats[2],(unsigned long long)rd_stats[3],(unsigned long long)rd_stats[4]);
}
static void rd_bind(RdArt *art,const RdRecord *r){
  int size=r->kind<=4?8:r->kind;
  if(art->png->w!=size*4||art->png->h!=size*4||r->flip>3||
     r->x+(size==32?16:size)>size||r->y+(size==32?16:size)>size)return;
  if(!art->index){
    art->index=malloc(size*size*16);
    if(!art->index)return;
    art->opaque=true;
    for(int y=0;y<size*4;y++)for(int x=0;x<size*4;x++){
      uint32_t c=rd_tex(art->png,x,y);
      if((c>>24)!=255)art->opaque=false;
      int best=1;
      for(int i=2;i<(r->kind==2?4:16);i++)
        if(rd_dist(c,r->palette[i])<rd_dist(c,r->palette[best]))best=i;
      art->index[y*size*4+x]=best;
    }
  }
  unsigned h=rd_hash(r->raw);
  RdBinding *b=malloc(sizeof *b);
  if(!b)return;
  b->rec=*r;b->art=art;b->next=rd_table[h];rd_table[h]=b;
}
static RdBinding *rd_find(const uint16_t *raw,int kind,const uint16_t *colors){
  RdBinding *first=NULL;
  for(RdBinding *b=rd_table[rd_hash(raw)];b;b=b->next){
    if((b->rec.kind==kind||(kind==16&&b->rec.kind==32))&&
        !memcmp(raw,b->rec.raw,rd_size(kind))){
      if(!memcmp(colors+1,b->rec.palette+1,kind==2?6:30))return b;
      if(!first)first=b;
    }
  }
  return first;
}
static RdBinding *rd_obj(Ppu *p,int slot,int size){
  if(size!=8&&size!=16)return NULL;
  const uint16_t *v=PpuRenderVram(p);
  unsigned word=p->oam[2*slot+1],t=word&255;
  int base=word&256?PPU_objTileAdr2(p):PPU_objTileAdr1(p);
  const uint16_t *first=v+((base+t*16)&32767);
  if(!rd_table[rd_hash(first)])return NULL;
  uint16_t raw[64];
  for(int j=0;j<size/8;j++)for(int i=0;i<size/8;i++){
    unsigned idx=((t+16*j)&240)|((t+i)&15);
    memcpy(raw+16*(j*2+i),v+((base+16*idx)&32767),32);
  }
  return rd_find(raw,size,p->cgram+128+((word>>9)&7)*16);
}
typedef struct {int tx;RdBinding *b;unsigned attr;} RdCache;
static RdPoint rd_point(Ppu *p,unsigned y,int x,int pixel,const RdObj *obj,RdCache *cache){
  int layer=(pixel>>8)&15;
  RdPoint pt={0};
  if(layer==4||layer==6){
    RdObj o=obj[x];int slot=o.slot;
    RdCache *c=cache+3;
    if(c->tx!=slot){c->tx=slot;c->b=rd_obj(p,slot,o.size);}
    if(!(pt.bind=c->b))return pt;
    RdRecord *r=&pt.bind->rec;
    pt.u=r->x+((r->flip&1)?o.size-1-o.u:o.u);
    pt.v=r->y+((r->flip&2)?o.size-1-o.v:o.v);
    pt.flip=(p->oam[2*slot+1]>>14)^r->flip;
    pt.pal=pixel&240;
  }else if(layer<=2&&!PPU_bigTiles(p,layer)&&
           !(PPU_mosaicEnabled(p,layer)&&PPU_mosaicSize(p)>1)){
    unsigned sx=x+p->hScroll[layer],sy=y+p->vScroll[layer];
    int tx=sx>>3,ty=sy>>3,kind=layer==2?2:4;
    RdCache *c=cache+layer;
    pt.pal=pixel&(kind==2?252:240);
    if(c->tx!=tx){
      int map=PPU_bgTilemapAdr(p,layer)+32*(ty&31)+(tx&31);
      if((tx&32)&&PPU_bgTilemapWider(p,layer))map+=1024;
      if((ty&32)&&PPU_bgTilemapHigher(p,layer))map+=PPU_bgTilemapWider(p,layer)?2048:1024;
      const uint16_t *v=PpuRenderVram(p);
      c->tx=tx;c->attr=v[map&32767];
      int addr=PPU_bgTileAdr(p,layer)+(c->attr&1023)*kind*4;
      c->b=rd_find(v+(addr&32767),kind,p->cgram+pt.pal);
    }
    pt.bind=c->b;pt.flip=c->attr>>14;
    pt.u=(sx&7)^((pt.flip&1)?7:0);pt.v=(sy&7)^((pt.flip&2)?7:0);
  }
  return pt;
}
/* Retain custom RGB detail as a residual relative to a live CGRAM entry. */
static uint32_t rd_sample(Ppu *p,RdPoint pt,int dx,int dy,uint16_t native){
  uint32_t base=(rd_ch(native,0)<<16)|(rd_ch(native,1)<<8)|rd_ch(native,2);
  if(!pt.bind)return base;
  RdArt *a=pt.bind->art;
  int u=4*pt.u+((pt.flip&1)?3-dx:dx),v=4*pt.v+((pt.flip&2)?3-dy:dy);
  uint32_t c=rd_tex(a->png,u,v),alpha=c>>24;
  // Hull coverage is applied after colour math against the HD terrain.
  if(pt.bind->rec.kind==32)alpha=255;
  if(!alpha)return base;
  // Tint the painted hull in its own colour space, preserving silver panels.
  if(rd_duo&&pt.pal==144&&pt.bind->rec.kind==32&&
     (p->cgram[pt.pal+8]>>10)>24){
    int r=c>>16&255,g=c>>8&255,b=c&255;
    if(r>b+12&&r>g+12){
      g+=(r-g)*2/5;
      c=(b<<16)|(g<<8)|r;
    }
    return rd_mix_world(base,c,alpha)&0xffffff;
  }
  int id=a->index[v*a->png->w+u];
  uint16_t old=pt.bind->rec.palette[id],live=p->cgram[pt.pal+id];
  uint32_t rgb=0;
  for(int k=0;k<3;k++){
    int shift=16-8*k;
    int t=(int)((c>>shift)&255)+rd_ch(live,k)-rd_ch(old,k);
    t=t<0?0:t>255?255:t;
    rgb|=((t*alpha+((base>>shift)&255)*(255-alpha)+127)/255)<<shift;
  }
  return rgb;
}
static uint32_t rd_clean[224][256];
static void rd_line(Ppu *p,unsigned y,const RdObj *obj,int left,int right,bool clip,unsigned math,bool sub){
  if(y<1||y>224)return;
  uint32_t *row=rd_overlay+(y-1)*4096;
  if(!obj){
    if(y==1){
      if(rd_log)rd_monitor_flush(false);
      rd_lang_frame=0;rd_page=0;rd_duo=false;rd_frame++;rd_any=false;rd_wave_pixels=0;memset(rd_hud,0,sizeof rd_hud);
      rd_draw_count=0;memset(rd_slot_state,0,sizeof rd_slot_state);memset(rd_fore,255,sizeof rd_fore);
    }
    memset(rd_pilot[y-1],0,sizeof rd_pilot[0]);
    if(rd_classic)memset(rd_clean[y-1],0,sizeof rd_clean[0]);
    rd_used[y-1]=false;return;
  }
  if(PPU_mode(p)!=1||!PPU_brightness(p)||p->extraObjectCount)return;
  if(rd_def&&!rd_duo&&g_ram[0x1c80]==0&&PPU_bgTilemapAdr(p,2)==0x4c00){
    const uint16_t *v=PpuRenderVram(p)+0x4c00;
    rd_duo=v[26*32+27]==0x210b&&v[26*32+28]==0x212e&&v[2*32+28]==0x212e;
  }
  if(y==110&&rd_def&&PPU_bgTilemapAdr(p,2)==0x4c00){
    rd_front_scan(p);rd_scroll3=p->vScroll[2];rd_lang_frame=1;
  }
  uint32_t score=rd_score_mask(p,y);
  if(rd_classic){
    if(score&&clip)for(int x=left;x<right;x++){
      if(((p->bgBuffers[0].data[x+kPpuLineBorder]>>8)&15)!=2||
         !(score&(1u<<(((x+p->hScroll[2])&255)/8))))continue;
      uint16_t c=p->cgram[rd_under[0][x]&255];
      rd_clean[y-1][x]=0xff000000u|rd_sample(p,(RdPoint){0},0,0,c);
    }
    return;
  }
  RdCache cache[8];
  int world0=rd_world_y(p,0,y),world1=rd_world_y(p,1,y);
  bool stage1=clip&&g_ram[0x1c7f]<=1&&(g_ram[0x1c80]==1||rd_duo)&&world0>=-3328&&world0<256;
  bool stage2=clip&&g_ram[0x1c7f]>=1&&g_ram[0x1c7f]<=2&&(g_ram[0x1c80]==1||rd_duo)&&world0<-3328&&world0>=-8448;
  bool stage3=clip&&g_ram[0x1c7f]>=2&&g_ram[0x1c7f]<=3&&(g_ram[0x1c80]==1||rd_duo)&&world0<-8448&&world0>=-13568;
  bool stage4=clip&&g_ram[0x1c7f]>=3&&g_ram[0x1c7f]<=4&&(g_ram[0x1c80]==1||rd_duo)&&world0<-13568&&world0>=-18688;
  bool stage5=clip&&g_ram[0x1c7f]>=4&&g_ram[0x1c7f]<=5&&(g_ram[0x1c80]==1||rd_duo)&&world0<-18688&&world0>=-23808;
  bool stage6=clip&&g_ram[0x1c7f]>=5&&g_ram[0x1c7f]<=6&&(g_ram[0x1c80]==1||rd_duo)&&world0<-23808&&world0>=-30464;
  bool stage7=clip&&g_ram[0x1c7f]>=6&&g_ram[0x1c7f]<=7&&(g_ram[0x1c80]==1||rd_duo)&&world0<-30464&&world0>=-35328;
  bool stage8=clip&&(g_ram[0x1c7f]==7||g_ram[0x1c7f]==8)&&(g_ram[0x1c80]==1||rd_duo)&&world0<-35328&&world0>=-41216;
  bool mapped=stage1||stage2||stage3||stage4||stage5||stage6||stage7||stage8;
  for(int i=0;i<8;i++)cache[i].tx=-1;
  for(int x=left;x<right;x++){
    int col=x+kPpuLineBorder;
    int pix=p->bgBuffers[0].data[col],layer=(pix>>8)&15;
    bool blend=(math&(1u<<layer))!=0;
    int second=sub?p->bgBuffers[1].data[col]:0;
    bool useSub=blend&&sub&&(second&255);
    RdPoint m={0},s={0};
    if(clip&&(!mapped||layer>=2||blend))m=rd_point(p,y,x,pix,obj,cache);
    // Restore the layer behind the original BG3 spiral before drawing the new ring.
    bool wave=m.bind && m.bind->rec.kind==2 && m.pal==4 && rd_wave_enabled;
    bool letter=clip&&layer==2&&(g_ram[0x1c80]==1||rd_duo)&&g_ram[0x1c7f]<=8&&cache[2].tx>=0&&
      rd_hud_record(x,y,x+p->hScroll[2],y+p->vScroll[2],cache[2].attr,PPU_brightness(p));
    if(letter&&score){
      int u=((x+p->hScroll[2])&255)/8;
      if(score&(1u<<u))rd_hud[((y+p->vScroll[2])&255)/8][u].light=0;
    }
    bool restore=wave||letter;
    if(wave){
      if(++rd_wave_pixels==129)rd_wave_tick(rd_frame);
      m.bind->art->hits++;
    }
    if(restore){
      pix=rd_under[0][x];
      m=rd_point(p,y,x,pix,obj,cache);
      blend=(math&(1u<<((pix>>8)&15)))!=0;
      useSub=blend&&sub&&(second&255);
    }
    if(useSub)s=rd_point(p,y,x,second,obj,cache+4);
    int visible=(pix>>8)&15;
    bool pad=false;
    if(stage1 && (visible==4||visible==6) && world0>=-2710 && world0<-2600){
      unsigned word=p->oam[2*obj[x].slot+1],tile=word&511;
      pad=((word>>9)&7)==6 && tile>=420 && tile<=426;
    }
    bool unit=false;
    if(mapped && !m.bind&&!pad&&(visible==4||visible==6)){
      int *state=&rd_slot_state[obj[x].slot];
        if(!*state)*state=rd_unit_register(p,obj[x],x,y,stage2||stage3||stage4||stage5||stage6||stage7||stage8)?1:-1;
      unit=*state>0;
    }
    if((visible==4||visible==6)&&!unit&&!pad)rd_fore[y-1][x]=obj[x].slot;
    bool world=mapped&&!blend&&(visible<2||pad||unit||((stage6||stage7||stage8)&&visible==5));
    if((rd_trace||rd_log)&&clip&&(visible==4||visible==6)&&(g_ram[0x1c80]==1||rd_duo))
      rd_trace_slot(p,obj[x],pad?2:unit?3:m.bind!=NULL);
    if(!m.bind&&!s.bind&&!restore&&!world)continue;
    if(!rd_used[y-1]){
      memset(row,0,4096*sizeof(*row));
      rd_used[y-1]=rd_any=true;
    }
    bool hull=mapped&&m.bind&&m.bind->rec.kind==32&&!m.bind->art->opaque;
    bool terrain=(world||hull)&&rd_world_pixel(p,x,world0,world1,row+4*x);
    if(terrain){
      // Crossfade the overlapping strip of sand in both HD maps.
      if((stage1&&world0<-3312&&g_ram[0x1c7f]==1)||(stage3&&world0<-13552&&g_ram[0x1c7f]==3)||
         (stage4&&world0<-18672&&g_ram[0x1c7f]==4)){
        RdWorld *next=stage1?rd_city:stage3?rd_ruins:rd_airbase;
        uint32_t *city=rd_world_at(next,x+p->hScroll[0],world0);
        if(city)for(int j=0;j<4;j++,city+=next->image->pitch/4)
          for(int i=0;i<4;i++){
            uint32_t *c=row+4*x+j*1024+i;
            *c=rd_mix_world(rd_mix_world(0,city[i],PPU_brightness(p)*256/15),*c,16*(world0+(stage1?3328:stage3?13568:18688))+4*j);
          }
      }
      if(!hull)continue;
    }
    if(!m.bind&&!s.bind&&!restore)continue;
    RdPoint hit=m.bind?m:s;
    if(hit.bind){
      if(hit.bind->rec.kind==32)rd_pilot[y-1][x]=true;
      hit.bind->art->hits++;
      rd_stats[hit.bind->rec.kind>4]++;
      if(hit.flip&1)rd_stats[2]++;
      if(hit.flip&2)rd_stats[3]++;
      bool recolor=memcmp(p->cgram+hit.pal+1,hit.bind->rec.palette+1,hit.bind->rec.kind==2?6:30)!=0;
      if(recolor)rd_stats[4]++;
      if(!recolor&&!blend&&m.bind&&!m.flip&&PPU_brightness(p)==15&&m.bind->art->opaque){
        SDL_Surface *surface=m.bind->art->png;
        const char *src=(const char*)surface->pixels+4*m.v*surface->pitch+16*m.u;
        for(int j=0;j<4;j++)memcpy(row+j*1024+4*x,src+j*surface->pitch,16);
        continue;
      }
    }
    uint16_t mainColor=clip?p->cgram[pix&255]:0;
    uint16_t subColor=useSub?p->cgram[second&255]:p->fixedColor;
    bool half=blend&&clip&&PPU_halfColor(p)&&(!PPU_addSubscreen(p)||useSub);
    for(int j=0;j<4;j++)for(int i=0;i<4;i++){
      uint32_t a=rd_sample(p,m,i,j,mainColor);
      uint32_t b=blend?rd_sample(p,s,i,j,subColor):0;
      uint32_t rgb=0;
      for(int sh=0;sh<=16;sh+=8){
        int va=(a>>sh)&255,vb=(b>>sh)&255;
        int v=va;
        if(blend||PPU_brightness(p)!=15){
          v=(va>>3)+(PPU_subtractColor(p)?-(vb>>3):(vb>>3));
          v=v<0?0:v;
          v=half?v/2:v;
          v=p->brightnessMult[v>31?31:v];
        }
        rgb|=(uint32_t)v<<sh;
      }
      uint32_t *target=row+j*1024+x*4+i;
      if(hull&&terrain){
        int u=4*m.u+((m.flip&1)?3-i:i),v=4*m.v+((m.flip&2)?3-j:j);
        unsigned coverage=rd_tex(m.bind->art->png,u,v)>>24;
        if(coverage<255){
          *target=rd_mix_world(*target,rgb,coverage+(coverage>>7));
          continue;
        }
      }
      *target=0xff000000u|rgb;
    }
  }
}
static void rd_init(void){
  static int once;
  const char *env=getenv("RAIDEN_HD");
  if(once||!env||strcmp(env,"1"))return;
  once=1;
  if(getenv("RAIDEN_AUDIT"))rd_trace=fopen("auditoria.bin","wb");
  rd_front_init();
  if(rd_def)rd_load_text();
  rd_classic=rd_def&&getenv("RAIDEN_CLASSIC")&&!strcmp(getenv("RAIDEN_CLASSIC"),"1");
  // Keep both paths available when the player changes visuals in game.
  rd_world_init();
  rd_units_init();
  FILE *idx=fopen("pack/tiles.bin","rb"),*list=fopen("pack/lista.txt","r");
  char head[8],group[16],key[17],path[100];
  if(!idx||!list||fread(head,1,8,idx)!=8||memcmp(head,"RDHD0001",8))goto done;
  while(fscanf(list,"%15s %16s",group,key)==2){
    int kind=!strcmp(group,"naves")?32:!strcmp(group,"objetos")?8:!strcmp(group,"blocos")?2:0;
    if(!kind||strspn(key,"0123456789abcdef")!=16)continue;
    snprintf(path,sizeof path,"pack/%s.png",key);
    SDL_Surface *src=SDL_LoadPNG(path);
    if(!src)continue;
    SDL_Surface *png=SDL_ConvertSurface(src,SDL_PIXELFORMAT_ARGB8888);
    SDL_DestroySurface(src);
    if(!png)continue;
    RdArt *a=realloc(rd_art,(rd_count+1)*sizeof *a);
    if(!a){SDL_DestroySurface(png);break;}
    rd_art=a;a+=rd_count++;*a=(RdArt){.png=png,.group=kind};strcpy(a->key,key);
  }
  RdRecord r;
  while(fread(&r,sizeof r,1,idx)==1){
    if(r.kind==16)rd_load_pickup(&r);
    int group=r.kind==32?32:r.kind==8||r.kind==16?8:r.kind==2||r.kind==4?2:0;
    for(int i=0;i<rd_count;i++)
      if(group==rd_art[i].group&&!memcmp(rd_art[i].key,r.key,16))rd_bind(rd_art+i,&r);
  }
  if(rd_count){rd_monitor_init();rd_scan=rd_line;atexit(rd_report);}
  for(int i=0;i<rd_count;i++)if(!strcmp(rd_art[i].key,"96cf45d19219f552"))rd_wave_enabled=true;
  if(rd_wave_enabled)rd_wave_init();
done:
  if(idx)fclose(idx);
  if(list)fclose(list);
}
#include "raiden_panel.h"
void rd_set_language(int lang){rd_language=(unsigned)lang<10?lang:0;}
int rd_menu_screen(void){return rd_def?rd_page:0;}
int rd_menu_cursor(void){return rd_focus;}
bool rd_configuration(void){return rd_page==5&&rd_light==15;}
void rd_video_options(bool classic,bool wide){rd_classic=classic;rd_wide=wide;}
static void rd_options_hint(void){
  if(rd_page==4&&rd_light==15)
    rd_menu_legend((RdPanel){rd_screen,1024,896},809,false);
  if(rd_configuration()){
    RdPanel d={rd_screen,1024,896};
    rd_rect(d,184,797,656,36,0x0b1b31);
    rd_label(d,512,804,3,"SELECT   OPCOES HD",RD_SKY);
      rd_menu_legend(d,861,true);
  }
}
static void rd_render(const uint32_t *p,int *w,int *h,const void **data){
  if(rd_menu_visible){
    *w=1024;*h=896;*data=rd_screen;
    if(rd_wide){
      rd_sidebars(rd_screen,1024);*w=1600;*h=900;*data=rd_canvas;
    }
    return;
  }
  if(rd_shot)rd_monitor_picture(p,*w,*h);
  if(*w!=256||*h!=224)return;
  if(rd_classic){
    // Preserve every SNES pixel, including the original menus and HUD.
    for(int y=0;y<224;y++){
      uint32_t *line=rd_screen+4096*y;
      for(int x=0;x<1024;x++)line[x]=rd_clean[y][x/4]?rd_clean[y][x/4]:p[256*y+x/4];
      for(int j=1;j<4;j++)memcpy(line+j*1024,line,4096);
    }
    if(rd_language!=1&&rd_nwords){
      if(rd_page==1||rd_page>=3)rd_front_draw();
      else if(rd_page==2&&rd_light==15)rd_caption((RdPanel){rd_screen,1024,896},292,741,440,"PRESS START",RD_GOLD);
      rd_messages();
    }
    rd_options_hint();
    if(rd_wide){
      rd_sidebars(rd_screen,1024);*w=1600;*h=900;*data=rd_canvas;
    }else{*w=1024;*h=896;*data=rd_screen;}
    return;
  }
  if(rd_page){rd_front_draw();rd_options_hint();}
  else if(rd_any){
  for(int y=0;y<224;y++){
    uint32_t *dst=rd_screen+4096*y;
    const uint32_t *src=p+256*y;
#ifdef __SSE2__
    if(rd_used[y]){
      const uint32_t *over=rd_overlay+4096*y;
      for(int k=0;k<4096;k+=4){
        __m128i c=_mm_loadu_si128((const __m128i *)(over+k));
        __m128i mask=_mm_cmpeq_epi32(c,_mm_setzero_si128());
        __m128i base=_mm_set1_epi32(src[(k>>2)&255]);
        _mm_storeu_si128((__m128i *)(dst+k),_mm_or_si128(c,_mm_and_si128(mask,base)));
      }
      continue;
    }
#endif
    for(int x=0;x<256;x++)dst[4*x]=dst[4*x+1]=dst[4*x+2]=dst[4*x+3]=src[x];
    for(int j=1;j<4;j++)memcpy(dst+1024*j,dst,4096);
    if(rd_used[y]){
      const uint32_t *over=rd_overlay+4096*y;
      for(int k=0;k<4096;k++)if(over[k])dst[k]=over[k];
    }
  }
  if(rd_draw_count)rd_units_draw(rd_screen);
  if(getenv("RAIDEN_TRACE_WAVE"))fprintf(stderr,"WAVE %d %d %d %d\n",(int)rd_frame,rd_wave_pixels,rd_wave_age,g_ram[0x1c59]);
  bool bench=getenv("RAIDEN_BENCH")!=NULL;
  uint64_t mark=bench?SDL_GetTicksNS():0;
  if(rd_wave_pixels>128)rd_wave_draw(rd_screen);
  if(bench){
    static uint64_t last;
    uint64_t now=SDL_GetTicksNS();
    if(last)fprintf(stderr,"BENCH %u %d %llu %llu\n",rd_frame,rd_wave_pixels>128,(unsigned long long)(now-last),(unsigned long long)(now-mark));
    last=now;
  }
  rd_hud_draw(rd_screen);
  }
  if(rd_any)rd_messages();
  bool hd=rd_any||rd_page;
  if(rd_wide){
    rd_sidebars(hd?rd_screen:p,hd?1024:256);
    *w=1600;*h=900;*data=rd_canvas;
  }else if(hd){*w=1024;*h=896;*data=rd_screen;}
}
#if defined(__GNUC__) && !defined(__clang__)
#pragma GCC pop_options
#endif
#endif
