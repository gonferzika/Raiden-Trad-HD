#pragma once
#include <math.h>
// The SPC output remains untouched. Apply linked stereo mastering only at
// output, with the same sample-count and frequency response for device and WAV.
typedef struct {
  int rate,active;
  float dc[2],low[2],body[2],air[2],peak,slow,fast;
  float hp,bass,mid,treble,release,smooth,attack;
} RdMaster;
static float rd_coeff(float hz,int rate){
  return 1.0f-expf(-6.2831853f*hz/rate);
}
static void rd_master(RdMaster *m,int16_t *pcm,int frames,int rate){
  int setting=SDL_GetAtomicInt(&rd_sound_mode);
  const char *opt=setting?NULL:getenv("RAIDEN_AUDIO");
  int active=setting?setting==1:opt&&!strcmp(opt,"HD");
  if(m->rate!=rate||m->active!=active){
    *m=(RdMaster){.rate=rate,.active=active,
      .hp=rd_coeff(24,rate),.bass=rd_coeff(155,rate),
      .mid=rd_coeff(640,rate),.treble=rd_coeff(3900,rate),
      .release=expf(-1.0f/(rate*.085f)),.smooth=rd_coeff(4,rate),.attack=rd_coeff(95,rate)};
  }
  if(!m->active)return;
  for(int i=0;i<frames;i++){
    float v[2];
    for(int c=0;c<2;c++){
      float x=pcm[2*i+c];
      m->dc[c]+=m->hp*(x-m->dc[c]);x-=m->dc[c];
      m->low[c]+=m->bass*(x-m->low[c]);
      m->body[c]+=m->mid*(x-m->body[c]);
      m->air[c]+=m->treble*(x-m->air[c]);
      // Bass shelf, reduced low-mid masking, and high-frequency detail.
      v[c]=x+.40f*m->low[c]-.105f*m->body[c]+.31f*(x-m->air[c]);
    }
    float side=.055f*(v[0]-v[1]);
    v[0]+=side;v[1]-=side;
    float amp=fmaxf(fabsf(v[0]),fabsf(v[1]));
    m->fast+=m->attack*(amp-m->fast);
    m->slow+=m->smooth*(amp-m->slow);
    float gain=1.08f+.09f*fmaxf(0,(m->fast-m->slow)/(m->fast+400));
    m->peak=fmaxf(m->peak*m->release,amp*gain);
    if(m->peak>30000)gain*=30000/m->peak;
    for(int c=0;c<2;c++)pcm[2*i+c]=(int16_t)lrintf(v[c]*gain);
  }
}
