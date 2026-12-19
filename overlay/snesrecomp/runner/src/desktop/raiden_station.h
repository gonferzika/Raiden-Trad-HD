#pragma once
#include "raiden_rails.h"
static RdWorld rd_station,rd_fortress;
static uint64_t rd_space7,rd_stars7;
// Apply a brushed alloy finish at output resolution before installing the
// hand-painted bridge plates. Keep every rail on the original collision grid.
static void rd_station_init(void){
  rd_world_load(&rd_station,"pack/estrutura7.png",0,-35200,352,4352);
  rd_world_load(&rd_fortress,"pack/fortaleza7.png",62,-36626,228,222);
  SDL_Surface *s=rd_station.image;
  if(!s)return;
  for(int y=1;y<s->h-1;y++){
    uint32_t *p=(uint32_t*)((char*)s->pixels+y*s->pitch);
    for(int x=1;x<s->w-1;x++){
      uint32_t c=p[x],a=c>>24;
      if(!a)continue;
      int r=c>>16&255,g=c>>8&255,b=c&255;
      uint32_t grain=x*314159u+y*103123u;
      grain=(grain^(grain>>9))*2654435761u;
      int light=(grain>>28)-8;
      bool ivory=r+15>b&&r>90;
      if(ivory){
        light+=((x&63)==5||(y&127)==5)?28:0;
        light-=((x&63)<4||(y&127)<4)?45:0;
        if(((x+5)&63)<5&&((y+5)&63)<5)light-=55;
      }else if(b>r+12){
        light+=(g>120?22:-8)+(((y&127)==0||(x&127)==0)?14:0);
      }
      if(g>2*r&&g>80)light+=28;
      r=SDL_clamp(r+light+(ivory?13:-8),0,255);
      g=SDL_clamp(g+light+(ivory?6:0),0,255);
      b=SDL_clamp(b+light+(ivory?0:14),0,255);
      p[x]=(a<<24)|(r<<16)|(g<<8)|b;
    }
  }
  rd_install_rails7(s);
  SDL_Surface *art=SDL_LoadPNG("pack/modulos7.png");
  if(!art)return;
  SDL_SetSurfaceBlendMode(art,SDL_BLENDMODE_BLEND);
  const SDL_Rect plates[]={{24,179,579,271},{653,235,577,163},
                           {23,808,582,268},{674,820,534,246}};
  const SDL_Rect layout[]={{0,1040,352,160},{0,1616,352,96},
                           {0,2032,352,160},{16,3088,320,144}};
  for(int i=0;i<4;i++){
    SDL_Rect r=layout[i],to={4*r.x,4*r.y,4*r.w,4*r.h};
    SDL_BlitSurfaceScaled(art,&plates[i],s,&to,SDL_SCALEMODE_LINEAR);
  }
  SDL_DestroySurface(art);
}
static inline uint32_t rd_overlay7(uint32_t c,uint32_t layer){
  unsigned alpha=layer>>24;
  return alpha==255?layer:alpha?rd_mix_world(c,layer,alpha):c;
}
