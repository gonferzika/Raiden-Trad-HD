#pragma once
// Indices are the VRAM signatures listed in fase5/inventario.csv.
static bool rd_airbase_unit(Ppu *p,int i,int u,int v,int fx,int slot,int pal){
  if((g_ram[0x1c7f]!=4&&!((g_ram[0x1c7f]==5||g_ram[0x1c7f]==7)&&i>=5&&i<=12))||i<0||i>=46)return false;
  int k,w=16,h=16,variant=0;
  if(i==1){
    k=LENS;variant=3;
  }else if(i<5){
    k=RAIL5;u+=1-16*(i==0||i==4);v+=3-16*(i==0||i==2);w=30;h=28;
  }else if(i<=12){
    k=BOMBER5;w=80;h=37;
    int col=(i==8||i==9)?4*fx:(i==6||i==10||i==12)?2:1+2*fx;
    u-=16*col;
    v+=6-(i==9?8:i==8?24:i>=11?0:i==5||i==10?16:32);
  }else if(i==35||i==40||i==17){
    k=CANNON5;w=30;h=45;u+=1-16*fx;v-=i==35?0:i==40?16:32;
  }else if(i==27||i==39){
    k=BEACON5;u+=4;v++;w=10;h=15;variant=i;
  }else if(i==23||i==24||i==25||i==30||i==31||i==36||i==37||i==42||i==45){
    k=WING5;w=64;h=26;variant=fx;
    int col=i==37||i==31?0:i==23?1:i==30||i==45?2:3;
    if(i==25||i==42){
      // The two middle columns share the same pattern. OAM stores the
      // four columns in screen order even on the mirrored side.
      int prev=slot?p->oam[2*slot-1]&511:-1;
      bool second=prev==352||prev==322||prev==324;
      col=1+(second^fx);
    }
    u-=16*(fx?3-col:col);
    v+=2-16*(i==31||i==23||i==30||i==24);
  }else{
    // Both halves of a mirrored pair resolve to a single hull command.
    int col,row;
    switch(i){
      case 44:col=3*fx;row=0;break;
      case 41:col=3*fx;row=1;break;
      case 43:col=1+fx;row=1;break;
      case 38:col=3*fx;row=2;break;
      case 34:col=1+fx;row=2;break;
      case 29:
        // When the beacons close, tile 266 covers both outer columns.
        // Match its left sibling at the same screen Y even if occluded.
        col=0;row=3;
        for(int j=0;j<128;j++){
          if((p->oam[2*j+1]&511)==266 && (p->oam[2*j]>>8)==(v&255) &&
             (p->oam[2*j]&255)==((u-48)&255)){col=3;break;}
        }
        break;
      case 33:case 26:case 32:
        col=i==33?1:i==26?2:3;row=3;break;
      case 20:case 22:case 15:case 16:
        col=i==20?0:i==22?1:i==15?2:3;row=4;break;
      case 13:col=3*fx;row=5;break;
      case 18:col=1+fx;row=5;break;
      case 14:col=3*fx;row=6;break;
      case 19:case 21:case 28:
        k=GATE5;w=32;h=12;u-=16*fx;v+=4;variant=i;
        return rd_unit_add((RdDraw){k,u,v,w,h,0,slot,pal==4,variant});
      default:return false;
    }
    k=HULL5;u-=16*col;v+=4-16*row;w=64;h=108;
  }
  return rd_unit_add((RdDraw){k,u,v,w,h,0,slot,pal==(i<13?7:4),variant});
}
