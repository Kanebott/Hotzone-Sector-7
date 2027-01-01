-- Skipping a cutscene: only when everybody who travels together has voted.
local process = require("@lune/process")
local Check = require("./check")
local World = require("./world")

World.mount(process.args[1])
World.flat = true
local run = World.startServer()
local server = World.game:GetService("ServerScriptService").Server
local CutsceneService = run(server.Systems.CutsceneService)
World.advance(1)

local function join()
	local player = World.join()
	World.enter(player)
	World.advance(1.5)
	World.request(player, "ClientReady")
	return player
end
local a, b, c = join(), join(), join()
local function kind(player)
	return player.received.Cutscene and player.received.Cutscene.kind
end
local function vote(player)
	World.request(player, "SkipCutscene")
	World.advance(0.2)
end
-- Starts the flyover of the hospital (6 s); the returned table says whether the server has moved on.
local function show(players, crew)
	local state = { over = false }
	World.spawn(function()
		CutsceneService.map(players, "Hospital", crew)
		state.over = true
	end)
	World.advance(0.2)
	return state
end

-- Leaving together
local state = show({ a, b, c })
Check.equal(kind(a), "Votes", "everybody hears how many votes there are")
Check.equal(a.received.Cutscene.needed, 3, "three have to agree")
vote(a)
vote(a)
vote(b)
Check.equal(c.received.Cutscene.votes, 2, "two of three, and nobody counts twice")
Check.that(not state.over, "two are not enough")
vote(c)
Check.equal(kind(a), "Skip", "the last vote skips it")
Check.equal(kind(c), "Skip", "for everybody")
Check.that(state.over, "and the server goes on at once")

-- Nobody votes: it runs to its end
state = show({ a, b })
World.advance(5)
Check.that(not state.over, "still playing")
World.advance(1.5)
Check.that(state.over, "over by itself")

-- Alone it skips at once
state = show({ a })
vote(a)
Check.that(state.over, "one vote is everybody")

-- Arriving one by one on a run server
local crew = { key = "first", ids = { a.UserId, b.UserId } }
local first = show({ a }, crew)
vote(a)
Check.that(not first.over, "the one who is still on the way has a say")
local second = show({ b }, crew)
Check.equal(b.received.Cutscene.votes, 1, "and sees the vote that is in")
vote(b)
Check.that(first.over and second.over, "then both go on")

-- One has seen it all before the other arrives
crew = { key = "second", ids = { a.UserId, b.UserId } }
first = show({ a }, crew)
World.advance(7)
second = show({ b }, crew)
vote(b)
Check.that(second.over, "who has seen it counts no more")

-- One leaves the game
state = show({ a, b, c })
vote(a)
vote(b)
World.leave(c)
World.advance(0.2)
Check.that(state.over, "who left is not waited for")

Check.finish("skipvote")
