-- lune run shots.luau <out.json>, from the project folder: cameras, ride and waiting spots of Config/Travel at the middle of every shot, for look.py
local fs, luau, roblox, serde, process = require("@lune/fs"), require("@lune/luau"), require("@lune/roblox"), require("@lune/serde"), require("@lune/process")
local env = { Vector3 = roblox.Vector3, CFrame = roblox.CFrame, Color3 = roblox.Color3, Enum = roblox.Enum, require = nil }
env.require = function()
	return { seconds = function()
		return 0
	end }
end
local Travel = luau.load(fs.readFile("src/shared/Config/Travel.luau"), { environment = env })()
local function lerp(keys, t)
	local last = keys[1]
	for _, key in keys do
		if key.time >= t then
			local a = if key.time > last.time then (t - last.time) / (key.time - last.time) else 0
			local at = last.offset:Lerp(key.offset, a)
			return { at.X, at.Y, at.Z, last.yaw + (key.yaw - last.yaw) * a, last.pitch + (key.pitch - last.pitch) * a }
		end
		last = key
	end
	return { last.offset.X, last.offset.Y, last.offset.Z, last.yaw, last.pitch }
end
local out = {}
for map, ride in Travel.Maps do
	local entry = { shots = {}, dolls = {}, lamps = {} }
	local function film(way, leaving)
	local t = 0
	for _, shot in way.shots do
		local mid = t + shot.seconds * 0.45
		local eye, look = shot.eye:Lerp(shot.toEye, 0.45), shot.look:Lerp(shot.toLook, 0.45)
		local at = lerp(way.keys, mid)
		if shot.on == "Track" then
			look += roblox.Vector3.new(at[1], at[2], at[3])
		elseif shot.on == "Ride" then
			local by = roblox.Vector3.new(at[1], at[2], at[3])
			eye, look = eye + by, look + by
		end
		table.insert(entry.shots, {
			eye = { eye.X, eye.Y, eye.Z },
			look = { look.X, look.Y, look.Z },
			fov = shot.fov,
			ride = at,
			open = math.clamp((if leaving then way.doors.to - mid else mid - way.doors.from) / (way.doors.to - way.doors.from), 0, 1),
		})
		t += shot.seconds
	end
	end
	film(ride.leave, true)
	film(ride.arrive, false)
	for _, spot in ride.spots do
		local face = math.deg(math.atan2(spot.X, spot.Z)) -- towards the ride
		table.insert(entry.dolls, { spot.X, spot.Y, spot.Z, face })
	end
	for _, lamp in ride.lamps do
		table.insert(entry.lamps, { lamp.at.X, lamp.at.Y, lamp.at.Z, lamp.ride, lamp.color.R, lamp.color.G, lamp.color.B, lamp.range, lamp.brightness })
	end
	out[map] = entry
end
fs.writeFile(process.args[1], serde.encode("json", out))
