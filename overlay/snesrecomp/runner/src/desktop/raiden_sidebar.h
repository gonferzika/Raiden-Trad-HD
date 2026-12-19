#pragma once
extern unsigned rd_kills(void);
extern unsigned rd_dps(void);
static void rd_meter_value(RdPanel d,int x,int y,const char *label,unsigned value,unsigned color){
  char digits[16];snprintf(digits,sizeof digits,"%u",value);
  rd_label(d,x,y,3,label,RD_SKY);
  rd_label(d,x,y+40,value>99999?3:value>999?4:5,digits,color);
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
  // Draw a miniature of the active shot pattern or missile.
  for(int j=0;j<48;j++)for(int i=-24;i<=24;i++){
    int u=abs(i),v=j-4;
    unsigned pixel=0;
    if(!missile){
      if(weapon){
        if(u<10&&v>=0&&v<42)pixel=u<3?0xf6ffff:u<6?c:0x1355a1;
      }else if(v>=0&&v<=40){
        int r=SDL_min(u,abs(u-(40-v)/2));
        if(r<=3)pixel=r<2?0xffedd6:c;
      }
    }else if(v>=0){
      if(v<32&&u<=SDL_min(7,1+v/2))pixel=v<10?c:u<3?0xffffff:0x95acc7;
      if(v>=20&&v<=34&&u>=7&&u<7+(v-19)*2/3)pixel=c;
      if(v>32&&u<(45-v)/2)pixel=n?0xffad42:0x465969;
      if((rocket&128)&&v<19&&(u==12||u==13||((v==2||v==17)&&u>8&&u<13)))pixel=c;
    }
    if(pixel)rd_rect(d,x+i,y+6+j,1,1,pixel);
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
