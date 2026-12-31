"""Writes src/client/Models/MutantRigs.luau from the sculpts: blender -b --factory-startup --python rigs.py
Joints, points that touch the ground, eyes, and a rough body of rounded pieces for when the real model is missing."""
import importlib
import math
import os
import sys
import traceback
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
import skin
from sculpt import Ball

MAP = np.array([[1., 0, 0], [0, 0, 1.], [0, -1., 0]])
PIECES = 34
# touch: points of the body that may stand on the ground (sculpt axes); stride: studs per full step cycle
MORE = dict(
    BlindOne=dict(stride=dict(Walk=4.2, Run=9.), touch=[('footR', (.52, .4, 0)), ('footL', (-.52, .4, 0)), ('footR', (.48, -.3, 0)), ('footL', (-.48, -.3, 0)), ('handR', (1.37, 1.1, .1)), ('handL', (-1.37, 1.1, .1))]),
    Burrower=dict(stride=dict(Walk=5., Run=5.), touch=[('clawR', (2.3, 2.4, .1)), ('clawL', (-2.3, 2.4, .1)), ('footR', (1.24, -1.1, 0)), ('footL', (-1.24, -1.1, 0))]),
    PackHunter=dict(stride=dict(Walk=4.6, Run=9.5), touch=[('frontPawR', (.46, 1., 0)), ('frontPawL', (-.46, 1., 0)), ('hindPawR', (.46, -1.05, 0)), ('hindPawL', (-.46, -1.05, 0))]),
    Ripper=dict(stride=dict(Walk=4.6, Run=9., Sprint=13.), touch=[('toeR', (.56, -.4, 0)), ('toeL', (-.56, -.4, 0)), ('bladeR', (1.1, 1.72, .02)), ('bladeL', (-1.1, 1.72, .02))]),
    StillOne=dict(stride=dict(Walk=3., Run=7.), touch=[('footR', (.35, .36, 0)), ('footL', (-.35, .36, 0)), ('footR', (.33, -.14, 0)), ('footL', (-.33, -.14, 0))]),
    # it flies: only its body lies down in the end, so the ground is a point below it
    Moth=dict(stride=dict(Walk=4., Run=6.), touch=[('hips', (0, -.1, 0))]),
    Snatcher=dict(stride=dict(Walk=2.8, Run=6., Flee=6.), touch=[('footR', (.42, .58, 0)), ('footL', (-.42, .58, 0)), ('footR', (.40, -.2, 0)), ('footL', (-.40, -.2, 0))]),
    Crier=dict(stride=dict(Walk=3., Run=6.2, Flee=6.2), touch=[('footR', (.27, .38, 0)), ('footL', (-.27, .38, 0)), ('footR', (.25, -.13, 0)), ('footL', (-.25, -.13, 0)), ('shinR', (.25, .20, 1.40)), ('shinL', (-.25, .20, 1.40))]),
    Brute=dict(stride=dict(Walk=5.4, Run=8.5), touch=[('footR', (.84, .85, 0)), ('footL', (-.84, .85, 0)), ('footR', (.80, -.33, 0)), ('footL', (-.80, -.33, 0)), ('handR', (2.1, .9, .68)), ('handL', (-2.05, .9, .95)), ('hips', (0, -.4, 2.6))]))


def num(v):
    s = '%.2f' % (v + 0.)
    s = s.rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


def v3(v):
    return 'v(%s)' % ', '.join(num(x) for x in v)


def row(v):
    return ' '.join(num(x) for x in v)


def angles(R):
    """CFrame.Angles(x, y, z) = Rx Ry Rz, in degrees"""
    y = math.asin(max(-1, min(1, R[0, 2])))
    if abs(R[0, 2]) > .9999:
        return math.degrees(math.atan2(R[2, 1], R[1, 1])), math.degrees(y), 0.
    return math.degrees(math.atan2(-R[1, 2], R[2, 2])), math.degrees(y), math.degrees(math.atan2(-R[0, 1], R[0, 0]))


def colour(C, paint):
    key = dict(claw='claw', dark='dark', bone='bone', plate='plate', hide='hide', fur='fur', cloth='cloth', flesh='flesh', skin='skin').get(paint, 'skin')
    h = C[key]
    return '%d %d %d' % tuple(int(int(h[i:i + 2], 16) * .82) for i in (0, 2, 4))


def rig(kind):
    M = importlib.import_module(kind.lower())
    S = M.make()
    at = {b[0]: b[2] for b in S.bones}
    out = ['local function %s(): Rig' % (kind[0].lower() + kind[1:]), '\treturn {', '\t\tbones = {']
    for n, p, a in S.bones:
        out.append('\t\t\tbone("%s", %s, %s),' % (n, '"%s"' % p if p else 'nil', v3(MAP @ (a - (at[p] if p else 0)))))
    out += ['\t\t},', '\t\ttouch = {']
    for n, p in MORE[kind]['touch']:
        out.append('\t\t\t{ bone = "%s", at = %s },' % (n, v3(MAP @ (np.array(p) - at[n]))))
    out += ['\t\t},', '\t\teyes = {']
    for q in S.shapes:
        if q['paint'] == 'eye':
            out.append('\t\t\t{ bone = "%s", at = %s, size = %s },' % (q['bone'], v3(MAP @ (q['shape'].c - at[q['bone']])), num(q['shape'].r[0] * 2.1)))
    out += ['\t\t},', '\t\tstride = { %s },' % ', '.join('%s = %s' % (k, num(v)) for k, v in MORE[kind]['stride'].items()), '\t\tpieces = pieces([[']
    L = []
    for q in S.shapes:
        if q['cut'] or q['paint'] in ('eye', 'rope', 'tongue'):
            continue
        s = q['shape']
        if isinstance(s, Ball):
            c, size, R = s.c, 2 * s.r, s.R
        else:
            r, l = (s.ra + s.rb) / 2, np.linalg.norm(s.b - s.a)
            z = s.axis
            x = np.cross(z, (0, 0, 1.) if abs(z[2]) < .9 else (0, 1., 0))
            x /= np.linalg.norm(x)
            c, size, R = (s.a + s.b) / 2, np.array([2.1 * r, 2.1 * r, l + 1.6 * r]), np.stack([x, np.cross(z, x), z], 1)
        L.append((np.prod(size), q, c, size, R))
    for q in S.spikes:
        a, b = q['pts'][0], q['pts'][-1]
        l = np.linalg.norm(b - a)
        if q['r'] < .06:
            continue
        z = (b - a) / l
        x = np.cross(z, (0, 0, 1.) if abs(z[2]) < .9 else (0, 1., 0))
        x /= np.linalg.norm(x)
        L.append((9 * q['r'] ** 2 * l, q, (a + b) / 2, np.array([2 * q['r'], 2 * q['r'], l]), np.stack([x, np.cross(z, x), z], 1)))
    for _, q, c, size, R in sorted(L, key=lambda k: -k[0])[:PIECES]:
        # the piece's own axes: sculpt (x, y, z) -> game (x, z, -y)
        G = MAP @ R @ MAP.T
        out.append(' '.join([q['bone'], row(np.abs(MAP @ size)), row(MAP @ (c - at[q['bone']])), ' '.join('%d' % round(a) for a in angles(G)), colour(M.COLOURS, q['paint'])]))
    out += [']]),', '\t}', 'end', '']
    return out


HEAD = '''--!strict
-- Written by assets/source/mutants/rigs.py from the sculpts, do not edit by hand.
-- Bones carry no rotation at rest: X tilts up or swings a limb forward, Y turns, Z rolls. Sizes in studs, Z- is forward, Y 0 the ground.
-- `pieces` is a rough body that is only drawn while the real model (ReplicatedStorage.Mutants) is missing.
local v = Vector3.new

export type Bone = { parent: string?, at: Vector3 }
export type Piece = { bone: string, size: Vector3, at: Vector3, turn: Vector3, color: Color3 }
export type Rig = {
	bones: { { name: string, bone: Bone } },
	touch: { { bone: string, at: Vector3 } }, -- points that stand on the ground
	eyes: { { bone: string, at: Vector3, size: number } },
	stride: { [string]: number }, -- studs per full cycle of steps
	pieces: { Piece },
}

local function bone(name: string, parent: string?, at: Vector3)
	return { name = name, bone = { parent = parent, at = at } }
end

-- One line per piece: bone, size, place, turn in degrees, colour. As text, because the type checker gives up on this many tables.
local function pieces(text: string): { Piece }
	local result: { Piece } = {}
	for line in text:gmatch("[^\\n]+") do
		local n: { number } = {}
		local words = line:split(" ")
		for index = 2, 13 do
			n[index - 1] = tonumber(words[index]) or 0
		end
		table.insert(result, {
			bone = words[1],
			size = v(n[1], n[2], n[3]),
			at = v(n[4], n[5], n[6]),
			turn = v(n[7], n[8], n[9]),
			color = Color3.fromRGB(n[10], n[11], n[12]),
		})
	end
	return result
end
'''
try:
    kinds = list(MORE)
    out = HEAD.split('\n')
    for k in kinds:
        out += rig(k)
    out += ['local Rigs: { [string]: Rig } =', '\t{ %s }' % ', '.join('%s = %s()' % (k, k[0].lower() + k[1:]) for k in kinds), 'return Rigs', '']
    path = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'src', 'client', 'Models', 'MutantRigs.luau'))
    open(path, 'w', encoding='utf8', newline='\n').write('\n'.join(out))
    print('wrote', path)
except Exception:
    traceback.print_exc()
    os._exit(1)
