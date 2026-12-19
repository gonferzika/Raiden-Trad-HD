// Run from Definitiva with the game's actual renderer and station map.
#include <SDL3/SDL.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "raiden_rails.h"

int main(void){
  SDL_Surface *s=SDL_CreateSurface(1408,17408,SDL_PIXELFORMAT_ARGB8888);
  if(!s)return 1;
  SDL_ClearSurface(s,0,0,0,0);
  rd_install_rails7(s);
  FILE *out=fopen("juntas7.dat","wb");
  if(!out)return 2;
  for(int y=0;y<s->h;y+=64)for(int x=0;x<s->w;x+=64){
    uint32_t *p=(uint32_t*)((char*)s->pixels+y*s->pitch)+x;
    int step=s->pitch/4;
    for(int i=0;i<64;i++){
      uint32_t edges[]={p[i],p[63*step+i],p[step*i],p[step*i+63]};
      if(fwrite(edges,4,4,out)!=4)return 3;
    }
  }
  SDL_DestroySurface(s);
  return fclose(out);
}
