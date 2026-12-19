#pragma once
#include <math.h>
#ifdef __SSE2__
#include <emmintrin.h>
#endif
extern uint8_t g_ram[0x20000];
static int rd_wave_pixels;
static bool rd_wave_enabled;
static bool rd_pilot[224][256];
static float satw(float x){return x<0?0:x>1?1:x;}
static float peakw(float d){return 1.f/(1.f+d*d);}
static uint32_t addw(uint32_t p,float r,float g,float b,float a,float opacity){
  float keep=1.f-a*opacity;
  int R=((p>>16)&255)*keep+r*a,G=((p>>8)&255)*keep+g*a,B=(p&255)*keep+b*a;
  return 0xff000000u|((R>255?255:R)<<16)|((G>255?255:G)<<8)|(B>255?255:B);
}
// Polar coordinates and periodic noise are shared across the animation.
static float radii[896][896],grain[256][1024];
static unsigned short angles[896][896];
static float noiseW(int a,int r){return grain[r&255][a&1023];}
static void rd_wave_prepare(void){
  static bool ready;
  if(!ready){
    uint32_t seed=321;
    for(int r=0;r<256;r++)for(int i=0;i<1024;i++){
      seed=seed*1664525u+1013904223u;
      grain[r][i]=(seed>>16)/65535.f;
    }
    for(int y=0;y<896;y++)for(int x=0;x<896;x++){
      float u=x-447.5f,v=(y-447.5f)*1.24f;
      radii[y][x]=sqrtf(u*u+v*v);
      angles[y][x]=(int)(atan2f(v,u)*162.97466f+1024)&1023;
    }
    ready=true;
  }
}
static int rd_wave_age;
static unsigned rd_wave_last;
static void rd_wave_tick(unsigned frame){
  // Advance only on emulated frames containing the blast, never on re-presentation.
  if(frame==rd_wave_last)return;
  rd_wave_age=rd_wave_last && frame-rd_wave_last==1 ? rd_wave_age+1 : 0;
  rd_wave_last=frame;
}
typedef struct {
  uint32_t *dst;
  int t,step;
  float fade,start,radius,edge[1024],wake[1024],spark[1024];
} RdWave;
static RdWave waveJob;
// The additive RGB and attenuation of the ring do not depend on the scenery.
// Pack only non-empty horizontal runs. Ship occlusion remains live.
typedef struct {uint32_t *words;size_t size;} RdBlast;
static RdBlast rd_blast[112];
static bool rd_baking;
static void rd_wave_rows(int first){
  uint32_t *dst=waveJob.dst;
  int t=waveJob.t;
  float fade=waveJob.fade,start=waveJob.start,radius=waveJob.radius;
  const float *edge=waveJob.edge,*wake=waveJob.wake,*spark=waveJob.spark;
  for(int y=64+first;y<832;y+=waveJob.step)for(int x=0;x<896;x++){
    float r=radii[y][x];
    if(r>radius+95)continue;
    if(!rd_baking&&rd_pilot[y/4][(x+64)/4])continue;
    int i=angles[y][x];
    float d=r-radius,D=d-edge[i];
    float core=(peakw((r-6*t)/12)*.46f+peakw(r/72)*.62f)*start*satw((radius+92-r)/86);
    float front=peakw((d-25)*.5f)+.29f*peakw((d-25)*.12f)+.38f*peakw((d-36)*.8f);
    float inner=peakw((r-radius*(.29f+(t%30)*.022f))*.28f)*satw((t%30)*.16f)*satw((30-t%30)*.16f);
    float blue=front+.52f*inner;
    float dust=spark[i]>.79f?peakw((d+42-(int)(t*2+132*noiseW(i,9))%132)*.18f):0;
    float flame=0,hot=0;
    if(D<18 && D>-110){
      int j=(int)(r-2*t+512);
      float turbulence=.52f*noiseW((i+t)/8,j/9)+.31f*noiseW(i/3,j/4)+.17f*noiseW(i,j);
      float q=satw(1+D/(wake[i]+20))*satw(1-D*.07f)+.63f*(turbulence-.51f);
      flame=satw((q-.12f)*2.7f);
      hot=satw((q-.49f)*2.7f);
    }
    float white=peakw(D*.31f)+core+hot*hot*.40f;
    float glow=peakw(D*.04f);
    float red=242*flame+78*glow+210*dust+275*white+43*blue;
    float green=29*flame+114*hot+38*glow+154*dust+226*white+220*blue;
    float cyan=18*glow+62*dust+172*white+360*blue;
    uint32_t *p=dst+1024*y+x+64;
    float opacity=satw(.84f*flame+.68f*blue+.28f*core);
    if(rd_baking){
      uint32_t rgb=addw(0,red+.5f,green+.5f,cyan+.5f,fade,0)&0xffffff;
      *p=rgb|((uint32_t)(opacity*fade*255+.5f)<<24);
    }else *p=addw(*p,red,green,cyan,fade,opacity);
  }
}

// Each worker writes disjoint scanlines. Join before rendering HUD and menus.
typedef struct {SDL_Thread *thread;SDL_Semaphore *go,*done;int lane;bool stop;} RdLane;
static RdLane rd_lanes[3];
static int rd_workers;
static int SDLCALL rd_wave_worker(void *ptr){
  RdLane *l=ptr;
  for(;;){
    SDL_WaitSemaphore(l->go);
    if(l->stop)return 0;
    rd_wave_rows(l->lane);
    SDL_SignalSemaphore(l->done);
  }
}
static void rd_wave_shutdown(void){
  for(int i=0;i<rd_workers;i++){
    RdLane *l=rd_lanes+i;
    l->stop=true;SDL_SignalSemaphore(l->go);SDL_WaitThread(l->thread,NULL);
    SDL_DestroySemaphore(l->go);SDL_DestroySemaphore(l->done);
  }
  rd_workers=0;
}
static void rd_wave_workers(void){
  rd_wave_prepare();
  for(int i=0;i<3&&i+1<SDL_GetNumLogicalCPUCores();i++){
    RdLane *l=rd_lanes+i;
    *l=(RdLane){.lane=i+1,.go=SDL_CreateSemaphore(0),.done=SDL_CreateSemaphore(0)};
    if(l->go&&l->done)l->thread=SDL_CreateThread(rd_wave_worker,"wave",l);
    if(!l->thread){
      if(l->go)SDL_DestroySemaphore(l->go);
      if(l->done)SDL_DestroySemaphore(l->done);
      break;
    }
    rd_workers++;
  }
}
static void rd_wave_build(uint32_t *dst,int t){
  waveJob.dst=dst;waveJob.t=t;waveJob.step=rd_workers+1;
  waveJob.fade=satw((112-t)/24.f);
  if(!waveJob.fade)return;
  float start=waveJob.start=satw(1-t/19.f);
  waveJob.radius=323-267*start*start+0.24f*t;
  float *edge=waveJob.edge,*wake=waveJob.wake,*spark=waveJob.spark;
  for(int i=0;i<1024;i++){
    float a=i*0.006135923f;
    edge[i]=5*sinf(9*a+t*.14f)+4*cosf(17*a-t*.09f)+2*sinf(41*a+t*.21f)+1.4f*cosf(79*a-t*.13f);
    wake[i]=26+12*sinf(13*a-t*.12f)+10*cosf(23*a+t*.17f)+9*sinf(47*a-t*.23f)+13*noiseW(i/3,2);
    spark[i]=noiseW(i,10);
  }
  for(int i=0;i<rd_workers;i++)SDL_SignalSemaphore(rd_lanes[i].go);
  rd_wave_rows(0);
  for(int i=0;i<rd_workers;i++)SDL_WaitSemaphore(rd_lanes[i].done);
}

static void rd_clear_blast(void){
  for(int i=0;i<112;i++){free(rd_blast[i].words);rd_blast[i]=(RdBlast){0};}
}
static void rd_wave_init(void){
  rd_wave_workers();
  uint32_t *tmp=malloc(1024*896*4),*runs=malloc(1024*896*2*4);
  if(!tmp||!runs){free(tmp);free(runs);return;}
  rd_baking=true;
  for(int t=0;t<112;t++){
    memset(tmp,0,1024*896*4);
    rd_wave_build(tmp,t);
    size_t k=0;
    for(int y=64;y<832;y++){
      int end=y*1024+960,x=y*1024+64;
      while(x<end){
        while(x<end&&!tmp[x])x++;
        if(x==end)break;
        int left=x;
        while(x<end&&tmp[x])x++;
        int len=x-left;
        runs[k++]=(left<<10)|len;
        memcpy(runs+k,tmp+left,len*4);k+=len;
      }
    }
    uint32_t *words=malloc(k*4);
    if(!words)break;
    memcpy(words,runs,k*4);
    rd_blast[t]=(RdBlast){words,k};
  }
  rd_baking=false;
  free(tmp);free(runs);
  rd_wave_shutdown();
  atexit(rd_clear_blast);
}
#ifdef __SSE2__
static inline __m128i rd_darken(__m128i bg,__m128i rgba){
  __m128i alpha=_mm_shufflehi_epi16(_mm_shufflelo_epi16(rgba,255),255);
  __m128i keep=_mm_sub_epi16(_mm_set1_epi16(256),_mm_add_epi16(alpha,_mm_srli_epi16(alpha,7)));
  return _mm_srli_epi16(_mm_mullo_epi16(bg,keep),8);
}
#endif
static void rd_wave_draw(uint32_t *dst){
  if(rd_wave_age>=112)return;
  RdBlast f=rd_blast[rd_wave_age];
  if(!f.words){rd_wave_build(dst,rd_wave_age);return;}
  for(size_t k=0;k<f.size;){
    unsigned span=f.words[k++],off=span>>10,len=span&1023;
    const bool *pilot=rd_pilot[off>>12];
    for(unsigned i=0;i<len;){
#ifdef __SSE2__
      // Four HD samples occupy one SNES pixel and have one pilot mask bit.
      if(!((off+i)&3)&&i+4<=len){
        if(!pilot[((off+i)&1023)>>2]){
          __m128i zero=_mm_setzero_si128();
          __m128i c=_mm_loadu_si128((const __m128i *)(f.words+k));
          __m128i b=_mm_loadu_si128((const __m128i *)(dst+off+i));
          __m128i lo=rd_darken(_mm_unpacklo_epi8(b,zero),_mm_unpacklo_epi8(c,zero));
          __m128i hi=rd_darken(_mm_unpackhi_epi8(b,zero),_mm_unpackhi_epi8(c,zero));
          __m128i out=_mm_adds_epu8(_mm_packus_epi16(lo,hi),c);
          _mm_storeu_si128((__m128i *)(dst+off+i),_mm_or_si128(out,_mm_set1_epi32(0xff000000u)));
        }
        i+=4;k+=4;continue;
      }
#endif
      uint32_t c=f.words[k++];
      if(pilot[((off+i)&1023)>>2]){i++;continue;}
      uint32_t bg=dst[off+i],a=c>>24;
      unsigned keep=256-a-(a>>7);
      unsigned r=((bg>>16&255)*keep>>8)+(c>>16&255);
      unsigned g=((bg>>8&255)*keep>>8)+(c>>8&255);
      unsigned b=((bg&255)*keep>>8)+(c&255);
      dst[off+i]=0xff000000u|(SDL_min(r,255u)<<16)|(SDL_min(g,255u)<<8)|SDL_min(b,255u);
      i++;
    }
  }
}
