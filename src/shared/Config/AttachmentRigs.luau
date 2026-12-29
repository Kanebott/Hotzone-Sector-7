--!strict
-- Written by assets/source/arsenal/export.py. Where attachments sit on every gun, in studs from the right hand's grip; -Z is towards the muzzle.
export type Mount = { at: Vector3, scale: number?, roll: number? } -- roll: degrees round the barrel
-- `eye`: the line of sight through an optic. `tip`: where shots come out. `beam`: where light comes out. From the part's own origin.
export type Points = { eye: Vector3?, tip: Vector3?, beam: Vector3? }
export type StandIn = { size: Vector3, at: Vector3, color: Color3, round: boolean? }

return table.freeze({
	-- By slot; a name of a part instead of a slot is for that part alone.
	Mounts = {
		AssaultRifle = { Optic = { at = Vector3.new(0, 0.2785, -0.3427) }, Muzzle = { at = Vector3.new(0, 0.1892, -1.9992) }, Foregrip = { at = Vector3.new(0, 0.0678, -1.2495) }, Tactical = { at = Vector3.new(-0.0286, 0.2642, -1.5172) }, Magazine = { at = Vector3.new(0, 0, 0) }, Stock = { at = Vector3.new(0, -0.0928, 1.0353) }, Wrap = { at = Vector3.new(0, 0.1714, -1.2316) } },
		LightMachineGun = { Optic = { at = Vector3.new(0, 0.2785, -0.3427) }, Muzzle = { at = Vector3.new(0, 0.1892, -2.7775) }, Foregrip = { at = Vector3.new(0, 0.05, -1.2495) }, Tactical = { at = Vector3.new(-0.0286, 0.2642, -1.5172) }, Stock = { at = Vector3.new(0, -0.0928, 1.0389) }, Wrap = { at = Vector3.new(0, 0.1606, -1.2316), scale = 1.13 } },
		BoltRifle = { Optic = { at = Vector3.new(0, 0.2178, -0.357) }, Muzzle = { at = Vector3.new(0, 0.1571, -2.5204) }, Tactical = { at = Vector3.new(-0.0464, 0.1285, -1.7493) }, Stock = { at = Vector3.new(0, -0.1321, 1.0888), scale = 0.96 }, Wrap = { at = Vector3.new(0, 0.1142, -1.6065), scale = 0.66 } },
		Carbine = { Optic = { at = Vector3.new(0, 0.2463, -0.4284) }, Muzzle = { at = Vector3.new(0, 0.1642, -2.3383) }, Tactical = { at = Vector3.new(-0.0321, 0.1642, -1.5708) }, Magazine = { at = Vector3.new(0, -0.0286, 0) }, Stock = { at = Vector3.new(0, -0.1428, 1.0389), scale = 0.95 }, Wrap = { at = Vector3.new(0, 0.1553, -1.3209), scale = 0.8 } },
		Shotgun = { Optic = { at = Vector3.new(0, 0.232, -0.3927) }, Muzzle = { at = Vector3.new(0, 0.1785, -2.4633) }, Tactical = { at = Vector3.new(-0.0393, 0.1357, -1.9992) }, Stock = { at = Vector3.new(0, -0.1606, 1.1353), scale = 0.97 } },
		DoubleBarrel = { Stock = { at = Vector3.new(0, -0.1714, 1.1317), scale = 0.99 } },
		ServicePistol = { Muzzle = { at = Vector3.new(0, 0.1214, -0.4927), scale = 0.62 }, Tactical = { at = Vector3.new(0, 0.0321, -0.3856), scale = 0.6, roll = 90 } },
		MachinePistol = { Optic = { at = Vector3.new(0, 0.2285, -0.1785), scale = 0.85 }, Muzzle = { at = Vector3.new(0, 0.1785, -0.8282), scale = 0.7 }, Tactical = { at = Vector3.new(-0.0464, 0.1606, -0.2499), scale = 0.7 } },
		Revolver = { Optic = { at = Vector3.new(0, 0.2213, -0.1428), scale = 0.8 } },
	} :: { [string]: { [string]: Mount } },
	-- Guns that show a longer magazine by pushing a second one of their own this far out.
	Longer = { ServicePistol = Vector3.new(0, -0.0785, 0.0214), MachinePistol = Vector3.new(0, -0.1428, -0.0286) } :: { [string]: Vector3 },
	Points = {
		RedDot = { eye = Vector3.new(0, 0.1285, 0) },
		Scope = { eye = Vector3.new(0, 0.1571, 0) },
		Suppressor = { tip = Vector3.new(0, 0, -0.5998) },
		OilCan = { tip = Vector3.new(0, 0, -0.4213) },
		Brake = { tip = Vector3.new(0, 0, -0.2213) },
		Flashlight = { beam = Vector3.new(-0.0857, 0, -0.1964) },
		Laser = { beam = Vector3.new(-0.0678, 0, -0.1714) },
	} :: { [string]: Points },
	-- Shown until the models are uploaded.
	StandIns = {
		AngledGrip = { size = Vector3.new(0.1071, 0.1961, 0.4641), at = Vector3.new(0, -0.1052, 0.0036), color = Color3.fromRGB(30, 31, 32) },
		Brake = { size = Vector3.new(0.1071, 0.1071, 0.3284), at = Vector3.new(0, 0, -0.0571), color = Color3.fromRGB(46, 48, 49), round = true },
		Flashlight = { size = Vector3.new(0.1535, 0.1285, 0.4234), at = Vector3.new(-0.0732, 0, 0.0168), color = Color3.fromRGB(46, 48, 49), round = true },
		Laser = { size = Vector3.new(0.0964, 0.1, 0.3127), at = Vector3.new(-0.0553, 0, -0.0136), color = Color3.fromRGB(78, 82, 54) },
		LongMagazine = { size = Vector3.new(0.1108, 0.9597, 0.5669), at = Vector3.new(0, -0.3939, -0.719), color = Color3.fromRGB(92, 44, 28) },
		OilCan = { size = Vector3.new(0.2542, 0.2542, 0.5426), at = Vector3.new(0, 0, -0.1499), color = Color3.fromRGB(128, 40, 32), round = true },
		RedDot = { size = Vector3.new(0.2028, 0.2499, 0.2727), at = Vector3.new(-0.0164, 0.125, -0.0004), color = Color3.fromRGB(46, 48, 49), round = true },
		Scope = { size = Vector3.new(0.2035, 0.2856, 1.0624), at = Vector3.new(-0.0196, 0.1428, 0.0436), color = Color3.fromRGB(46, 48, 49), round = true },
		StockPad = { size = Vector3.new(0.1535, 0.457, 0.1016), at = Vector3.new(0, 0, 0.0401), color = Color3.fromRGB(28, 29, 30) },
		Suppressor = { size = Vector3.new(0.1621, 0.1621, 0.7069), at = Vector3.new(0, 0, -0.2463), color = Color3.fromRGB(46, 48, 49), round = true },
		VerticalGrip = { size = Vector3.new(0.1571, 0.3927, 0.2238), at = Vector3.new(-0.0071, -0.2035, 0), color = Color3.fromRGB(30, 31, 32) },
		Wrap = { size = Vector3.new(0.2138, 0.307, 0.3793), at = Vector3.new(0.0005, 0.0178, -0.0067), color = Color3.fromRGB(150, 122, 82) },
	} :: { [string]: StandIn },
})
