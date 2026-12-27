import os, subprocess, pathlib, tempfile, math
from PIL import Image, ImageDraw, ImageFont
W,H,FPS=720,1280,25
out=pathlib.Path("videos"); out.mkdir(exist_ok=True)
fontpath="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def font(n): return ImageFont.truetype(fontpath,n)
def run(*args): subprocess.run(args,check=True)
scenes=[
(4,"¿CUÁNTO PAGAS","SIN DARTE CUENTA?", "Cuatro pequeñas cuotas pueden sumar mucho más de lo que imaginas."),
(8,"CUATRO CUOTAS","CADA MES", "Diez euros con noventa y nueve, dos con noventa y nueve, doce con noventa y nueve y veintinueve con noventa."),
(8,"EL COSTE REAL","EN DOCE MESES", "Son cincuenta y seis euros con ochenta y siete al mes. En un año, seiscientos ochenta y dos euros con cuarenta y cuatro."),
(8,"REVISA TUS CUOTAS","¿LAS UTILIZAS?", "Pide a la inteligencia artificial que agrupe tus gastos recurrentes. Usa datos anonimizados y comprueba las sumas."),
(4,"KERNUVIA","MENOS ESFUERZO", "Revisa antes de cancelar. Guarda este truco.")]
voice=os.environ.get("PIPER_MODEL")
with tempfile.TemporaryDirectory() as tmp:
 p=pathlib.Path(tmp)
 for i,(seconds,h1,h2,narration) in enumerate(scenes):
  wav=p/f"{i}.wav"
  if voice:
   subprocess.run(["piper","--model",voice,"--speaker","1","--output_file",str(wav)],input=narration.encode(),check=True)
   duration=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",str(wav)]))
   seconds=max(seconds,math.ceil(duration+.4))
  cmd=["ffmpeg","-loglevel","error","-y","-f","rawvideo","-pixel_format","rgb24","-video_size",f"{W}x{H}","-framerate",str(FPS),"-i","pipe:0"]
  if voice: cmd+=["-i",str(wav),"-af","apad","-c:a","aac"]
  cmd+=["-t",str(seconds),"-c:v","libx264","-preset","fast","-pix_fmt","yuv420p",str(p/f"{i}.mp4")]
  proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
  for frame in range(seconds*FPS):
   t=frame/FPS; im=Image.new("RGB",(W,H),"#101418"); d=ImageDraw.Draw(im)
   def center(s,y,n,c="white"): d.text((W//2,y),s,font=font(n),fill=c,anchor="mt")
   center("KERNUVIA",100,30,"#BAFF39")
   center(h1,240,42); center(h2,300,42,"#BAFF39")
   if i in (0,1):
    for k,(label,amount) in enumerate(zip(["Música","Nube","Vídeo","Gimnasio"],["10,99","2,99","12,99","29,90"])):
     if t>=k*.65:
      y=420+k*112; d.rounded_rectangle((55,y,665,y+88),18,fill="#253038")
      d.text((78,y+24),label,font=font(30),fill="white")
      d.text((640,y+24),amount+" €",font=font(32),fill="#BAFF39",anchor="rt")
   elif i==2:
    value=682.44*min(1,t/2)
    center(f"{value:,.2f}".replace(",","X").replace(".",",").replace("X",".")+" €",540,78,"#BAFF39")
    center("56,87 € × 12 meses",690,32)
   elif i==3:
    for k,s in enumerate(["Agrupa gastos recurrentes","Comprueba las sumas","Oculta datos personales"]):
     if t>=k*.7: center(s,470+k*115,31)
   else: center("Protege tus datos",550,40); center("Guarda este truco",650,36,"#BAFF39")
   d.rectangle((55,1080,665,1088),fill="#354048"); d.rectangle((55,1080,55+int(610*(i+t/seconds)/5),1088),fill="#BAFF39")
   center("EJEMPLO FICTICIO",1130,22)
   proc.stdin.write(im.tobytes())
  proc.stdin.close()
  if proc.wait(): raise RuntimeError("Encoding failed")
 (p/"list").write_text("".join(f"file '{i}.mp4'\n" for i in range(len(scenes))))
 run("ffmpeg","-loglevel","error","-y","-f","concat","-safe","0","-i",str(p/"list"),"-c","copy","-movflags","+faststart",str(out/("piloto-02.mp4" if voice else "piloto-02-visual.mp4")))
