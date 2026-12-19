#pragma once
// Shaped once with Windows fonts, stored as monochrome coverage. No font
// installation, runtime layout engine or changes to the cartridge are needed.
typedef struct {int w,h;unsigned char *a;} RdMask;
typedef struct {char key[64];RdMask text[10];} RdPhrase;
static RdPhrase rd_words[160];
static int rd_nwords,rd_language=1,rd_scroll3,rd_lang_frame;
static void rd_load_text(void){
  FILE *f=fopen("pack/idiomas.bin","rb");
  if(!f)return;
  int n;
  if(fread(&n,4,1,f)!=1||n<1||n>160)goto end;
  for(int i=0;i<n;i++){
    RdPhrase *p=rd_words+i;
    if(fread(p->key,1,64,f)!=64||p->key[63])goto end;
    for(int j=0;j<10;j++){
      RdMask *m=p->text+j;
      if(fread(&m->w,4,1,f)!=1||fread(&m->h,4,1,f)!=1||m->w<1||m->w>2048||m->h<1||m->h>108)goto end;
      size_t bytes=m->w*m->h;
      m->a=malloc(bytes);
      if(!m->a||fread(m->a,1,bytes,f)!=bytes)goto end;
    }
  }
  rd_nwords=n;
end:
  fclose(f);
}
static bool rd_phrase(RdPanel d,int cx,int cy,int maxw,int height,const char *key,unsigned ink){
  if(!key[0]||!rd_nwords)return false;
  int index=0;
  while(index<rd_nwords&&strcmp(rd_words[index].key,key))index++;
  if(index==rd_nwords)return false;
  RdMask m=rd_words[index].text[rd_language];
  int h=m.h*height/39;
  if(h>height)h=height;
  if(h<1)h=1;
  int w=m.w*h/m.h;
  if(w>maxw)w=maxw;
  int x0=cx-w/2,y0=cy-h/2;
  for(int y=0;y<h;y++){
    if((unsigned)(y0+y)>=d.h)continue;
    int sy=(2*y+1)*m.h/(2*h);
    for(int x=0;x<w;x++){
      if((unsigned)(x0+x)>=d.w)continue;
      int a=m.a[sy*m.w+(2*x+1)*m.w/(2*w)];
      uint32_t *px=d.p+(y0+y)*d.w+x0+x;
      if(a)*px=rd_mix_world(*px,ink,a);
    }
  }
  return true;
}
static void rd_caption(RdPanel d,int x,int y,int w,const char *key,unsigned color){
  if(y<-40||y>=896)return;
  rd_rect(d,x,y,w,35,0x071423);
  rd_phrase(d,x+w/2,y+17,w-12,25,key,color);
}
// Mask only the source glyphs we actually replace, preserving totals and icons.
static uint32_t rd_score_mask(Ppu *p,int y){
  if(!rd_def||rd_language==1||!rd_nwords||PPU_bgTilemapAdr(p,2)!=0x4c00)return 0;
  int row=((y+p->vScroll[2])&255)/8;
  const char *key=row==9?"S T A G E":row==12||row==15?"PCS.":row==17?"BONUS":row==19?"PTS.":NULL;
  if(!key)return 0;
  const uint16_t *v=PpuRenderVram(p)+0x4c00+32*row;
  uint32_t mask=0;
  for(int col=0;col<28;col++){
    if(row==9&&col!=4)continue;
    int n=0;
    while(key[n]&&col+n<32&&rd_char(v[col+n])==key[n])n++;
    if(!key[n])mask|=((1u<<(row==9?23:n))-1)<<col;
  }
  return mask;
}
static void rd_score_text(RdPanel d,int x,int y,int w,const char *key,unsigned ink){
  for(int j=-2;j<=2;j+=2)for(int i=-2;i<=2;i+=2)
    if(i||j)rd_phrase(d,x+w/2+i,y+17+j,w-8,30,key,0x081423);
  rd_phrase(d,x+w/2,y+17,w-8,30,key,ink);
}
static void rd_ending_line(RdPanel d,int cy,const char *key,bool gold){
  int k=0;
  while(k<rd_nwords&&strcmp(rd_words[k].key,key))k++;
  if(k==rd_nwords||cy<-23||cy>=d.h+23)return;
  RdMask m=rd_words[k].text[rd_language];
  // Latin credits are already at native HUD scale. Keep shaped scripts intact.
  bool pixel=rd_language==0||rd_language==4||rd_language==6||rd_language==8;
  int h=pixel?m.h:(gold?36:30),w=m.w*h/m.h;
  if(w>944)w=944;
  if(!w)return;
  rd_rect(d,0,cy-21,1024,44,0);
  for(int y=0;y<h;y++){
    int dy=cy-h/2+y;
    if((unsigned)dy>=d.h)continue;
    int sy=(2*y+1)*m.h/(2*h);
    int t=(y-(pixel?7:0))*256/(pixel?h-12:h);
    if(t<0)t=0;
    if(t>256)t=256;
    unsigned ink=t<110?rd_mix_world(gold?0xfff9cc:0xffffff,gold?0xffdc62:0xe1faff,t*2):
                        rd_mix_world(gold?0xffb533:0xa6e4ff,gold?0xff731a:0x5996de,(t-110)*7/4);
    for(int x=0;x<w;x++){
      int p=sy*m.w+(2*x+1)*m.w/(2*w),a=m.a[p];
      if(!a)continue;
      unsigned c=ink;
      if(!sy||m.a[p-m.w]<80)c=gold?0xfff9cc:0xffffff;
      if(sy==m.h-1||m.a[p+m.w]<80)c=gold?0xc64b13:0x4475ad;
      d.p[dy*d.w+(d.w-w)/2+x]=rd_mix_world(0,c,(a+(a==255))*rd_light/15);
    }
  }
}
static void rd_messages(void){
  if(!rd_lang_frame||rd_language==1||!rd_nwords||rd_page)return;
  RdPanel d={rd_screen,1024,896};
  if(g_ram[0x1c7f]==8&&g_ram[0x1c80]<=1){
    static const char *prefix[]={"CONGRAT","YOU CAN","ALL THE","WILL NE","A HERO","YOUR ME","FOREVER","TO GENE","NEVERT","YOU MUST","AN ATTA","MAY COM","NOBODY","ATTACKS","AT SUCH","PEACE A","THOSE P","'LEGEND","SAVE EA","LET'S G","WING OF","TRUSTIN","PEOPLE W","'LEGEND"};
    for(int i=0;i<24;i++){
      int row=(2+2*i)&31,x=0;
      while(x<32&&rd_char(rd_map[32*row+x])==' ')x++;
      if(x>24||!rd_match(x,row,prefix[i]))continue;
      int y=(row*8-rd_scroll3-1)&255;
      if(y>=240)y-=256;
      char key[12];sprintf(key,"END%d",i);
      rd_ending_line(d,y*4+16,key,i==0);
    }
  }
  for(int col=0;col<23;col++){
    if(rd_match(col,3,"CONTINUE"))rd_caption(d,col*32,92,260,"CONTINUE",0xffcd62);
    if(rd_match(col,3,"GAME OVER"))rd_caption(d,col*32,92,302,"GAME OVER",0xffcd62);
  }
  if(rd_match(4,9,"S T A G E")){
    rd_score_text(d,200,284,560,"CLEAR",0xffcd62);
    int num=rd_map[9*32+15]-0x2100;
    if(num>=0&&num<=9){
      char digit[2]={(char)('0'+num),0};
      for(int j=-2;j<=2;j+=2)for(int i=-2;i<=2;i+=2)
        rd_label(d,794+i,290+j,3,digit,0x081423);
      rd_label(d,794,290,3,digit,0xffcd62);
    }
  }
  for(int i=0;i<2;i++)for(int col=0;col<28;col++){
    int row=i?15:12;
    if(rd_match(col,row,"PCS."))rd_score_text(d,32*col,4*(8*row-1),138,"PCS.",0xffffff);
  }
  for(int col=0;col<28;col++){
    if(rd_match(col,17,"BONUS"))rd_score_text(d,32*col,540,200,"BONUS",0xffcd62);
    if(rd_match(col,19,"PTS."))rd_score_text(d,32*col,604,138,"PTS.",0xffffff);
  }
}
