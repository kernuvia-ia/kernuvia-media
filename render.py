from PIL import Image, ImageDraw, ImageFont
import subprocess, pathlib, textwrap, tempfile
scenes=[
("¿Un audio caótico?","Convierte tus ideas en un correo claro.","¿Tienes una idea desordenada y necesitas escribir un correo?"),
("01 / DICTA","Mañana no puedo ir. ¿Podemos quedar el jueves a las diez?","Abre el dictado de tu móvil y cuenta lo que quieres comunicar. Por ejemplo, mañana no puedo ir, podemos quedar el jueves a las diez."),
("02 / PIDE A LA IA","Redacta un correo breve y amable. No inventes datos.","Pega el texto en ChatGPT y pide un correo breve y amable, sin inventar datos."),
("03 / REVISA","Hola, ¿podríamos cambiar nuestra reunión al jueves a las 10? Gracias.","Revisa el resultado, comprueba la fecha y copia el correo. No incluyas información confidencial."),
("GUARDA ESTE TRUCO","Menos esfuerzo. Más inteligencia.","Guarda este truco para tu próximo correo. Kernuvia.")]
out=pathlib.Path("videos").resolve(); out.mkdir(exist_ok=True)
def run(*args): subprocess.run(args,check=True)
with tempfile.TemporaryDirectory() as tmp:
 p=pathlib.Path(tmp)
 for i,(h,b,v) in enumerate(scenes):
  im=Image.new("RGB",(720,1280),"#101418"); d=ImageDraw.Draw(im)
  font=lambda s:ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",s)
  reg=lambda s:ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",s)
  d.rounded_rectangle((55,75,115,135),12,fill="#BAFF39"); d.text((69,82),"K",font=font(40),fill="#101418"); d.text((132,87),"Kernuvia",font=font(32),fill="white")
  d.text((55,245),f"{i+1:02d} / 05",font=reg(26),fill="#BAFF39")
  y=330
  for line in textwrap.wrap(h,19): d.text((55,y),line,font=font(51),fill="#BAFF39"); y+=65
  y+=65
  for line in textwrap.wrap(b,24): d.text((55,y),line,font=reg(40),fill="white"); y+=55
  d.text((55,1110),"IA / PRODUCTIVIDAD",font=reg(24),fill="#BAFF39")
  d.rectangle((55,1170,665,1178),fill="#394047"); d.rectangle((55,1170,55+122*(i+1),1178),fill="#BAFF39")
  im.save(p/f"{i}.png")
  run("espeak","-v","es","-s","155","-w",str(p/f"{i}.wav"),v)
  run("ffmpeg","-loglevel","error","-y","-loop","1","-i",str(p/f"{i}.png"),"-i",str(p/f"{i}.wav"),"-c:v","libx264","-preset","ultrafast","-tune","stillimage","-pix_fmt","yuv420p","-r","25","-c:a","aac","-af","apad=pad_dur=0.4","-shortest",str(p/f"{i}.mp4"))
 (p/"list").write_text("".join(f"file '{i}.mp4'\n" for i in range(len(scenes))))
 run("ffmpeg","-loglevel","error","-y","-f","concat","-safe","0","-i",str(p/"list"),"-c","copy","-movflags","+faststart",str(out/"piloto.mp4"))
