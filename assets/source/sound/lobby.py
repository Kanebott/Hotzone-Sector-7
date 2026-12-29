"""Sounds of the lobby, made with numpy: python lobby.py. Writes UPLOAD TO ROBLOX/Sounds/HZ_*.wav; loops are seamless."""
import os
import wave
import numpy as np

SR = 32000
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'UPLOAD TO ROBLOX', 'Sounds')
R = np.random.default_rng(1986)


def noise(sec, lo, hi, tilt=0.):
    """seamless band noise, tilt < 0 gives darker sound"""
    n = int(sec * SR)
    f = np.fft.rfftfreq(n, 1 / SR)
    a = np.where((f > lo) & (f < hi), np.maximum(f, 1.) ** tilt, 0) * np.exp(-((np.minimum(f - lo, hi - f) < 0) * 9.))
    x = np.fft.irfft(a * np.exp(2j * np.pi * R.random(len(f))), n)
    return x / np.abs(x).max()


def band(x, lo, hi):
    """round filter; the end runs into the beginning, so loops stay loops"""
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(np.fft.rfft(x) / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** 6) / np.sqrt(1 + (f / hi) ** 6), len(x))


def add(x, at, y, gain=1.):
    """mix in y, wrapping round the end"""
    i = (int(at * SR) + np.arange(len(y))) % len(x)
    np.add.at(x, i, y * gain)


def room(x, sec=1.2, wet=.3, lo=150, hi=4500):
    n = int(sec * SR)
    h = R.standard_normal(n) * np.exp(-6.5 * np.arange(n) / n)
    k = len(x)
    y = np.fft.irfft(np.fft.rfft(x) * np.fft.rfft(np.pad(h, (0, max(0, k - n)))[:k]), k)
    y = band(y, lo, hi)
    return x + wet * y / max(np.abs(y).max(), 1e-9) * np.abs(x).max()


def save(name, x, peak=.7):
    x = x - x.mean()
    x = np.tanh(1.2 * x / np.abs(x).max())
    x = x / np.abs(x).max() * peak
    os.makedirs(OUT, exist_ok=True)
    with wave.open(os.path.join(OUT, 'HZ_%s.wav' % name), 'wb') as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(SR)
        w.writeframes((x * 32767).astype('<i2').tobytes())
    print(name, round(len(x) / SR, 1), 's, loud', round(float(np.sqrt((x ** 2).mean())), 3), ', seam', round(float(abs(x[0] - x[-1])), 3))


def generator():
    sec = 6
    t = np.arange(sec * SR) / SR
    x = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in ((25, .8, 0), (50, 1, 1), (75, .5, 2), (100, .55, .4), (150, .3, 1.7), (200, .16, .3), (300, .08, 2.2)))
    fire = np.zeros_like(t)
    for i in range(sec * 25):                            # single strokes, never quite even
        n = int(.03 * SR)
        add(fire, i / 25 + R.normal(0, .0009), R.standard_normal(n) * np.exp(-np.arange(n) / n * 7), 1 + .35 * R.normal())
    x = x * (1 + .06 * np.sin(2 * np.pi * t / 3)) / 2 + .9 * band(fire, 90, 900) + .10 * noise(sec, 400, 5000, -.6)
    save('Generator', x, .6)


def stove():
    sec = 9
    x = .16 * noise(sec, 60, 700, -.7) * (1 + .3 * np.sin(2 * np.pi * np.arange(sec * SR) / SR / 4.5))
    for _ in range(150):
        n = int(R.uniform(.002, .02) * SR)
        c = R.standard_normal(n) * np.exp(-np.arange(n) / n * 6)
        add(x, R.uniform(0, sec), c, min(1., R.pareto(1.8) * .12 + .03))
    for _ in range(5):                                   # a log that gives way
        n = int(.12 * SR)
        add(x, R.uniform(0, sec), band(np.pad(R.standard_normal(n) * np.exp(-np.arange(n) / n * 9), (0, n)), 150, 1500), .8)
    save('Stove', band(x, 70, 7000), .7)


def radio():
    """a slow waltz in A minor on a worn tube radio"""
    beat, tune = .62, [(69, 2), (72, 1), (76, 2), (74, 1), (72, 2), (71, 1), (69, 3), (65, 2), (69, 1), (74, 2), (72, 1), (71, 2), (68, 1), (69, 3)]
    chords = [(45, 57, 60, 64), (45, 57, 60, 64), (40, 56, 59, 64), (45, 57, 60, 64), (41, 57, 60, 65), (38, 57, 62, 65), (40, 56, 59, 62), (45, 57, 60, 64)]
    x = np.zeros(int(len(chords) * 3 * beat * SR))
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)

    def reed(m, sec, a):
        t = np.arange(int(sec * SR)) / SR
        f = hz(m) * (1 + .004 * np.sin(2 * np.pi * 5.2 * t))
        p = 2 * np.pi * np.cumsum(f) / SR
        y = sum(np.sin(k * p + k) / k ** 1.25 for k in range(1, 8)) + .5 * np.sin(2 * p * 1.003)
        return a * y * np.minimum(1, t / .05) * np.minimum(1, (sec - t) / .12)

    def pluck(m, a):
        t = np.arange(int(.9 * SR)) / SR
        return a * sum(np.sin(2 * np.pi * hz(m) * k * t) / k ** 1.4 * np.exp(-t * (3 + k)) for k in range(1, 7))
    at = 0
    for m, b in tune:
        add(x, at * beat, reed(m, b * beat * 1.02, .5)), add(x, at * beat, reed(m - 12, b * beat, .14))
        at += b
    for i, c in enumerate(chords):
        add(x, i * 3 * beat, pluck(c[0], .9))
        for j in (1, 2):
            for m in c[1:]:
                add(x, (i * 3 + j) * beat + R.uniform(0, .015), pluck(m, .28))
    n = len(x)
    s = n / SR
    x = band(np.tanh(1.6 * x), 320, 2700)
    x = x / np.abs(x).max() * (1 + .12 * np.sin(2 * np.pi * 3 * np.arange(n) / n)) + .05 * noise(s, 500, 6000, -.3)
    for _ in range(40):
        k = int(.004 * SR)
        add(x, R.uniform(0, s), R.standard_normal(k) * np.exp(-np.arange(k) / k * 5), R.uniform(.03, .22))
    save('Radio', x, .6)


def drip():
    sec = 11
    x = .03 * noise(sec, 80, 900, -.8)
    for at in (.4, 1.9, 2.15, 4.2, 5.6, 7.3, 7.55, 9.4):
        t = np.arange(int(.12 * SR)) / SR
        f = R.uniform(700, 1500)
        add(x, at, np.sin(2 * np.pi * (f * t + f * 3.2 * t * t)) * np.exp(-t * 45) * np.minimum(1, t / .002), R.uniform(.4, 1))
    save('Drip', room(x, 2.4, .5, 200, 5000), .7)


def wind():
    sec = 12
    t = np.arange(sec * SR) / SR
    g = .55 + .25 * np.sin(2 * np.pi * t / 12) + .2 * np.sin(2 * np.pi * t / 4 + 1)
    save('Wind', noise(sec, 50, 900, -.9) * g + .22 * noise(sec, 420, 640) * g ** 3 + .06 * noise(sec, 2000, 7000, -.4) * g ** 2, .6)


def ring(freqs, decay, sec):
    t = np.arange(int(sec * SR)) / SR
    return sum(a * np.sin(2 * np.pi * f * t + i) * np.exp(-t * decay * (1 + i * .25)) for i, (f, a) in enumerate(freqs))


def crate():
    """two latches, the lid's long creak, and the stop"""
    x = np.zeros(int(2.6 * SR))
    for at in (.02, .2):
        k = int(.01 * SR)
        add(x, at, np.concatenate([R.standard_normal(k) * np.linspace(1, 0, k), np.zeros(9 * k)]), .7), add(x, at, ring(((1850, 1), (2730, .6), (4120, .4)), 28, .25), .5)
    at, gap = .42, .02
    while at < 1.35:                                     # stick and slip
        add(x, at, ring(((310 + 160 * at, 1), (742, .5), (1290, .35)), 60, .06), .30 * R.uniform(.5, 1))
        gap = .009 + .009 * abs(np.sin(5 * at)) + R.uniform(0, .004)
        at += gap
    add(x, 1.4, ring(((92, 1.2), (171, .9), (388, .5), (906, .3)), 9, .9), .9)
    k = int(.03 * SR)
    add(x, 1.4, R.standard_normal(k) * np.exp(-np.arange(k) / k * 6), .5)
    save('Crate', room(x, .9, .22) * np.minimum(1, (len(x) - np.arange(len(x))) / (.1 * SR)), .85)


def horn():
    """departure signal of the hall"""
    t = np.arange(int(2.4 * SR)) / SR
    env = np.minimum(1, t / .06) * np.where(t < 1.3, 1, np.exp(-(t - 1.3) * 14))
    y = sum(np.sign(np.sin(2 * np.pi * f * t)) * .5 + np.sin(2 * np.pi * f * t) for f in (233, 294, 349))
    save('Horn', room(band(np.tanh(y) * env, 180, 2600), 1.5, .35) * np.minimum(1, (2.4 - t) / .1), .75)


if __name__ == '__main__':
    for f in (generator, stove, radio, drip, wind, crate, horn):
        f()
