"""Reject the candidate on audio, subtitle, format or synchronization defects."""
import sys, json, subprocess, re, unicodedata, difflib, pathlib
import numpy as np
from faster_whisper import WhisperModel
import ast
module=ast.parse(pathlib.Path('render_v3.py').read_text())
scenes=next(ast.literal_eval(n.value) for n in module.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='scenes' for t in n.targets))
p=pathlib.Path(sys.argv[1])
cues=json.loads(p.with_name(p.stem+"-cues.json").read_text())
def ff(*a): return subprocess.check_output(a)
probe=json.loads(ff("ffprobe","-v","error","-show_format","-show_streams","-of","json",str(p)))
video=next(s for s in probe["streams"] if s["codec_type"]=="video")
audio=next(s for s in probe["streams"] if s["codec_type"]=="audio")
duration=float(probe["format"]["duration"])
assert (video["width"],video["height"],video["codec_name"],audio["codec_name"])==(720,1280,"h264","aac")
assert video["pix_fmt"]=="yuv420p" and 15<=duration<=60
assert abs(float(video["duration"])-float(audio["duration"]))<.1
assert len(cues)==len(scenes) and len(cues)==10
assert abs(cues[0]["start"])<.001 and abs(cues[-1]["end"]-duration)<.1
for i,c in enumerate(cues):
    assert c["text"]==scenes[i][1]
    assert c["end"]>c["start"]
    if i: assert abs(c["start"]-cues[i-1]["end"])<.001
raw=ff("ffmpeg","-v","error","-i",str(p),"-vn","-ac","1","-ar","16000","-f","f32le","pipe:1")
pcm=np.frombuffer(raw,dtype=np.float32).copy()
def words(s): return re.findall(r"\w+",unicodedata.normalize("NFKD",s.lower()).encode("ascii","ignore").decode())
segments,_=WhisperModel("small",device="cpu",compute_type="int8").transcribe(pcm,language="es",beam_size=5,word_timestamps=True)
segments=list(segments)
actual=words(" ".join(s.text for s in segments))
expected=words(" ".join(s[1] for s in scenes))
ratio=difflib.SequenceMatcher(None,expected,actual,autojunk=False).ratio()
first=difflib.SequenceMatcher(None,expected[:7],actual[:7],autojunk=False).ratio()
log=subprocess.run(["ffmpeg","-hide_banner","-i",str(p),"-af","silencedetect=n=-40dB:d=0.8","-f","null","-"],capture_output=True,text=True,check=True).stderr
pauses=[float(x) for x in re.findall(r"silence_duration: ([0-9.]+)",log)]
max_silence=max(pauses,default=0)
first_speech=next((i/16000 for i,x in enumerate(pcm) if abs(x)>.02),duration)
peak=float(np.max(np.abs(pcm)))
rms=float(np.sqrt(np.mean(pcm**2)))
report=dict(duration=duration,format="720x1280 H264 AAC",subtitles=len(cues),transcription_similarity=ratio,opening_similarity=first,first_speech_s=first_speech,max_silence_s=max_silence,peak=peak,rms=rms,transcription=" ".join(s.text for s in segments),expected=" ".join(s[1] for s in scenes))
print(json.dumps(report,ensure_ascii=False,indent=2))
passed=ratio>=.92 and first>=.85 and max_silence<1.6 and first_speech<.5 and .04<rms<.35 and peak<1.0
report["pass"]=passed
p.with_name(p.stem+"-qa.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
if not passed: sys.exit("REJECTED: automatic audio gate")
print("PASS AUTOMATIC: listening and final visual review still required")
