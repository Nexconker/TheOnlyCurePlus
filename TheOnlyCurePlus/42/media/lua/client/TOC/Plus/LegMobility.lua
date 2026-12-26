-- TOC+ LegMobility: what a leg amputee can do. Runs for the local player only.
--  NONE   -> no longer produced (kept for API users): a missing leg without crutch now crawls
--  CRAWL  -> a leg missing with no crutch, or both legs with no prosthesis: crawls on the ground (animation variable TOC_Crawl
--            selects the zombie crawler clips added in media/AnimSets/player/*/TOC_Crawl*.xml)
--  CRUTCH -> crutch in a hand: walk only, no running, stamina drains while moving (per second, sandbox CrutchStaminaDrain)
--  PEG    -> peg leg: run but never sprint
--  + ASSIST (3.3.13): both legs there (or a prosthesis on) but a leg is badly hurt (fracture, deep wound, bullet...) and there
--            is a crutch in a hand: it limps lightly instead of heavily, about twice as fast, and costs no extra stamina
--  + rehabilitation (3.4.0, TOC/Plus/Rehab): a prosthetic leg you are not used to limps and cannot run (< 25 %), then runs but
--            does not sprint (< 60 %)
--  FULL   -> mechanical / medical leg or no leg amputation at all
local DataController = require("TOC/Controllers/DataController")
local StaticData = require("TOC/StaticData")
local Messages = require("TOC/Plus/Messages")
local Rehab = require("TOC/Plus/Rehab")
-----------------

local LegMobility = {}
LegMobility.applied = { blocked = false, cantSprint = false, crawl = false, crutch = false, crutchSide = nil }
LegMobility.CRUTCH_VARS = { "TOC_Crutch1", "TOC_Crutch2", "TOC_Crutch3", "TOC_Crutch4", "TOC_Crutch5", "TOC_Crutch6", "TOC_Crutch7" }
LegMobility.missingSide = "L"
LegMobility.CRAWL_VARS = { "TOC_Crawl", "TOC_Crawl2", "TOC_Crawl3", "TOC_Crawl4", "TOC_Crawl5", "TOC_Crawl6", "TOC_Crawl7" }
LegMobility.tick = 0
LegMobility.lastHint = 0
LegMobility.current = StaticData.MOBILITY.FULL
LegMobility.oneLeg = false     -- crawling with one leg left: the hint asks for a crutch

LegMobility.noRun, LegMobility.noSprint = false, false       -- by rehabilitation (3.4.0)
LegMobility.crutchWear = 0
LegMobility.LIMP_VARS = { "TOC_Limp1", "TOC_Limp2", "TOC_Limp3", "TOC_Limp4", "TOC_Limp5", "TOC_Limp6", "TOC_Limp7" }

-- Resistencia (3.1.1): antes se restaban 0.0025 (muleta) / 0.004 (arrastre) cada 10 actualizaciones del jugador, es decir,
-- por FOTOGRAMA: a 60 fps cansado en ~17 s con muleta, a 144 fps en ~7 ("cansado tras 7-10 pasos", comentario del Workshop).
-- Ahora es por segundo real mientras se mueve, con opciones de sandbox. 100 % = moodle de cansancio tras ~1 min con muleta y
-- ~40 s arrastrándose; los rasgos de pierna amputada (ya sabe usar muletas) gastan el % de AmputeeTraitStaminaDrain.
-- 3.3.13: la muleta gasta la mitad que antes (100 % = cansado tras ~2 min).
local DRAIN_PER_SECOND = { crutch = 0.002, crawl = 0.006 }

-- 3.3.13, muleta útil. La velocidad sale de la zancada del clip x TOC_CrutchSpeed (variable que lee el nodo al empezar a andar).
-- Zancada medida: andar 1.417, cojera leve 1.181, cojera fuerte 0.591; el juego las reproduce a 1.04.
-- Los clips TOC_Crutch_* (tools/make_crutch_anims.py) son la cojera leve con la muleta apoyada de verdad en el suelo.
--   amputado con muleta: x 0.70 = 0.83 (antes cojera fuerte x 0.80 = 0.47, más lento que una pierna rota sin nada)
--   pierna herida con muleta: x 1.04 = 1.23 (sin muleta, con una fractura grave, 0.61)
--   3.5.0, "carry": both legs fine (or a prosthesis already mastered) and the crutch in a hand: it used to be held like a
--   club (Workshop: "the character just holds it like a weapon"). Same walk at x 1.24 = 1.46, as fast as walking without it;
--   running, sprinting, stamina and wear are not touched
local CRUTCH_SPEED = { cut = 0.70, hurt = 1.04, carry = 1.24 }
-- |WalkInjury| del juego: 0.5 = cojera leve, 1 = fuerte. Por debajo de 0.5 la muleta no aportaría nada.
local HURT_ON, HURT_OFF, HURT_NO_RUN = 0.55, 0.45, 0.80
LegMobility.assist = false
LegMobility.lastSync = 0
local LEG_TRAITS = { "Amputee_Foot", "Amputee_LowerLeg", "Amputee_Foot_R", "Amputee_LowerLeg_R" }
LegMobility.dt = 0

-- 3.3.13: en multijugador estas variables sólo existían en el cliente del propio jugador, y los demás veían a un amputado con
-- muleta (o arrastrándose) andando normal. El juego trae su propio mecanismo para compartirlas (VariableSyncPacket).
if addVariableToSyncList then
    for _, list in ipairs({ LegMobility.CRUTCH_VARS, LegMobility.CRAWL_VARS, { "TOC_CrutchSide", "TOC_CrutchHand", "TOC_CrutchSpeed", "TOC_LimpSide" }, LegMobility.LIMP_VARS }) do
        for _, v in ipairs(list) do addVariableToSyncList(v) end
    end
end

local function sv(name, default)
    local v = SandboxVars.TOC and SandboxVars.TOC[name]
    if v == nil then return default end
    return v
end

local function isPractised(player)
    local reg = _TOCRegistries and _TOCRegistries.traits
    if not reg then return false end
    for _, k in ipairs(LEG_TRAITS) do
        if reg[k] and player:hasTrait(reg[k]) then return true end
    end
    return false
end

---Resta la resistencia de dt segundos moviéndose con muleta ("crutch") o arrastrándose ("crawl").
function LegMobility.DrainEndurance(player, kind, dt)
    if dt <= 0 then return end
    local pct = sv(kind == "crutch" and "CrutchStaminaDrain" or "CrawlStaminaDrain", 100)
    if kind == "crutch" then
        local def = LegMobility.GetCrutch(player)
        pct = pct * (def and def.drain or 1)
    end
    if isPractised(player) then pct = pct * sv("AmputeeTraitStaminaDrain", 50) / 100 end
    local amount = DRAIN_PER_SECOND[kind] * dt * pct / 100
    if amount <= 0 then return end
    local stats = player:getStats()
    stats:set(CharacterStat.ENDURANCE, math.max(0, (stats:get(CharacterStat.ENDURANCE) or 1) - amount))
end

---@param player IsoPlayer
---@return boolean
function LegMobility.HasCrutch(player)
    return LegMobility.GetCrutch(player) ~= nil
end

---3.4.0: the crutch in use (any of StaticData.CRUTCHES; one that wears out by walking does not hold you once broken)
---@param player IsoPlayer
---@return table? def, InventoryItem? item, string? hand "R" primary / "L" secondary
function LegMobility.GetCrutch(player)
    for _, h in ipairs({ { player:getPrimaryHandItem(), "R" }, { player:getSecondaryHandItem(), "L" } }) do
        local item = h[1]
        local def = item and StaticData.CRUTCHES[item:getFullType()]
        if def and not (def.secondsPerPoint and item:getCondition() <= 0) then return def, item, h[2] end
    end
    return nil
end

---The improvised crutch wears out while it holds you
local function wearCrutch(player, dt)
    local def, item = LegMobility.GetCrutch(player)
    if not def or not def.secondsPerPoint then return end
    LegMobility.crutchWear = LegMobility.crutchWear + dt
    if LegMobility.crutchWear < def.secondsPerPoint then return end
    LegMobility.crutchWear = 0
    local cond = math.max(0, item:getCondition() - 1)
    item:setCondition(cond)
    if isClient() then pcall(function() item:syncItemFields() end) end
    if cond == 0 then
        Messages.Say(player, getText("IGUI_TOC_CrutchBroke"), true)
        pcall(function()
            player:removeFromHands(item)
            if isClient() and sendEquip then sendEquip(player) end
        end)
    elseif cond == 2 then
        Messages.Say(player, getText("IGUI_TOC_CrutchCreaks"), true)
    end
end

---Prótesis de pierna puesta en ese lado (por su ubicación toc:legprost_X), aunque el estado guardado no la tenga
---@param player IsoPlayer
---@param side string "L" / "R"
---@return InventoryItem?
function LegMobility.FindWornLeg(player, side)
    local worn = player:getWornItems()
    local want = "toc:legprost_" .. string.lower(side)
    for i = 0, (worn and worn:size() or 0) - 1 do
        local it = worn:get(i):getItem()
        local bl = it and it:getBodyLocation()
        if bl and string.lower(bl:toString()) == want then return it end
    end
    return nil
end

---@param player IsoPlayer
---@return string mobility
function LegMobility.Evaluate(player)
    local dc = DataController.GetReady(player:getUsername())
    if not dc or not dc:getIsAnyLimbCut() then return StaticData.MOBILITY.FULL end
    local missing, pegs = 0, 0
    LegMobility.oneLeg = false
    for _, side in ipairs(StaticData.SIDES_STR) do
        if dc:getIsCut("Foot_" .. side) then
            -- 2026-10-17 (con dos piernas cibernéticas puestas se arrastraba): si la marca guardada de "prótesis puesta"
            -- se perdió (ponerla desde el modo debug, cambiar de versión con la partida empezada...) pero la pierna está
            -- puesta, se vuelve a registrar en vez de tratar la pierna como ausente
            local group = "Bottom_" .. side
            local worn = LegMobility.FindWornLeg(player, side)
            if not dc:getIsProstEquippedGroup(group) then
                if worn then pcall(function() require("TOC/Handlers/ProsthesisHandler").SearchAndSetupProsthesis(player, worn, true) end) end
            elseif not worn then
                -- 3.3.8 (Workshop: "when having no legs ... you can remove them and still walk normal"): al revés, la
                -- prótesis se quitó (en multijugador lo termina el servidor) pero el estado seguía diciendo "puesta"
                local ProsthesisHandler = require("TOC/Handlers/ProsthesisHandler")
                if not ProsthesisHandler.FindWornProsthesis(player, group) then
                    dc:setIsProstEquipped(group, false)
                    dc:setProstType(group, nil)
                    if isClient() then
                        local CommandsData = require("TOC/CommandsData")
                        sendClientCommand(CommandsData.modules.TOC_RELAY, CommandsData.server.Relay.RelayProsthesisState, {group = group, isEquipped = false})
                    end
                end
            end
            local t = dc:getProstType("Bottom_" .. side)
            local tier = t and StaticData.GetProsthesisTier(t) or nil
            if not dc:getIsProstEquippedGroup("Bottom_" .. side) then
                missing = missing + 1
                LegMobility.missingSide = side
            elseif tier and tier.sprint == false then
                pegs = pegs + 1
            end
        end
    end
    if missing >= 2 then return StaticData.MOBILITY.CRAWL end
    if missing == 1 then
        if LegMobility.HasCrutch(player) then return StaticData.MOBILITY.CRUTCH end
        -- one leg and nothing to lean on: crawl. It used to be NONE (frozen in place), and a character created with
        -- a leg amputee trait had no way to move at all.
        LegMobility.oneLeg = true
        return StaticData.MOBILITY.CRAWL
    end
    if pegs > 0 then return StaticData.MOBILITY.PEG end
    return StaticData.MOBILITY.FULL
end

local function setBlocked(player, blocked)
    if LegMobility.applied.blocked == blocked then return end
    pcall(function() player:setBlockMovement(blocked) end)
    LegMobility.applied.blocked = blocked
end

-- 3.3.4 (Workshop: "you can still run and sprint with a crutch", también en servidor dedicado): setRunning(false) en
-- OnPlayerUpdate llegaba tarde: el juego decide correr en el mismo fotograma con isAllowRun() y la tecla, antes del
-- evento. setAllowRun / setAllowSprint (los que usa el tutorial del juego) cortan eso de raíz. Sólo se tocan si cambian.
local function setAllow(player, run, sprint)
    local a = LegMobility.applied
    if a.allowRun ~= run then pcall(function() player:setAllowRun(run) end); a.allowRun = run end
    if a.allowSprint ~= sprint then pcall(function() player:setAllowSprint(sprint) end); a.allowSprint = sprint end
end

local function setCantSprint(player, cant)
    if LegMobility.applied.cantSprint == cant then return end
    pcall(function() player:setMoodleCantSprint(cant) end)
    LegMobility.applied.cantSprint = cant
end

---Cojera que calcula el juego: 0 = sana, 0.5 = leve, 1 = fuerte (la suma puede pasar de 1); negativa = pierna izquierda peor.
---En multijugador llega del servidor en la misma variable.
---@param player IsoPlayer
---@return number amount, string side
function LegMobility.GetLimp(player)
    local ok, v = pcall(function() return player:getVariableFloat("WalkInjury", 0) end)
    v = ok and tonumber(v) or 0
    return math.abs(v), v < 0 and "L" or "R"
end

---¿La muleta que lleva en la mano le ayuda con una pierna herida? (con margen para no alternar en el límite)
local function evaluateAssist(player, mobility)
    if mobility ~= StaticData.MOBILITY.FULL and mobility ~= StaticData.MOBILITY.PEG then return false end
    if not sv("CrutchHelpsInjuredLeg", true) then return false end
    local limp, side = LegMobility.GetLimp(player)
    -- 3.4.0: a new prosthetic leg: the crutch helps with it too
    if LegMobility.noRun and limp < HURT_ON then limp, side = HURT_ON, LegMobility.rehabSide end
    if limp < (LegMobility.assist and HURT_OFF or HURT_ON) then
        if limp < 0.3 then LegMobility.hurtHinted = false end
        return false, limp, side
    end
    if LegMobility.HasCrutch(player) then return true, limp, side end
    if limp >= HURT_NO_RUN and not LegMobility.hurtHinted and player:getVehicle() == nil then
        LegMobility.hurtHinted = true           -- una vez por herida
        Messages.Say(player, getText("IGUI_TOC_CrutchWouldHelp"), true)
    end
    return false, limp, side
end

---Multiplicador de TOC_CrutchSpeed: opción de sandbox y lo mismo que frena al andar normal (carga, cansancio, frío, bosque)
local function crutchSpeed(player, kind)
    local ws = 0.8
    pcall(function() ws = tonumber(player:getVariableFloat("WalkSpeed", 0.8)) or 0.8 end)
    local cond = math.max(0.67, math.min(1.05, 0.67 + 0.41 * ws))
    local def = LegMobility.GetCrutch(player)
    if kind ~= "carry" then cond = cond * (def and def.speed or 1)
    else cond = cond * (1 - 0.33 * math.min(0.55, (LegMobility.GetLimp(player)))) end      -- a light limp still slows down
    local speed = CRUTCH_SPEED[kind] * sv("CrutchSpeed", 100) / 100 * cond
    return string.format("%.2f", math.floor(speed * 20 + 0.5) / 20)      -- de 0.05 en 0.05: en multijugador cada cambio es un paquete
end

---3.5.0: side to lean on when nothing forces one: the prosthetic leg, or the leg opposite to the hand with the crutch
local function carrySide(player, dc)
    for _, s in ipairs(StaticData.SIDES_STR) do if dc and dc:getIsCut("Foot_" .. s) then return s end end
    local limp, side = LegMobility.GetLimp(player)
    if limp > 0.1 then return side end
    local _, _, hand = LegMobility.GetCrutch(player)
    return hand == "R" and "L" or "R"
end

---@param kind string? "cut" (falta una pierna) / "hurt" (pierna herida) / "carry" (piernas sanas); nil = sin muleta
---@param side string? lado malo
local function setCrutchAnim(player, kind, side)
    local a = LegMobility.applied
    local on = kind ~= nil
    -- mano que la lleva: la principal es siempre la derecha (Bip01_Prop1)
    local _, _, hand = LegMobility.GetCrutch(player)
    hand = hand or "L"
    local value = on and (side .. hand) or nil
    local now = getTimestampMs and getTimestampMs() or 0
    -- a quien se acerca más tarde no le llegó el aviso: se repite cada 20 s mientras se usa
    local resend = on and isClient() and now - LegMobility.lastSync > 20000
    if on then
        local speed = crutchSpeed(player, kind)
        if speed ~= a.crutchSpeed or resend then
            pcall(function() player:setVariable("TOC_CrutchSpeed", speed) end)
            a.crutchSpeed = speed
        end
    end
    if a.crutch == on and (not on or a.crutchSide == value) and not resend then return end
    LegMobility.lastSync = now
    pcall(function()
        if on then
            player:setVariable("TOC_CrutchSide", side)
            player:setVariable("TOC_CrutchHand", hand)
        end
        for _, v in ipairs(LegMobility.CRUTCH_VARS) do player:setVariable(v, on and "true" or "false") end
    end)
    a.crutch = on; a.crutchSide = value
end

---3.4.0: light limp of a prosthetic leg you are not used to (nodes movement/A_TOC_Limp*); nil = walks normally
---@param side string?
local function setLimp(player, side)
    local a = LegMobility.applied
    if a.limp == side then return end
    pcall(function()
        if side then player:setVariable("TOC_LimpSide", side) end
        for _, v in ipairs(LegMobility.LIMP_VARS) do player:setVariable(v, side and "true" or "false") end
    end)
    a.limp = side
end

local function setCrawl(player, crawl)
    if LegMobility.applied.crawl == crawl then return end
    pcall(function()
        -- 7 variables iguales: el juego prefiere el nodo con más condiciones cumplidas (ver patch_crawl2.py)
        for _, v in ipairs(LegMobility.CRAWL_VARS) do player:setVariable(v, crawl and "true" or "false") end
        if crawl then
            if player:isSneaking() then player:setSneaking(false) end
            -- cae al suelo: tras la caída vanilla el estado idle ya elige el nodo de arrastre
            if not player:isKnockedDown() then player:setKnockedDown(true) end
        end
    end)
    LegMobility.applied.crawl = crawl
end

---@param player IsoPlayer
function LegMobility.Apply(player)
    local dt = math.min(LegMobility.dt, 1.0)        -- segundos reales desde la última vez (tope por pausas)
    LegMobility.dt = 0
    local m = LegMobility.Evaluate(player)
    LegMobility.current = m
    local inVehicle = player:getVehicle() ~= nil
    if m ~= StaticData.MOBILITY.CRAWL then setCrawl(player, false) end
    -- 3.4.0: rehabilitation of a prosthetic leg
    local walks = m == StaticData.MOBILITY.FULL or m == StaticData.MOBILITY.PEG
    local dc = walks and DataController.GetReady(player:getUsername()) or nil
    local rehab = 100
    if dc and dc:getIsAnyLimbCut() then rehab, LegMobility.rehabSide = Rehab.LegValue(dc) end
    LegMobility.noRun, LegMobility.noSprint = rehab < Rehab.RUN_AT, rehab < Rehab.SPRINT_AT
    local assist, limp, hurtSide = evaluateAssist(player, m)
    LegMobility.assist = assist
    if m == StaticData.MOBILITY.CRUTCH and not inVehicle then setCrutchAnim(player, "cut", LegMobility.missingSide)
    elseif assist and not inVehicle then setCrutchAnim(player, "hurt", hurtSide)
    elseif walks and not inVehicle and LegMobility.HasCrutch(player) and (LegMobility.GetLimp(player)) < HURT_ON then setCrutchAnim(player, "carry", carrySide(player, dc))
    else setCrutchAnim(player, nil) end
    -- con la pierna así "correr" es cojear más despacio que con la muleta: no se deja
    local noRun = (assist and limp >= HURT_NO_RUN or LegMobility.noRun) and not inVehicle
    local noSprint = noRun or LegMobility.noSprint and not inVehicle
    -- its own limp only while the game does not make it limp harder (a wound) and there is no crutch
    setLimp(player, LegMobility.noRun and not assist and not inVehicle and (LegMobility.GetLimp(player)) < HURT_ON and LegMobility.rehabSide or nil)
    if (assist or m == StaticData.MOBILITY.CRUTCH) and not inVehicle and player:isPlayerMoving() then wearCrutch(player, dt) end
    if m == StaticData.MOBILITY.CRAWL then
        -- se arrastra: libre de moverse pero a ras de suelo, sin correr ni sigilo, gastando resistencia
        setBlocked(player, false)
        setCantSprint(player, true)
        setAllow(player, false, false)
        setCrawl(player, not inVehicle)
        pcall(function()
            if player:isRunning() then player:setRunning(false) end
            if player:isSprinting() then player:setSprinting(false) end
            if player:isSneaking() then player:setSneaking(false) end
            if player:isPlayerMoving() and not inVehicle then LegMobility.DrainEndurance(player, "crawl", dt) end
        end)
        local now = getTimestampMs and getTimestampMs() or 0
        if not inVehicle and now - LegMobility.lastHint > 20000 then
            LegMobility.lastHint = now
            Messages.Say(player, getText(LegMobility.oneLeg and "IGUI_TOC_NeedCrutch" or "IGUI_TOC_Crawling"), true)
        end
    elseif m == StaticData.MOBILITY.NONE then
        setBlocked(player, not inVehicle)
        setCantSprint(player, true)
        setAllow(player, false, false)
        local now = getTimestampMs and getTimestampMs() or 0
        if not inVehicle and now - LegMobility.lastHint > 12000 then
            LegMobility.lastHint = now
            Messages.Say(player, getText("IGUI_TOC_NeedCrutch"), true)
        end
    elseif m == StaticData.MOBILITY.CRUTCH then
        setBlocked(player, false)
        setCantSprint(player, true)
        setAllow(player, inVehicle, false)
        pcall(function()
            if player:isRunning() then player:setRunning(false) end
            if player:isSprinting() then player:setSprinting(false) end
            if player:isPlayerMoving() and not inVehicle then LegMobility.DrainEndurance(player, "crutch", dt) end
        end)
    elseif m == StaticData.MOBILITY.PEG then
        setBlocked(player, false)
        setCantSprint(player, true)
        setAllow(player, not noRun, false)
        pcall(function() if player:isSprinting() then player:setSprinting(false) end end)
    else
        setBlocked(player, false)
        setCantSprint(player, noSprint)
        setAllow(player, not noRun, not noSprint)
    end
end

---@param player IsoPlayer
function LegMobility.Reset(player)
    if not player then return end
    pcall(function()
        if LegMobility.applied.blocked then player:setBlockMovement(false) end
        if LegMobility.applied.cantSprint then player:setMoodleCantSprint(false) end
        if LegMobility.applied.allowRun == false then player:setAllowRun(true) end
        if LegMobility.applied.allowSprint == false then player:setAllowSprint(true) end
        if LegMobility.applied.crawl then
            for _, v in ipairs(LegMobility.CRAWL_VARS) do player:setVariable(v, "false") end
        end
        if LegMobility.applied.limp then
            for _, v in ipairs(LegMobility.LIMP_VARS) do player:setVariable(v, "false") end
        end
        if LegMobility.applied.crutch then
            for _, v in ipairs(LegMobility.CRUTCH_VARS) do player:setVariable(v, "false") end
        end
    end)
    LegMobility.applied = { blocked = false, cantSprint = false, crawl = false, crutch = false, crutchSide = nil }
    LegMobility.assist = false
    LegMobility.noRun, LegMobility.noSprint = false, false
    LegMobility.current = StaticData.MOBILITY.FULL       -- 3.3.5: si no, se seguía sin poder correr hasta el siguiente Apply
end

local function OnPlayerUpdate(player)
    if not player or not instanceof(player, "IsoPlayer") or not player:isLocalPlayer() then return end
    if player:getPlayerNum() ~= 0 then return end       -- 3.6.0: split screen: the mod handles the first player only
    -- 3.3.5 (revisión): personaje nuevo (respawn): lo aplicado era del anterior; el nuevo empieza sin nada puesto
    if LegMobility.obj ~= player then
        LegMobility.obj = player
        LegMobility.assist = false
        LegMobility.hurtHinted = false
        LegMobility.crutchWear = 0
        LegMobility.noRun, LegMobility.noSprint = false, false
        LegMobility.applied = { blocked = false, cantSprint = false, crawl = false, crutch = false, crutchSide = nil }
    end
    LegMobility.tick = LegMobility.tick + 1
    local gt = getGameTime and getGameTime()
    if gt and gt.getRealworldSecondsSinceLastUpdate then
        local speed = (getGameSpeed and getGameSpeed()) or 1
        LegMobility.dt = LegMobility.dt + math.min(gt:getRealworldSecondsSinceLastUpdate(), 0.25) * math.max(1, speed)
    end
    -- 3.1.2: el juego reescribe la marca "no puede esprintar" en cada actualización (sistema de moodles) y Apply sólo corre
    -- cada 10 fotogramas: con la tecla pulsada se volvía a esprintar entre medias ("con muleta esprinto como si nada").
    -- Se impone en CADA fotograma.
    local m = LegMobility.current
    if m == StaticData.MOBILITY.CRUTCH or m == StaticData.MOBILITY.CRAWL or m == StaticData.MOBILITY.PEG
        or (LegMobility.noSprint and player:getVehicle() == nil) then
        pcall(function()
            player:setMoodleCantSprint(true)
            if player:isSprinting() then player:setSprinting(false) end
            local canRun = (m == StaticData.MOBILITY.PEG or m == StaticData.MOBILITY.FULL) and not LegMobility.noRun
            if not canRun and player:isRunning() then player:setRunning(false) end
        end)
    end
    if LegMobility.tick % 10 ~= 0 then return end
    local ok, err = pcall(LegMobility.Apply, player)
    if not ok then TOC_DEBUG.print("LegMobility error: " .. tostring(err)) end
end

Events.OnPlayerUpdate.Add(OnPlayerUpdate)
Events.OnTOCCacheUpdated.Add(function(username)
    local pl = getPlayer()
    if pl and pl:getUsername() == username then pcall(LegMobility.Apply, pl) end
end)

return LegMobility
