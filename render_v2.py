import os, subprocess, pathlib, tempfile, math
from PIL import Image, ImageDraw, ImageFont
W,H,FPS=720,1280,25
out=pathlib.Path("videos"); out.mkdir(exist_ok=True)
fontpath="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def font(n): return ImageFont.truetype(fontpath,n)
def run(*args): subprocess.run(args,check=True)
scenes=[
(4,"REVISA TUS SUSCRIPCIONES","CON CHATGPT","¿Pagas suscripciones que ya no utilizas? Prueba este método."),
(7,"PASO 1 · PREPARA LOS DATOS","SIN DATOS PERSONALES","Abre ChatGPT y escribe los importes mensuales y la frecuencia de uso. Aquí tienes un ejemplo ficticio."),
(10,"PASO 2 · COPIA ESTE PROMPT","EN EL CHAT","Pídele que calcule el coste anual de cada servicio y ordene los que no utilizas. Que no invente datos."),
(9,"PASO 3 · REVISA EL RESULTADO","ANTES DE DECIDIR","En este ejemplo, vídeo y gimnasio no se usan. Revisarlos supone valorar quinientos catorce euros con sesenta y ocho al año. Comprueba los cálculos."),
(4,"GUARDA EL PROMPT","PARA EL PRÓXIMO MES","Guarda este prompt y repite la revisión cuando quieras.")]
voice=os.environ.get("PIPER_MODEL")
with tempfile.TemporaryDirectory() as tmp:
 p=pathlib.Path(tmp)
 for i,(seconds,h1,h2,narration) in enumerate(scenes):
  wav=p/f"{i}.wav"
  if voice:
   subprocess.run(["piper","--model",voice,"--speaker","1","--output_file",str(wav)],input=narration.encode(),check=True)
   duration=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",str(wav)]))
   seconds=max(seconds,math.ceil(duration+.7))
  cmd=["ffmpeg","-loglevel","error","-y","-f","rawvideo","-pixel_format","rgb24","-video_size",f"{W}x{H}","-framerate",str(FPS),"-i","pipe:0"]
  if voice: cmd+=["-i",str(wav),"-af","adelay=400:all=1,apad","-c:a","aac"]
  cmd+=["-t",str(seconds),"-c:v","libx264","-preset","fast","-pix_fmt","yuv420p",str(p/f"{i}.mp4")]
  proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
  for frame in range(seconds*FPS):
   t=frame/FPS; im=Image.new("RGB",(W,H),"#101418"); d=ImageDraw.Draw(im)
   def center(s,y,n,c="white"): d.text((W//2,y),s,font=font(n),fill=c,anchor="mt")
   d.text((55,100),"@kernuvia",font=font(20),fill="#8D999F")
   center(h1,240,42); center(h2,300,42,"#BAFF39")
   if i==1:
    for k,(label,amount) in enumerate(zip(["Música · diario","Nube · diario","Vídeo · nunca","Gimnasio · nunca"],["10,99","2,99","12,99","29,90"])):
     if t>=k*.65:
      y=420+k*112; d.rounded_rectangle((55,y,665,y+88),18,fill="#253038")
      d.text((78,y+24),label,font=font(30),fill="white")
      d.text((640,y+24),amount+" €",font=font(32),fill="#BAFF39",anchor="rt")
   elif i==2:
    d.rounded_rectangle((45,410,675,900),24,fill="#253038")
    for k,line in enumerate(["Calcula el coste anual de","cada servicio. Ordena los","que no utilizo por coste.","No inventes datos.","Devuelve una tabla."]):
     if t>=k*.45: center(line,460+k*65,31)
   elif i==3:
    for k,line in enumerate(["Vídeo: 155,88 €/año","Gimnasio: 358,80 €/año","Total a revisar: 514,68 €"]):
     if t>=k*.7: center(line,460+k*105,34,"#BAFF39" if k==2 else "white")
    center("No equivale a ahorro garantizado",830,24)
   elif i==0: center("¿Qué servicios no usas?",550,40)
   else: center("Repite cada mes",550,40); center("Kernuvia · IA práctica",650,30,"#BAFF39")
   d.rectangle((55,1080,665,1088),fill="#354048"); d.rectangle((55,1080,55+int(610*(i+t/seconds)/5),1088),fill="#BAFF39")
   center("DEMOSTRACIÓN SIMULADA",1130,22)
   proc.stdin.write(im.tobytes())
  proc.stdin.close()
  if proc.wait(): raise RuntimeError("Encoding failed")
 (p/"list").write_text("".join(f"file '{i}.mp4'\n" for i in range(len(scenes))))
 run("ffmpeg","-loglevel","error","-y","-f","concat","-safe","0","-i",str(p/"list"),"-c","copy","-movflags","+faststart",str(out/("piloto-03.mp4" if voice else "piloto-03-visual.mp4")))
