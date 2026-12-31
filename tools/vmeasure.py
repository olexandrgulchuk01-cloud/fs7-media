# usage: vmeasure.py file1 [file2 ...]  -> JSON per file: tempo (склади/с мовлення), F0 median, mean pause, dur
import sys, os, re, json, subprocess, numpy as np
from faster_whisper import WhisperModel
import librosa
M = WhisperModel(os.environ.get('WHISPER', 'small'), compute_type='int8')
V = 'аеєиіїоуюяАЕЄИІЇОУЮЯ'
def meas(f):
    y, sr = librosa.load(f, sr=16000, mono=True)
    segs, _ = M.transcribe(y, language='uk', word_timestamps=True, beam_size=5)
    W = [(w.start, w.end, w.word.strip()) for s in segs for w in s.words if re.search(r'\w', w.word)]
    syl = sum(sum(c in V for c in w[2]) for w in W)
    gaps = [W[i + 1][0] - W[i][1] for i in range(len(W) - 1)]
    pauses = [g for g in gaps if g > 0.15]
    speech = (W[-1][1] - W[0][0]) - sum(pauses)
    f0, vf, _ = librosa.pyin(y[: sr * 60], fmin=60, fmax=300, sr=sr, frame_length=1024)
    f0 = f0[~np.isnan(f0)]
    return dict(f=os.path.basename(f), dur=round(len(y) / sr, 2), words=len(W), tempo=round(syl / speech, 2),
                f0=round(float(np.median(f0)), 1), pause=round(float(np.mean(pauses)) if pauses else 0, 3),
                text=' '.join(w[2] for w in W))
for f in sys.argv[1:]:
    print(json.dumps(meas(f), ensure_ascii=False), flush=True)
