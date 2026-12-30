import json, os, subprocess, wave, re, difflib, unicodedata
from pathlib import Path
import numpy as np
from faster_whisper import WhisperModel
from piper import PiperVoice
root=Path(__file__).parent
story=json.loads((root/'story.json').read_text()); rate=22050; fps=30
voice=PiperVoice.load(os.environ['PIPER_MODEL'])
from piper.config import SynthesisConfig
config=SynthesisConfig(speaker_id=1,length_scale=1.03)
model=WhisperModel(os.environ['WHISPER_MODEL'],device='cpu',compute_type='int8',cpu_threads=5)
allpcm=[]; cues=[]; frame=0; report=[]
def norm(s): return ''.join(c for c in unicodedata.normalize('NFKD',s.lower()) if c.isalnum() and not unicodedata.combining(c))
for i,scene in enumerate(story):
 chunks=list(voice.synthesize(scene['text'],syn_config=config)); pcm=np.concatenate([np.frombuffer(c.audio_int16_bytes,dtype=np.int16) for c in chunks]).copy(); active=np.flatnonzero(abs(pcm.astype(float))>max(170,abs(pcm.astype(float)).max()*.012))
 pcm=pcm[max(0,active[0]-int(.13*rate)):min(len(pcm),active[-1]+int(.20*rate))]; pcm=np.concatenate([np.zeros(int(.10*rate),np.int16),pcm,np.zeros(int(.22*rate),np.int16)])
 pcm=np.round(pcm.astype(float)*min(3,24000/max(abs(pcm.astype(float))))).astype(np.int16)
 pad=(-len(pcm))%(rate//fps); pcm=np.pad(pcm,(0,pad)); duration=len(pcm)/rate; start=frame/fps
 # Whisper receives actual audio; use alignment from recognition with conservative fallback for unmatched words.
 floats=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-f','s16le','-ar',str(rate),'-ac','1','-i','pipe:0','-ar','16000','-f','f32le','pipe:1'],input=pcm.tobytes()),dtype=np.float32)
 segs,_=model.transcribe(floats,language='es',beam_size=5,word_timestamps=True,condition_on_previous_text=False)
 heard=[w for s in segs for w in s.words or []]; expected=scene['text'].split(); actual=[w.word.strip() for w in heard]; align=difflib.SequenceMatcher(None,[norm(w) for w in expected],[norm(w) for w in actual],autojunk=False)
 times=[]
 for tag,a,b,c,d in align.get_opcodes():
  if tag=='equal': times.extend([(heard[j].start,heard[j].end) for j in range(c,d)])
  elif b>a:
   lo=heard[c].start if c<len(heard) else (heard[-1].end if heard else .10)
   hi=heard[d-1].end if d>c else (heard[c].start if c<len(heard) else duration-.18)
   if hi<=lo: lo=times[-1][1] if times else .10; hi=max(lo+.04*(b-a),hi)
   times.extend([(lo+(hi-lo)*k/(b-a),lo+(hi-lo)*(k+1)/(b-a)) for k in range(b-a)])
 assert len(times)==len(expected)
 words=[dict(text=w,start=round(max(0,min(s,duration))*fps),end=round(max(0,min(e,duration))*fps)) for w,(s,e) in zip(expected,times)]
 # Break captions into readable chunks at four words, avoiding long lines.
 groups=[]; group=[]
 for w in words:
  if group and (len(group)>=4 or len(' '.join(x['text'] for x in group+[w]))>31): groups.append(group); group=[]
  group.append(w)
 if group: groups.append(group)
 frames=round(duration*fps); cues.append(dict(id=scene['id'],start=frame,frames=frames,words=words,groups=groups,text=scene['text'])); frame+=frames; allpcm.append(pcm); report.append(dict(id=scene['id'],expected=scene['text'],heard=' '.join(actual),similarity=align.ratio(),seconds=duration)); print(report[-1],flush=True)
with wave.open(str(root/'public/narration.wav'),'wb') as w: w.setparams((1,2,rate,0,'NONE','not compressed')); w.writeframes(np.concatenate(allpcm).tobytes())
(root/'src/timeline.json').write_text(json.dumps(dict(fps=fps,frames=frame,scenes=cues),ensure_ascii=False,indent=2)); (root/'qa-voice.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
