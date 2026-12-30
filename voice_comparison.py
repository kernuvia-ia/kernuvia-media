"""A/B voice comparison of pilot 04. Does not change the production renderer or Buffer."""
import array, os, pathlib, subprocess, sys
import render_v3 as base

variant=sys.argv[1]
if variant not in ("mls9972","kokoro-dora"):
    raise SystemExit("unknown variant")
out=pathlib.Path("voice-comparison")/variant
out.mkdir(parents=True,exist_ok=True)
base.OUT=out
os.environ["PIPER_MODEL"]="/tmp/voice/es_ES-mls_9972-low.onnx"
if variant=="kokoro-dora":
    import soundfile as sf
    from kokoro_onnx import Kokoro
    model=Kokoro("/tmp/voice/kokoro-v1.0.onnx","/tmp/voice/voices-v1.0.bin")

def synth(text,path,voice):
    if variant=="mls9972":
        subprocess.run(["piper","--model",voice,"--output_file",str(path)],input=text.encode(),check=True)
    else:
        samples,rate=model.create(text,voice="ef_dora",speed=1.0,lang="es")
        sf.write(str(path),samples,rate,subtype="PCM_16")
    # Match the production renderer's sample rate, padding and peak normalization.
    raw=subprocess.check_output(["ffmpeg","-v","error","-i",str(path),"-ar",str(base.RATE),"-ac","1","-f","s16le","pipe:1"])
    samples=array.array("h");samples.frombytes(raw)
    threshold=max(200,max(abs(x) for x in samples)*.018)
    active=[j for j,x in enumerate(samples) if abs(x)>threshold]
    assert active,"empty synthesis"
    s=samples[max(0,active[0]-int(.12*base.RATE)):min(len(samples),active[-1]+int(.14*base.RATE))]
    gain=min(3,24000/max(abs(x) for x in s))
    s=array.array("h",(round(x*gain) for x in s))
    s=array.array("h",[0]*int(.10*base.RATE))+s+array.array("h",[0]*int(.10*base.RATE))
    s.extend([0]*((-len(s))%base.SAMPLES))
    return s

base.pcm_for=synth
base.main()
