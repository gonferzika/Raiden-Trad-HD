#pragma once
// Only used during explicit headless integration tests, in an isolated profile.
static SDL_Joystick *rd_virtual[2];
static int rd_test_step;
static SDL_Joystick *rd_attach(int s){
  SDL_VirtualJoystickDesc desc;
  SDL_INIT_INTERFACE(&desc);
  desc.type=s?SDL_JOYSTICK_TYPE_ARCADE_STICK:SDL_JOYSTICK_TYPE_GAMEPAD;
  desc.naxes=6;desc.nbuttons=s?24:15;desc.nhats=1;
  desc.name=s?"Raiden raw arcade fixture":"Raiden gamepad fixture";
  SDL_JoystickID id=SDL_AttachVirtualJoystick(&desc);
  return id?SDL_OpenJoystick(id):NULL;
}
static void rd_test_begin(void){
  if(!HeadlessCapture_Enabled()||!getenv("RAIDEN_TEST_INPUT"))return;
  if(!SDL_InitSubSystem(SDL_INIT_GAMEPAD))return;
  SDL_SetHint(SDL_HINT_JOYSTICK_ALLOW_BACKGROUND_EVENTS,"1");
  for(int s=0;s<2;s++)rd_virtual[s]=rd_attach(s);
  if(!rd_virtual[1])rd_virtual[0]=NULL;
}
static void rd_test_tick(unsigned frame){
  if(!rd_virtual[0]||frame>55)return;
  SDL_Joystick *a=rd_virtual[0],*b=rd_virtual[1];
  if(frame==5){
    SDL_SetJoystickVirtualButton(a,1,true);
    SDL_SetJoystickVirtualAxis(a,0,-21000);
    SDL_SetJoystickVirtualHat(b,0,SDL_HAT_RIGHTUP);
    SDL_SetJoystickVirtualButton(b,2,true);
  }
  if(frame==10){
    SDL_SetJoystickVirtualButton(a,1,false);
    SDL_SetJoystickVirtualAxis(a,0,3300);
    SDL_SetJoystickVirtualHat(b,0,0);
    SDL_SetJoystickVirtualButton(b,2,false);
  }
  if(frame==15){
    rd_profiles[1].key[0]=24;
    rd_profiles[1].key[9]=262;
    rd_profiles[1].dead=55;
    rd_store(1);
    SDL_SetJoystickVirtualButton(b,23,true);
    SDL_SetJoystickVirtualAxis(b,2,24500);
  }
  if(frame==20){
    SDL_JoystickID id=SDL_GetJoystickID(b);
    SDL_CloseJoystick(b);SDL_DetachVirtualJoystick(id);rd_virtual[1]=NULL;
  }
  if(frame==25)rd_virtual[1]=rd_attach(1);
  if(frame==30)SDL_SetJoystickVirtualButton(b,23,true);
  if(frame==35)SDL_SetJoystickVirtualButton(b,23,false);
  if(frame==40)rd_switch=1;
  if(frame==41)SDL_SetJoystickVirtualButton(b,23,true);
  SDL_UpdateJoysticks();
  if(frame==45){SDL_SetJoystickVirtualButton(b,23,false);rd_switch=0;}
}
static void rd_test_check(unsigned frame){
  if(!rd_virtual[0])return;
  if(frame<=50&&frame%5==3)fprintf(stderr,"[PADTEST] frame=%u word=%06x raw=%d dead=%d\n",
    frame,rd_inputs(),g_gamepad[1].raw_joystick,rd_profiles[1].dead);
  if(frame==2450){
    g_ram[0x1c57]=1;g_ram[0x1c59]=0;
  }
  if(frame==2400||frame==2700)fprintf(stderr,"[PADTEST] cheats=%d,%d lives=%d,%d bombs=%d,%d\n",
    rd_help[0],rd_help[1],g_ram[0x1c57],g_ram[0x1c58],g_ram[0x1c59],g_ram[0x1c5a]);
}
static void rd_test_drive(void){
  const int route[]={0,32,0,1,0,32,0,1,0,32,0,1,0,32,0,1,0,1,0,512,0,256,0,256};
  int i=rd_test_step++;
  if(i>=sizeof(route)/sizeof(*route)){rd_pending=2;return;}
  SDL_SetJoystickVirtualButton(rd_virtual[0],12,route[i]==32);
  SDL_SetJoystickVirtualButton(rd_virtual[0],0,route[i]==1);
  SDL_SetJoystickVirtualButton(rd_virtual[0],1,route[i]==256);
  SDL_SetJoystickVirtualButton(rd_virtual[0],10,route[i]==512);
  SDL_UpdateJoysticks();
}