#pragma once
// Rendering only. The cartridge owns the cursor, transitions and menu values.
static bool rd_wide,rd_classic;
static SDL_Surface *rd_cover;
static uint32_t rd_canvas[1600*900],rd_back[1024*896];
static int rd_page,rd_focus,rd_light;
static uint16_t rd_map[1024];
static void rd_front_init(void){
  rd_def=getenv("RAIDEN_DEFINITIVE")&&!strcmp(getenv("RAIDEN_DEFINITIVE"),"1");
  if(!rd_def)return;
  rd_wide=getenv("RAIDEN_WIDE")&&!strcmp(getenv("RAIDEN_WIDE"),"1");
  SDL_Surface *src=SDL_LoadPNG("pack/abertura.png");
  if(!src)return;
  rd_cover=SDL_ConvertSurface(src,SDL_PIXELFORMAT_ARGB8888);
  SDL_DestroySurface(src);
  if(rd_cover){
    SDL_Surface *dst=SDL_CreateSurfaceFrom(1024,896,SDL_PIXELFORMAT_ARGB8888,rd_back,4096);
    if(dst){
      SDL_BlitSurfaceScaled(rd_cover,NULL,dst,NULL,SDL_SCALEMODE_LINEAR);
      SDL_DestroySurface(dst);
    }
  }
}
static char rd_char(unsigned t){
  if(t<0x2100||t>0x212c)return ' ';
  if(t==0x2128)return 39;
  if(t==0x212b)return '!';
  return "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ .,'-+?! "[t-0x2100];
}
static bool rd_match(int x,int y,const char *s){
  for(;*s;s++)if(rd_char(rd_map[y*32+x++])!=*s)return false;
  return true;
}
static void rd_front_scan(Ppu *p){
  if(!rd_cover||PPU_bgTilemapAdr(p,2)!=0x4c00)return;
  memcpy(rd_map,PpuRenderVram(p)+0x4c00,sizeof rd_map);
  rd_light=PPU_brightness(p);
  if(rd_match(4,14,"PRESENTED BY"))rd_page=1;
  else if(rd_match(5,18,"1992 TOEI"))rd_page=2;
  else if(rd_match(13,2,"TOP 10"))rd_page=3;
  else if(rd_match(11,13,"1 PLAYER"))rd_page=4;
  else if(rd_match(9,5,"CONFIGURATION"))rd_page=5;
  rd_focus=-1;
  if(rd_page>=4)for(int i=0;i<128;i++){
    int xy=p->oam[2*i];
    if((xy&255)==(rd_page==4?68:84)&&(xy>>8)<200){
      rd_focus=((xy>>8)-(rd_page==4?98:50))/16;
      break;
    }
  }
}
typedef struct {uint32_t *p;int w,h;} RdPanel;
static void rd_rect(RdPanel d,int x,int y,int w,int h,unsigned c){
  for(int j=0;j<h;j++)if((unsigned)(y+j)<d.h)
    for(int i=0;i<w;i++)if((unsigned)(x+i)<d.w)d.p[(j+y)*d.w+i+x]=0xff000000|c;
}
static void rd_label(RdPanel,int,int,int,const char*,unsigned);
#include "raiden_text.h"
static void rd_label(RdPanel d,int cx,int y,int s,const char *str,unsigned c){
  int maxw=d.w==1600?248:cx==512?895:cx==770?245:cx==680?300:336;
  if(rd_def&&rd_phrase(d,cx,y+7*s/2,maxw,s*8+1,str,c))return;
  int x=cx-((int)strlen(str)*7-2)*s/2;
  for(;*str;str++,x+=7*s){
    int id=*str>='A'&&*str<='Z'?*str-'A'+10:*str>='0'&&*str<='9'?*str-'0':*str=='.'?37:*str=='!'?43:*str==39?40:-1;
    if(*str=='-')rd_rect(d,x,y+3*s,5*s,s,c);
    if(*str=='@'){
      rd_rect(d,x,y,5*s,7*s,c);rd_rect(d,x-s,y+s,7*s,5*s,c);
      rd_rect(d,x,y+s,5*s,5*s,0x071524);
      rd_rect(d,x+s,y+2*s,3*s,3*s,c);rd_rect(d,x+2*s,y+3*s,2*s,s,0x071524);
    }
    if(id<0)continue;
    for(int j=0;j<7;j++)for(int i=0;i<5;i++)if(rd_glyph[id][j]&(16>>i)){
      rd_rect(d,x+i*s,y+j*s,s,s+2,0x031120);
      rd_rect(d,x+i*s,y+j*s,s,s,j<4?c:rd_mix_world(c,0x315072,55));
    }
  }
}
static void rd_button(RdPanel d,int cx,int cy,bool a){
  for(int y=-22;y<=22;y++)for(int x=-22;x<=22;x++){
    int r=x*x+y*y;
    if(r>484)continue;
    unsigned c=r>400?0x03101c:r>361?(a?0x82ee78:0xff9486):
      rd_mix_world(a?0x48ce44:0xff5245,a?0x087924:0xbb1521,(y+20)*6);
    d.p[(cy+y)*d.w+cx+x]=0xff000000|c;
  }
  if(!rd_phrase(d,cx,cy,31,36,a?"ICON_A":"ICON_B",0xffffff))
    rd_label(d,cx,cy-11,3,a?"A":"B",0xffffff);
}
static void rd_menu_legend(RdPanel d,int y,bool back){
  int x=back?225:350;
  rd_button(d,x,y,true);
  rd_rect(d,x+32,y-15,96,30,0x203953);
  rd_label(d,x+80,y-7,2,"START",0xe4f6ff);
  rd_phrase(d,x+224,y,174,30,"OK_MENU",0xe4f6ff);
  if(back){
    rd_button(d,616,y,false);
    rd_phrase(d,731,y,164,30,"VOLTAR",0xe4f6ff);
  }
}
static void rd_dynamic(RdPanel d,int x,int y,int row,int col,int count,int size,unsigned ink){
  char buf[33];int len=0;
  for(int i=0;i<count;i++){
    char ch=rd_char(rd_map[row*32+col+i]);
    if(ch!=' '||len)buf[len++]=ch;
  }
  while(len&&buf[len-1]==' ')len--;
  buf[len]=0;rd_label(d,x,y,size,buf,ink);
}
#define RD_GOLD 0xffc356
#define RD_ICE 0xdaf7ff
#define RD_SKY 0x67d8ff
static void rd_front_draw(void){
  RdPanel d={rd_screen,1024,896};
  for(int i=0;i<1024*896;i++){
    int y=i/1024;
    unsigned c=rd_back[i];
    if(rd_page!=2)c=rd_mix_world(0x030d1e,c,rd_page==4&&y<300?26+194*(300-y)/300:y<300?26+(300-y)/10:26);
    d.p[i]=rd_classic?0xff000000:0xff000000|c;
  }
  if(rd_page==1){
    rd_label(d,512,218,6,"RAIDEN TRAD",RD_ICE);
    rd_rect(d,322,296,380,3,RD_GOLD);
    rd_label(d,512,360,4,"@ 1992 TOEI ANIMATION",RD_ICE);
    rd_label(d,512,410,4,"@ 1992 MICRONICS",RD_ICE);
    rd_label(d,512,522,3,"PRESENTED BY",RD_SKY);
    rd_label(d,512,568,4,"ELECTRO BRAIN CORP.",RD_ICE);
    rd_label(d,512,674,3,"LICENSED BY NINTENDO",RD_SKY);
  }else if(rd_page==2){
    rd_menu_legend(d,725,false);
    rd_label(d,512,788,3,"@ 1992 TOEI ANIMATION   @ 1992 MICRONICS",RD_ICE);
    rd_label(d,512,828,3,"@ 1992 ELECTRO BRAIN CORP.",RD_ICE);
  }else if(rd_page==3){
    rd_label(d,512,85,7,"TOP 10",RD_GOLD);
    rd_label(d,325,186,3,"RANK",RD_SKY);rd_label(d,650,186,3,"SCORE",RD_SKY);
    for(int i=0;i<10;i++){
      int y=242+i*59;
      rd_rect(d,214,y-12,596,52,i%2?0x0d1c30:0x122840);
      rd_dynamic(d,325,y,6+i*2,11,2,4,i<3?RD_GOLD:RD_SKY);
      rd_dynamic(d,650,y,6+i*2,14,9,4,RD_ICE);
    }
  }else{
    bool menu=rd_page==4;
    rd_label(d,512,menu?334:94,menu?7:6,menu?"RAIDEN TRAD":"CONFIGURATION",RD_ICE);
    for(int i=0;i<(menu?3:7);i++){
      int y=menu?470+i*94:205+i*65;
      bool active=i==rd_focus;
      rd_rect(d,175,y-17,674,menu?70:57,active?0x204563:0x0a192c);
      rd_rect(d,175,y-17,active?9:3,menu?70:57,active?RD_GOLD:0x316589);
      if(menu)rd_dynamic(d,512,y,13+2*i,11,13,5,active?RD_GOLD:RD_ICE);
      else{
        rd_dynamic(d,352,y,7+2*i,13,7,4,active?RD_GOLD:RD_ICE);
        rd_dynamic(d,680,y,7+2*i,20,9,4,active?RD_GOLD:RD_SKY);
      }
    }
    if(!menu){
      rd_label(d,512,707,3,"NAME OF B.G.M.",RD_SKY);
      rd_dynamic(d,512,762,23,8,20,4,RD_ICE);
    }
  }
  if(rd_light<15)for(int i=0;i<1024*896;i++)d.p[i]=0xff000000|rd_mix_world(0,d.p[i],rd_light*256/15);
}

// 8:7 playfield, centred without resampling in a 16:9 composition.
#include "raiden_sidebar.h"
static void rd_sidebars(const uint32_t *center,int width){
  RdPanel d={rd_canvas,1600,900};
  static uint32_t border[900][576];
  static bool composed;
  for(int y=0;y<900;y++){
    if(!composed)for(int x=0;x<288;x++){
      int u=287-x;
      unsigned c=rd_back[(y*896/900)*1024+u];
      c=rd_mix_world(0x030c19,c,36+(x>250?20:0));
      border[y][x]=border[y][575-x]=c;
    }
    memcpy(d.p+y*1600,border[y],288*4);
    memcpy(d.p+y*1600+1312,border[y]+288,288*4);
    if(y>=2&&y<898){
      const uint32_t *line=center+(width==1024?y-2:(y-2)/4)*width;
      uint32_t *out=d.p+y*1600+288;
      if(width==1024)memcpy(out,line,4096);
      else for(int x=0;x<1024;x++)out[x]=line[x/4];
    }else rd_rect(d,288,y,1024,1,0);
  }
  composed=true;
  for(int j=0;j<2;j++){
    int cx=j?1456:144,edge=j?1312:285;
    rd_rect(d,edge,0,3,900,0x245778);
    rd_rect(d,edge,42,3,112,RD_SKY);
    rd_rect(d,edge,746,3,112,RD_GOLD);
    rd_label(d,cx,86,4,j?"TRAD":"RAIDEN",RD_ICE);
    rd_rect(d,cx-66,142,132,2,0x5b96ae);
    rd_label(d,cx,812,2,rd_classic?(j?"HD":"CLASSIC"):(j?"EDITION":"DEFINITIVE"),RD_SKY);
  }
  if(rd_page||(!rd_duo&&g_ram[0x1c80]!=1)||g_ram[0x1c7f]>7||!rd_any)return;
  rd_side_stats(d);
}
