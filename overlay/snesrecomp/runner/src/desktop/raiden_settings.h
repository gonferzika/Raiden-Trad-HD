#pragma once
// The ROM remains on its Configuration screen while this panel has focus.
extern bool rd_configuration(void);
extern void rd_video_options(bool classic,bool wide);
static SDL_AtomicInt rd_sound_mode;
extern void rd_set_language(int);
static int rd_settings[5]; // compatible with preferencias.txt: aspect, audio, size, art
static const char *rd_sizes[]={"TELA CHEIA","1280 X 720","1600 X 900","1920 X 1080","2560 X 1440","3840 X 2160"};
static const int rd_width[]={0,1280,1600,1920,2560,3840};
static void rd_settings_init(void){
  rd_settings[0]=!(getenv("RAIDEN_WIDE")&&atoi(getenv("RAIDEN_WIDE")));
  rd_settings[1]=!(getenv("RAIDEN_AUDIO")&&!strcmp(getenv("RAIDEN_AUDIO"),"HD"));
  rd_settings[2]=0;
  if(!g_config.fullscreen)for(int i=1;i<=5;i++)
    if(g_config.window_width==rd_width[i])rd_settings[2]=i;
  rd_settings[3]=getenv("RAIDEN_CLASSIC")&&atoi(getenv("RAIDEN_CLASSIC"));
  const char *locale=getenv("RAIDEN_LANG");
  int lang=locale?atoi(locale):1;
  rd_set_language(rd_settings[4]=(unsigned)lang<10?lang:0);
  SDL_SetAtomicInt(&rd_sound_mode,rd_settings[1]+1);
}
static bool rd_persist(void){
  FILE *f=fopen("preferencias.tmp","w");
  if(!f)return false;
  bool ok=fprintf(f,"%d\n%d\n%d\n%d\n%d\n",rd_settings[0],rd_settings[1],rd_settings[2],rd_settings[3],rd_settings[4])>0;
  if(fclose(f)||!ok)return false;
  return SDL_RenamePath("preferencias.tmp","preferencias.txt");
}
static bool rd_change_size(int size){
  if(!HeadlessCapture_Enabled()){
    if(!SDL_SetWindowFullscreen(g_window,size==0))return false;
    SDL_SyncWindow(g_window);
    if(size){
      if(!SDL_SetWindowSize(g_window,rd_width[size],rd_width[size]*9/16))return false;
      SDL_SetWindowPosition(g_window,SDL_WINDOWPOS_CENTERED,SDL_WINDOWPOS_CENTERED);
    }
    g_win_flags&=~(SDL_WINDOW_FULLSCREEN|SNESRECOMP_SDL_WINDOW_FULLSCREEN_DESKTOP);
    if(!size)g_win_flags|=SNESRECOMP_SDL_WINDOW_FULLSCREEN_DESKTOP;
    g_config.fullscreen=!size;
    g_config.window_width=rd_width[size];g_config.window_height=rd_width[size]*9/16;
    RefreshGameCursor(true);
  }
  return true;
}
// Double-layer scrolling in the two empty corridors of stage 6. Leave
// tile boundaries to the ROM so every map DMA and event still runs.
static void rd_transit6(void){
  if(rd_settings[3]||g_ram[0x1c7f]!=5||g_ram[0x1c80]>1||g_ram[0x1c82]<2)return;
  int y=g_ram[0x17]+256*g_ram[0x18];
  int deck=g_ram[0x1d]+256*g_ram[0x1e];
  bool flyover=g_ram[0x1c78]==255&&y>0x9c18&&y<0xa1f0;
  bool approach=y>0x8b20&&y<0x8c40;
  if(!(flyover||approach)||y-deck!=0x700||!(y&7))return;
  if(g_ram[0x2e]!=((y+1)&255)&&g_ram[0x2e]!=(y&255))return;
  if(approach){
    for(int i=0;i<128;i++){
      int t=g_ppu->oam[2*i+1]&511;
      if((g_ppu->oam[2*i]>>8)<224&&t>30&&t!=32&&t!=142)return;
    }
  }
  // Both pilots use world coordinates, even during the automatic flyover.
  // Translate active ships with the deck to keep their screen Y unchanged.
  for(int seat=0;seat<2;seat++){
    if(seat&&g_ram[0x1c80]!=0)break;
    int addr=seat?0x101d:0x1002;
    int ship=g_ram[addr]+256*g_ram[addr+1];
    if(ship-y>=-32&&ship-y<288){
      ship--;
      g_ram[addr]=ship&255;g_ram[addr+1]=ship>>8;
    }
  }
  g_ram[0x17]--;g_ram[0x1d]--;
}
static void rd_options_loop(bool *running,bool config){
  int pos=0;
  uint32 old=~0u;
  int size=rd_settings[2];
  const char *error=NULL;
  bool test=HeadlessCapture_Enabled()&&getenv("RAIDEN_TEST_OPTIONS");
  int step=0;
  rd_pending=rd_arrow=0;
  SetOverlayModal(true);SetAudioPaused(true);
  while(*running){
    PumpOverlayEvents(running,rd_menu_key);
    uint32 now=rd_read_inputs(true),pressed=now&~old;
    int edge=(pressed|(pressed>>12))&4095;old=now;
    if(rd_arrow)edge=rd_arrow;
    rd_arrow=0;
    if(test){
      static const int path[]={0,128,32,128,32,128,32,128,256,32,128,32,32,8};
      edge=step<sizeof(path)/sizeof(*path)?path[step++]:1;
      if(getenv("RAIDEN_TEST_BACK"))edge=1;
    }
    bool confirm=rd_pending==1||(edge&264);
    bool back=rd_pending==2||(edge&1);
    if(back&&config)rd_leave_config=true;
    rd_pending=0;
    if(!*running||back||(confirm&&pos==6))break;
    if(edge&48)pos=(pos+(edge&16?6:1))%7;
    else if(pos==4&&(confirm||(edge&192))){
      rd_set_language(rd_settings[4]=(rd_settings[4]+(edge&64?9:1))%10);
      error=rd_persist()?NULL:"FALHA AO SALVAR AJUSTES";
    }else if(confirm&&pos==5){
      rd_menu_loop(running);
      if(rd_stage_loaded)break;
      SetOverlayModal(true);SetAudioPaused(true);
      old=~0u;rd_pending=rd_arrow=0;
    }else if(pos==3&&(edge&192)){
      size=(size+(edge&64?5:1))%6;
    }else if((pos<3&&(confirm||(edge&192)))||(pos==3&&confirm)){
      if(pos==3&&!rd_change_size(size))error="FALHA AO ALTERAR TELA";
      else{
        if(pos==3)rd_settings[2]=size;
        else rd_settings[(int[]){3,1,0}[pos]]^=1;
        rd_video_options(rd_settings[3],!rd_settings[0]);
        SDL_SetAtomicInt(&rd_sound_mode,rd_settings[1]+1);
        error=rd_persist()?NULL:"FALHA AO SALVAR AJUSTES";
      }
    }
    char rows[15][64]={"VISUAL","AUDIO","FORMATO","TELA","IDIOMA","CONTROLES E CHEATS","OPCOES DO SNES"};
    char values[15][32]={{0}};
    if(!config)strcpy(rows[6],"VOLTAR AO JOGO");
    strcpy(values[0],rd_settings[3]?"CLASSICO HD":"REMASTER");
    strcpy(values[1],rd_settings[1]?"ORIGINAL":"REMASTER");
    strcpy(values[2],rd_settings[0]?"8 X 7":"16 X 9");
    strcpy(values[4],"LANG");
    strcpy(values[3],rd_sizes[size]);
    const char *note=
      pos==6&&config?"SELECT REABRE ESTE MENU":"MENU_KEYS";
    rd_show_menu(0,pos,7,"CONFIGURACAO",error?error:note,rows,values);
    PresentFrozenWithOverlay();SDL_Delay(12);
  }
  rd_hide_menu();SetOverlayModal(false);ResetAudioTimeline();SetAudioPaused(g_paused);
  OverlayNoteClosed();
}
