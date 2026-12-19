#pragma once
#include <time.h>
// Optional presentation-only journal. Never store it in emulated memory.
typedef struct RdGap {
  struct RdGap *next;
  unsigned id,stage,size,tile,first,last,count,slot,attr,xy;
  uint8_t planes[128],colors[32];
  bool dirty;
} RdGap;
static RdGap *rd_gaps[1024];
static FILE *rd_log;
static char rd_folder[128];
static unsigned rd_unique,rd_total,rd_missing,rd_shot,rd_last_flush,rd_errors;

static void rd_monitor_init(void){
  const char *mode=getenv("RAIDEN_MONITOR");
  if(!mode||strcmp(mode,"1"))return;
  time_t now=time(NULL);
  char stamp[32],path[180];
  struct tm *t=localtime(&now);
  if(!t||!strftime(stamp,sizeof stamp,"%Y-%m-%d_%H-%M-%S",t))return;
  snprintf(rd_folder,sizeof rd_folder,"Auditoria/%s_%llu",stamp,(unsigned long long)SDL_GetTicksNS());
  snprintf(path,sizeof path,"%s/eventos.csv",rd_folder);
  if(!SDL_CreateDirectory(rd_folder)||!(rd_log=fopen(path,"wb"))){
    fprintf(stderr,"[Monitor HD] Falha ao abrir %s\n",path);return;
  }
  fprintf(stderr,"[Monitor HD] %s\n",path);
  fputs("tipo;quadro;visiveis;sem_hd;variantes;erros;id;fase;tile;tamanho;primeiro;ultimo;ocorrencias;slot;x;y;atributo;paleta;planos\n",rd_log);
  fflush(rd_log);
}
static void rd_monitor_hit(unsigned stage,unsigned slot,unsigned attr,unsigned xy,
                           unsigned size,const void *colors,const void *planes){
  rd_missing++;
  unsigned tile=attr&511;
  uint32_t hash=tile+stage*513;
  const uint8_t *bytes=planes;
  for(int j=0;j<128;j++)hash=(hash^bytes[j])*16777619u;
  RdGap **head=rd_gaps+(hash&1023),*g=*head;
  while(g){
    if(g->stage==stage&&g->size==size&&g->tile==tile&&
       !memcmp(g->planes,planes,128)&&!memcmp(g->colors,colors,32))break;
    g=g->next;
  }
  if(!g){
    g=calloc(1,sizeof *g);
    if(!g){rd_errors++;return;}
    *g=(RdGap){.next=*head,.id=++rd_unique,.stage=stage,.size=size,.tile=tile,
               .first=rd_frame,.slot=slot,.attr=attr,.xy=xy};
    *head=g;
    memcpy(g->planes,planes,128);memcpy(g->colors,colors,32);
    rd_shot=rd_frame;
  }
  g->count++;g->last=rd_frame;g->dirty=true;
}
static void rd_monitor_hex(const uint8_t *p,int n){
  static const char hex[]="0123456789abcdef";
  for(int i=0;i<n;i++){fputc(hex[p[i]>>4],rd_log);fputc(hex[p[i]&15],rd_log);}
}
static void rd_monitor_flush(bool end){
  if(!rd_log)return;
  if(rd_shot){rd_errors++;rd_shot=0;}
  if(!end&&rd_frame-rd_last_flush<60)return;
  rd_last_flush=rd_frame;
  for(int i=0;i<1024;i++)for(RdGap *g=rd_gaps[i];g;g=g->next){
    if(!g->dirty)continue;
    g->dirty=false;
    fprintf(rd_log,"sprite;%u;%u;%u;%u;%u;%u;%u;%u;%u;%u;%u;%u;%u;%d;%u;%u;",
            rd_frame,rd_total,rd_missing,rd_unique,rd_errors,g->id,g->stage,g->tile,g->size,
            g->first,g->last,g->count,g->slot,(int)(g->xy&255)-(g->xy>>16?256:0),(g->xy>>8)&255,g->attr);
    rd_monitor_hex(g->colors,32);fputc(';',rd_log);rd_monitor_hex(g->planes,128);fputc('\n',rd_log);
  }
  fprintf(rd_log,"%s;%u;%u;%u;%u;%u;;;;;;;;;;;;;\n",end?"fim":"parcial",rd_frame,rd_total,rd_missing,rd_unique,rd_errors);
  if(fflush(rd_log)||ferror(rd_log)){
    fprintf(stderr,"[Monitor HD] Erro de escrita em %s\n",rd_folder);
    end=true;
  }
  if(end){
    fclose(rd_log);rd_log=NULL;
    for(int i=0;i<1024;i++)while(rd_gaps[i]){
      RdGap *g=rd_gaps[i];rd_gaps[i]=g->next;free(g);
    }
  }
}
static void rd_monitor_picture(const uint32_t *p,int w,int h){
  if(!rd_shot)return;
  char path[180];
  snprintf(path,sizeof path,"%s/quadro_%08u.png",rd_folder,rd_shot);
  rd_shot=0;
  SDL_Surface *s=SDL_CreateSurfaceFrom(w,h,SDL_PIXELFORMAT_XRGB8888,(void*)p,w*4);
  if(!s||!SDL_SavePNG(s,path))rd_errors++;
  if(s)SDL_DestroySurface(s);
}
