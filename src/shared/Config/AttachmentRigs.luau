--!strict
-- Written by assets/source/arsenal/export.py. Where attachments sit on every gun, in studs from the right hand's grip; -Z is towards the muzzle.
export type Mount = { at: Vector3, scale: number?, roll: number? } -- roll: degrees round the barrel
-- `eye`: the line of sight through an optic. `tip`: where shots come out. `beam`: where light comes out. From the part's own origin.
export type Points = { eye: Vector3?, tip: Vector3?, beam: Vector3? }
export type StandIn = { size: Vector3, at: Vector3, color: Color3, round: boolean? }

return table.freeze({
	-- By slot; a name of a part instead of a slot is for that part alone.
	Mounts = {
		AssaultRifle = { Optic = { at = Vector3.new(0, 0.2785, -0.3427) }, Muzzle = { at = Vector3.new(0, 0.1892, -1.9992) }, Foregrip = { at = Vector3.new(0, 0.0678, -1.2495) }, Tactical = { at = Vector3.new(-0.0286, 0.2642, -1.5172) }, Magazine = { at = Vector3.new(0, 0, 0) }, Stock = { at = Vector3.new(0, -0.0928, 1.0353) }, Wrap = { at = Vector3.new(0, 0.1714, -1.2316) }, Bipod = { at = Vector3.new(0, 0.1428, -1.6779) }, DrumMagazine = { at = Vector3.new(0, 0.0857, -0.5426) }, CheekRest = { at = Vector3.new(0, 0.1285, 0.614) } },
		LightMachineGun = { Optic = { at = Vector3.new(0, 0.2785, -0.3427) }, Muzzle = { at = Vector3.new(0, 0.1892, -2.7775) }, Foregrip = { at = Vector3.new(0, 0.05, -1.2495) }, Tactical = { at = Vector3.new(-0.0286, 0.2642, -1.5172) }, Stock = { at = Vector3.new(0, -0.0928, 1.0389) }, Wrap = { at = Vector3.new(0, 0.1606, -1.2316), scale = 1.13 }, CheekRest = { at = Vector3.new(0, 0.1482, 0.6355) } },
		BoltRifle = { Optic = { at = Vector3.new(0, 0.2178, -0.357) }, Muzzle = { at = Vector3.new(0, 0.1571, -2.5204) }, Tactical = { at = Vector3.new(-0.0464, 0.1285, -1.7493) }, Stock = { at = Vector3.new(0, -0.1321, 1.0888), scale = 0.96 }, Wrap = { at = Vector3.new(0, 0.1142, -1.6065), scale = 0.66 }, Bipod = { at = Vector3.new(0, 0.0607, -1.785) }, CheekRest = { at = Vector3.new(0, 0.0821, 0.6355) } },
		Carbine = { Optic = { at = Vector3.new(0, 0.2463, -0.4284) }, Muzzle = { at = Vector3.new(0, 0.1642, -2.3383) }, Tactical = { at = Vector3.new(-0.0321, 0.1642, -1.5708) }, Magazine = { at = Vector3.new(0, -0.0286, 0) }, Stock = { at = Vector3.new(0, -0.1428, 1.0389), scale = 0.95 }, Wrap = { at = Vector3.new(0, 0.1553, -1.3209), scale = 0.8 }, Bipod = { at = Vector3.new(0, 0.0553, -1.6779) }, CheekRest = { at = Vector3.new(0, 0.0678, 0.6355) } },
		Shotgun = { Optic = { at = Vector3.new(0, 0.232, -0.3927) }, Muzzle = { at = Vector3.new(0, 0.1785, -2.4633) }, Tactical = { at = Vector3.new(-0.0393, 0.1357, -1.9992) }, Stock = { at = Vector3.new(0, -0.1606, 1.1353), scale = 0.97 }, CheekRest = { at = Vector3.new(0, 0.0768, 0.6426) }, Choke = { at = Vector3.new(0, 0.1785, -2.4633) } },
		DoubleBarrel = { Stock = { at = Vector3.new(0, -0.1714, 1.1317), scale = 0.99 }, CheekRest = { at = Vector3.new(0, 0.0643, 0.6355) } },
		ServicePistol = { Muzzle = { at = Vector3.new(0, 0.1214, -0.4927), scale = 0.62 }, Tactical = { at = Vector3.new(0, 0.0321, -0.3856), scale = 0.6, roll = 90 } },
		MachinePistol = { Optic = { at = Vector3.new(0, 0.2285, -0.1785), scale = 0.85 }, Muzzle = { at = Vector3.new(0, 0.1785, -0.8282), scale = 0.7 }, Tactical = { at = Vector3.new(-0.0464, 0.1606, -0.2499), scale = 0.7 } },
		Revolver = { Optic = { at = Vector3.new(0, 0.2213, -0.1428), scale = 0.8 } },
		Submachine = { Optic = { at = Vector3.new(0, 0.2428, -0.3356) }, Muzzle = { at = Vector3.new(0, 0.1214, -1.096), scale = 0.9 }, VerticalGrip = { at = Vector3.new(0, -0.0036, -0.7318), scale = 0.8 }, Tactical = { at = Vector3.new(-0.0607, 0.1285, -0.6997), scale = 0.8 }, DrumMagazine = { at = Vector3.new(0, -0.1571, -0.5141), scale = 0.86 }, Stock = { at = Vector3.new(0, -0.0286, 0.839), scale = 0.9 } },
		Whisper = { Optic = { at = Vector3.new(0, 0.2892, -0.3284) }, Foregrip = { at = Vector3.new(0, 0.0643, -0.9639) }, Tactical = { at = Vector3.new(-0.0821, 0.1642, -1.0353), scale = 0.9 }, DrumMagazine = { at = Vector3.new(0, 0.0857, -0.5034) }, Stock = { at = Vector3.new(0, -0.0536, 0.9353), scale = 0.97 } },
		MarksmanRifle = { Optic = { at = Vector3.new(0, 0.2713, -0.4284) }, Muzzle = { at = Vector3.new(0, 0.1856, -2.9988) }, Bipod = { at = Vector3.new(0, 0.0892, -1.7779) }, Tactical = { at = Vector3.new(-0.0643, 0.1785, -1.6065), scale = 0.9 }, Stock = { at = Vector3.new(0, -0.1, 1.0781) }, Wrap = { at = Vector3.new(0, 0.1714, -1.3566), scale = 0.92 }, CheekRest = { at = Vector3.new(0, 0.1285, 0.614) } },
		RangerRifle = { Optic = { at = Vector3.new(0, 0.3106, -0.3891) }, Muzzle = { at = Vector3.new(0, 0.1892, -2.7418) }, HeavyBrake = { at = Vector3.new(0, 0.1892, -2.7775) }, Foregrip = { at = Vector3.new(0, 0.075, -1.428) }, Bipod = { at = Vector3.new(0, 0.1, -1.8028) }, Tactical = { at = Vector3.new(-0.0714, 0.1714, -1.6779) }, Stock = { at = Vector3.new(0, -0.0964, 1.0639) }, Wrap = { at = Vector3.new(0, 0.1821, -1.6244), scale = 0.96 }, CheekRest = { at = Vector3.new(0, 0.2071, 0.664) } },
		SniperRifle = { Optic = { at = Vector3.new(0, 0.307, -0.4284) }, Muzzle = { at = Vector3.new(0, 0.2035, -2.9488) }, HeavyBrake = { at = Vector3.new(0, 0.2035, -2.9917) }, Foregrip = { at = Vector3.new(0, 0.0892, -1.428) }, Bipod = { at = Vector3.new(0, 0.0892, -1.8421) }, Tactical = { at = Vector3.new(-0.0785, 0.2071, -1.7136) }, Stock = { at = Vector3.new(0, -0.0357, 1.0924), scale = 1.02 }, Wrap = { at = Vector3.new(0, 0.1856, -1.5708) }, CheekRest = { at = Vector3.new(0, 0.2785, 0.6283) } },
		FiftyCal = { Optic = { at = Vector3.new(0, 0.3641, -0.4284) }, Muzzle = { at = Vector3.new(0, 0.2213, -3.263), scale = 1.7 }, Suppressor = { at = Vector3.new(0, 0.2213, -3.2844), scale = 1.9 }, OilCan = { at = Vector3.new(0, 0.2213, -3.263), scale = 1.3 }, Foregrip = { at = Vector3.new(0, 0.1178, -1.428) }, Tactical = { at = Vector3.new(-0.0821, 0.2213, -1.6779) }, Stock = { at = Vector3.new(0, 0.0536, 1.1138), scale = 1.12 }, Wrap = { at = Vector3.new(0, 0.232, -1.4137), scale = 1.06 }, CheekRest = { at = Vector3.new(0, 0.3606, 0.5712) } },
		DrumShotgun = { Optic = { at = Vector3.new(0, 0.4177, -0.6069) }, Muzzle = { at = Vector3.new(0, 0.1642, -2.0777) }, VerticalGrip = { at = Vector3.new(0, -0.0428, -1.2067) }, Tactical = { at = Vector3.new(-0.0821, 0.1571, -1.3566) }, Stock = { at = Vector3.new(0, -0.0357, 1.046) } },
		HeavySniper = { Optic = { at = Vector3.new(0, 0.3213, -0.2499) }, Tactical = { at = Vector3.new(-0.0821, 0.1428, -1.071) }, Stock = { at = Vector3.new(0, 0.0071, 1.0389), scale = 1.1 } },
	} :: { [string]: { [string]: Mount } },
	-- Guns that show a longer magazine by pushing a second one of their own this far out.
	Longer = { ServicePistol = Vector3.new(0, -0.0785, 0.0214), MachinePistol = Vector3.new(0, -0.1428, -0.0286), Submachine = Vector3.new(0, -0.1785, -0.0157), Whisper = Vector3.new(0, -0.1214, -0.025), MarksmanRifle = Vector3.new(0, -0.1071, -0.0143), HeavySniper = Vector3.new(0, -0.1428, 0.0057), RangerRifle = Vector3.new(0, -0.0928, -0.0071), SniperRifle = Vector3.new(0, -0.0928, -0.0071), FiftyCal = Vector3.new(0, -0.1142, -0.0071) } :: { [string]: Vector3 },
	Points = {
		RedDot = { eye = Vector3.new(0, 0.1285, 0) },
		Scope = { eye = Vector3.new(0, 0.1571, 0) },
		HoloSight = { eye = Vector3.new(0, 0.1428, 0) },
		Choke = { tip = Vector3.new(0, 0, -0.3142) },
		Suppressor = { tip = Vector3.new(0, 0, -0.5998) },
		OilCan = { tip = Vector3.new(0, 0, -0.4213) },
		Brake = { tip = Vector3.new(0, 0, -0.2213) },
		ScopeShort = { eye = Vector3.new(0, 0.1571, 0) },
		ScopeVariable = { eye = Vector3.new(0, 0.1642, 0) },
		ScopeLong = { eye = Vector3.new(0, 0.1892, 0) },
		LongSuppressor = { tip = Vector3.new(0, 0, -0.7497) },
		HeavyBrake = { tip = Vector3.new(0, 0, -0.2785) },
		Flashlight = { beam = Vector3.new(-0.0857, 0, -0.1964) },
		Laser = { beam = Vector3.new(-0.0678, 0, -0.1714) },
	} :: { [string]: Points },
	-- Shown until the models are uploaded.
	StandIns = {
		ScopeShort = { size = Vector3.new(0.2142, 0.3106, 0.8475), at = Vector3.new(0.0071, 0.1374, 0.0146), color = Color3.fromRGB(46, 48, 49), round = true },
		ScopeVariable = { size = Vector3.new(0.1996, 0.2892, 1.2167), at = Vector3.new(0.0073, 0.1267, 0.0264), color = Color3.fromRGB(46, 48, 49), round = true },
		ScopeLong = { size = Vector3.new(0.2713, 0.3748, 1.4951), at = Vector3.new(0.0178, 0.1696, -0.0878), color = Color3.fromRGB(138, 116, 88), round = true },
		LongSuppressor = { size = Vector3.new(0.1956, 0.2049, 0.8711), at = Vector3.new(0, 0.0046, -0.3142), color = Color3.fromRGB(50, 51, 48), round = true },
		HeavyBrake = { size = Vector3.new(0.1781, 0.1285, 0.4355), at = Vector3.new(0, 0, -0.0607), color = Color3.fromRGB(120, 118, 114) },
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
		Bipod = { size = Vector3.new(0.6328, 0.64, 0.1746), at = Vector3.new(0, -0.3236, -0.0016), color = Color3.fromRGB(46, 48, 49) },
		CheekRest = { size = Vector3.new(0.2121, 0.2071, 0.4284), at = Vector3.new(-0.0064, -0.0178, 0.0071), color = Color3.fromRGB(96, 60, 38) },
		Choke = { size = Vector3.new(0.1471, 0.1471, 0.4355), at = Vector3.new(0, 0, -0.0964), color = Color3.fromRGB(46, 48, 49), round = true },
		DrumMagazine = { size = Vector3.new(0.3213, 0.5783, 0.457), at = Vector3.new(0, -0.2892, -0.0214), color = Color3.fromRGB(46, 48, 49) },
		HoloSight = { size = Vector3.new(0.1906, 0.2335, 0.2856), at = Vector3.new(-0.0096, 0.1167, 0), color = Color3.fromRGB(46, 48, 49) },
	} :: { [string]: StandIn },
})
