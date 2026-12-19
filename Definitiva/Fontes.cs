using System;
using System.Drawing;
using System.Drawing.Imaging;
using System.Drawing.Text;
using System.Runtime.InteropServices;
using System.IO;
using System.Text;
class Fontes {
 // Reuse the actual credits alphabet. Extra rows leave room for accents.
 static void Credits(BinaryWriter output,string text,bool title,string[] glyphs){
  text=text.ToUpperInvariant().Replace('\u2019','\'');
  int pitch=Math.Min(title?40:32,944/text.Length), w=pitch*text.Length;
  int h=title?28:21, width=pitch*25/32;
  byte[] mask=new byte[w*(h+12)];
  for(int i=0;i<text.Length;i++){
   string s=text[i].ToString().Normalize(NormalizationForm.FormD);
   char c=s[0];
   if(c==' ')continue;
   int id=c=='.'?37:c==','?38:c=='\''?40:c=='!'||c=='\u00a1'?43:c-'A'+10;
   string bits=c=='-'?"0,0,0,31,31,0,0":glyphs[id];
   int[] rows=Array.ConvertAll(bits.Split(','),int.Parse);
   int left=i*pitch+(pitch-width)/2;
   for(int y=0;y<h;y++)for(int x=0;x<width;x++){
    int row=y*7/h;
    if((rows[c=='\u00a1'?6-row:row]&(16>>(5*x/width)))!=0)
     mask[(7+y)*w+left+x]=255;
   }
   if(s.Length==1)continue;
   bool below=s[1]=='\u0327';
   int[] mark=below?new[]{4,2,6}:s[1]=='\u0301'?new[]{2,4,8}:
    s[1]=='\u0300'?new[]{8,4,2}:s[1]=='\u0303'?new[]{9,22,0}:
    s[1]=='\u0302'?new[]{4,10,17}:null;
   if(mark==null)throw new Exception(s);
   for(int y=0;y<(below?5:6);y++)for(int x=0;x<width;x++)
    if((mark[y/2]&(16>>(5*x/width)))!=0)
     mask[((below?7+h:0)+y)*w+left+x]=255;
  }
  output.Write(w);output.Write(h+12);output.Write(mask);
 }
 static void Main(){
  var glyphs=new string[47];
  var hud=File.ReadAllText("../snesrecomp/runner/src/desktop/raiden_hud.h");
  foreach(System.Text.RegularExpressions.Match m in System.Text.RegularExpressions.Regex.Matches(hud,@"\[(\d+)\]=\{([0-9,]+)\}"))
   glyphs[int.Parse(m.Groups[1].Value)]=m.Groups[2].Value;
  var rows=File.ReadAllLines("idiomas.txt",Encoding.UTF8);
  using(var output=new BinaryWriter(File.Create("pack/idiomas.bin")))
  using(var bmp=new Bitmap(2048,108,PixelFormat.Format32bppArgb))
  using(var g=Graphics.FromImage(bmp)){
   g.TextRenderingHint=TextRenderingHint.AntiAliasGridFit;
   output.Write(rows.Length);
   foreach(var row in rows){
    var cells=row.Split('|');
    if(cells.Length!=11||cells[0].Length>=64)throw new Exception(row);
    output.Write(Encoding.ASCII.GetBytes(cells[0].PadRight(64,'\0')));
    for(int i=1;i<=10;i++){
     if(cells[0].StartsWith("END")&&char.IsDigit(cells[0][3])&&(i==1||i==5||i==7||i==9)){
      Credits(output,cells[i],cells[0]=="END0",glyphs);
      continue;
     }
     string face=i==3?"Microsoft YaHei":i==4||i==8?"Nirmala UI":"Segoe UI";
     using(var f=new Font(face,40,FontStyle.Bold,GraphicsUnit.Pixel))
     using(var fmt=new StringFormat()){
      if(i==6||i==10)fmt.FormatFlags=StringFormatFlags.DirectionRightToLeft;
      fmt.Alignment=fmt.LineAlignment=StringAlignment.Center;
      g.Clear(Color.Black);
      g.DrawString(cells[i],f,Brushes.White,new RectangleF(0,0,2048,108),fmt);
     }
     var data=bmp.LockBits(new Rectangle(0,0,2048,108),ImageLockMode.ReadOnly,bmp.PixelFormat);
     var b=new byte[data.Stride*108];Marshal.Copy(data.Scan0,b,0,b.Length);bmp.UnlockBits(data);
     int l=2048,r=0,t=108,d=0;
     for(int y=0;y<108;y++)for(int x=0;x<2048;x++)if(b[4*(2048*y+x)]>0){
      l=Math.Min(l,x);r=Math.Max(r,x);t=Math.Min(t,y);d=Math.Max(d,y);
     }
     if(l<1||r>=2047||t<1||d>=107||r<=l)throw new Exception(cells[i]);
     output.Write(r-l+1);output.Write(d-t+1);
     for(int y=t;y<=d;y++)for(int x=l;x<=r;x++)output.Write(b[4*(2048*y+x)]);
    }
   }
  }
  Console.WriteLine(rows.Length+" x 10");
 }
}
