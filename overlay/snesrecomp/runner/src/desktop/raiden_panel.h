#pragma once
static bool rd_menu_visible;
void rd_hide_menu(void){rd_menu_visible=false;}
void rd_show_menu(int page,int pos,int count,const char *title,const char *note,char rows[][64],char values[][32]){
  rd_menu_visible=true;
  RdPanel d={rd_screen,1024,896};
  for(int i=0;i<1024*896;i++)d.p[i]=rd_mix_world(0x030d1e,rd_back[i],42);
  rd_label(d,512,48,5,title,RD_ICE);
  rd_rect(d,108,110,808,3,RD_SKY);
  for(int i=0;i<count;i++){
    int y=count==7?166+i*88:(page?138:151)+i*(page?43:70);
    bool active=i==pos;
    rd_rect(d,108,y-10,808,page?39:60,active?0x204563:0x0a192c);
    rd_rect(d,108,y-10,active?8:3,page?39:60,active?RD_GOLD:0x316589);
    int z=page?3:4;
    if(!rd_phrase(d,370,y+7*z/2,465,z*8+1,rows[i],active?RD_GOLD:RD_ICE))rd_label(d,147+((int)strlen(rows[i])*7-2)*z/2,y,z,rows[i],active?RD_GOLD:RD_ICE);
    if(values[i][0])rd_label(d,770,y,3,values[i],active?RD_GOLD:RD_SKY);
  }
  rd_label(d,512,778,3,note,!strcmp(note,"STAGE_ASK")?RD_GOLD:RD_SKY);
  rd_menu_legend(d,848,true);
  if(count==9&&HeadlessCapture_Enabled()&&getenv("RAIDEN_TEST_STAGES")&&pos==7){
    SDL_Surface *img=SDL_CreateSurfaceFrom(1024,896,SDL_PIXELFORMAT_ARGB8888,rd_screen,4096);
    if(img){SDL_SavePNG(img,!strcmp(note,"STAGE_ASK")?"confirmar.png":"seletor.png");SDL_DestroySurface(img);}
  }
  if(count==7&&HeadlessCapture_Enabled()&&getenv("RAIDEN_TEST_OPTIONS")){
    SDL_Surface *img=SDL_CreateSurfaceFrom(1024,896,SDL_PIXELFORMAT_ARGB8888,rd_screen,4096);
    if(img){SDL_SavePNG(img,pos?"ajustes.png":"visual.png");SDL_DestroySurface(img);}
  }
  if(getenv("RAIDEN_TEST_INPUT")&&getenv("RAIDEN_OPEN_MENU")){
    SDL_Surface *shot=SDL_CreateSurfaceFrom(1024,896,SDL_PIXELFORMAT_ARGB8888,rd_screen,4096);
    if(shot){SDL_SavePNG(shot,page?"pad-test.png":"cheats-test.png");SDL_DestroySurface(shot);}
  }
}
