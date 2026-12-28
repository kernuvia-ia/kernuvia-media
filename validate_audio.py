import sys, subprocess, re, unicodedata, difflib, ast
from faster_whisper import WhisperModel
from pathlib import Path
video=sys.argv[1]
tree=ast.parse(Path("render_v2.py").read_text())
scenes=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="scenes" for t in n.targets))
def words(s):
 return re.findall(r"\w+",unicodedata.normalize("NFKD",s.lower()).encode("ascii","ignore").decode())
model=WhisperModel("small",device="cpu",compute_type="int8")
import numpy as np
pcm=subprocess.check_output(["ffmpeg","-v","error","-i",video,"-vn","-ac","1","-ar","16000","-f","f32le","pipe:1"])
audio=np.frombuffer(pcm,dtype=np.float32).copy()
segments,_=model.transcribe(audio,language="es",beam_size=5,word_timestamps=True)
segments=list(segments)
actual=words(" ".join(s.text for s in segments))
expected=words(" ".join(s[3] for s in scenes))
ratio=difflib.SequenceMatcher(None,expected,actual,autojunk=False).ratio()
print("Expected:", " ".join(expected))
print("Recognized:", " ".join(actual))
print("Similarity:",ratio)
first=difflib.SequenceMatcher(None,expected[:5],actual[:5],autojunk=False).ratio()
print("Opening similarity:",first)
log=subprocess.run(["ffmpeg","-hide_banner","-i",video,"-af","silencedetect=n=-40dB:d=2","-f","null","-"],capture_output=True,text=True,check=True).stderr
print(log)
pauses=[float(x) for x in re.findall(r"silence_duration: ([0-9.]+)",log)]
if ratio<.85 or first<.8 or any(x>3 for x in pauses):
 sys.exit("REJECTED: narration requires review")
print("PASS: automated checks only; not human listening")
