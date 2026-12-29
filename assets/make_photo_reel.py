# usage: python3 make_photo_reel.py OUT.mp4 "HOOK LINE 1" "HOOK LINE 2" AUDIO.mp3 img1.jpg img2.jpg ...
# Photo post -> 9:16 Reel: blurred bg of each photo, sharp photo fitted in the safe area, slim top banner,
# SAFE AREA (IG/TikTok/YouTube Shorts UI): all text, banner and card stay inside y=230..1480 and x=90..890 (see SAFE_AREA.md).
# AutoDash App Store card visible from the first second, whoosh on every slide change, post audio as music, ad appended.
import sys, subprocess
from audio_level import main_audio_filter,SFX,SFX_SLIDE,FINAL_LIMIT
from PIL import Image, ImageDraw, ImageFont
out,l1,l2,audio=sys.argv[1:5]; imgs=sys.argv[5:]
P='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
# slim TRANSPARENT banner 1080x170 (user rule, 6 Dec 2026: no dark background bar, text with outline only).
# It sits above the photo (photo starts at y=420), so it does not cover content and stays for the whole reel.
subprocess.run([sys.executable,'make_banner.py',l1,l2,'banner_photo.png','170'],check=True)
N=len(imgs); CL=3.0; X=0.5; step=CL-X; total=round(CL+(N-1)*step,2)
inp=[]
for im in imgs: inp+=["-loop","1","-framerate","30","-t",str(CL),"-i",im]
k=N
inp+=["-i","banner_photo.png","-i","lower.png","-i",audio,"-i","whoosh.wav","-i","pop.wav","-i","ad.mp4"]
ib,ic,ia,iw,ip,iad=N,N+1,N+2,N+3,N+4,N+5
fc=[]
for i in range(N):
    fc.append(f"[{i}:v]split[s{i}a][s{i}b];[s{i}a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=40:5,eq=brightness=-0.18[bg{i}];"
              f"[s{i}b]scale=w=-2:h='trunc(850*(1+0.04*t/3)/2)*2':eval=frame[fg{i}];[bg{i}][fg{i}]overlay=x=(W-w)/2:y=420,fps=30,setsar=1,format=yuv420p[c{i}]")
cur="c0"
TR=['slideleft','circleopen','smoothleft','wipeleft','fadewhite','smoothup','radial','slideright']
for i in range(1,N):
    off=round(i*step,2)
    fc.append(f"[{cur}][c{i}]xfade=transition={TR[(i-1)%len(TR)]}:duration={X}:offset={off}[x{i}]"); cur=f"x{i}"
fc.append(f"[{cur}][{ib}:v]overlay=x=0:y=240[t1]")
fc.append(f"[{ic}:v]format=rgba,scale=780:-2[cd]")
fc.append(f"[t1][cd]overlay=x=90:y='1310+620*exp(-12*(t-0.15))'[t2]")
fc.append(f"color=c=0x00E5FF:s=1080x14:r=30:d={total+1}[bar]")
fc.append(f"[t2][bar]overlay=x='-W+W*t/{total}':y=H-14:shortest=1,format=yuv420p[v]")
# audio
fc.append(f"[{ia}:a]aresample=48000,{main_audio_filter(audio)},atrim=0:{total},afade=t=in:d=0.4,afade=t=out:st={total-1.5}:d=1.5[mu]")
fc.append(f"[{iw}:a]asplit={N-1}"+"".join(f"[w{i}]" for i in range(1,N)) if N>2 else f"[{iw}:a]anull[w1]")
labs=["[mu]"]
for i in range(1,N):
    ms=int(max(0,i*step-0.05)*1000); fc.append(f"[w{i}]adelay={ms}|{ms},volume={SFX_SLIDE}[wd{i}]"); labs.append(f"[wd{i}]")
fc.append(f"[{ip}:a]adelay=150|150,volume={SFX}[pd]"); labs.append("[pd]")
fc.append(f"{''.join(labs)}amix=inputs={len(labs)}:duration=first:normalize=0,{FINAL_LIMIT}[a]")
cmd=["ffmpeg","-v","error","-y"]+inp+["-filter_complex",";".join(fc),"-map","[v]","-map","[a]","-t",str(total),"-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-r","30","-c:a","aac","-b:a","160k","photo_body.mp4"]
r=subprocess.run(cmd,capture_output=True,text=True); print(r.stderr[-1500:])
off=round(total-0.35,2)
cmd2=["ffmpeg","-v","error","-y","-i","photo_body.mp4","-i","ad.mp4","-filter_complex",
 f"[0:v]fps=30,format=yuv420p[a];[1:v]fps=30,format=yuv420p[b];[a][b]xfade=transition=smoothleft:duration=0.35:offset={off}[v];[0:a]aresample=48000[a0];[1:a]aresample=48000[a1];[a0][a1]acrossfade=d=0.35[ao]",
 "-map","[v]","-map","[ao]","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-movflags","+faststart",out]
r=subprocess.run(cmd2,capture_output=True,text=True); print(r.stderr[-800:])
