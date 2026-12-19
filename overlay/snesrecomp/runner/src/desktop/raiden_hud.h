#pragma once
// One marker per visible BG3 cell, populated from the winning pixels only.
typedef struct {int x,y,id,light;} RdLetter;
static RdLetter rd_hud[32][32];
static const uint8_t rd_glyph[47][7]={
 {14,27,27,27,27,27,14},{4,12,28,12,12,12,30},{30,3,3,14,24,24,31},
 {30,3,3,14,3,3,30},{6,14,22,22,31,6,6},{31,24,24,30,3,3,30},
 {14,24,24,30,27,27,14},{31,3,6,6,12,12,12},{14,27,27,14,27,27,14},
 {14,27,27,15,3,3,14},
 [10]={14,27,27,31,27,27,27},[11]={30,27,27,30,27,27,30},
 [12]={15,24,24,24,24,24,15},[14]={31,24,24,30,24,24,31},
 [16]={15,24,24,27,27,27,15},[21]={24,24,24,24,24,24,31},
 [23]={17,25,29,31,23,19,17},[24]={14,27,27,27,27,27,14},
 [25]={30,27,27,30,24,24,24},[27]={30,27,27,30,28,30,27},
 [28]={15,24,24,14,3,3,30},[29]={31,14,14,14,14,14,14},
 [30]={27,27,27,27,27,27,14},[37]={0,0,0,0,0,12,12},
 [13]={30,27,27,27,27,27,30},[15]={31,24,24,30,24,24,24},
 [17]={27,27,27,31,27,27,27},[18]={31,14,14,14,14,14,31},
 [19]={7,3,3,3,3,27,14},[20]={27,27,30,28,30,27,27},
 [22]={17,27,31,31,27,27,27},[26]={14,27,27,27,31,14,3},
 [31]={27,27,27,27,27,14,4},[32]={27,27,27,31,31,27,17},
 [33]={27,27,14,4,14,27,27},[34]={27,27,27,14,4,4,4},
 [35]={31,3,6,12,24,24,31},[38]={0,0,0,0,0,12,8},
 [40]={12,12,8,0,0,0,0},[43]={14,14,14,4,4,0,4},
 [45]={4,4,14,14,31,21,10},[46]={0,0,17,10,4,10,17}
};
static bool rd_hud_record(int x,int y,int sx,int sy,int attr,int light){
  int id=attr-0x2100;
  bool ending=g_ram[0x1c7f]==8;
  if(!ending&&(id==13||id==15||(id>=17&&id<=20)||id==22||id==26||
               (id>=31&&id<=35)||id==38||id==40||id==43))return false;
  if((unsigned)id>=47||(!rd_glyph[id][0]&&id!=37&&id!=38&&id!=46))return false;
  int u=(sx&255)/8,v=(sy&255)/8;
  if(v>=28&&!ending)return false;
  rd_hud[v][u]=(RdLetter){x-(sx&7),y-1-(sy&7),id,light};
  return true;
}
static int rd_ink(int id,int x,int y){
  if(x<0||y<0||x>=25||y>=21)return 0;
  return (rd_glyph[id][y/3]>>(4-x/5))&1;
}
static void rd_hud_draw(uint32_t *dst){
  for(int v=0;v<32;v++)for(int u=0;u<32;u++){
    RdLetter g=rd_hud[v][u];
    if(!g.light)continue;
    int id=g.id;
    bool gold=g_ram[0x1c7f]==8?rd_hud[v][rd_def?23:21].id==43:(v==9||v==17||v==26);
    for(int j=-2;j<25;j++)for(int i=-2;i<28;i++){
      int x=g.x*4+i+3,y=g.y*4+j+5;
      if((unsigned)x>=1024||(unsigned)y>=896)continue;
      uint32_t c=0;
      if(rd_ink(id,i,j)){
        c=gold?(j<9?0xffdc62:0xff9224):(j<9?0xf7ffff:0x98d7fb);
        if(!rd_ink(id,i,j-1))c=gold?0xfff9cc:0xffffff;
        if(!rd_ink(id,i,j+1))c=gold?0xc64b13:0x4475ad;
        if(id==45)c=(i>=10&&i<15)?0xd6faff:(j>17?0x27eaff:0xff342c);
      }else{
        for(int dy=-3;dy<=2&&!c;dy++)for(int dx=-2;dx<=2;dx++)
          if(rd_ink(id,i+dx,j+dy)){c=0x081325;break;}
      }
      if(rd_def&&c&&g_ram[0x1c7f]<8&&id<10&&rd_ink(id,i,j)){
        // Distinct score, reserve and bomb colours with a bevel for contrast.
        uint32_t top=v==26?0xffed91:v==2?0xbafff3:0xffffff;
        uint32_t base=v==26?0xff850f:v==2?0x16c9d6:0x6ab6ff;
        c=rd_mix_world(top,base,j*12);
        if(!rd_ink(id,i,j-1))c=0xffffff;
        if(!rd_ink(id,i,j+1))c=rd_mix_world(base,0x081325,95);
      }
      if(rd_duo&&id==45&&u>=22&&c==0xff342c)c=0x2192ff;
      if(c)dst[y*1024+x]=rd_mix_world(0,c,g.light*256/15);
    }
  }
}
