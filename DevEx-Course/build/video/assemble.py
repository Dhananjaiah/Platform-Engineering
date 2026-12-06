import json, subprocess, pathlib
items = json.load(open("items.json"))
def sh(*a): subprocess.run(a, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def dur(f): return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]).decode())
parts=[]; chapters=[]; t=0.0
for it in items:
    key = f"{it['kind']}{it['n']}"
    wav=f"seg/{key}.wav"; mp4=f"seg/{key}.mp4"
    if not pathlib.Path(mp4).exists():
        txt = "\n\n".join(it["text"]) if it["text"] else it["title"]
        subprocess.run(["python3","-m","piper","-m","en_US-lessac-medium.onnx","--sentence-silence","0.35","-f",wav], input=txt.encode(), check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        D = dur(wav) + 1.0
        if it["kind"]=="slide":
            vf="scale=1920:1080,format=yuv420p"
            sh("ffmpeg","-y","-loop","1","-framerate","25","-i",f"seg/{key}.png","-i",wav,"-af","apad=pad_dur=1","-t",f"{D:.2f}","-vf",vf,"-c:v","libx264","-preset","veryfast","-crf","22","-c:a","aac","-b:a","128k","-r","25",mp4)
        else:
            fc=(f"color=c=0x0f1722:s=1920x1080:r=25[bg];[0:v]scale=1160:-1[im];"
                f"[bg][im]overlay=x=(W-w)/2:y='if(gte(h,H-40),20-(h-H+40)*min(1,max(0,(t-2)/({D:.2f}-4))),(H-h)/2)':shortest=1,format=yuv420p")
            sh("ffmpeg","-y","-loop","1","-framerate","25","-i",f"seg/{key}.png","-i",wav,"-af","apad=pad_dur=1","-t",f"{D:.2f}","-filter_complex",fc,"-c:v","libx264","-preset","veryfast","-crf","22","-c:a","aac","-b:a","128k","-r","25",mp4)
    d=dur(mp4); chapters.append((t,("Slide %d: "%it["n"] if it["kind"]=="slide" else "Lab step %d: "%it["n"])+it["title"])); t+=d
    parts.append(f"file '{mp4}'")
open("list.txt","w").write("\n".join(parts))
sh("ffmpeg","-y","-f","concat","-safe","0","-i","list.txt","-c","copy","Module01-Platform-Mindset.mp4")
open("chapters.txt","w").write("\n".join(f"{int(a//60):02d}:{int(a%60):02d}  {n}" for a,n in chapters))
print("total", round(t/60,1), "min")
