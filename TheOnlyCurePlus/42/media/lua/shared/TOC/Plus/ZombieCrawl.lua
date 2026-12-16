-- TOC+ 3.3.11 (Workshop, Aimcore): un jugador sin pierna que muere y se levanta como zombi caminaba como si la tuviera.
-- El zombi hereda la ropa del cadáver, así que el muñón dice qué le falta: sin una pierna y sin prótesis se arrastra.
-- El juego ya lo soporta: IsoDeadBody:setCrawling(true) hace que se levante arrastrándose (se guarda y viaja por red).
--  - un jugador: OnDeadBodySpawn, al crearse el cadáver;
--  - servidor: ese evento no se lanza allí; se busca el cadáver junto a donde murió el jugador;
--  - cada minuto del juego se repasan los zombis de jugador que anden de pie (muertos antes de esta versión).
-- Usa la opción de sandbox "Los zombis que pierden una pierna se vuelven rastreros".
local StaticData = require("TOC/StaticData")
local CommandsData = require("TOC/CommandsData")
------------------

local ZombieCrawl = {}

local function enabled()
    local v = SandboxVars.TOC and SandboxVars.TOC.ZombieCrawlerOnLegHit
    return v ~= false
end

---¿Le falta una pierna y no lleva prótesis en ese lado? Sólo mira lo que lleva puesto.
---@param body IsoDeadBody|IsoZombie|IsoPlayer
---@return boolean
function ZombieCrawl.IsLegless(body)
    local worn = body and body:getWornItems()
    if not worn then return false end
    local stump, prost = {}, {}
    local base = StaticData.AMPUTATION_CLOTHING_ITEM_BASE
    for i = 0, worn:size() - 1 do
        local it = worn:get(i):getItem()
        if it then
            local ft = it:getFullType()
            if string.sub(ft, 1, #base) == base then
                local limb = string.sub(ft, #base + 1)
                if StaticData.IsLegLimb(limb) then stump[string.sub(limb, -1)] = true end
            else
                local bl = it:getBodyLocation()
                local side = bl and string.match(string.lower(bl:toString()), "toc:legprost_(%a)")
                if side then prost[string.upper(side)] = true end
            end
        end
    end
    return (stump.L == true and not prost.L) or (stump.R == true and not prost.R)
end

---Pone a un zombi a arrastrarse, sin que pueda volver a ponerse de pie.
---@param zombie IsoZombie
function ZombieCrawl.Make(zombie)
    if not zombie:isCrawling() then zombie:toggleCrawling() end
    -- sin esto shouldGetUpFromCrawl() lo levanta en cuanto hay sitio
    zombie:setCanWalk(false)
end

---@param body IsoDeadBody
function ZombieCrawl.OnBody(body)
    if not enabled() or not body or not instanceof(body, "IsoDeadBody") then return end
    if body:isAnimal() or body:isZombie() or body:isCrawling() then return end
    if ZombieCrawl.IsLegless(body) then body:setCrawling(true) end
end

---Zombis de jugador que caminan sin pierna
function ZombieCrawl.CheckReanimated()
    if not enabled() then return end
    local cell = getCell()
    local list = cell and cell:getZombieList()
    if not list then return end
    for i = 0, list:size() - 1 do
        local z = list:get(i)
        if z and z:isReanimatedPlayer() and not z:isDead() and (not z:isCrawling() or z:isCanWalk()) and ZombieCrawl.IsLegless(z) then
            ZombieCrawl.Make(z)
            if isServer() then
                sendServerCommand(CommandsData.modules.TOC_RELAY, CommandsData.client.Relay.ReceiveZombieCrawler, {zombieID = z:getOnlineID()})
            end
        end
    end
end

if isClient() then return ZombieCrawl end            -- en MP cadáveres y zombis los lleva el servidor

Events.EveryOneMinute.Add(function()
    local ok, err = pcall(ZombieCrawl.CheckReanimated)
    if not ok then print("[TOC+] ZombieCrawl: " .. tostring(err)) end
end)

if not isServer() then
    Events.OnDeadBodySpawn.Add(function(body) pcall(ZombieCrawl.OnBody, body) end)
    return ZombieCrawl
end

-- servidor: el cadáver aparece unos instantes después de la muerte
local pending = {}
Events.OnCharacterDeath.Add(function(chr)
    if not chr or not instanceof(chr, "IsoPlayer") then return end
    local ok, legless = pcall(ZombieCrawl.IsLegless, chr)
    if ok and legless then pending[#pending + 1] = { x = chr:getX(), y = chr:getY(), z = chr:getZ(), ticks = 0 } end
end)

Events.OnTick.Add(function()
    for n = #pending, 1, -1 do
        local p = pending[n]
        p.ticks = p.ticks + 1
        if p.ticks % 10 == 0 then
            pcall(function()
                for dx = -2, 2 do
                    for dy = -2, 2 do
                        local sq = getCell():getGridSquare(math.floor(p.x) + dx, math.floor(p.y) + dy, math.floor(p.z))
                        local bodies = sq and sq:getDeadBodys()
                        for i = 0, (bodies and bodies:size() or 0) - 1 do ZombieCrawl.OnBody(bodies:get(i)) end
                    end
                end
            end)
        end
        if p.ticks > 300 then table.remove(pending, n) end
    end
end)

return ZombieCrawl
