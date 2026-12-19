#pragma once
// Local IDs correspond to the VRAM signatures in fase4/inventario.csv.
// Derive the assembly origin from any winning tile, including clipped rows.
static bool rd_ruins_unit(int i,int u,int v,int fx,int fy,int slot,int pal){
  if(g_ram[0x1c7f]!=3||i<0||i>99)return false;
  int k=0,w=16,h=16,mirror=0,rot=0;
  if(i<6){
    k=SILO;w=h=46;u+=1-16*((i&1)?1:2*fx);v+=1-16*((i/2+2)%3);
  }else if(i<18){
    static const int cell[]={11,9,10,8,3,5,7,6,4,2,1,0};
    int c=cell[i-6];k=TRACKS;w=58;h=40;u+=3-16*(c%4);v+=4-16*(c/4);
  }else if(i<30){
    h=22;v+=5;
    if(i==18||i==25){k=DART;w=25;u+=3-16*fx;v-=16*(i==18);}
    else if(i==19||i==22||i==21||i==24){
      k=ROLL;mirror=fx;w=i==19||i==22?10:14;u+=(16-w)/2;v-=16*(i==21||i==22);
    }else if(i==23||i==26){k=SWEEP;w=26;u+=3-16*fx;v-=16*(i==26);}
    else{k=BANK4;w=20;mirror=fx;u+=6-16*((i==28||i==29)^fx);v-=16*(i==20||i==29);}
  }else if(i<34){
    k=LENS;mirror=2+i-30;
  }else if(i<40){
    k=PAD4;w=h=42;u+=3-16*((i&1)?(i>=38?1:2*fx):(i>=38?2*fx:1));v+=3-16*(2-(i-34)/2);
  }else if(i<46){
    k=DELTA;w=64;h=38;v+=5;
    if(i==45)u-=16+16*fx;
    else if(i==41||i==44){u-=i==44?24:16+16*fx;v-=32;}
    else{u-=i==40?48*fx:16*(i-41);v-=16;}
  }else if(i==51||i==53||i==56){k=GUN4;mirror=fx;rot=i==53?-1:i==56?1:0;}
  else if(i<57){
    k=ARMOR4;w=60;h=62;
    int outer=i==54||i==50||i==47||i==46;
    u+=2-16*(outer?3*(1-fx):2-fx);
    v+=1-16*(i>=54?0:i>=50?1:i==47||i==48?2:3);
  }else if(i==57){k=FAIRY;mirror=fx;}
  else if(i<83){
    // Each independent arm follows the vertical pivot set by the ROM.
    static const int grid[]={3,1,3,5,1,3,2,8,1,4,0,0,4,0,5,4,7,6,2,0,5,1,1,2,0};
    int c=grid[i-58];
    if(i==68||i==62||i==77||i==59){
      k=i==68||i==62?CAP_L:CAP_R;w=h=32;u-=16*c;v-=16*fy;
    }else{
      k=(i==69||i==66||i==76||i==63||i==73||i==61)?ARM_L:
        (i==71||i==79||i==64||i==58||i==67||i==72)?ARM_R:REACTOR4;
      w=48;h=k==REACTOR4?48:32;u-=16*(c%3);v-=16*(c/3);
    }
  }else if(i==87||i==89||i==90||i==96){
    k=VENT4;mirror=i;
  }else if(i==97||i==98||i==92||i==84){
    k=DOOR4;w=h=32;u-=16*(i==98||i==84);v-=16*(i==92||i==84);
  }else if(i==99){k=POINTS4;w=23;u-=3;}
  else{
    k=POD4;w=64;h=48;mirror=fx;
    int col=i==93||i==85?0:i==88||i==91?1:i==95||i==83?2:3;
    u-=16*(fx?3-col:col);v-=16*(i==85||i==91||i==83||i==86?1:2*fy);
  }
  return rd_unit_add((RdDraw){k,u,v,w,h,rot,slot,pal==7,mirror});
}
