#!/bin/sh
# builds every piece, four at a time: PY=<python with bpy> sh lib_all.sh <folder>
cd "$(dirname "$0")"
run() { $PY -W ignore lib.py "$OUT" "$@" > "$OUT/log_$1" 2>&1; }
OUT=$1; mkdir -p "$OUT"
run magpie Scale Till &
run anvil Ledger Small Lantern Hubcap Clock &
run VestHeavy VestLight MaskT1 MaskT2 MaskT3 Helmet Headset Balaclava Medkit DoctorsKit Bandage Ammo MRE RadAway Filter ScrapMetal Toolset &
run Can OldBanknotes SilverWatch SealedDossier GoldIcon Cloth BackpackSmall BackpackT1 BackpackT2 BackpackT3 EmberCore SparkShard IronHeart AssaultRifle BoltRifle Carbine DoubleBarrel LightMachineGun MachinePistol Revolver ServicePistol Shotgun &
wait
