#pragma once
// SDL3 controllers and raw HID devices. A profile uses physical inputs, so it
// remains usable even when the OS does not supply an SDL gamepad mapping.
typedef struct {
  SDL_JoystickID id;
  char guid[33];
  int dead, key[12];
} RdProfile;
static RdProfile rd_profiles[2];
static int rd_help[2],rd_switch,rd_pending,rd_arrow;
static const char *rd_names[]={"B  DISPARO","Y  BOMBA","SELECT","START","CIMA","BAIXO","ESQUERDA","DIREITA","A","X","L","R"};
static const int rd_order[]={4,5,6,7,0,1,8,9,10,11,2,3};

static SDL_Joystick *rd_pad_device(int s){
  GamepadInfo *g=g_gamepad+s;
  if(g->joystick_id==(SDL_JoystickID)-1)return NULL;
  return SDL_GetJoystickFromID(g->joystick_id);
}
static void rd_path(char *path,int s){
  snprintf(path,80,"pad-%s-%d.txt",rd_profiles[s].guid,s+1);
}
static void rd_profile(int s,SDL_Joystick *j){
  RdProfile *p=rd_profiles+s;
  SDL_JoystickID id=j?SDL_GetJoystickID(j):0;
  if(p->id==id)return;
  *p=(RdProfile){.id=id,.dead=30};
  if(!j)return;
  SDL_GUIDToString(SDL_GetJoystickGUID(j),p->guid,33);
  char path[80];rd_path(path,s);
  FILE *f=fopen(path,"r");
  if(!f)return;
  int k;
  if(fscanf(f,"%d",&k)==1&&k>=10&&k<=90)p->dead=k;
  for(int i=0;i<12;i++)
    if(fscanf(f,"%d",&k)==1&&k>=-1&&k<=448)p->key[i]=k;
  fclose(f);
}
static bool rd_store(int s){
  if(!rd_profiles[s].id)return false;
  char path[80];rd_path(path,s);
  FILE *f=fopen(path,"w");
  if(!f)return false;
  fprintf(f,"%d",rd_profiles[s].dead);
  for(int i=0;i<12;i++)fprintf(f," %d",rd_profiles[s].key[i]);
  fprintf(f,"\n");
  return fclose(f)==0;
}
// Codes 1..256 buttons, 257..384 signed axes, 385..448 hat directions.
static bool rd_read(SDL_Joystick *j,int code,int dz){
  if(!j||code<=0)return false;
  int b=code-1;
  if(b<256)return b<SDL_GetNumJoystickButtons(j)&&SDL_GetJoystickButton(j,b);
  if(b<384){
    int a=(b-256)/2;
    if(a>=SDL_GetNumJoystickAxes(j))return false;
    int v=SDL_GetJoystickAxis(j,a);
    return ((b&1)?v:-v)>dz;
  }
  int h=(b-384)/4;
  return h<SDL_GetNumJoystickHats(j)&&(SDL_GetJoystickHat(j,h)&(1<<(b%4)));
}
static int rd_direction(int x,int y,int dz){
  return (x<-dz?64:x>dz?128:0)|(y<-dz?16:y>dz?32:0);
}
static uint32 rd_read_inputs(bool menu){
  uint32 word=g_input_state;
  for(int s=0;s<2;s++){
    SDL_Joystick *j=rd_pad_device(s);
    rd_profile(s,j);
    if(!j||!SDL_JoystickConnected(j))continue;
    RdProfile *p=rd_profiles+s;
    int dz=p->dead*32767/100;
    SDL_Gamepad *pad=SDL_GetGamepadFromID(p->id);
    int bits=0;
    if(pad){
      bits=(g_pad_buttons>>(s*12))&4095;
      bits|=rd_direction(SDL_GetGamepadAxis(pad,SDL_GAMEPAD_AXIS_LEFTX),
                         SDL_GetGamepadAxis(pad,SDL_GAMEPAD_AXIS_LEFTY),dz);
    }else{
      static const int button[]={0,2,6,7,11,12,13,14,1,3,4,5};
      for(int i=0;i<12;i++)if(rd_read(j,button[i]+1,dz))bits|=1<<i;
      if(SDL_GetNumJoystickAxes(j)>=2)
        bits|=rd_direction(SDL_GetJoystickAxis(j,0),SDL_GetJoystickAxis(j,1),dz);
      if(SDL_GetNumJoystickHats(j)){
        int h=SDL_GetJoystickHat(j,0);
        bits|=(h&1?16:0)|(h&2?128:0)|(h&4?32:0)|(h&8?64:0);
      }
    }
    for(int i=0;i<12;i++)if(p->key[i]){
      bits&=~(1<<i);
      if(rd_read(j,p->key[i],dz))bits|=1<<i;
    }
    if(menu){
      // Use the face labels for menus, independent of the SNES action layout.
      bits&=~257;
      if(pad){
        SDL_GamepadButton a=SDL_GAMEPAD_BUTTON_SOUTH,b=SDL_GAMEPAD_BUTTON_EAST;
        if(SDL_GetGamepadButtonLabel(pad,a)==SDL_GAMEPAD_BUTTON_LABEL_B){
          a=SDL_GAMEPAD_BUTTON_EAST;b=SDL_GAMEPAD_BUTTON_SOUTH;
        }
        if(SDL_GetGamepadButton(pad,a))bits|=256;
        if(SDL_GetGamepadButton(pad,b))bits|=1;
      }else{
        if(rd_read(j,1,dz))bits|=256;
        if(rd_read(j,2,dz))bits|=1;
      }
    }
    word|=(uint32)bits<<((s^rd_switch)*12);
  }
  return word;
}
static uint32 rd_inputs(void){return rd_read_inputs(false);}
static bool rd_stage_loaded,rd_leave_config;
extern int rd_menu_screen(void);
extern int rd_menu_cursor(void);
static bool rd_start_stage(int stage){
  if(stage<1||stage>8)return false;
  char path[40];sprintf(path,"pack/fase%d.state",stage);
  if(!RtlLoadSnapshot(path))return false;
  GameReset();
  g_ram[0x1c59]=3; // Entry saves from the bot may have spent every bomb.
  if(HeadlessCapture_Enabled())fprintf(stderr,"[STAGE] %d RAM=%d lives=%d bombs=%d\n",stage,g_ram[0x1c7f],g_ram[0x1c57],g_ram[0x1c59]);
  rd_stage_loaded=true;rd_leave_config=false;
  return true;
}
static uint32 rd_front_input(uint32 word){
  static unsigned pulses;
  int page=rd_menu_screen();
  if(page!=5){rd_leave_config=false;pulses=0;}
  if(page!=2&&page!=4&&page!=5)return word;
  uint32 menu=rd_read_inputs(true);
  if(g_overlay_release_mask&0x109109u)menu&=~0x109109u;
  if(page==5&&(menu&(1u|4096u)))rd_leave_config=true;
  if(rd_leave_config){
    // Navigate to the cartridge's Exit row, leaving the selected values intact.
    if(++pulses>90){rd_leave_config=false;pulses=0;return 0;}
    if(pulses%5!=2)return 0;
    return rd_menu_cursor()==6?8:32;
  }
  for(int seat=0;seat<2;seat++){
    uint32 mask=(menu>>(12*seat))&4095;
    word&=~(257u<<(12*seat));
    if(mask&256)word|=8u<<(12*seat);
  }
  return word;
}
static bool rd_in_play(void){
  return g_ram[0x1c7f]<8&&g_ram[0x1c82]>=2&&g_ram[0x1c80]<=1;
}
static uint32 rd_cheats(uint32 word,unsigned frame){
  if(!(rd_help[0]|rd_help[1])||!rd_in_play())return word;
  for(int s=0;s<(g_ram[0x1c80]?1:2);s++){
    if((rd_help[s]&1)&&g_ram[0x1c57+s]<3)g_ram[0x1c57+s]=3;
    if((rd_help[s]&2)&&g_ram[0x1c59+s]<3)g_ram[0x1c59+s]=3;
    if((rd_help[s]&4)&&frame%6<3)word|=1u<<(12*s);
  }
  return word;
}
static void rd_binding(char *dst,int code){
  if(code<=0)strcpy(dst,code?"OFF":"AUTO");
  else if(code<=256)sprintf(dst,"B%d",code);
  else if(code<=384)sprintf(dst,"AX%d %s",1+(code-257)/2,(code&1)?"NEG":"POS");
  else sprintf(dst,"POV %d %c",1+(code-385)/4,"URDL"[(code-385)%4]);
}
extern void rd_show_menu(int page,int pos,int count,const char *title,const char *note,char rows[][64],char values[][32]);
extern void rd_hide_menu(void);
static void rd_menu_key(int key,int repeat){
  if(repeat)return;
  if(key==SDLK_ESCAPE||key==SDLK_HOME||key==SDLK_Z)rd_pending=2;
  if(key==SDLK_DELETE)rd_pending=3;
  if(key==SDLK_RETURN||key==SDLK_X)rd_pending=1;
  if(key==SDLK_UP)rd_arrow=16;
  if(key==SDLK_DOWN)rd_arrow=32;
  if(key==SDLK_LEFT)rd_arrow=64;
  if(key==SDLK_RIGHT)rd_arrow=128;
}
#include "raiden_pad_test.h"
static void rd_menu_loop(bool *running){
  int page=0,pos=0,player=0,listen=-1;
  int stage=g_ram[0x1c7f]<8?1+g_ram[0x1c7f]:1;
  bool ask=false,stage_error=false;
  bool testing=HeadlessCapture_Enabled()&&getenv("RAIDEN_TEST_STAGES");
  int tick=0;
  rd_stage_loaded=false;
  bool held[449]={0},done=false,failed=false;
  uint32 old=~0u;
  rd_pending=0;
  SetOverlayModal(true);SetAudioPaused(true);
  while(*running&&!done){
    if(rd_virtual[0])rd_test_drive();
    PumpOverlayEvents(running,rd_menu_key);
    uint32 both=rd_read_inputs(true);
    uint32 nav=both,press=nav&~old,edge=(press|(press>>12))&4095;
    if(rd_arrow)edge=rd_arrow;
    rd_arrow=0;old=nav;
    if(testing){
      static const int path[]={16,16,128,256,1,8,256};
      if(!tick)stage=8;
      edge=tick<7?path[tick++]:1;
    }
    int s=player^rd_switch;
    RdProfile *p=rd_profiles+s;
    SDL_Joystick *j=rd_pad_device(s);
    int count=page?15:9;
    if(listen>=0){
      if(!j||rd_pending==2||((edge&12)==12))listen=-1;
      else for(int k=1;k<=448;k++){
        bool now=rd_read(j,k,19000);
        if(now&&!held[k]){
          // Remove the default action of the button just reassigned.
          unsigned actions=(press>>(12*player))&4095;
          for(int i=0;i<12;i++)
            if(p->key[i]==k||(!p->key[i]&&(actions&(1u<<i))))p->key[i]=-1;
          p->key[listen]=k;failed=!rd_store(s);listen=-1;old=~0u;break;
        }
        held[k]=now;
      }
    }else if(ask){
      if(rd_pending==2||(edge&1))ask=false;
      else if(rd_pending==1||(edge&264)){
        done=rd_start_stage(stage);
        stage_error=!done;ask=false;
      }
    }else if(rd_pending==2||(edge&1)){
      if(page){page=0;pos=4;}else done=true;
    }else if(!page&&pos==7&&(edge&192)){
      stage=1+(stage-1+(edge&64?7:1))%8;stage_error=false;
    }else if(edge&48){
      stage_error=false;
      pos=(pos+((edge&16)?count-1:1))%count;
    }else if(page&&pos<12&&rd_pending==3&&j){
      p->key[rd_order[pos]]=-1;failed=!rd_store(s);
    }else if(rd_pending==1||(edge&264)||((edge&192)&&((!page&&pos<4)||(page&&pos==12)))){
      if(!page){
        if(pos==0)player^=1;
        else if(pos<=3)rd_help[player]^=1<<(pos-1);
        else if(pos==4){page=1;pos=0;old=~0u;}
        else if(pos==5)rd_switch^=1;
        else if(pos==6)rd_help[0]=rd_help[1]=0;
        else if(pos==7){ask=true;stage_error=false;}
        else done=true;
      }else if(pos==14){page=0;pos=4;}
      else if(j){
        if(pos<12){
          listen=rd_order[pos];
          for(int k=1;k<=448;k++)held[k]=rd_read(j,k,19000);
        }else if(pos==12){
          p->dead+=edge&64?-5:5;
          if(p->dead<10)p->dead=90;
          if(p->dead>90)p->dead=10;
          failed=!rd_store(s);
        }else{
          memset(p->key,0,sizeof p->key);p->dead=30;failed=!rd_store(s);
        }
      }
    }
    rd_pending=0;
    if(done)break;
    count=page?15:9;
    s=player^rd_switch;p=rd_profiles+s;j=rd_pad_device(s);
    char rows[15][64]={"JOGADOR","VIDAS INFINITAS","BOMBAS INFINITAS","TIRO AUTOMATICO","CONFIGURAR CONTROLE","TROCAR CONTROLES","DESLIGAR CHEATS","STAGE_MENU","VOLTAR"};
    char values[15][32]={{0}},title[40],note[60];
    if(page)sprintf(title,"CONTROL%d",player+1);
    else strcpy(title,"CONTROLES E CHEATS");
    if(!page){
      sprintf(values[0],"P%d",player+1);
      sprintf(values[7],"%d",stage);
      for(int i=1;i<=3;i++)strcpy(values[i],rd_help[player]&(1<<(i-1))?"ON":"OFF");
      strcpy(values[4],!j?"SEM PAD":SDL_GetGamepadFromID(p->id)?"GAMEPAD":"JOYSTICK");
      strcpy(values[5],rd_switch?"P2  P1":"P1  P2");
    }else{
      for(int i=0;i<12;i++){
        strcpy(rows[i],rd_names[rd_order[i]]);
        rd_binding(values[i],p->key[rd_order[i]]);
      }
      strcpy(rows[12],"ZONA MORTA");sprintf(values[12],"%d - 100",p->dead);
      strcpy(rows[13],"RESTAURAR PADRAO");strcpy(rows[14],"VOLTAR");
      if(listen>=0)strcpy(values[pos],"AGUARDANDO");
    }
    strcpy(note,listen>=0?"MOVA OU APERTE NO CONTROLE    ESC CANCELA":
      failed?"FALHA AO SALVAR PERFIL":page&&!j?"CONECTE O CONTROLE    ESC VOLTA":
      page?"MENU_BIND":ask?"STAGE_ASK":stage_error?"STAGE_FAIL":"MENU_KEYS");
    rd_show_menu(page,pos,count,title,note,rows,values);
    PresentFrozenWithOverlay();SDL_Delay(12);
  }
  rd_hide_menu();SetOverlayModal(false);ResetAudioTimeline();SetAudioPaused(g_paused);
  OverlayNoteClosed();
}

