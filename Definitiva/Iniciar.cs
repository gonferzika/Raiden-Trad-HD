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
            if(args.Length>0&&args[0]=="--teste")File.WriteAllText(Path.Combine(root,"falha.txt"),e.ToString());
            else MessageBox.Show(e.Message,"Raiden Trad HD");
            return 1;
        }
    }
}
