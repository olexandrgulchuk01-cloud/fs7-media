import sys, json, subprocess, os
from faster_whisper import WhisperModel
src = sys.argv[1]; size = sys.argv[2] if len(sys.argv) > 2 else 'small'
wav = '/tmp/stt.wav'
subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-vn','-ac','1','-ar','16000',wav], check=True)
m = WhisperModel(size, device='cpu', compute_type='int8')
import numpy as np
raw=subprocess.run(['ffmpeg','-v','error','-i',wav,'-f','s16le','-ac','1','-ar','16000','-'],capture_output=True,check=True).stdout
audio=np.frombuffer(raw,np.int16).astype(np.float32)/32768
segs, info = m.transcribe(audio, language='uk', word_timestamps=True, vad_filter=False)
out = []
for s in segs:
    out.append({'start': round(s.start,2), 'end': round(s.end,2), 'text': s.text.strip(),
                'words': [{'w': w.word.strip(), 's': round(w.start,2), 'e': round(w.end,2)} for w in (s.words or [])]})
json.dump(out, open('voice.stt.json','w'), ensure_ascii=False, indent=1)
for s in out:
    print(' '.join(f"{w['w']}@{w['s']}" for w in s['words']))
os.remove(wav)
