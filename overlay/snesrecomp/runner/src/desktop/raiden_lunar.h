#pragma once
// Pieces ordered as in fase8/objetos.py. OAM coordinates are the leading
// corner of each 16x16 component, even when only a few pixels are visible.
static bool rd_lunar_unit(int i,int u,int v,int fx,int slot,int pal){
  if(g_ram[0x1c7f]!=7||i<0||i>=30)return false;
  int k,w,h,variant=0;
  if(i<=8){
    k=LASER8;w=48;h=47;u-=16*(i%3);v+=1-16*(i/3);
  }else if(i<=10){
    k=NOZZLE8;w=32;h=30;u-=16*fx;v-=16*(i-9);
  }else if(i<=21){
    static const int col[]={32,48,64,32,48,64,0,16,32,8,24};
    int j=i-11;
    k=HULL8;w=80;h=63;
    u-=fx?64-col[j]:col[j];v+=1-16*(j/3);
  }else if(i<=25){
    k=SHIELD8;w=48;h=31;
    u-=i&1?16:32*fx;v-=16*(i>=24);
  }else{
    k=POD8;w=h=32;variant=fx;
    u-=16*((i&1)^fx);v-=16*(i>=28);
  }
  return rd_unit_add((RdDraw){k,u,v,w,h,0,slot,pal==7,variant});
}
