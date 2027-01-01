"""Makes the upload files in UPLOAD TO ROBLOX/Sounds from the free recordings in raw/ (CC0, see raw/CREDITS.md).
Many short sounds share one file, so there are only a few files to upload. Where each sound sits goes to src/shared/Config/SfxRegions.luau.
Needs python3 with numpy, and ffmpeg. Run: python3 build.py"""
import os
import subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
OUT = os.path.join(ROOT, 'UPLOAD TO ROBLOX', 'Sounds')
SR = 44100
GAP = .3                                                     # silence between sounds; the game stops a sound inside it
rng = np.random.default_rng(7)
_raw = {}


# ---------- tools ----------
def raw(name):
    if name not in _raw:
        b = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(HERE, 'raw', name + '.mp3'), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
        _raw[name] = np.frombuffer(b, 'f4').astype(float)
    return _raw[name].copy()


def cut(x, a=0., b=None):
    return x[int(a * SR):None if b is None else int(b * SR)]


def trim(x, db=-45):
    k = np.flatnonzero(np.abs(x) > np.abs(x).max() * 10 ** (db / 20))
    return x[max(0, k[0] - 60):k[-1] + 1]


def speed(x, r):
    """r > 1 is faster and higher, like a tape"""
    return np.interp(np.arange(0, len(x) - 1, r), np.arange(len(x)), x)


def band(x, lo=0., hi=None, soft=.35):
    """smooth band-pass"""
    n = len(x) + SR // 10
    f, X = np.fft.rfftfreq(n, 1 / SR), np.fft.rfft(x, n)
    lf = np.log2(np.maximum(f, 1))
    if lo:
        X *= 1 / (1 + np.exp(-(lf - np.log2(lo)) / soft * 2))
    if hi:
        X *= 1 / (1 + np.exp((lf - np.log2(hi)) / soft * 2))
    return np.fft.irfft(X, n)[:len(x)]


def tilt(x, low, high, at=900, soft=.6):
    """low and high in dB: how much quieter or louder everything below and above `at` gets"""
    n = len(x) + SR // 10
    f, X = np.fft.rfftfreq(n, 1 / SR), np.fft.rfft(x, n)
    w = 1 / (1 + np.exp(-(np.log2(np.maximum(f, 1)) - np.log2(at)) / soft * 2))
    return np.fft.irfft(X * 10 ** ((low + (high - low) * w) / 20), n)[:len(x)]


def stretch(x, k):
    """k times as long at the same pitch; only for breath and other noise, because it shuffles the phases"""
    N, H = 1024, 256
    x = np.concatenate([np.zeros(N), x, np.zeros(N)])
    w = np.hanning(N)
    A = np.array([np.abs(np.fft.rfft(x[i:i + N] * w)) for i in range(0, len(x) - N, H)])
    m = int(len(A) * k)
    y, at = np.zeros(m * H + N), np.linspace(0, len(A) - 1.001, m)
    for i, t in enumerate(at):
        j = int(t)
        M = A[j] * (1 - t + j) + A[j + 1] * (t - j)
        y[i * H:i * H + N] += np.fft.irfft(M * np.exp(2j * np.pi * rng.random(len(M))), N) * w
    return trim(y, -38)


def airy(x, amount, lo=4500):
    """adds the fine hiss of open air that the recordings have lost: noise as loud as the sound at every moment"""
    w = int(.012 * SR)
    e = np.sqrt(np.convolve(x * x, np.hanning(w) / np.hanning(w).sum(), 'same'))
    return unit(x) + unit(band(noise(len(x) / SR + .01)[:len(x)] * e, lo, 15000)) * amount


def fade(x, a=.002, b=.02):
    x, a, b = x.copy(), min(len(x), max(1, int(a * SR))), min(len(x), max(1, int(b * SR)))
    x[:a] *= np.linspace(0, 1, a)
    x[-b:] *= np.linspace(1, 0, b) ** 2
    return x


def unit(x):
    """loudest 40 ms at the same level for everything, so gains in the recipes mean something"""
    w = int(.04 * SR)
    e = np.convolve(x * x, np.ones(w) / w, 'full') if len(x) < 20 * SR else x * x
    return x / (np.sqrt(e.max()) + 1e-9)


def mix(*layers):
    """layers of (sound, gain, start in seconds)"""
    n = max(int(t * SR) + len(x) for x, _, t in layers)
    y = np.zeros(n)
    for x, g, t in layers:
        i = int(t * SR)
        y[i:i + len(x)] += unit(x) * g
    return y


def noise(sec):
    return rng.normal(size=int(sec * SR))


def decay(sec, t):
    return np.exp(-np.arange(int(sec * SR)) / SR / t)


def room(x, sec, wet, lo=150, hi=4000, pre=.0):
    """echo of a place: the sound smeared by fading noise"""
    ir = band(noise(sec) * decay(sec, sec / 5), lo, hi)
    n = len(x) + len(ir)
    y = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(ir, n), n)
    y = np.concatenate([np.zeros(int(pre * SR)), y])
    dry = np.zeros(len(y))
    dry[:len(x)] = unit(x)
    return dry + unit(y) * wet


def shots(name):
    """single shots of a recording with several"""
    x = raw(name)
    a, last, out = np.abs(x), -SR, []
    for i in np.flatnonzero(a > a.max() * .5):
        if i - last > .15 * SR:
            out.append(i)
        last = i if i - last > .15 * SR else last
    return [x[max(0, i - 80):(out + [len(x)])[k + 1] - 200] for k, i in enumerate(out)]


SHEETS = {}


def add(sheet, name, x, level=-14., tail=.03, top=.94):
    """level = dB of the loudest 40 ms"""
    x = fade(unit(trim(x)) * 10 ** (level / 20), .001, tail)
    x = np.tanh(x * 1.15) / 1.15 if np.abs(x).max() > .5 else x
    p = np.abs(x).max()
    SHEETS.setdefault(sheet, []).append((name, x * min(1, top / p)))


# ---------- footsteps: heel and toe of a boot on every floor ----------
def steps():
    boots = ['footstep%02d' % i for i in range(10)]
    for i in range(6):
        boot = speed(raw(boots[i]), .93 + .03 * (i % 3))
        grit = band(noise(.16) * decay(.16, .04) * (rng.random(int(.16 * SR)) > .93), 1800, 9000)
        add('Steps', 'StepHard', mix((boot, 1, 0), (raw('footstep_concrete_00%d' % (i % 5)), .5, 0), (grit, .12, .05)))
        w = [(boot, .7, 0), (speed(raw('footstep_wood_00%d' % (i % 5)), .9), .9, 0)]
        if i % 3 == 2:                                       # one board in three gives way
            w.append((speed(raw('creak3'), .8), .16, .05))
        add('Steps', 'StepWood', mix(*w))
        add('Steps', 'StepSoft', mix((band(raw('footstep_carpet_00%d' % (i % 5)), 60, 5000), 1, 0), (raw('cloth%d' % (1 + i % 4)), .15, 0)))
        crunch = speed(raw('footstep_snow_00%d' % (i % 5)), .9 + .05 * (i % 3))
        leaf = band(cut(raw('leaves-%d' % (1 + i % 5)), .1, .55), 1200, 9000)
        add('Steps', 'StepGround', mix((boot, .35, 0), (crunch, .8, 0), (leaf, .22, .02)))
        clang = band(speed(raw('impactMetal_light_00%d' % (i % 5)), .55), 180, 5000)
        add('Steps', 'StepMetal', mix((boot, .8, 0), (clang, .4, 0)))
        s = raw('splash-%d' % (1, 2, 4, 5, 1, 2)[i])
        add('Steps', 'StepWater', mix((band(speed(s, .9 + .07 * (i % 3)), 120, 8000), 1, 0), (boot, .25, 0)), tail=.1)


# ---------- the player's body ----------
def body():
    out, inn = raw('breath-1'), raw('breath-2')
    more = raw('breath-3')
    b3 = [band(cut(more, a, b), 350, 9000) for a, b in ((.12, .62), (1.32, 1.76), (2.5, 3.1))]
    chest = lambda x, r: mix((band(speed(x, r), 220, 7000), 1, 0), (band(speed(x, r * .8), 150, 1200), .3, 0))
    for x, r in ((out, .82), (out, .74), (b3[0], .9), (b3[2], .85)):
        add('Body', 'Exhale', fade(chest(x, r), .05, .18), -17, .15)
    for x, r in ((inn, .62), (inn, .55), (b3[1], .95), (inn, .68)):
        add('Body', 'Inhale', fade(chest(x, r), .09, .1), -20, .1)
    for g in ('gasp-1', 'gasp-2'):
        add('Body', 'Gasp', band(speed(raw(g), .9), 150, 8000), -16, .1)
    beat = lambda f, s: np.sin(2 * np.pi * np.cumsum(f * (1 + .8 * decay(s, .02))) / SR) * decay(s, .06)
    add('Body', 'Heartbeat', mix((beat(52, .3), 1, 0), (beat(60, .25), .65, .26), (band(noise(.3) * decay(.3, .03), 40, 180), .3, 0)), -12, .1)
    for i in range(3):
        add('Body', 'Cloth', mix((raw('cloth%d' % (i + 1)), 1, 0), (raw('handleSmallLeather'), .3, .06)), -22, .08)
        add('Body', 'Land', mix((raw('impactSoft_heavy_00%d' % i), 1, 0), (raw('footstep0%d' % (i + 5)), .6, 0), (raw('clothBelt'), .35, .03)), -13, .08)
        add('Body', 'Hurt', mix((raw('impactPunch_medium_00%d' % i), 1, 0), (raw('squish-%d' % (i + 1)), .35, .01)), -13, .06)
    add('Body', 'Pills', mix((raw('plastic-3'), .7, 0), (raw('drink-2'), .8, 1.1)), -18, .1)
    add('Body', 'Bandage', mix((raw('paper-3'), .5, 0), (raw('cloth1'), .8, .5), (raw('cloth3'), .8, 1.1), (raw('cloth4'), .6, 1.6)), -19, .1)
    add('Body', 'Mask', mix((raw('handleSmallLeather2'), .8, 0), (raw('metalClick'), .5, .35), (band(speed(inn, .5), 300, 3000), .5, .7)), -19, .1)


# ---------- doors, wardrobes, crates ----------
def doors():
    latch, creaks = raw('metalLatch'), [raw('creak%d' % i) for i in (1, 2, 3)]
    for a, b, c, r in ((0, 1, 2, .62), (1, 2, 0, .55), (2, 0, 1, .66)):        # the hinge gives a little at a time
        s = [band(speed(creaks[k], r * f), 120, 6000) for k, f in ((a, 1), (b, .9), (c, 1.08))]
        drag = band(noise(2.3), 200, 900) * np.sin(np.linspace(0, np.pi, int(2.3 * SR))) ** .5
        add('Doors', 'DoorSlow', room(mix((speed(latch, .8), .35, 0), (s[0], .8, .25), (s[1], .65, 1.0), (s[2], .7, 1.75), (drag, .05, .1)), .5, .12), -21, .2)
    for i in (1, 2):
        hit = speed(raw('impactWood_heavy_00%d' % i), .85)
        add('Doors', 'DoorFast', room(mix((raw('doorOpen_%d' % i), 1, 0), (speed(creaks[i], 1.25), .45, .18), (hit, .9, .42)), .7, .22), -11, .2)
        add('Doors', 'DoorSlam', room(mix((raw('doorClose_%d' % i), 1, 0), (speed(raw('impactWood_heavy_003'), .7), .7, .19)), .9, .25), -10, .25)
    add('Doors', 'DoorShut', mix((speed(creaks[2], .7), .35, 0), (speed(raw('doorClose_4'), .9), .5, .4), (latch, .4, .75)), -21, .1)
    cloth = [raw('cloth%d' % i) for i in (1, 2, 3, 4)]
    for i in range(2):                                       # hands inside a container; the game repeats these while searching
        add('Doors', 'SearchQuiet', band(mix((cloth[i], .8, 0), (raw('paper-%d' % (i + 1)), .35, .6), (cloth[3 - i], .7, 1.1)), 120, 5000), -25, .1)
        add('Doors', 'SearchLoud', mix((raw('impactWood_medium_00%d' % i), .9, 0), (cloth[i], .8, .12), (raw('metalPot%d' % (i + 1)), .6, .45), (raw('dropLeather'), .8, .75), (raw('impactWood_light_00%d' % i), .8, 1.1)), -13, .1)
        add('Doors', 'SearchMetal', mix((raw('impactTin_medium_00%d' % i), .9, 0), (raw('chain-%d' % (i + 2)), .5, .3), (raw('impactMetal_light_00%d' % i), .6, .7), (raw('metalPot3'), .7, 1.05)), -13, .1)
    add('Doors', 'OpenWood', mix((creaks[0], .6, 0), (raw('doorOpen_1'), .8, .1)), -16, .1)
    add('Doors', 'OpenMetal', mix((raw('unlock-3'), .8, 0), (raw('metalLatch'), .8, .5), (speed(raw('impactPlate_light_000'), .6), .5, .6)), -15, .1)
    add('Doors', 'Take', mix((raw('handleSmallLeather'), .8, 0), (raw('cloth2'), .7, .08)), -20, .08)


# ---------- the same body and hands without a mask over the ears and mouth ----------
def fresh():
    """Open and close. Same names with Fresh behind them, in a file of their own, so the sounds with a mask stay as they are."""
    out, inn, more = raw('breath-1'), raw('breath-2'), raw('breath-3')
    for x, k, r in ((out, 1.6, 1.0), (out, 1.9, .94), (cut(more, .12, .62), 1.6, 1.25), (cut(more, 2.5, 3.1), 1.5, 1.2)):
        y = tilt(band(stretch(speed(x, r), k), 260, 15000), -5, 5, 1500)
        add('Fresh', 'ExhaleFresh', fade(airy(y, .22), .04, .2), -18, .16)
    for x, k, r in ((inn, 2.1, 1.0), (inn, 2.4, .94), (cut(more, 1.32, 1.76), 1.4, 1.3), (inn, 1.9, 1.06)):
        y = tilt(band(stretch(speed(x, r), k), 500, 15000), -5, 5, 1800)
        add('Fresh', 'InhaleFresh', fade(airy(y, .28, 5000), .08, .07), -21, .07)
    for g in ('gasp-1', 'gasp-2'):
        add('Fresh', 'GaspFresh', airy(tilt(raw(g), -5, 7, 1200), .12), -16, .1)
    cloth = [raw('cloth%d' % i) for i in (1, 2, 3, 4)]
    clear = lambda x, a=.1: airy(tilt(x, -6, 6, 1100), a, 5000)
    for i in range(2):
        add('Fresh', 'SearchQuietFresh', clear(mix((cloth[i], .8, 0), (raw('paper-%d' % (i + 1)), .5, .6), (cloth[3 - i], .7, 1.1)), .14), -24, .1)
        add('Fresh', 'SearchLoudFresh', clear(mix((raw('impactWood_medium_00%d' % i), .8, 0), (cloth[i], .8, .12), (raw('metalPot%d' % (i + 1)), .7, .45), (raw('dropLeather'), .8, .75), (raw('impactWood_light_00%d' % i), .9, 1.1))), -13, .1)
        add('Fresh', 'SearchMetalFresh', tilt(mix((raw('impactTin_medium_00%d' % i), .9, 0), (raw('chain-%d' % (i + 2)), .5, .3), (raw('impactMetal_light_00%d' % i), .7, .7), (raw('metalPot3'), .7, 1.05)), -5, 2, 900), -13, .1)
    add('Fresh', 'OpenWoodFresh', clear(mix((raw('creak1'), .6, 0), (raw('doorOpen_1'), .8, .1)), .06), -16, .1)
    add('Fresh', 'OpenMetalFresh', tilt(mix((raw('unlock-3'), .8, 0), (raw('metalLatch'), .8, .5), (speed(raw('impactPlate_light_000'), .75), .5, .6)), -5, 2, 900), -15, .1)
    add('Fresh', 'TakeFresh', clear(mix((raw('handleSmallLeather'), .8, 0), (raw('cloth2'), .7, .08))), -19, .08)

# ---------- opening things: one sound per kind of container, heard by everybody near ----------
def opening():
    latch, unlock, tin = raw('metalLatch'), raw('unlock-3'), raw('impactPlate_light_000')
    creaks = [raw('creak%d' % i) for i in (1, 2, 3)]
    clothes = [raw('cloth%d' % i) for i in (1, 2, 3, 4)]
    for i in range(2):
        r = 1 - .06 * i
        lid = band(speed(tin, .5 * r), 90, 5000)
        rounds = [(speed(trim(cut(raw('casing-1'), 0, 1.2)), .9 + .13 * k), .1 + .04 * (k % 2), .95 + .09 * k) for k in range(4)]
        add('Open', 'OpenAmmo', room(mix((speed(latch, 1.1 * r), .8, 0), (speed(latch, .95 * r), .8, .24), (speed(creaks[i], 1.3), .3, .45), (lid, .9, .8), *rounds), .5, .12), -13, .2)
        add('Open', 'OpenCrate', mix((speed(raw('impactWood_medium_00%d' % i), .9), .6, 0), (speed(creaks[2 - i], .8 * r), .7, .12), (speed(raw('impactWood_heavy_002'), .8 * r), .8, .75)), -14, .1)
        ticks = [(raw('metalClick'), .35, .09 * k) for k in range(6)]
        add('Open', 'OpenSafe', room(mix(*ticks, (speed(unlock, .7 * r), .8, .62), (speed(raw('impactMetal_heavy_001'), .75 * r), .9, 1.05), (speed(creaks[1], .45 * r), .5, 1.2)), .6, .14), -14, .25)
        add('Open', 'OpenTin', mix((speed(latch, 1.2 * r), .7, 0), (speed(creaks[i], 1.6), .25, .15), (speed(raw('impactTin_medium_00%d' % i), .9), .7, .4)), -16, .1)
        add('Open', 'OpenCloth', mix((clothes[i], .8, 0), (speed(raw('clothBelt'), 1.1 * r), .7, .25), (raw('handleSmallLeather'), .6, .5), (clothes[3 - i], .6, .7)), -19, .1)
        add('Open', 'OpenCar', room(mix((speed(unlock, .8 * r), .6, 0), (speed(creaks[2], .6 * r), .5, .3), (speed(raw('doorOpen_1'), .7 * r), .9, .3)), .5, .1), -14, .2)
        slide = band(noise(.5), 300, 2500) * np.sin(np.linspace(0, np.pi, int(.5 * SR)))
        add('Open', 'OpenDrawer', mix((slide, .3, 0), (speed(raw('impactWood_light_00%d' % i), .8 * r), .8, .45), (raw('paper-%d' % (i + 1)), .3, .6)), -18, .1)
    add('Open', 'OpenStash', room(mix((speed(latch, .7), .9, 0), (speed(latch, .62), .9, .3), (speed(creaks[0], .55), .6, .55), (speed(raw('impactMetal_heavy_001'), .6), 1, 1.5), (raw('chain-2'), .25, 1.55)), .9, .2), -13, .3)


# ---------- weapons ----------
def guns():
    parts = {k: shots('gunshot-%d' % k) for k in (1, 2, 3, 4)}
    def gun(src, r, boom, body, tail, wet, crack):
        x = speed(cut(src, 0, .5), r)
        low = band(speed(raw('lowFrequency_explosion_001'), 1.3) * decay(1.04 / 1.3, boom)[:len(speed(raw('lowFrequency_explosion_001'), 1.3))], 35, 260)
        snap = band(noise(.02) * decay(.02, .004), 2500, 14000)
        dry = mix((x, 1, 0), (low, body, 0), (snap, crack, 0))
        return room(dry, tail, wet, 120, 2600, .035)
    for i in range(3):
        p = lambda k: parts[k][i % len(parts[k])]
        r = 1 + .03 * (i - 1)
        add('Guns', 'ShotPistol', gun(p(4), 1.05 * r, .06, .5, 1.1, .16, .5), -8, .3)
        add('Guns', 'ShotRifle', gun(p(1), .92 * r, .1, .8, 1.9, .24, .8), -6, .5)
        add('Guns', 'ShotHeavy', gun(p(3), .76 * r, .16, 1.1, 1.8, .26, .4), -6, .5)
        add('Guns', 'Swing', band(speed(raw('whoosh-5'), .55 + .08 * i), 150, 6000), -20, .05)
        add('Guns', 'HitFlesh', mix((raw('impactPunch_heavy_00%d' % i), 1, 0), (raw('squish-%d' % (i + 2)), .6, .01)), -12, .06)
        chips = band(noise(.35) * decay(.35, .09) * (rng.random(int(.35 * SR)) > .985), 1500, 9000)
        add('Guns', 'HitWall', mix((speed(raw('impactMining_00%d' % i), 1.2), 1, 0), (chips, .25, .04)), -15, .06)
        add('Guns', 'Casing', speed(trim(cut(raw('casing-1'), 0, 1.2)), .95 + .07 * i), -28, .2)
    add('Guns', 'MagOut', mix((raw('reload-1'), 1, 0), (raw('handleSmallLeather'), .3, .2)), -17, .08)
    add('Guns', 'MagIn', mix((raw('reload-4'), 1, 0), (raw('metalClick'), .5, .16)), -16, .08)
    add('Guns', 'Rack', cut(raw('reload-2'), .85, 1.38), -15, .08)
    add('Guns', 'Shell', raw('reload-3'), -18, .05)
    add('Guns', 'Dry', cut(raw('lever-1'), 0, .2), -19, .04)
    add('Guns', 'Jam', mix((raw('lever-2'), 1, 0), (raw('metalClick'), .6, .1)), -16, .06)
    add('Guns', 'Draw', mix((raw('clothBelt2'), .8, 0), (raw('metalClick'), .5, .25)), -20, .08)


# ---------- every gun's own shot, and how each muzzle part changes it ----------
# src: (recording, speed). thump: (pitch in Hz, seconds, gain) of the blow in the chest. crack: (gain, lowest Hz, seconds) of the bullet and the
# edge of the blast. tone: low and high in dB. echo: (seconds, gain, highest Hz). act: the moving parts, (recording, speed, gain, start).
# hand: (start, seconds) of a bolt or pump worked by hand, as in ACTIONS of Controllers/Viewmodel.
SLIDE, BOLT, CLACK = 'metalClick', 'lever-2', 'impactMetal_light_001'
OWN = {
    # Pistols and submachine guns: short and dry
    'ServicePistol': dict(src=(4, 1.08), thump=(120, .05, .5), crack=(.55, 2800, .005), tone=(0, 2), echo=(.9, .13, 3200), act=[(SLIDE, 1.15, .22, .05)], level=-9),
    'Revolver': dict(src=(3, 1.02), thump=(88, .09, .9), crack=(.75, 1900, .008), tone=(2, 0), echo=(1.5, .24, 2400), act=[(SLIDE, .7, .1, .16)], level=-7),
    'MachinePistol': dict(src=(4, 1.34), thump=(165, .03, .3), crack=(.7, 3600, .004), tone=(-4, 4), echo=(.45, .09, 4200), act=[(SLIDE, 1.5, .3, .03)], level=-10.5, auto=True),
    'Submachine': dict(src=(2, 1.28), thump=(140, .04, .45), crack=(.4, 2400, .005), tone=(-1, 0), echo=(.5, .1, 3000), act=[(CLACK, 1.5, .3, .03)], level=-10, auto=True),
    # Rifles: a crack in front and a long echo
    'AssaultRifle': dict(src=(1, 1.0), thump=(95, .07, .75), crack=(.9, 2600, .007), tone=(0, 1), echo=(1.0, .17, 2800), act=[(CLACK, 1.2, .2, .04)], level=-7, auto=True),
    'Carbine': dict(src=(1, 1.16), thump=(118, .055, .6), crack=(.6, 2700, .005), tone=(-2, 1), echo=(1.3, .2, 3400), act=[(SLIDE, .95, .25, .06)], level=-7.5),
    'BoltRifle': dict(src=(2, .8), thump=(78, .1, .9), crack=(1.1, 2200, .009), tone=(1, 0), echo=(2.0, .34, 2000), act=[], hand=(.4, .6, 1.0), level=-6.5),
    'MarksmanRifle': dict(src=(1, .86), thump=(84, .09, .8), crack=(1.3, 3000, .008), tone=(-1, 3), echo=(1.9, .28, 3000), act=[(CLACK, 1.0, .18, .06)], level=-6.5),
    'RangerRifle': dict(src=(3, .9), thump=(74, .11, 1.0), crack=(1.0, 2000, .01), tone=(2, 1), echo=(1.9, .3, 2200), act=[(CLACK, .8, .24, .07)], level=-6.5),
    'SniperRifle': dict(src=(2, .64), thump=(62, .14, 1.1), crack=(1.5, 2400, .012), tone=(1, 2), echo=(2.6, .42, 2200), act=[], hand=(.5, .7, .92), level=-6),
    'FiftyCal': dict(src=(1, .56), thump=(44, .24, 1.7), crack=(1.5, 1500, .018), tone=(4, 0), echo=(3.0, .5, 1500), act=[(CLACK, .55, .15, .05)], hand=(.6, .9, .72), level=-5),
    # Big ones
    'HeavySniper': dict(src=(3, .58), thump=(52, .2, 1.5), crack=(1.2, 1900, .014), tone=(3, 1), echo=(2.8, .46, 1800), act=[('impactMetal_heavy_001', 1.1, .14, .05)], hand=(.6, .9, .82), level=-5.5),
    'LightMachineGun': dict(src=(1, .8), thump=(72, .08, 1.1), crack=(.7, 1800, .009), tone=(3, -1), echo=(1.0, .18, 2000), act=[(CLACK, .85, .34, .04), ('chain-2', 1.6, .16, .05)], level=-6.5, auto=True),
    'Shotgun': dict(src=(3, .74), thump=(66, .13, 1.3), crack=(.5, 1200, .02), tone=(3, -2), echo=(1.6, .28, 1800), act=[], hand=(.25, .45, .86), level=-6),
    'DoubleBarrel': dict(src=(4, .6), thump=(56, .17, 1.5), crack=(.7, 900, .028), tone=(4, -1), echo=(2.0, .36, 1700), act=[], level=-5.5),
    'DrumShotgun': dict(src=(2, .7), thump=(80, .09, 1.1), crack=(.5, 1500, .015), tone=(2, 0), echo=(1.1, .2, 2400), act=[('impactMetal_heavy_001', 1.5, .2, .08), ('metalPot1', .8, .1, .1)], level=-6.5),
    # Silenced from the factory
    'Whisper': dict(src=(4, .9), thump=(105, .045, .9), crack=(0, 2500, .005), tone=(0, 0), echo=(.35, .06, 1500), act=[(CLACK, 1.35, .5, .035), (SLIDE, 1.3, .3, .06)], level=-17, auto=True, quiet=(900, .7, .05, 1900)),
}
LONG_GUNS = ('BoltRifle', 'Carbine', 'AssaultRifle', 'LightMachineGun', 'MarksmanRifle', 'RangerRifle', 'SniperRifle')
SNIPERS = ('MarksmanRifle', 'RangerRifle', 'SniperRifle')
FITS = {                                                     # as in Config/Attachments; tests/sound.test.luau compares
    'Suppressor': LONG_GUNS + ('ServicePistol', 'MachinePistol', 'Submachine', 'FiftyCal'),
    'OilCan': ('BoltRifle', 'Carbine', 'AssaultRifle', 'LightMachineGun', 'MarksmanRifle', 'ServicePistol', 'MachinePistol', 'Submachine'),
    'LongSuppressor': SNIPERS + ('FiftyCal',),
    'Brake': LONG_GUNS + ('Shotgun', 'DrumShotgun'),
    'HeavyBrake': SNIPERS,
    'Choke': ('Shotgun', 'DrumShotgun'),
}


def own_shot(g, muzzle, i):
    r = 1 + .025 * (i - 1)
    takes = shots('gunshot-%d' % g['src'][0])
    takes = [x for x in takes if len(x) > .25 * SR]
    x = speed(cut(takes[i % len(takes)], 0, .6), g['src'][1] * r)
    hz, sec, blow = g['thump']
    crack, edge, snap = g['crack']
    size, wet, top = g['echo']
    low, high = g['tone']
    act = [(speed(raw(n), v * r), k, t) for n, v, k, t in g['act']]
    t = np.arange(int(sec * 6 * SR)) / SR
    thump = lambda f, d: np.sin(2 * np.pi * np.cumsum(f * r * (1 + 1.6 * np.exp(-t / .012))) / SR) * np.exp(-t / d)
    burst = lambda lo, d, hi=15000: band(noise(d * 7) * decay(d * 7, d), lo, hi)
    quiet = g.get('quiet')
    if muzzle == 'Suppressor':
        quiet = (1100, .55, .04 + sec * .25, 2300)
    elif muzzle == 'OilCan':
        quiet = (1700, .8, .06 + sec * .3, 3800)
    elif muzzle == 'LongSuppressor':
        quiet = (650, .5, .09 + sec * .3, 1300)
    if quiet:                                                # cutoff of the bang, gain and seconds of the gas, highest Hz of the gas
        cutoff, gas, hiss, gas_top = quiet
        bang = band(x, 50, cutoff) * np.exp(-np.arange(len(x)) / SR / (.05 + sec * .5))
        air = band(noise(hiss * 6) * decay(hiss * 6, hiss), 350, gas_top)
        layers = [(bang, 1, 0), (thump(hz * 1.15, sec * .6), blow * .55, 0), (air, gas, .004)]
        layers += [(a, k * (1.5 if g.get('quiet') is None else 1), s) for a, k, s in act]                   # the moving parts are what is left to hear
        if crack > .8:                                       # a can does nothing about a fast bullet
            layers.append((burst(3500, .003, 9000), .16, 0))
        if muzzle == 'OilCan':                               # thin tin: it rings, and the filter inside rattles
            n = np.arange(int(.35 * SR)) / SR
            ring = sum(a * np.sin(2 * np.pi * f * r * n) * np.exp(-n / d) for f, a, d in ((430 + hz, 1, .05), (1130 + hz, .6, .07), (2210, .35, .04)))
            layers += [(ring, .5, .002), (speed(raw('impactTin_medium_00%d' % (i % 2)), 1.3 * r), .3, .012)]
        y = room(mix(*layers), .25 + size * .2, wet * .35, 120, 1400, .02)
    else:
        layers = [(tilt(x, low, high), 1, 0), (thump(hz, sec), blow, 0)]
        if muzzle == 'Brake':                                # gas thrown sideways: sharp, and a second slap right behind the first
            layers += [(burst(edge * 1.25, snap * 1.3), crack * 1.5 + .3, 0), (burst(600, .022, 7000), 1.1, .016), (tilt(x, -8, 5), .5, .016)]
            size, wet, top = size * 1.1, wet * 1.35, top * 1.4
        elif muzzle == 'HeavyBrake':                         # a wall of air in front of the shooter
            layers += [(burst(edge, snap * 1.8), crack * 1.3, 0), (burst(250, .045, 5000), 1.0, .008), (thump(hz * .72, sec * 1.5), blow * .8, .006)]
            size, wet = size * 1.25, wet * 1.5
        elif muzzle == 'Choke':                              # the shot leaves as one: a hard knock, higher and shorter
            layers = [(tilt(speed(x, 1.14), low - 5, high + 2) * np.exp(-np.arange(len(speed(x, 1.14))) / SR / .12), 1, 0), (thump(hz * 1.5, sec * .6), blow * .7, 0),
                      (band(burst(700, .02), 700, 2600), .7, 0), (burst(edge * 1.8, snap * .6), crack, 0)]
            size, wet = size * .8, wet * .75
        else:
            layers.append((burst(edge, snap), crack, 0))
        y = room(mix(*layers, *act), size, wet, 110, top, .03)
    if 'hand' in g:                                          # bolt or pump: back, then forward; as loud whatever is on the muzzle
        at, sec, v = g['hand']
        rack = cut(raw('reload-2'), .85, 1.38)
        half = len(rack) // 2
        k = .5 if quiet else .2
        y = mix((y, 1, 0), (fade(speed(rack[:half], v)), k, at), (fade(speed(rack[half:], v)), k * 1.1, at + sec * .5))
    return y


def own_guns():
    """One file for the loud ones, one for the silenced ones. 3 takes of every gun as it comes and of everything automatic, 2 of the rest."""
    for gun, g in OWN.items():
        for muzzle in [None] + [m for m in FITS if gun in FITS[m]]:
            hushed = 'quiet' in g or muzzle in ('Suppressor', 'OilCan', 'LongSuppressor')
            level = g['level'] + {'Suppressor': -10, 'OilCan': -7, 'LongSuppressor': -11.5, 'Brake': 1, 'HeavyBrake': 1.5}.get(muzzle, 0)
            for i in range(3 if not muzzle or g.get('auto') else 2):
                add('Hushed' if hushed else 'Shots', 'Shot' + gun + (muzzle or ''), own_shot(g, muzzle, i), level, .1 if hushed else .25, .86)


# ---------- monsters ----------
def monsters():
    deep = lambda n, r, lo=50, hi=5000: band(speed(raw(n), r), lo, hi)
    def clicks(n, gap):                                      # the Blind One feels its way with its tongue
        one = band(speed(raw('twig_snap-1'), 1.5)[:int(.05 * SR)] * decay(.05, .008)[:int(.05 * SR)], 900, 7000)
        t = np.cumsum(gap * rng.uniform(.75, 1.25, n))
        return room(mix(*[(one, rng.uniform(.5, 1), v) for v in t]), .5, .3)
    for i in range(3):
        add('Monsters', 'BlindIdle', clicks(5 + 2 * i, .11), -21, .2)
    for i in (1, 2):
        add('Monsters', 'BlindAlert', room(mix((deep('zombie-%d' % i, .8), 1, 0), (clicks(9, .05), .4, 0)), .9, .2), -12, .2)
        add('Monsters', 'BlindAttack', mix((deep('zombie-%d' % (i + 2), .85, 80, 7000), 1, 0), (deep('hiss-%d' % i, .8, 500), .35, 0)), -11, .1)
        add('Monsters', 'PackIdle', deep('zombie-3', .5 + .07 * i, 50, 1800), -20, .2)
        add('Monsters', 'PackAttack', mix((deep('roar-%d' % (i + 3), .95), 1, 0), (raw('whoosh-2'), .3, 0)), -11, .1)
        add('Monsters', 'BurrowAttack', room(mix((deep('roar-%d' % i, .7), 1, 0), (speed(raw('dig-1'), .7), .7, 0), (raw('ground_slam-%d' % i), .7, 0), (band(raw('lowFrequency_explosion_000'), 30, 300), .8, .05)), .8, .2), -8, .3)
        add('Monsters', 'MonsterDeath', deep(('zombie-1', 'roar-3')[i - 1], .62, 40, 3500), -14, .4)
        add('Monsters', 'MonsterHurt', deep('zombie-%d' % (i + 3), 1.05, 90, 7000), -14, .1)
    for i in (1, 2):
        add('Monsters', 'PackHowl', room(mix((deep('wolf_howl-%d' % i, .82, 120, 6000), 1, 0), (deep('wolf_howl-%d' % i, .8, 120, 5000), .5, .12)), 2.2, .35, 200, 3000), -13, .8)
    pulse = mix(*[(clicks(1, .01), 1 - k * .02, .035 * k) for k in range(24)])   # a burst of clicks that swells into a shriek
    add('Monsters', 'BlindShriek', room(mix((pulse, .8, 0), (deep('scream-1', .8, 300, 8000), .8, .45), (deep('scream-1', .62, 200, 6000), .5, .5)), 1.6, .3, 300, 5000), -10, .4)
    for i in (1, 2):
        add('Monsters', 'PackPounce', mix((deep('roar-%d' % (i + 3), 1.15, 90, 7000), 1, 0), (band(speed(raw('whoosh-4'), 1.1), 150, 7000), .5, .1)), -11, .1)
        blade = band(speed(raw('drawKnife%d' % i), .7), 900, 10000)
        add('Monsters', 'RipperIdle', room(mix((blade, .7, 0), (deep('hiss-%d' % (i + 2), .6, 200, 5000), .5, .35)), .5, .15), -22, .2)
        add('Monsters', 'RipperAttack', mix((speed(raw(('knifeSlice', 'knifeSlice2')[i - 1]), .85), .9, 0), (raw('drawKnife3'), .5, .05), (deep('zombie-%d' % (i + 3), 1.2, 200, 8000), .8, 0)), -11, .1)
    swell = np.linspace(.15, 1, int(1.1 * SR)) ** 2
    rise = band(speed(raw('scream-1'), 1.1), 500, 9000)[:len(swell)]
    add('Monsters', 'RipperSprint', room(mix((rise * swell[:len(rise)], 1, 0), (speed(raw('drawKnife1'), .9), .5, 0), (speed(raw('drawKnife2'), .95), .6, .3), (speed(raw('drawKnife1'), 1.05), .7, .55)), 1.2, .25, 300, 5000), -10, .3)
    pant = [(band(speed(raw(n), r), 120, 4000), g, t) for n, r, g, t in (('breath-1', .6, 1, 0), ('breath-2', .5, .6, .75), ('breath-1', .56, .9, 1.4), ('breath-2', .48, .5, 2.2), ('breath-1', .52, .8, 2.9))]
    add('Monsters', 'RipperTired', mix(*pant), -17, .3)
    rumble = band(noise(3), 28, 130) * (1 + .6 * np.sin(np.linspace(0, 60, 3 * SR))) * np.linspace(.3, 1, 3 * SR)
    add('Monsters', 'BurrowRumble', mix((rumble, 1, 0), (speed(raw('dig-1'), .5), .35, .4), (speed(raw('dig-1'), .42), .4, 1.6)), -13, .3)


# ---------- the world and the signals ----------
def world():
    add('World', 'Rush', room(mix((band(speed(raw('sting-3'), .8), 40, 7000), 1, 0), (raw('lowFrequency_explosion_000'), .8, 0)), 1.5, .2), -13, .8)
    click = band(noise(.012) * decay(.012, .0018), 1200, 9000)
    for r in (1, 1.15, .9):
        add('World', 'Geiger', mix((speed(click, r), 1, 0), (band(noise(.03) * decay(.03, .006), 500, 2500), .25, .001)), -17, .01)
    for i in range(3):
        add('World', 'Bolt', mix((speed(raw('impactMetal_light_00%d' % i), 1.1), 1, 0), (speed(raw('impactMetal_light_00%d' % (i + 1)), 1.25), .45, .22), (speed(raw('impactMetal_light_00%d' % (i + 2)), 1.35), .2, .36)), -18, .1)
    add('World', 'Spark', cut(raw('electric-1'), 0, 1.6), -15, .3)
    far = lambda x, w=.8: room(band(x, 60, 1800), 2.6, w, 120, 1500)
    add('World', 'Far', far(speed(raw('gate-4'), .6)[:int(3 * SR)]), -27, .9)
    add('World', 'Far', far(speed(raw('impactMetal_heavy_001'), .5)), -26, .9)
    add('World', 'Far', far(speed(raw('creak2'), .4)), -28, .9)
    add('World', 'Crow', room(mix((raw('crow-1'), 1, 0), (speed(raw('crow-1'), .95), .8, .8)), 1.8, .3, 300, 4000), -27, .6)
    for i in (1, 3):
        add('World', 'Drip', room(cut(raw('drip-%d' % i), 0, 1.5), 1.6, .3, 300, 5000), -28, .5)


# ---------- somebody is extracting: an old motor siren over a klaxon, in the echo of an empty city ----------
def alarm():
    n = int(2.9 * SR)
    t = np.arange(n) / SR
    f = 300 + 330 * np.clip(np.minimum(t / .9, (2.9 - t) / 1.3), 0, 1) ** .7                # winds up, holds, runs down
    ph = 2 * np.pi * np.cumsum(f * (1 + .004 * np.sin(2 * np.pi * 11 * t))) / SR
    siren = np.tanh(2.2 * (np.sin(ph) + .5 * np.sin(2 * ph + .4) + .35 * np.sin(3 * ph) + .2 * np.sin(5 * ph)))
    buzz = np.sign(np.sin(2 * np.pi * 233 * t)) * (np.sin(2 * np.pi * 2.07 * t) > 0)       # klaxon, on and off
    buzz = np.convolve(buzz, np.ones(60) / 60, 'same')
    horn = mix((band(siren, 220, 3800), 1, 0), (band(buzz, 200, 2600), .42, 0), (band(noise(2.9), 500, 2500), .05, 0))
    add('Alarm', 'Alarm', room(fade(horn, .08, .3), 1.0, .4, 200, 2600, .07), -11, .35)


def wind():
    """loops without a seam: the end is blended into the start"""
    x = band(raw('wind-4'), 60, 6000)
    n = 2 * SR
    t = np.linspace(0, np.pi / 2, n)
    y = x[n // 4:-n // 4]
    y = np.concatenate([y[-n:] * np.cos(t) + y[:n] * np.sin(t), y[n:-n]])
    return y / np.sqrt((y * y).mean()) * 10 ** (-26 / 20)


def save(name, x):
    os.makedirs(OUT, exist_ok=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libvorbis', '-q:a', '6', '-bitexact', os.path.join(OUT, name + '.ogg')], input=x.astype('<f4').tobytes(), check=True)


def main():
    for make in (steps, body, doors, guns, monsters, world):
        make()
    # fresh() and opening() were each made right after world(): both start from the same noise, so the files stay the same to the byte.
    state = rng.bit_generator.state
    fresh()
    rng.bit_generator.state = state
    for make in (opening, alarm, own_guns):                  # new ones go last, or the noise in the older files changes
        make()
    regions = {}
    for sheet, items in SHEETS.items():
        track, t = [], 0.
        for name, x in items:
            track += [np.zeros(int(GAP * SR)), x]
            t += int(GAP * SR) / SR
            s, L = regions.setdefault(name, (sheet, []))
            assert s == sheet
            L.append((t, len(x) / SR))
            t += len(x) / SR
        x = np.concatenate(track + [np.zeros(int(GAP * SR))])
        save('HZ_SFX_' + sheet, x)
        print('%-9s %2d sounds %5.1f s  peak %.2f' % (sheet, len(items), len(x) / SR, np.abs(x).max()))
    x = wind()
    save('HZ_SFX_Wind', x)
    print('Wind      loop %.1f s  peak %.2f' % (len(x) / SR, np.abs(x).max()))
    out = ['--!strict', '-- Written by assets/source/sfx/build.py: where each sound sits in its file, as { start, length } in seconds, one pair per variation.',
           'return table.freeze({']
    for n in sorted(regions):
        s, L = regions[n]
        out.append('\t%s = { sheet = "%s", takes = { %s } },' % (n, s, ', '.join('{ %.3f, %.3f }' % v for v in L)))
    out.append('} :: { [string]: { sheet: string, takes: { { number } } } })')
    open(os.path.join(ROOT, 'src', 'shared', 'Config', 'SfxRegions.luau'), 'w', newline='\n').write('\n'.join(out) + '\n')


if __name__ == '__main__':
    main()
