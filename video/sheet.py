# 2초 간격 시트: python sheet.py 영상 결과.jpg [간격] [시작] [끝] [칸]
import subprocess,sys;v,o=sys.argv[1:3];st=float(sys.argv[3]) if len(sys.argv)>3 else 2;a=float(sys.argv[4]) if len(sys.argv)>4 else 0;b=float(sys.argv[5]) if len(sys.argv)>5 else 999;c=int(sys.argv[6]) if len(sys.argv)>6 else 6
import json,math;d=float(subprocess.run(['/opt/homebrew/bin/ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',v],capture_output=True,text=True).stdout);b=min(b,d);n=math.ceil((b-a)/st)
w=1920//c;subprocess.run(['/opt/homebrew/bin/ffmpeg','-nostdin','-loglevel','error','-y','-ss',str(a),'-t',str(b-a),'-i',v,'-vf',f'fps=1/{st}:round=down,scale={w}:-2,tile={c}x{math.ceil(n/c)}:padding=4','-frames:v','1','-q:v','3',o]);print(n)
