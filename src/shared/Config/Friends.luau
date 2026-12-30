--!strict
-- Playing with friends: more XP for everybody who has friends in the same server. Never more rubles, loot or items,
-- because what things are worth is what the game is about.
return table.freeze({
	-- by number of friends; the last one also counts for more friends
	Multipliers = table.freeze({ 1.25, 1.5, 1.75, 2 }),
})
