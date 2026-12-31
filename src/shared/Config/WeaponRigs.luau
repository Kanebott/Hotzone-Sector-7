--!strict
-- Written by assets/source/weapons/export.py. Points of every weapon in studs from the right hand's grip; -Z is towards the muzzle.
-- Hand weapons stand upright in the fist, their blade looks to -Z.
export type Rig = {
	grip: "Pistol" | "Stock" | "Fist", -- which right hand fits
	muzzle: Vector3,
	sight: Vector3?, -- rear notch
	front: Vector3?, -- tip of the front sight
	eject: Vector3?,
	axis: Vector3?, -- the drum of a revolver turns round this line
	left: ("Support" | "Cup")?, -- which left hand fits
	leftAt: Vector3?,
}

local Rigs: { [string]: Rig } = {
	AssaultRifle = { grip = "Pistol", muzzle = Vector3.new(0, 0.1892, -2.0777), sight = Vector3.new(0, 0.3506, -0.7426), front = Vector3.new(0, 0.352, -1.8314), eject = Vector3.new(0.0643, 0.2071, -0.4213), left = "Support", leftAt = Vector3.new(0, 0.0678, -1.2316) },
	LightMachineGun = { grip = "Pistol", muzzle = Vector3.new(0, 0.1892, -2.7775), sight = Vector3.new(0, 0.3506, -0.7426), front = Vector3.new(0, 0.352, -2.4954), eject = Vector3.new(0.0643, 0.2071, -0.4213), left = "Support", leftAt = Vector3.new(0, 0.0536, -1.2316) },
	BoltRifle = { grip = "Stock", muzzle = Vector3.new(0, 0.1571, -2.5204), sight = Vector3.new(0, 0.2735, -0.9675), front = Vector3.new(0, 0.2727, -2.4205), eject = Vector3.new(0.05, 0.2071, -0.482), left = "Support", leftAt = Vector3.new(0, 0.0036, -1.0353) },
	Carbine = { grip = "Stock", muzzle = Vector3.new(0, 0.1642, -2.3383), sight = Vector3.new(0, 0.3049, -0.8318), front = Vector3.new(0, 0.3034, -2.2348), eject = Vector3.new(0.0571, 0.2071, -0.4998), left = "Support", leftAt = Vector3.new(0, 0.0214, -1.0353) },
	Shotgun = { grip = "Stock", muzzle = Vector3.new(0, 0.1785, -2.4633), sight = Vector3.new(0, 0.2592, -0.1999), front = Vector3.new(0, 0.2606, -2.4062), eject = Vector3.new(0.0714, 0.1714, -0.5355), left = "Support", leftAt = Vector3.new(0, 0, -1.4458) },
	DoubleBarrel = { grip = "Stock", muzzle = Vector3.new(0, 0.1499, -2.5026), sight = Vector3.new(0, 0.2192, -0.3499), front = Vector3.new(0, 0.2178, -2.449), eject = Vector3.new(0, 0.2142, -0.2856), left = "Support", leftAt = Vector3.new(0, -0.0357, -0.8211) },
	ServicePistol = { grip = "Pistol", muzzle = Vector3.new(0, 0.1214, -0.4355), sight = Vector3.new(0, 0.1899, 0.1178), front = Vector3.new(0, 0.1906, -0.3713), eject = Vector3.new(0.0428, 0.1571, -0.1606), left = "Cup", leftAt = Vector3.new(0, 0, 0) },
	Revolver = { grip = "Pistol", muzzle = Vector3.new(0, 0.1785, -0.7354), sight = Vector3.new(0, 0.2428, 0.0107), front = Vector3.new(0, 0.2442, -0.6997), eject = Vector3.new(0.0643, 0.1428, -0.1428), axis = Vector3.new(0, 0.1178, 0), left = "Cup", leftAt = Vector3.new(0, 0, 0) },
	MachinePistol = { grip = "Pistol", muzzle = Vector3.new(0, 0.1785, -0.8282), sight = Vector3.new(0, 0.2749, 0.1035), front = Vector3.new(0, 0.2749, -0.5212), eject = Vector3.new(0.05, 0.2071, -0.3463), left = "Cup", leftAt = Vector3.new(0, 0, 0) },
	Knife = { grip = "Fist", muzzle = Vector3.new(0, 0.814, 0) },
	Crowbar = { grip = "Fist", muzzle = Vector3.new(0, 1.6422, -0.2142) },
	Axe = { grip = "Fist", muzzle = Vector3.new(0, 1.785, -0.2142) },
	MarksmanRifle = { grip = "Pistol", muzzle = Vector3.new(0, 0.1892, -2.8846), sight = Vector3.new(0, 0.3777, -0.7604), front = Vector3.new(0, 0.3806, -2.4597), eject = Vector3.new(0.0643, 0.2071, -0.4641), left = "Support", leftAt = Vector3.new(0, 0.0714, -1.328) },
	SniperRifle = { grip = "Pistol", muzzle = Vector3.new(0, 0.2035, -3.1095), sight = Vector3.new(0, 0.3827, -0.1499), front = Vector3.new(0, 0.382, -1.8921), eject = Vector3.new(0.0678, 0.2142, -0.5212), left = "Support", leftAt = Vector3.new(0, 0.0892, -1.328) },
	HeavySniper = { grip = "Pistol", muzzle = Vector3.new(0, 0.2213, -3.3844), sight = Vector3.new(0, 0.4398, 0.0428), front = Vector3.new(0, 0.4391, -1.6636), eject = Vector3.new(0.0928, 0.2356, -0.5783), left = "Support", leftAt = Vector3.new(0, 0.1178, -1.328) },
}

return table.freeze(Rigs)
