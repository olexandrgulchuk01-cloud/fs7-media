import os, numpy as np, wave, subprocess, json
from scipy.signal import butter, sosfilt
SR = 48000; R = os.environ.get('WORK', '/home/claude/work')
J = json.load(open(R + '/sent.json')); S = J['sent']; DUR = J['dur']; N = int(SR * DUR)
rng = np.random.default_rng(21); t = np.arange(N) / SR
def db(x): return 10 ** (x / 20)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], btype='band', fs=SR, output='sos'), x)
def lp(x, fc, o=2): return sosfilt(butter(o, fc, btype='low', fs=SR, output='sos'), x)
def norm(x): return x / (np.max(np.abs(x)) + 1e-9)
def win(a, b, fi=0.3, fo=0.4): return np.interp(t, [a - fi, a, b, b + fo], [0, 1, 1, 0], left=0, right=0)
L = np.zeros(N); Rr = np.zeros(N)
def add(sig, at, g=0, pan=0.0):
    i = int(at * SR)
    if i >= N: return
    sig = sig[:N - i]
    L[i:i + len(sig)] += sig * db(g) * np.sqrt(0.5 * (1 - pan)); Rr[i:i + len(sig)] += sig * db(g) * np.sqrt(0.5 * (1 + pan))
def bed(sig, g): L[:] += sig * db(g); Rr[:] += sig * db(g)
def boom(l=2.5, f0=52, f1=32):
    n = int(l * SR); k = np.arange(n) / SR
    return norm(np.sin(2 * np.pi * np.cumsum(np.linspace(f0, f1, n)) / SR) * np.exp(-k * 1.8) * np.minimum(1, k / 0.005) + lp(rng.normal(0, 1, n), 150) * np.exp(-k * 8))
def note(f, l=3.0):
    k = np.arange(int(l * SR)) / SR
    s = sum(a * np.sin(2 * np.pi * f * h * k) for h, a in ((1, 1), (2, .35), (3, .12), (4, .05)))
    return s * np.exp(-k * 1.2) * np.minimum(1, k / 0.008)
def tick():
    k = np.arange(int(0.03 * SR)) / SR; return norm(bp(rng.normal(0, 1, len(k)), 2500, 9000) * np.exp(-k * 250))
def st(i): return S[i][1]

# quiet score
drone = np.sin(2 * np.pi * 49 * t) + .4 * np.sin(2 * np.pi * 73.4 * t + 1)
dl = np.interp(t, [0, 7, 22, 30, 40, 47.6, 51, 63, 71, 77, 88, 92, 98, 101, DUR], [-34, -32, -32, -30, -28, -22, -32, -30, -26, -30, -34, -28, -24, -30, -36])
bed(drone * db(dl) * .7, 0)
pad = sum(np.sin(2 * np.pi * f * t + p) for f, p in ((196, 0), (246.9, 1), (293.7, 2))) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * t))
bed(pad * (win(0, 7.0, .1, .8) * 0.8 + win(70.7, 80.4, .8, .8) + win(54.7, 63.0, .6, .6) * 0.7) * db(-38), 0)
mel = [(0.2, 392), (2.9, 349.2), (4.8, 293.7), (st(17), 392), (st(19), 349.2), (st(27), 293.7), (st(29), 329.6), (st(36), 440),
       (st(38), 392), (st(40), 349.2), (st(45), 293.7)]
for at, f in mel: add(note(f) * 0.5, at, -30, pan=-0.2); add(note(f / 2) * 0.4, at, -32, pan=0.2)
# workshop ambience: many clocks ticking
tk = np.zeros(N)
for per, ph, g in ((1.0, 0.0, 1.0), (0.5, 0.13, 0.5), (0.75, 0.31, 0.6)):
    x = tick()
    for a in np.arange(ph, DUR, per):
        i = int(a * SR); tk[i:i + len(x)] += x[:max(0, N - i)] * g
ws = win(st(5), st(17) - 0.2) + win(st(33) - 0.2, st(51) + 2) * 0.9
bed(tk * ws, -36)
wind = norm(lp(rng.normal(0, 1, N), 500)); bed(wind * win(st(3), st(5)), -32)
# foley
k = np.arange(int(1.6 * SR)) / SR
bell = sum(a * np.sin(2 * np.pi * f * k) for f, a in ((1568, 1), (2350, .5), (3140, .25))) * np.exp(-k * 3) * (1 + 0.3 * np.sin(2 * np.pi * 7 * k))
add(norm(bell), st(5) - 0.1, -22)
add(tick() * 3, st(9) + 0.6, -20)  # watch on bench
k = np.arange(int(0.6 * SR)) / SR
crack = norm(bp(rng.normal(0, 1, len(k)), 2000, 10000) * np.exp(-k * 18))
add(boom(1.8, 60, 34), st(25) + 0.9, -20); add(crack, st(25) + 0.9, -18); add(crack, st(26), -24)
add(boom(1.2, 50, 36), st(22), -28)
add(tick() * 2, st(33) + 0.5, -22)
add(boom(2.5, 46, 30), st(36), -22)
# old phone ring (two bells, 2s on / pause)
for r0 in (st(46) - 0.3, st(46) + 2.9, st(46) + 6.1):
    k = np.arange(int(1.4 * SR)) / SR
    rg = (np.sin(2 * np.pi * 1000 * k) + np.sin(2 * np.pi * 1250 * k)) * (np.sin(2 * np.pi * 20 * k) > 0) * np.minimum(1, k / 0.01) * np.minimum(1, (1.4 - k) / 0.05)
    add(rg, r0, -30, pan=0.3)
add(tick() * 4, st(49) + 1.2, -18)  # handset lift click
# phone breathing after "І хтось дихає" + under the line
for a, l in ((st(50) - 0.2, 1.4), (st(51) + 0.9, 1.6), (st(51) + 2.4, 1.3)):
    n = int(l * SR); k = np.linspace(0, 1, n)
    br = bp(rng.normal(0, 1, n), 300, 3000) * (np.sin(np.pi * k) ** 2)
    add(norm(br), a, -26)
# voice
v = np.load(R + '/dialog.npy'); voice = np.zeros(N); voice[:min(len(v), N)] = v[:N]
venv = lp(np.abs(voice), 6, 1); venv /= venv.max() + 1e-9
duck = 1 - 0.45 * np.clip(venv * 4, 0, 1); L *= duck; Rr *= duck
mix = np.stack([L + voice * db(-1), Rr + voice * db(-1)], 1)
mix *= np.interp(t, [0, DUR - 0.03, DUR], [1, 1, 0])[:, None]
mix = mix / max(1.0, np.max(np.abs(mix)) / 0.97)
with wave.open(R + '/mix_raw.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', R + '/mix_raw.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', R + '/mix.wav'], check=True)
print('mix ok')
