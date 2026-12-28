"""Kernuvia: re-usable narrated vertical clip; subtitles are tied to the exact audio chunks."""
import os, math, pathlib, tempfile, subprocess, wave, array, json, statistics, sys
from PIL import Image, ImageDraw, ImageFont
W,H,FPS,RATE=720,1280,25,22050
SAMPLES=RATE//FPS
OUT=pathlib.Path("videos")
OUT.mkdir(exist_ok=True)
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
BG="#101820"; CARD="#1C2A34"; GREEN="#C5FF55"; WHITE="#F4F7FA"; MUTED="#ACB9C4"
# Each cue is a complete short sentence. Its caption starts with its actual PCM.
scenes=[
(0,"¿Pagas por cosas que ya no usas?"),
(0,"Prueba este truco con inteligencia artificial."),
(1,"Abre tu chat de inteligencia artificial."),
(1,"Escribe cuánto pagas al mes y qué servicios utilizas."),
(2,"Copia la instrucción que ves en pantalla."),
(2,"Pide el coste anual y los servicios que no usas."),
(3,"Aquí aparecen dos cuotas que podrías revisar."),
(3,"Suman más de quinientos euros al año."),
(4,"Comprueba las cifras antes de cancelar nada."),
(4,"Guarda esta idea para tu próxima revisión.")
]
def f(s,b=True): return ImageFont.truetype(BOLD if b else FONT,s)
def run(*a,**kw): return subprocess.run(a,check=True,**kw)
def wrapped(d,txt,size,width,b=True):
    fo=f(size,b); lines=[]; line=""
    for word in txt.split():
        trial=(line+" "+word).strip()
        if d.textlength(trial,font=fo)>width and line:
            lines.append(line); line=word
        else: line=trial
    if line: lines.append(line)
    assert all(d.textlength(x,font=fo)<=width for x in lines),txt
    return lines,fo
def block(d,txt,x,y,size,width,fill=WHITE,b=True,leading=1.2):
    lines,fo=wrapped(d,txt,size,width,b)
    for i,line in enumerate(lines):
        d.text((x,y+int(i*size*leading)),line,font=fo,fill=fill,anchor="lt")
    return y+int(len(lines)*size*leading)
def rect(d,box,fill=CARD,r=22): d.rounded_rectangle(box,radius=r,fill=fill)
def frame(i,n,t,total):
    group,caption=scenes[i]; im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
    d.text((44,108),"KERNUVIA",font=f(25),fill=MUTED,anchor="lt")
    d.text((44,156),"IA PRÁCTICA  /  EJEMPLO FICTICIO",font=f(20),fill=GREEN,anchor="lt")
    # Keep all meaningful content outside right-side and lower social controls.
    titles=["¿Pagas por servicios que no usas?","1. Prepara tus datos","2. Copia esta instrucción","3. Revisa el resultado","Antes de decidir"]
    bottom=block(d,titles[group],44,220,48,580)
    assert bottom<=365
    y=382
    if group==0:
        rect(d,(44,y,620,740)); d.text((72,y+32),"CUOTAS PARA REVISAR",font=f(25),fill=MUTED)
        d.text((72,y+105),"514,68 €",font=f(76),fill=GREEN)
        d.text((72,y+208),"al año · ejemplo",font=f(33,False),fill=WHITE)
        block(d,"No significa ahorro garantizado.",72,y+280,25,500,MUTED,False)
    elif group==1:
        rows=[("Música","10,99 €","Diario"),("Nube","2,99 €","Diario"),("Vídeo","12,99 €","Nunca"),("Gimnasio","29,90 €","Nunca")]
        for k,(label,amount,use) in enumerate(rows):
            yy=y+88*k
            rect(d,(44,yy,620,yy+76))
            d.text((65,yy+12),label,font=f(28),fill=WHITE)
            d.text((65,yy+43),use,font=f(20,False),fill=GREEN if use=="Nunca" else MUTED)
            d.text((596,yy+17),amount,font=f(29),anchor="rt",fill=WHITE)
    elif group==2:
        rect(d,(44,y,620,790))
        d.text((68,y+26),"INSTRUCCIÓN PARA TU CHAT",font=f(22),fill=GREEN)
        bottom=block(d,"Calcula el coste anual de cada cuota. Ordena por coste las que no uso. Devuelve una tabla. No inventes datos.",68,y+80,37,520,WHITE,False)
        assert bottom<775
    elif group==3:
        for k,(label,amount) in enumerate([("Vídeo","155,88 €"),("Gimnasio","358,80 €")]):
            yy=y+94*k
            rect(d,(44,yy,620,yy+78))
            d.text((66,yy+22),label,font=f(30),fill=WHITE)
            d.text((594,yy+22),amount,font=f(30),fill=WHITE,anchor="rt")
        rect(d,(44,y+212,620,y+365),GREEN)
        d.text((66,y+232),"TOTAL A REVISAR",font=f(22),fill=BG)
        d.text((66,y+275),"514,68 € / año",font=f(46),fill=BG)
    else:
        rect(d,(44,y,620,735))
        for k,txt in enumerate(["Comprueba las cifras","No compartas datos bancarios","Cancela solo si te conviene"]):
            yy=y+38+92*k
            d.text((66,yy),"✓",font=f(29),fill=GREEN)
            bottom=block(d,txt,110,yy,30,480)
            assert bottom<=yy+80
    # Captions always visible in top half of lower safe area.
    rect(d,(44,830,620,1020),"#060A0E",20)
    lines,fo=wrapped(d,caption,37,530)
    assert len(lines)<=3,caption
    yc=925-(len(lines)-1)*24
    for j,line in enumerate(lines):
        d.text((332,yc+j*48),line,font=fo,fill=WHITE,anchor="mm")
    d.rectangle((44,1047,620,1053),fill="#35444F")
    d.rectangle((44,1047,44+round(576*min(1,(t+n)/total)),1053),fill=GREEN)
    return im

def pcm_for(text,path,voice):
    run("piper","--model",voice,"--speaker","1","--output_file",str(path),input=text.encode())
    with wave.open(str(path),"rb") as w:
        assert (w.getframerate(),w.getnchannels(),w.getsampwidth())==(RATE,1,2)
        samples=array.array("h",w.readframes(w.getnframes()))
    threshold=max(200,max(abs(x) for x in samples)*.018)
    active=[j for j,x in enumerate(samples) if abs(x)>threshold]
    assert active
    # Retain soft initial phonemes and final consonants; pad to video-frame boundary.
    s=samples[max(0,active[0]-int(.12*RATE)):min(len(samples),active[-1]+int(.14*RATE))]
    gain=min(3,24000/max(abs(x) for x in s))
    s=array.array("h",(round(x*gain) for x in s))
    s=array.array("h",[0]*int(.10*RATE))+s+array.array("h",[0]*int(.10*RATE))
    s.extend([0]*((-len(s))%SAMPLES))
    return s

def stamp(frames):
    ms=round(frames/FPS*1000); return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}"

def main():
    preview="--preview" in sys.argv
    if preview:
        for i in range(len(scenes)):
            frame(i,0,i,10).save(f"preview-{i:02}.png")
        return
    voice=os.environ["PIPER_MODEL"]
    with tempfile.TemporaryDirectory() as tmp:
        p=pathlib.Path(tmp)
        pcm=[pcm_for(text,p/f"{i}.wav",voice) for i,(_,text) in enumerate(scenes)]
        sizes=[len(x)//SAMPLES for x in pcm]; total=sum(sizes)
        with wave.open(str(p/"narration.wav"),"wb") as w:
            w.setparams((1,2,RATE,0,"NONE","not compressed"))
            for s in pcm: w.writeframes(s.tobytes())
        start=0; srt=[]; detail=[]
        proc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pixel_format","rgb24","-video_size",f"{W}x{H}","-framerate",str(FPS),"-i","pipe:0","-i",str(p/"narration.wav"),"-c:v","libx264","-preset","fast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","128k","-ar","48000","-movflags","+faststart",str(OUT/"piloto-04.mp4")],stdin=subprocess.PIPE)
        for i,count in enumerate(sizes):
            srt.append(f"{i+1}\n{stamp(start)} --> {stamp(start+count)}\n{scenes[i][1]}\n")
            detail.append(dict(start=start/FPS,end=(start+count)/FPS,text=scenes[i][1]))
            for n in range(count): proc.stdin.write(frame(i,n,start,total).tobytes())
            start+=count
        proc.stdin.close()
        if proc.wait(): raise RuntimeError("Encoder failed")
        (OUT/"piloto-04.srt").write_text("\n".join(srt),encoding="utf-8")
        (OUT/"piloto-04-cues.json").write_text(json.dumps(detail,ensure_ascii=False,indent=2),encoding="utf-8")
        print(f"Rendered {total/FPS:.2f}s with {len(srt)} synchronized cues")
if __name__=="__main__": main()
