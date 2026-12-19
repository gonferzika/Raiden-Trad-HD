using System;
using System.IO;
using System.Drawing;
using System.Text;
using System.Text.RegularExpressions;
using System.Diagnostics;
using System.Windows.Forms;

class Iniciar {
    static readonly string root=AppDomain.CurrentDomain.BaseDirectory;
    static readonly string dir=Path.Combine(root,"Jogo");
    static readonly string profile=Path.Combine(dir,"preferencias.txt");
    static readonly string[] sizes={"Tela cheia","1280x720","1600x900","1920x1080","2560x1440","3840x2160"};
    const string expected="5fd7666e509f9d3cf1fd6b209dc22f2f3848f74eae7b83239d1090e031fc6df2";
    const int size=1048576;
    static string Digest(byte[] bytes){
        using(var h=System.Security.Cryptography.SHA256.Create())
            return BitConverter.ToString(h.ComputeHash(bytes)).Replace("-","").ToLowerInvariant();
    }
    static byte[] ReadRom(Stream input,long length){
        if(length!=size && length!=size+512)return null;
        using(var reader=new BinaryReader(input)){
            if(length!=size)reader.ReadBytes(512);
            var data=reader.ReadBytes(size);
            return data.Length==size && Digest(data)==expected?data:null;
        }
    }
    static byte[] LoadRom(string path){
        using(var f=File.OpenRead(path)){
            if(!path.EndsWith(".zip",StringComparison.OrdinalIgnoreCase))return ReadRom(f,f.Length);
            using(var zip=new System.IO.Compression.ZipArchive(f,System.IO.Compression.ZipArchiveMode.Read)){
                foreach(var e in zip.Entries){
                    if(e.Length!=size && e.Length!=size+512)continue;
                    using(var stream=e.Open()){
                        var data=ReadRom(stream,e.Length);
                        if(data!=null)return data;
                    }
                }
            }
        }
        return null;
    }
    static void Store(string path,byte[] data){
        string tmp=path+"."+Guid.NewGuid().ToString("N")+".tmp";
        try{
            File.WriteAllBytes(tmp,data);
            if(File.Exists(path))File.Replace(tmp,path,null);
            else File.Move(tmp,path);
        }finally{if(File.Exists(tmp))File.Delete(tmp);}
    }
    static void PrepareStages(byte[] rom){
        string pack=Path.Combine(dir,"pack");
        for(int n=1;n<=8;n++){
            string path=Path.Combine(pack,"fase"+n+".state");
            if(!File.Exists(path+".delta")&&File.Exists(path))continue;
            using(var r=new BinaryReader(File.OpenRead(path+".delta"))){
                string hash=Encoding.ASCII.GetString(r.ReadBytes(64));
                if(File.Exists(path)&&new FileInfo(path).Length<2097152&&Digest(File.ReadAllBytes(path))==hash)continue;
                byte[] data=r.ReadBytes(1239585);
                while(r.BaseStream.Position<r.BaseStream.Length){
                    int dst=r.ReadInt32(),src=r.ReadInt32(),len=r.ReadInt32();
                    Buffer.BlockCopy(rom,src,data,dst,len);
                }
                if(Digest(data)!=hash)throw new InvalidDataException("Pacote incompleto. Extraia o ZIP novamente.");
                Store(path,data);
            }
        }
    }
    static bool PrepareRom(bool silent,string import){
        string dest=Path.Combine(dir,"raiden.sfc");
        byte[] rom=null;
        if(import!=null)rom=LoadRom(import);
        else if(File.Exists(dest)&&new FileInfo(dest).Length==size)rom=LoadRom(dest);
        while(rom==null){
            if(silent)throw new InvalidDataException("ROM inválida. Use Raiden Trad (USA).");
            using(var dialog=new OpenFileDialog()){
                dialog.Title="Selecione sua ROM de Raiden Trad (USA) para SNES";
                dialog.Filter="Raiden Trad (USA)|*.sfc;*.smc;*.zip|Todos os arquivos|*.*";
                dialog.RestoreDirectory=true;
                if(dialog.ShowDialog()!=DialogResult.OK)return false;
                try{rom=LoadRom(dialog.FileName);}
                catch(IOException){rom=null;}
                catch(InvalidDataException){rom=null;}
                catch(UnauthorizedAccessException){rom=null;}
                if(rom==null)MessageBox.Show("Não foi possível validar o arquivo. Selecione Raiden Trad (USA) para SNES em .sfc, .smc ou .zip.","Raiden Trad HD",MessageBoxButtons.OK,MessageBoxIcon.Warning);
            }
        }
        PrepareStages(rom);
        if(!File.Exists(dest)||new FileInfo(dest).Length!=size||LoadRom(dest)==null){
            if(File.Exists(dest))File.Move(dest,dest+"."+Guid.NewGuid().ToString("N")+".bak");
            Store(dest,rom);
        }
        return true;
    }
    static Process StartGame(int aspect,int audio,int resolution,bool bot,bool check,int mode,int lang){
        string ini=Path.Combine(dir,"config.ini");
        string cfg=File.ReadAllText(ini);
        cfg=Regex.Replace(cfg,@"(?m)^WindowSize[ \t]*=[^\r\n]*","WindowSize = "+(resolution==0?"Auto":sizes[resolution]));
        cfg=Regex.Replace(cfg,@"(?m)^Fullscreen[ \t]*=[^\r\n]*","Fullscreen = "+(resolution==0?"1":"0"));
        File.WriteAllText(ini,cfg,new UTF8Encoding(false));
        File.WriteAllLines(profile,new string[]{aspect.ToString(),audio.ToString(),resolution.ToString(),mode.ToString(),lang.ToString()});
        string args="--rom raiden.sfc";
        if(bot || check)args+=" --input-script camp-pad.txt --script bot.txt --exit-at-frame "+(check?"2601":"110001");
        if(check)args+=" --capture-out Prova --capture-from 100 --capture-every 50 --capture-size "+(aspect==0?"800x450":"512x448")+" --capture-wav Prova/audio.wav";
        ProcessStartInfo si=new ProcessStartInfo(Path.Combine(dir,"RaidenTradSNESRecomp.exe"),args);
        si.WorkingDirectory=dir;
        si.UseShellExecute=false;
        si.CreateNoWindow=true;
        si.EnvironmentVariables["RAIDEN_HD"]="1";
        si.EnvironmentVariables["RAIDEN_CLASSIC"]=mode==1?"1":"0";
        if(mode==0)si.EnvironmentVariables["RAIDEN_MONITOR"]="1";
        else si.EnvironmentVariables.Remove("RAIDEN_MONITOR");
        si.EnvironmentVariables.Remove("RAIDEN_OPEN_MENU");
        si.EnvironmentVariables["RAIDEN_LANG"]=lang.ToString();
        si.EnvironmentVariables["RAIDEN_DEFINITIVE"]="1";
        si.EnvironmentVariables["RAIDEN_AUDIO"]=audio==0?"HD":"Original";
        si.EnvironmentVariables["RAIDEN_WIDE"]=aspect==0?"1":"0";
        si.EnvironmentVariables["SNESRECOMP_APU_MASTER_CLOCK"]="0";
        if(check){
            Directory.CreateDirectory(Path.Combine(dir,"Prova"));
            si.RedirectStandardError=true;
            si.RedirectStandardOutput=true;
        }
        return Process.Start(si);
    }
    [STAThread] static int Main(string[] args){
        try{
            int[] opt={0,0,0,0,0},limit={2,2,6,2,10};
            bool test=args.Length>0&&args[0]=="--teste";
            bool importing=args.Length==2&&args[0]=="--importar";
            if(!PrepareRom(test||importing,importing?args[1]:null)||importing)return 0;
            bool bot=args.Length>0&&args[0]=="--bot";
            string[] values=test?args:File.Exists(profile)?File.ReadAllLines(profile):new string[0];
            for(int i=0;i<opt.Length;i++){
                int v,k=i+(test?1:0);
                if(k<values.Length&&int.TryParse(values[k],out v)&&v>=0&&v<limit[i])opt[i]=v;
            }
            using(Process p=StartGame(opt[0],opt[1],opt[2],bot,test,opt[3],opt[4])){
                if(test){
                    var stdout=p.StandardOutput.ReadToEndAsync();
                    string log=p.StandardError.ReadToEnd();p.WaitForExit();
                    File.WriteAllText(Path.Combine(dir,"prova.log"),log+stdout.Result);
                }else p.WaitForExit();
                if(p.ExitCode!=0&&!test)MessageBox.Show("Confira Jogo/RaidenTradSNESRecomp.log","Raiden Trad HD");
                return p.ExitCode;
            }
        }catch(Exception e){
            if(args.Length>0&&(args[0]=="--teste"||args[0]=="--importar"))File.WriteAllText(Path.Combine(root,"falha.txt"),e.ToString());
            else MessageBox.Show(e.Message,"Raiden Trad HD");
            return 1;
        }
    }
}
