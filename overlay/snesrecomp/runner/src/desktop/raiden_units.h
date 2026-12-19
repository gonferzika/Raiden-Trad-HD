#pragma once
// Stage 1: recover articulated units from their original visible components.
// OAM slot order defines foreground priority. The 16x16 planes, not the palette,
// identify streamed pieces. Each chassis and each turret has a separate anchor.
typedef struct {uint16_t tile,id,planes[64];} RdPart;
typedef struct {int kind,x,y,w,h,angle,slot,flash,variant;} RdDraw;
enum {JET=1,BOMBER,CARGO,WING,HEAVY,TANK,TURRET,PIT,BOSS,ROCKET,
      BOX,ITEM,BONUS,SPARK,EXHAUST,LIFT,
      MOTHER,TIP,DRONE,FORT,WAGON,TRAIN,RAILGUN,HATCH,BOAT,FOAM,MINE,ROTOR,
      FLAK,PATROL,BARGE,SKIFF,BANK_R,LEVEL_SHIP,BANK_L,SHUTTER,CORE,
      SILO,TRACKS,PAD4,DELTA,ARMOR4,POD4,DOOR4,REACTOR4,
      CAP_L,ARM_L,ARM_R,CAP_R,DART,ROLL,BANK4,SWEEP,FAIRY,LENS,GUN4,VENT4,POINTS4,
      BOMBER5,RAIL5,WING5,CANNON5,HULL5,BEACON5,GATE5,SCOUT6,BANK6,SIDE6,ROCK6,
      RAIL7,CLAW7,HOOK7,BACK7,CRUISER7,PLUME7,CORE7,VENT7,
      SHUT7,SLIT7,OPEN7,BAY7,HULL8,SHIELD8,POD8,LASER8,NOZZLE8};
static SDL_Surface *rd_paint[LASER8+1];
static RdPart rd_parts[768];
static int rd_part_count;
static RdDraw rd_draws[128];
static int rd_draw_count,rd_slot_state[128];
static uint8_t rd_fore[224][256];
static uint64_t rd_units[NOZZLE8+1];
static unsigned rd_multiple_hulls;
static bool rd_painted(int k){return k<=ROCKET||(k>=MOTHER&&k<=BOAT)||(k>=FLAK&&k<=BANK_L)||(k>=SILO&&k<=VENT4)||(k>=BOMBER5&&k<=HULL5)||(k>=SCOUT6&&k<=LASER8);}
static void rd_paint_load(const char *name,int first,int count){
  SDL_Surface *src=SDL_LoadPNG(name);
  if(!src)return;
  SDL_Surface *im=SDL_ConvertSurface(src,SDL_PIXELFORMAT_ARGB8888);
  SDL_DestroySurface(src);
  if(!im)return;
  SDL_SetSurfaceBlendMode(im,SDL_BLENDMODE_NONE);
  for(int i=0;i<count;i++){
    int w=im->w/(count==4?2:1),h=im->h/(count==4?2:1);
    int row=h*(i/2);
    if(first==CRUISER7){
      int split=im->h*56/100;
      row=i<2?0:split;h=i<2?split:im->h-split;
    }
    int x0=w,y0=h,x1=-1,y1=-1;
    for(int y=0;y<h;y++)for(int x=0;x<w;x++){
      if(rd_tex(im,x+w*(i%2),y+row)>>24<128)continue;
      if(x<x0)x0=x;if(y<y0)y0=y;if(x>x1)x1=x;if(y>y1)y1=y;
    }
    if(x1<=x0||y1<=y0)continue;
    SDL_Rect r={x0+w*(i%2),y0+row,x1-x0+1,y1-y0+1};
    SDL_Surface *s=SDL_CreateSurface(256,256,SDL_PIXELFORMAT_ARGB8888);
    if(s&&SDL_BlitSurfaceScaled(im,&r,s,NULL,SDL_SCALEMODE_LINEAR))rd_paint[first+i]=s;
    else SDL_DestroySurface(s);
  }
  SDL_DestroySurface(im);
}
static void rd_units_init(void){
  FILE *f=fopen("pack/unidades.bin","rb");
  if(!f)return;
  rd_part_count=(int)fread(rd_parts,sizeof(RdPart),256,f);
  fclose(f);
  rd_paint_load("pack/esquadra.png",JET,4);
  rd_paint_load("pack/blindados.png",HEAVY,4);
  rd_paint_load("pack/railboss.png",BOSS,1);
  rd_paint_load("pack/1207647104b742bc.png",ROCKET,1);
  f=fopen("pack/unidades2.bin","rb");
  if(f){
    rd_part_count+=(int)fread(rd_parts+rd_part_count,sizeof(RdPart),256-rd_part_count,f);
    fclose(f);
    rd_paint_load("pack/hangar2.png",MOTHER,4);
    rd_paint_load("pack/trem2.png",WAGON,4);
    rd_paint_load("pack/barco2.png",BOAT,1);
  }
  f=fopen("pack/unidades3.bin","rb");
  if(f){
    rd_part_count+=(int)fread(rd_parts+rd_part_count,sizeof(RdPart),512-rd_part_count,f);
    fclose(f);
    rd_paint_load("pack/frota3.png",FLAK,4);
    rd_paint_load("pack/0e5d29dbab5efd0e.png",BANK_R,1);
    rd_paint_load("pack/a83dfbd92170c016.png",LEVEL_SHIP,1);
    rd_paint_load("pack/518db1ae6a779f9e.png",BANK_L,1);
  }
  f=fopen("pack/unidades4.bin","rb");
  if(f){
    rd_part_count+=(int)fread(rd_parts+rd_part_count,sizeof(RdPart),768-rd_part_count,f);
    fclose(f);
    rd_paint_load("pack/defesas4.png",SILO,4);
    rd_paint_load("pack/motores4.png",ARMOR4,4);
    rd_paint_load("pack/asas4.png",CAP_L,4);
    rd_paint_load("pack/cacas4.png",DART,4);
    rd_paint_load("pack/extras4.png",FAIRY,4);
  }
  f=fopen("pack/unidades5.bin","rb");
  if(f){
    rd_part_count+=(int)fread(rd_parts+rd_part_count,sizeof(RdPart),768-rd_part_count,f);
    fclose(f);
    rd_paint_load("pack/aeronaves5.png",BOMBER5,4);
    rd_paint_load("pack/casco5.png",HULL5,1);
  }
  f=fopen("pack/unidades6.bin","rb");
  if(f){
    rd_part_count+=(int)fread(rd_parts+rd_part_count,sizeof(RdPart),768-rd_part_count,f);
    fclose(f);
    rd_paint_load("pack/cacas6.png",SCOUT6,4);
  }
  f=fopen("pack/unidades7.bin","rb");
  if(f){
    rd_part_count+=(int)fread(rd_parts+rd_part_count,sizeof(RdPart),768-rd_part_count,f);
    fclose(f);
    rd_paint_load("pack/trilhos7.png",RAIL7,4);
    rd_paint_load("pack/reator7.png",CRUISER7,4);
    rd_paint_load("pack/tampas7.png",SHUT7,4);
  }
  f=fopen("pack/unidades8.bin","rb");
  if(f){
    rd_part_count+=(int)fread(rd_parts+rd_part_count,sizeof(RdPart),768-rd_part_count,f);
    fclose(f);
    rd_paint_load("pack/comando8.png",HULL8,4);
  }
}
static int rd_part(Ppu *p,int t){
  int base=t>=256?PPU_objTileAdr2(p):PPU_objTileAdr1(p);
  const uint16_t *v=PpuRenderVram(p);
  for(int i=0;i<rd_part_count;i++){
    RdPart *a=rd_parts+i;
    if(a->tile!=t)continue;
    int j=0;
    for(;j<4;j++){
      int idx=((t+16*(j>>1))&240)|((t+(j&1))&15);
      if(memcmp(v+((base+idx*16)&32767),a->planes+j*16,32))break;
    }
    if(j==4)return a->id;
  }
  return -1;
}
static bool rd_unit_add(RdDraw d){
  if(rd_painted(d.kind)&&!rd_paint[d.kind])return false;
  for(int i=0;i<rd_draw_count;i++){
    RdDraw *b=rd_draws+i;
    if(d.kind==HULL5&&b->kind==HULL5&&(d.x!=b->x||d.y!=b->y))rd_multiple_hulls++;
    if(b->kind==d.kind&&b->x==d.x&&b->y==d.y&&b->angle==d.angle){
      if(d.slot<b->slot)b->slot=d.slot;
      b->flash|=d.flash;return true;
    }
  }
  if(rd_draw_count>=128)return false;
  rd_draws[rd_draw_count++]=d;rd_units[d.kind]++;return true;
}
#include "raiden_ruins.h"
#include "raiden_airbase.h"
#include "raiden_lunar.h"
static bool rd_unit_register(Ppu *p,RdObj o,int x,int y,bool city){
  int slot=o.slot,a=p->oam[slot*2+1],t=a&511,flip=a>>14,pal=a>>9&7;
  int id=rd_part(p,t);
  if(id<0||o.size!=16)return false;
  int fx=flip&1,fy=flip>>1;
  int u=x-(o.u^(fx?15:0)),v=y-1-(o.v^(fy?15:0));
  int k=0,w=16,h=16,rot=0,variant=id;
  if(id>=800)return rd_lunar_unit(id-800,u,v,fx,slot,pal);
  if(id>=700){
    if(g_ram[0x1c7f]!=6||id>=752)return false;
    int i=id-700;
    if(i<32){
      // Four angles of a crawler wrapping around each rail.
      static const int rect[8][4]={{3,6,28,19},{3,8,28,19},{7,7,24,21},{5,5,22,21},
                                   {6,4,20,25},{5,4,21,25},{4,5,21,23},{6,6,20,22}};
      const int *r=rect[i/4];
      k=RAIL7+(i/4)%4;
      u+=r[0]-16*(i&1);v+=r[1]-16*((i>>1)&1);
      w=r[2];h=r[3];
      if(i>=16){rot=2;u+=(w-h)/2;v+=(h-w)/2;int tmp=w;w=h;h=tmp;}
    }else if(i<=38){
      k=CRUISER7;w=48;h=56;
      u-=i==38?4+24*fx:(i&1)?16:32*fx;
      v+=2-16*((i-32)/2);
    }else if(i<=41){
      k=PLUME7;w=30;h=43;
      u+=1-(i==41?8:16*fx);v-=16*(i-39);
    }else if(i<=46){
      k=CORE7;w=40;h=30;
      u+=4-(i>=45?8+16*(i-45):16*(i-42));v-=16*(i>=45);
    }else if(i==47){
      k=VENT7;u+=2;v+=4;w=12;h=11;
    }else k=SHUT7+i-48;
    return rd_unit_add((RdDraw){k,u,v,w,h,rot,slot,pal==7,0});
  }
  if(id>=600){
    if((g_ram[0x1c7f]!=5&&g_ram[0x1c7f]!=6)||id>=616)return false;
    static const int rect[4][4]={{3,3,26,22},{1,2,30,27},{4,4,26,23},{1,5,31,24}};
    int pose=(id-600)/4;
    const int *r=rect[pose];
    w=r[2];h=r[3];
    u+=(fx?32-r[0]-w:r[0])-16*((id&1)^fx);
    v+=(fy?32-r[1]-h:r[1])-16*(((id>>1)&1)^fy);
    return rd_unit_add((RdDraw){SCOUT6+pose,u,v,w,h,0,slot,pal==7,flip});
  }
  if(id>=500)return rd_airbase_unit(p,id-500,u,v,fx,slot,pal);
  if(id>=400)return rd_ruins_unit(id-400,u,v,fx,fy,slot,pal);
  if(id>=300){
    if(g_ram[0x1c7f]!=2&&!(id==312&&(g_ram[0x1c7f]==4||g_ram[0x1c7f]==7))&&!(id<=303&&g_ram[0x1c7f]==6))return false;
    variant=t;
    if(id<=302){
      k=BANK_R+id-300;u+=4-15*((t/2)&1);v+=6-16*(t>=4);w=23;h=25;
    }else if(id==303)k=ITEM;
    else if(id==304){
      k=SHUTTER;w=h=30;u+=1-16*(fx^(t==166||t==170));v+=1-16*fy;
    }else if(id==305){
      // Recover the gunboat origin from any row. Its railing repeats tiles.
      k=BARGE;w=108;h=56;
      int dx=0,dy=0;
      if(t==174)dx=16;
      else if(t==194)dx=48;
      else if(t==196)dx=96;
      else if(t==198){dx=16;dy=16;}
      else if(t==200){dx=32+16*fx;dy=16+16*fy;}
      else if(t==202){dx=64;dy=16+16*fy;}
      else if(t==204){dx=80+16*fx;dy=16+16*fy;}
      else if(t==296||t==298){dx=t==296?0:16;dy=32;}
      else if(t==300||t==320){dx=t==300?16:96;dy=48;}
      else {
        int ref=t==192?194:300;
        for(int j=0;j<128;j++)if((p->oam[2*j+1]&511)==ref&&(p->oam[2*j]>>8)==(v&255)){
          dx=(ref==194?48:16)+(int8_t)(u-(p->oam[2*j]&255));break;
        }
        if(!dx)return true;
        dy=t==192?0:48;
      }
      u+=4-dx;v+=4-dy;
    }else if(id==306){
      k=FLAK;u+=9-(t%4==2?16:32*fx);v+=8-16*((t-228)/4);w=h=30;
    }else if(id==307){
      k=CORE;u+=4-(t==224?16+16*fx:(t-230)*8);v+=7-(t==224?0:16);w=64;h=32;
    }else if(id==308){
      k=PATROL;w=32;h=21;
      if(t>=420){u-=16*((t==422)^fx);v-=16*fy;}
      else {u-=4+16*(t==394);v-=16*!fy;}
      v+=8;
    }else if(id==309){
      k=SKIFF;u+=2-16*fx;v+=(t>=424?3:0)-16*((t==418||t==426)^fy);w=28;h=33;
    }else if(id==310){
      k=TURRET;rot=t==362?(fx?1:-1):0;v-=1;
    }else if(id==311){
      k=SHUTTER;w=22;h=48;
      if(t==362){w=h=16;}
      else {u+=10-16*(t==366||t==386||t==390);v-=t>=388?32:t>=384?16:0;}
      variant=364;
    }else if(id==312){
      if(t<=358){k=HATCH;w=h=30;u+=1-16*(t==354||t==358);v+=1-16*(t>=356);}
      else {k=TURRET;rot=t<=362?0:t<=366?(fx?1:-1):(fx?2:-2);
        if(t==360)v-=16;if(t==364){u+=fx?8:-8;v-=8;}if(t==384)u+=fx?16:-16;h=22;}
    }else if(id==313){
      k=SHUTTER;u-=16*fx;w=32;
    }else if(id==315){
      k=TURRET;w=15;h=25;
      if(t==268)v-=16;
      if(t>=290){
        if(t==292){v-=8;u+=fx?-4:4;}
        rot=fx?-1:1;
      }
    }else{
      k=SHUTTER;w=32;u-=16*(((t/2)&1)^fx);variant=t&~3;
    }
    return rd_unit_add((RdDraw){k,u,v,w,h,rot,slot,pal==7,variant});
  }
  if(id>=200){
    if(!city)return false;
    // Live OAM anchors for each articulated part, including mirrored wings.
    if(id==200)k=ITEM;
    else if(id==201){
      k=WAGON;u-=((t-160)/2%3)*16;v-=t>=166?16:0;v+=6;w=48;h=20;
    }else if(id==202){
      k=FORT;w=68;h=40;
      int j=t==398?0:t>=416?1+(t-416)/2:0;
      int dx=t<=388?24:16*(j%2);
      u+=6-(fx?64-dx:dx);v+=3-16*(t<=388?(t-384)/2:j/2);
    }else if(id==203){
      k=DRONE;w=32;h=26;u-=t==398?8:t==396?16:0;v+=t==398?-12:4;
    }else if(id==204){
      if(t<=170){
        int dx[]={0,16,0,16,32,16},dy[]={0,0,16,16,16,32};
        k=TRAIN;w=h=40;u-=dx[(t-160)/2];v-=dy[(t-160)/2];
      }else if(t<196){
        k=RAILGUN;w=h=28;u+=2-16*((t==174)||(t==194));v+=2-16*(t>=192);
      }else {k=SPARK;u+=(t-196)/2;v+=(t-196)/2;}
    }else if(id==205){k=HATCH;w=h=13;u+=1;v+=1;}
    else if(id==206){
      k=TIP;w=48;h=17;u-=fx?(238-t)*8:(t-234)*8;variant=fx;
    }else if(id==208){
      u-=16*fx;
      if(t>=230){k=FOAM;w=32;variant=t-230;}
      else {k=BOAT;u+=3;v+=1-(t-224)*8;w=26;h=45;}
    }else if(id==209){
      if(t==354||t==356){k=MINE;h=24;v-=t==356?16:0;}
      else {k=ROTOR;w=32;u-=16*((t==360)^fx);variant=t==352?0:fx?1:-1;}
    }else{
      int dx[]={16,32,48,0,16,32,48,0,16,32,48,32,48};
      int dy[]={0,0,0,16,16,16,16,32,32,32,32,48,48};
      int i=t<192?(t-160)/2:8+(t-192)/2;
      k=MOTHER;w=96;h=53;u-=fx?80-dx[i]:dx[i];v-=dy[i];
    }
    return rd_unit_add((RdDraw){k,u,v,w,h,0,slot,pal==7||(id==204&&pal==0)||(id==208&&pal==6),variant});
  }
  if(id==0){k=EXHAUST;}
  else if(id==1){k=PIT;u-=16*fx;v-=16*fy;w=h=32;}
  else if(id<=5){k=BONUS;}
  else if(id<=7){k=SPARK;}
  else if(id<=11){k=ROCKET;u+=4;w=8;}
  else if(id<=14||id==19){k=ITEM;}
  else if(id<=18){k=BOX;u-=16*((t-70)/2%2);v-=16*(t>=74);w=28;h=26;}
  else if(id<=27||(id>=35&&id<=38)){
    k=JET;
    int dir=(t%32)/4;
    u-=16*(((t/2)&1)^fx);v-=16*((t>=192)^fy);
    rot=dir==0?0:dir==1?(fx?1:-1):(fx?-2:2);
    w=22;h=29;u+=5;v+=1;
  }else if(id<=34){
    k=CARGO;w=40;h=46;
    if(t==236){u-=8+16*fx;v-=32;}
    else {u-=16*((t-224)/2%3);v-=16*(t>=230);}
    u+=4;
  }else if(id<=44){
    k=WING;w=48;h=32;u-=16*((t-416)/2%3);v-=16*(t>=422);
  }else if(id<=52){
    k=LIFT;w=32;u-=16*((t>>1)&1);
  }else if(id==53||id==55||id==57||id==59||id==61||id==63||id==65){
    k=BOMBER;w=74;h=53;
    int dx[]={24,0,16,32,16,32,32},dy[]={0,16,16,16,32,32,48};
    int i=(t-352)/2;
    u-=(fx?64-dx[i]:dx[i]);v-=dy[i];u+=3;
  }else if(id<=68){
    k=HEAVY;w=42;h=44;
    if(t==396){
      // Outer tracks duplicate the chassis. Match the neighboring hull.
      int s=slot;
      while(s>0&&(p->oam[2*s+1]&511)==396)s--;
      int right=((p->oam[2*s] &255)-u+256)%256<16;
      u-=right?32:0;v-=fy?-8:32;
    }else if(t==364){u-=8+16*fx;v-=12;}
    else if(t==366){u-=16;v-=28;}
    else {int i=(t-352)/2;u-=i%2?16:fx*32;v-=16*(i/2);}
    u+=3;v-=3;
  }else if(id>=154&&id<=157){
    k=TANK;w=20;h=20;rot=fx==fy?1:-1;
    u-=16*(((t>>1)&1)^fx);v-=16*((t>=296)^fy);
    u+=6;v+=6;
  }else if(id<=72||(id>=92&&id<=95)){
    k=TANK;w=20;h=19;
    u-=16*(((t>>1)&1)^fx);v-=16*((t==288||t==290||t==320||t==322)^fy);
    u+=6;v+=6;
    if(t==268||t==270||t==288||t==290)rot=2;
  }else if(id<=78){
    k=TURRET;w=15;h=22;
    // Both pieces share the flip bits. Recover the pivot from either one,
    // including when the other half is clipped or hidden by a projectile.
    if(t<=326){if(t==326)v+=fy?-16:16;rot=fy?0:4;}
    else if(t<=330){
      if(t==330){u+=fx?8:-8;v+=fy?-8:8;}
      rot=(fx?1:-1)*(fy?1:3);
    }else {if(t==334)u+=fx?16:-16;rot=fx?2:-2;}
    v+=1;
  }else if(id<=91||id==100||id==101){
    k=BOSS;w=78;h=66;
    // Center of the five transverse beams, including when only part of the
    // vehicle has entered the playfield. Tread groups use four mirrored tiles.
    if(t<=194){
      u-=((t/2)&1)?36:(fx?52:20);
      v-=t>=192?64:16*((t-160)/4);
    }else if(t>=428){u-=t==428?(fx?60:12):(fx?56:16);v-=t==428?28:48;}
    else{
      int s=slot;
      while(s>0&&(p->oam[2*s+1]&511)>=196&&(p->oam[2*s+1]&511)<=202)s--;
      int ox=p->oam[2*s]&255,oy=p->oam[2*s]>>8;
      int tile=p->oam[2*s+1]&511;
      if(tile==192||tile==194){
        u+=(int8_t)(ox-u);v+=(int8_t)(oy-v);
        u-=tile==194?36:((p->oam[2*s+1]&0x4000)?52:20);v-=64;
      }else{
        // The center beams can be completely culled outside a horizontal edge.
        // Recover the chassis from the nearest surviving pair of track pods.
        int first=slot;
        while(first>0){
          int prev=p->oam[2*first-1]&511;
          if(prev!=200&&prev!=202&&prev!=196)break;
          first--;
        }
        int minY=v;
        for(int j=first;j<128;j++){
          int part=p->oam[2*j+1]&511;
          if(part!=200&&part!=202&&part!=196)break;
          int top=v+(int8_t)((p->oam[2*j]>>8)-v);
          if(part==196)top-=8;
          if(top<minY)minY=top;
        }
        if(t==196)u-=fx?8:64;
        else u-=(u>128?0:56)+16*fx;
        v=minY;
      }
    }
    u+=5;v+=6;
  }else{
    k=TURRET;w=23;h=30;
    u-=16*(((t/2)&1)^fx);v-=16*((t>=384)^fy);
    rot=(t%32)<4?0:(t%32)<8?(fx?1:-1):(fx?2:-2);
    u+=5;v+=5;
  }
  return rd_unit_add((RdDraw){k,u,v,w,h,rot,slot,pal==7||(pal==6&&k!=PIT),variant});
}
static uint32_t rd_small(RdDraw d,int x,int y){
  int id=d.variant,w=d.w*4,h=d.h*4;
  int sx=x<w-1-x?x:w-1-x,sy=y<h-1-y?y:h-1-y;
  int rim=sx<sy?sx:sy;
  if(d.kind==NOZZLE8){
    // Ribbed telescope and a glowing lens on the paired entrance cannons.
    int dx=abs(x-64),dy=abs(y-88);
    if(y<66){
      if(dx>30)return 0;
      if(dx>27||y%17<3)return 0xff151d28;
      if(y%17<6)return 0xffebe2c5;
      return rd_mix_world(0x364254,0xc6d9e1,(30-dx)*7);
    }
    int r=dx*dx+dy*dy*3;
    if(r>3100)return 0;
    if(r>2600)return 0xff1c2230;
    if(r>1700)return rd_mix_world(0xa26a32,0xffedbb,(3100-r)/6);
    int pulse=rd_ripple[(g_ram[0xae]*6)&255]/5;
    return rd_mix_world(0xffb545,0xfffff4,255-r/9-pulse);
  }
  if(d.kind==BEACON5){
    if(rim<3)return 0xff121617;
    if(sy<9||sx<6)return y<26?0xff898660:0xff44462e;
    if(y>35&&y<47)return id==39?0xffffdd59:0xffc23616;
    return y%9<3?0xff191c16:0xff514d33;
  }
  if(d.kind==GATE5){
    int span=id==19?64:id==21?48:17;
    if(sx>=span||y>20+sx*2)return 0;
    if(sx<3||span-sx<4||y<4)return 0xff101516;
    return y<9?0xffe8d698:y%10<2?0xff302d21:0xff70684c;
  }
  if(d.kind==POINTS4){
    int digit=x/23?0:5;
    return rd_ink(digit,(x%23),y-20)?0xffff5840:rd_ink(digit,(x%23)-2,y-22)?0xff210811:0;
  }
  if(d.kind==CORE){
    int u=x-128,v=y-61,r=u*u+v*v;
    // Leave the painted reactor housing visible. Only the glass is emissive.
    if(r>435)return 0;
    if((u+7)*(u+7)+(v+8)*(v+8)<16)return 0xffffffff;
    int pulse=rd_ripple[(g_ram[0xae]*5)&255]/4;
    return rd_mix_world(0x00516b,0x71ffff,188+pulse-r*2/5);
  }
  if(d.kind==SHUTTER){
    if(sx+sy<12)return 0;
    int aperture=id==358||id==388?24:id==356||id==384?15:id==352||id==364?6:0;
    if(id>=334&&h==64&&abs(y-h/2)<aperture&&sx>10){
      int u=(x%64)-32,v=y-h/2,r=u*u+v*v;
      if(r>450)return (x%10<2)?0xff34383e:0xff10141b;
      if(r>305)return r>403?0xff0b1217:u+v<0?0xffa3afb1:0xff434a50;
      if(r>215)return 0xff04171a;
      if(r<36||(u+5)*(u+5)+(v+6)*(v+6)<10)return 0xfffaffff;
      return rd_mix_world(0x036060,0x4affff,256-r);
    }
    if(rim<3)return 0xff111924;
    if(rim<6)return x==sx&&sx<sy||y==sy&&sy<=sx?0xffedceb0:0xff45291d;
    int bolt=(sx-11)*(sx-11)+(sy-11)*(sy-11);
    if(bolt<23)return bolt>11?0xff211919:sy<11?0xffeee1cb:0xff615650;
    if(h>64&&sx>16&&sy>17){
      int gap=id==162?38:id==168?27:id==164?14:0;
      if(abs(x-w/2)<gap)return (y%12<3)?0xff424a4e:0xff101a22;
      if(sx<22||sy<23)return sx==18||sy==18?0xffe0ab7a:0xff39271f;
      if(abs(x-w/2)<=2)return 0xff201919;
    }
    if(h==64&&sx>20&&sx<29&&sy<11)return sy>7?0xffff5414:0xff301714;
    if((sx==19&&sy>13)||(sy==14&&sx>18))return 0xff4e3023;
    if(h==64&&abs(y-32)<2)return y<32?0xff241a14:0xffcd9368;
    unsigned grain=((x*73u+y*169u+x*y*31u)^(x*48u))%38;
    int level=55+grain+(h-y)*95/h+(w-x)*22/w;
    if(sx<9||sy<9)level-=44;
    return rd_mix_world(0x38211d,0xc58156,level);
  }
  if(d.kind==FOAM){
    int dy=y-12-(x-64)*(x-64)/80;
    unsigned noise=(x*127u+y*41u+x*y*17u+id*31u)%97;
    if(dy<0||dy>22||sx<7||noise<40)return 0;
    return noise>77?0xd0faffff:0x794adadc;
  }
  if(d.kind==ROTOR){
    int dx=x-64,dy=y-35-dx*id/5;
    if(y>=35&&abs(dx)<13)return abs(dx)>10?0xff111927:abs(dx+5)<4?0xfffbffff:0xff707a85;
    if(abs(dy)>5||sx<7)return 0;
    return dy<-2?0xffe9fbff:dy<3?0xff849498:0xff132333;
  }
  if(d.kind==MINE){
    int dx=abs(x-32);
    if(y<20)return dx>17?0:y%8<4?0xff131827:0xffb5af89;
    if(dx>29||y>93-dx*dx/35)return 0;
    if(dx>25||y>88-dx*dx/35||y<24)return 0xff191423;
    if(y>64)return x<25&&y<76?0xffff7451:x<40?0xffed1224:0xff970917;
    if(y<29||y>59)return 0xff42342e;
    return x<13?0xff978360:x<21?0xfffff8cb:x<39?0xffd3b785:0xff7b6648;
  }
  if(d.kind==EXHAUST){
    int dx=abs(x-(x<32?16:47));
    if(y>26||dx>9-y/3)return 0;
    return y<7?0xff8cdcff:y<14?0xffe6ffff:0xff23cbff;
  }
  if(d.kind==SPARK){
    int u=x-32,v=y-32;float r=u*u+v*v;
    if(r>100&&abs(u+v)>2&&abs(u-v)>2&&abs(u)>1&&abs(v)>1)return 0;
    return r<65?0xffffffff:r<180?0xffffe565:0xffff7511;
  }
  if(d.kind==LIFT||d.kind==BOX){
    if(d.kind==LIFT&&id>=47){
      int lift=(id-47)/2;
      if(y>54-9*lift)return 0;
    }
    if(rim<2||sx+sy<11)return 0;
    if(rim<5)return 0xff071021;
    if(rim<9)return y<h/2?0xffbecdda:0xff4c6571;
    if(sy<16)return ((x+y)/8)%2?0xff262c30:0xfffdb52c;
    if(sx<16||sx==18)return 0xff273849;
    if(sx<20)return 0xffd6ebf2;
    if(abs(x-w/2)<4)return 0xff0b1828;
    if(abs(x-w/2)<8&&sy>h/3)return 0xff5cfaff;
    return (y%9<2)?0xff3a4852:0xff74838a;
  }
  if(d.kind==BONUS){
    int u=x-32,v=y-32;
    if(id==3||id==5){int tmp=u;u=v;v=-tmp;}
    if(id>=4){u=-u;v=-v;}
    int t=v+26;
    if(t<0||t>=52||abs(u)>5+t/2)return 0;
    if(abs(u)>2+t/2||t>=48)return 0xff96240d;
    if(rd_ink(11,u+12,v+6))return 0xff311425;
    return abs(u)<t/2-4?0xffffdf4a:0xffff8419;
  }
  if(rim<5||sx+sy<17)return 0;
  if(id==136){
    if(rim<8)return 0xff061017;
    if(rim<13)return y<32?0xffdcfaff:0xff657e97;
    return rd_ink(25,x-20,y-21)?0xfff3ffff:0xff15344f;
  }
  if(id==200){
    if(rim<9)return 0xff0b1724;
    if(rim<13)return y<32?0xffe4fbff:0xff617481;
    int letter=x<25?1:x<40?30:25;
    int xx=x<25?x-11:x<40?x-26:x-41;
    return xx>=0&&xx<12&&rd_ink(letter,xx*2,y-21)?0xff91ff85:0xff152337;
  }
  if(rim<8)return 0xff060f1a;
  if(sx<14)return y<25?0xffe3eff5:0xff6d8594;
  if(sy<12)return y<28?0xffb9d3df:0xff304862;
  int r=x-32,b=y-32;
  if(id==12||id==13){
    if(abs(r)+abs(b)>24)return 0xff142133;
    int n=abs(r)+abs(b);
    if(id==12)return n>19?0xffffa27e:b<-6?0xffff735e:b>8?0xffb40f26:0xffff2333;
    return n>19?0xff9eeeff:b<-6?0xff6ddcff:b>8?0xff1136aa:0xff227dff;
  }
  if(sx<18||sy<16)return 0xff081023;
  int left=abs(r);
  bool ink=left>=8||(id==14?abs(b)<=3:(b<6&&abs(2*left+b-4)<6));
  return ink?(id==14?0xff65ff75:0xffff4146):0xff10172b;
}
// A four-tap footprint retains small rivets, cockpit highlights and edge
// coverage when a 256px source is projected to a small aircraft.
static uint32_t rd_sprite_sample(SDL_Surface *img,int x,int y,int w,int h){
  int x0=(4*x+1)*64/w,x1=(4*x+3)*64/w,y0=(4*y+1)*64/h,y1=(4*y+3)*64/h;
  uint32_t a=rd_tex(img,x0,y0),b=rd_tex(img,x1,y0),c=rd_tex(img,x0,y1),d=rd_tex(img,x1,y1);
  uint32_t m=0x00ff00ff;
  uint32_t rb=(((a&m)+(b&m)+(c&m)+(d&m))>>2)&m;
  uint32_t ag=((((a>>8)&m)+((b>>8)&m)+((c>>8)&m)+((d>>8)&m))>>2)&m;
  return rb|(ag<<8);
}
static void rd_units_draw(uint32_t *dst){
  // One command per visible assembly, back to front. Preserve frontmost
  // projectiles, player pixels, labels, and the original letterbox.
  for(int s=127;s>=0;s--)for(int n=0;n<rd_draw_count;n++){
    RdDraw d=rd_draws[n];if(d.slot!=s)continue;
    int w=d.w*4,h=d.h*4;
    int cx=4*d.x+w/2,cy=4*d.y+(d.kind==TURRET?h*43/100:h/2);
    int rad=d.angle?(w+h)*3/8+12:0;
    int left=rad?cx-rad:d.x*4,right=rad?cx+rad:d.x*4+w;
    int top=rad?cy-rad:d.y*4,bottom=rad?cy+rad:d.y*4+h;
    int sn=(int)roundf(sinf(d.angle*.785398163f)*256),cs=(int)roundf(cosf(d.angle*.785398163f)*256);
    if(left<0)left=0;if(right>1024)right=1024;
    if(top<0)top=0;if(bottom>896)bottom=896;
    for(int y=top;y<bottom;y++)for(int x=left;x<right;x++){
      if(rd_fore[y>>2][x>>2]<s)continue;
      int u=((cs*(x-cx)+sn*(y-cy))>>8)+w/2;
      int v=((cs*(y-cy)-sn*(x-cx))>>8)+cy-4*d.y;
      if((unsigned)u>=w||(unsigned)v>=h)continue;
      uint32_t c;
      if(rd_painted(d.kind)){
        if(d.kind==TIP&&d.variant)u=w-1-u;
        if(d.kind>=SCOUT6&&(d.variant&2))v=h-1-v;
        if(d.kind>=SILO&&(d.variant==1||(d.kind>=SCOUT6&&d.variant==3)))u=w-1-u;
        c=rd_sprite_sample(rd_paint[d.kind],u,v,w,h);
        if(d.kind==LENS||d.kind==VENT4){
          int a=c>>24,dx=u-32,dy=v-32;
          if(dx*dx+dy*dy<330){
            int glow=d.kind==LENS?(d.variant-2)*52:(d.variant==87?0:d.variant==90?40:d.variant==96?125:200);
            c=(rd_mix_world(c,d.kind==LENS?0x28ceff:0xff8033,glow)&0xffffff)|(uint32_t)a<<24;
          }
        }
        if(d.kind==PLUME7){
          int glow=rd_ripple[(g_ram[0xae]*11+v)&255]/5;
          c=(c&0xff000000)|(rd_mix_world(c,0x91fcff,glow)&0xffffff);
        }
        if(d.kind==ROCKET&&v>h*2/3&&d.variant%2)c=(rd_mix_world(c,0xffad22,80)&0xffffff)|(c&0xff000000);
      }else c=rd_small(d,u,v);
      if(!(c>>24))continue;
      uint32_t *px=dst+y*1024+x;
      unsigned a=c>>24;
      if(d.flash)c=rd_mix_world(c,0xfff3cd,135);
      *px=a==255?c:rd_mix_world(*px,c,a);
    }
  }
}
