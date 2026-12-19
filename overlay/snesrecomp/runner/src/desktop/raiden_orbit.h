#pragma once
// Preserve the original moving stars and their palette cycles even behind OBJ.
static inline bool rd_orbit_pixel(Ppu *p,int x,int y,int y1,uint32_t *dst){
  int sx=x+p->hScroll[0],bright=PPU_brightness(p);
  bool sky=y<-25344;
  RdWorld *m=rd_orbit+(sky?2:0),*carrier=rd_orbit+1;
  // Overlap 32 scanlines on each repeat. Dust moves at half speed.
  int sy=(sky?y-(rd_world_y(p,0,0)>>1):y)&511;
  uint32_t *a=rd_world_at(m,sx,sy);
  if(!a)return false;
  uint32_t *b=sy<32?rd_world_at(m,sx,sy+512):NULL;
  uint32_t *deck=rd_world_at(carrier,x+p->hScroll[1],y1);
  uint32_t *coast=y>=-23824?rd_world_at(rd_airbase+9,sx,y):NULL;
  bool lunar=y<-35328;
  bool station=!lunar&&y<-30464;
  RdWorld *plate=NULL;
  uint32_t *ground=NULL,*overlap=NULL;
  if(lunar){
    rd_sky8++;
    // The ending streams the same damaged carrier as stage six. Its last
    // visible scanline is world Y -40707, in the coordinate system of BG1.
    deck=rd_world_at(carrier,x+p->hScroll[1],y1+16128);
    if(deck&&deck[0]>>24)rd_return8++;
    if(y<-35808&&y>=-40448){
      int j=(-35809-y)/512;if(j>8)j=8;
      plate=rd_lunar+j;
      ground=rd_world_at(plate,sx,y);
      if(ground)plate->hits++;
      if(j)overlap=rd_world_at(plate-1,sx,y);
      // The solid lunar surface covers stars completely outside the transitions.
      if(ground&&!deck&&!overlap&&bright==15&&y<=-36170&&y>=-40090){
        for(int row=0;row<4;row++)memcpy(dst+row*1024,ground+row*(plate->image->pitch/4),16);
        m->hits++;
        return true;
      }
    }
  }
  uint32_t *rail=station?rd_world_at(&rd_station,sx,y):NULL;
  uint32_t *boss=station?rd_world_at(&rd_fortress,x+p->hScroll[1],y1):NULL;
  if(station)rd_space7++;
  if(rail&&rail[0]>>24)rd_station.hits++;
  if(boss&&boss[0]>>24)rd_fortress.hits++;
  m->hits++;
  if(deck&&deck[0]>>24)carrier->hits++;
  uint32_t star=0;
  if(sky){
    const uint16_t *v=PpuRenderVram(p);
    int map=PPU_bgTilemapAdr(p,0)+32*((y>>3)&31)+((sx>>3)&31)+((sx&256)?1024:0);
    unsigned t=v[map&32767];
    if((t>=0x1404&&t<=0x1413)||(lunar&&t>=0x1804&&t<=0x1813)){
      int addr=PPU_bgTileAdr(p,0)+(t&1023)*16+(y&7),bit=7-(sx&7);
      unsigned lo=v[addr&32767]>>bit,hi=v[(addr+8)&32767]>>bit;
      int index=(lo&1)|((lo>>7)&2)|((hi&1)<<2)|((hi>>5)&8);
      if(index){
        unsigned c=p->cgram[((t>>10)&7)*16+index];
        star=((c&31)<<19)|((c&992)<<6)|((c&31744)>>7);
        if(station)rd_stars7++;else rd_stars++;
      }
    }
  }
  for(int j=0;j<4;j++){
    for(int i=0;i<4;i++){
      uint32_t c=a[i];
      if(b)c=rd_mix_world(b[i],c,8*sy+2*j);
      if(coast)c=rd_mix_world(c,coast[i],16*(y+23824)+4*j);
      if(!sky){
        c=rd_glint(c,4*sx+i,4*y+j);
        if(y<-25088)c=rd_mix_world(c,0x030718,-25088-y);
      }else if(star){
        int dx=2*i-3,dy=2*j-3;
        c=rd_mix_world(c,star,256-10*(dx*dx+dy*dy));
      }
      if(ground){
        uint32_t base=ground[i];
        if(overlap)base=rd_mix_world(base,overlap[i],(y-(plate-1)->top)*8+2*j);
        // Reveal the live stars through the black areas at both open ends.
        bool space=y>-36170||y<-40090;
        int l=(base&255)+((base>>8)&255)+((base>>16)&255);
        c=space&&l<48?rd_mix_world(c,base,5*l):base;
      }
      if(rail)c=rd_overlay7(c,rail[i]);
      if(boss)c=rd_overlay7(c,boss[i]);
      if(deck&&deck[i]>>24)c=rd_mix_world(c,deck[i],deck[i]>>24);
      dst[i]=bright==15?c:rd_mix_world(0,c,bright*256/15);
    }
    dst+=1024;
    a+=m->image->pitch/4;
    if(b)b+=m->image->pitch/4;
    if(ground)ground+=plate->image->pitch/4;
    if(overlap)overlap+=(plate-1)->image->pitch/4;
    if(rail)rail+=rd_station.image->pitch/4;
    if(boss)boss+=rd_fortress.image->pitch/4;
    if(deck)deck+=carrier->image->pitch/4;
    if(coast)coast+=rd_airbase[9].image->pitch/4;
  }
  return true;
}
