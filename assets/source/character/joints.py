"""The joints of the outfit in the frame of survivor.py: part -> (part it hangs on, name of the joint, place). Order: from the hip outwards."""
TREE = dict(LowerTorso=(None, 'Root', (0, .08, -5.6)), UpperTorso=('LowerTorso', 'Waist', (0, .08, -4.3)), Head=('UpperTorso', 'Neck', (0, .12, -1.2)))
for side, s in (('Right', -1), ('Left', 1)):              # it looks to -y, so its right hand is at -x
    for part, up, joint, x, y, z in (('UpperArm', 'UpperTorso', 'Shoulder', 1.80, .10, -2.05), ('LowerArm', side + 'UpperArm', 'Elbow', 2.40, -.04, -4.28), ('Hand', side + 'LowerArm', 'Wrist', 2.62, -.40, -5.93),
                                     ('UpperLeg', 'LowerTorso', 'Hip', .86, .08, -5.9), ('LowerLeg', side + 'UpperLeg', 'Knee', 1.02, -.02, -8.15), ('Foot', side + 'LowerLeg', 'Ankle', 1.10, .10, -10.1)):
        TREE[side + part] = (up, side + joint, (s * x, y, z))
