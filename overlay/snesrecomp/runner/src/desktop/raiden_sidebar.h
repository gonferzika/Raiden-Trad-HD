#pragma once
extern unsigned rd_kills(void);
extern unsigned rd_dps(void);
static void rd_meter_value(RdPanel d,int x,int y,const char *label,unsigned value,unsigned color){
  char digits[16];snprintf(digits,sizeof digits,"%u",value);
  rd_label(d,x,y,3,label,RD_SKY);
  rd_label(d,x,y+40,value>99999?3:value>999?4:5,digits,color);
}
// Decode the four collectible OBJ records once, even without an HD override.
// Their keys identify the original 16x16 pickups in pack/tiles.bin.
static uint32_t rd_pickups[4][16][16];
static void rd_load_pickup(const RdRecord *r){
  static const char keys[][17]={
    "ae4aecea0ab1575c","accbaa73b3a99812", // red spread, blue laser
    "e6dd07402a95d3d1","13d095a66d5dfe43"  // M, H
  };
  for(int k=0;k<4;k++){
    if(memcmp(r->key,keys[k],16))continue;
    for(int y=0;y<16;y++)for(int x=0;x<16;x++){
      const uint8_t *row=r->raw+32*((y/8)*2+x/8)+2*(y%8);
      int index=0;
      for(int b=0;b<4;b++)
        index|=((row[(b/2)*16+b%2]>>(7-x%8))&1)<<b;
      unsigned value=r->palette[index],rgb=0;
      for(int j=0;j<3;j++){
        unsigned channel=(value>>(5*j))&31;
        rgb=(rgb<<8)|((channel<<3)|(channel>>2));
      }
      rd_pickups[k][y][x]=index?0xff000000|rgb:0;
    }
    break;
  }
}
static void rd_gear(RdPanel d,int cx,int y,int seat,bool missile){
  int weapon=g_ram[0x1019+27*seat],rocket=g_ram[0xaf+seat];
  int n=missile?(rocket&15):1+g_ram[0x101a+27*seat],max=missile?4:8;
  if(n>max)n=max;
  unsigned c=missile?(!n?0x597489:(rocket&128)?0x5befb0:0xffac44):weapon?0x53cfff:0xff5447;
  const char *name=missile?(n&&(rocket&128)?"GUIDED":"STRAIGHT"):weapon?"BLUEBEAM":"SPREAD";
  int x=cx-82;
  rd_rect(d,cx-116,y-5,232,72,0x091c30);
  rd_rect(d,cx-116,y-5,3,72,c);
  int item=missile?2+(n&&(rocket&128)):(weapon!=0);
  for(int j=0;j<16;j++)for(int i=0;i<16;i++){
    unsigned pixel=rd_pickups[item][j][i];
    if(!pixel)continue;
    unsigned color=pixel&0xffffff;
    if(!n){
      unsigned gray=((color>>16)+((color>>8)&255)+(color&255))/6;
      color=gray*0x010101;
    }
    rd_rect(d,x-24+3*i,y+7+3*j,3,3,color);
  }
  rd_phrase(d,cx+27,y+13,151,24,name,n?RD_ICE:0x8096ac);
  for(int i=0;i<max;i++)
    rd_rect(d,cx-45+i*(144/max),y+39,144/max-4,9,i<n?c:0x264058);
}
static void rd_side_stats(RdPanel d){
  for(int seat=0;seat<(rd_duo?2:1);seat++){
    int cx=seat?1456:144;
    char score[12];int len=0;
    for(int u=seat?22:0;u<(seat?32:10);u++){
      RdLetter g=rd_hud[1][u];
      if(g.light&&g.id<10)score[len++]='0'+g.id;
    }
    score[len]=0;
    rd_label(d,cx,183,3,seat?"2P SCORE":"1P SCORE",RD_SKY);
    rd_label(d,cx,227,3,score,RD_ICE);
    rd_meter_value(d,cx,293,"LIVES",g_ram[0x1c57+seat],RD_GOLD);
    rd_meter_value(d,cx,398,"BOMBS",g_ram[0x1c59+seat],RD_GOLD);
    if(rd_duo){
      rd_meter_value(d,cx,504,seat?"TEAMDPS":"TEAMKILLS",seat?rd_dps():rd_kills(),RD_ICE);
      rd_gear(d,cx,618,seat,false);
      rd_gear(d,cx,704,seat,true);
    }else{
      rd_meter_value(d,cx,508,"MEDALS",g_ram[0xb2],RD_ICE);
      rd_meter_value(d,cx,643,"STAGE",1+g_ram[0x1c7f],RD_GOLD);
    }
  }
  if(rd_duo){
    char level[2]={(char)('1'+g_ram[0x1c7f]),0};
    rd_phrase(d,111,864,143,23,"STAGE",RD_SKY);
    rd_label(d,206,854,3,level,RD_GOLD);
    return;
  }
  rd_meter_value(d,1456,183,"KILLS",rd_kills(),RD_ICE);
  rd_meter_value(d,1456,298,"DPS",rd_dps(),RD_GOLD);
  rd_phrase(d,1456,400,220,21,"DAMAGE_SEC",0x97b3cc);
  rd_rect(d,1349,450,214,2,0x255375);
  rd_label(d,1456,490,3,"WEAPON",RD_SKY);
  rd_gear(d,1456,556,0,false);
  rd_gear(d,1456,650,0,true);
}
