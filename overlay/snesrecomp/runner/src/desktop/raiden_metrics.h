#pragma once
// The US cartridge has 24 enemy records, each 35 bytes. The explosion
// handler changes the type to 1 and clears HP. Despawning is not a kill.
typedef struct {unsigned hp,type,active;} RdTarget;
static struct {
  RdTarget previous[24];
  unsigned recent[60],cursor,dps,kills,stage;
  bool ready;
} rd_meter;
void rd_reset_metrics(void){memset(&rd_meter,0,sizeof rd_meter);}
unsigned rd_kills(void){return rd_meter.kills;}
unsigned rd_dps(void){return rd_meter.dps;}
static void rd_measure(void){
  unsigned stage=g_ram[0x1c7f];
  if(stage>=8||g_ram[0x1c80]>1||g_ram[0x1c82]<2){
    if(rd_meter.ready)rd_reset_metrics();
    return;
  }
  if(rd_meter.stage!=stage)rd_reset_metrics();
  rd_meter.stage=stage;
  unsigned damage=0;
  for(int i=0;i<24;i++){
    const uint8_t *slot=g_ram+0x1036+35*i;
    RdTarget prev=rd_meter.previous[i];
    RdTarget now={slot[33]+256u*slot[34],slot[27],slot[0]};
    rd_meter.previous[i]=now;
    if(!prev.active||!prev.hp||prev.type==1||now.hp>=prev.hp)continue;
    if(now.type!=prev.type&&now.type!=1)continue;
    if(!now.active&&now.type!=1)continue;
    damage+=prev.hp-now.hp;
    if(!now.hp)rd_meter.kills++;
  }
  unsigned k=rd_meter.cursor;
  rd_meter.dps-=rd_meter.recent[k];
  rd_meter.dps+=rd_meter.recent[k]=damage;
  rd_meter.cursor=(k+1)%60;
  rd_meter.ready=true;
  if(HeadlessCapture_Enabled()&&getenv("RAIDEN_TEST_METRICS"))
    fprintf(stderr,"METER %d %u %u %u %u %u %u\n",(int)snes_frame_counter,damage,rd_meter.dps,rd_meter.kills,g_ram[0x1019],g_ram[0x101a],g_ram[0xaf]);
}
