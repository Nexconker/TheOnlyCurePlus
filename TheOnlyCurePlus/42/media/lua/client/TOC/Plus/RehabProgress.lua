-- TOC+ RehabProgress (3.4.0): the local player's side of TOC/Plus/Rehab: hourly progress, messages, combat speed.
local CommandsData = require("TOC/CommandsData")
local DataController = require("TOC/Controllers/DataController")
local Messages = require("TOC/Plus/Messages")
local ProsthesisHandler = require("TOC/Handlers/ProsthesisHandler")
local Rehab = require("TOC/Plus/Rehab")
local StaticData = require("TOC/StaticData")
----------------

local RehabProgress = {}

---Store the new value, tell the server and the player
---@param player IsoPlayer
---@param dcInst DataController
---@param group string
---@param value number
---@param nextSession number? world hour of the next exercise session
function RehabProgress.Set(player, dcInst, group, value, nextSession)
    local before = dcInst:getRehab(group)
    dcInst:setRehab(group, value)
    if nextSession then dcInst:prost(group).rehabNext = nextSession end
    if isClient() then
        sendClientCommand(CommandsData.modules.TOC_RELAY, CommandsData.server.Relay.RelayRehab,
            {group = group, rehab = dcInst:getRehab(group), nextSession = nextSession})
    end
    local key = dcInst:getIsProstEquippedGroup(group) and Rehab.Milestone(group, before, dcInst:getRehab(group)) or nil
    if key then Messages.Say(player, getText(key), false) end
end

function RehabProgress.Hourly()
    if not Rehab.Enabled() then return end
    local player = getPlayer()
    if not player or player:isDead() or player:isAsleep() then return end
    local username = player:getUsername()
    local dcInst = DataController.GetReady(username)
    if not dcInst or not dcInst:getIsAnyLimbCut() then return end
    for _, group in ipairs(StaticData.AMP_GROUPS_STR) do
        local value = dcInst:getRehab(group)
        if value < 100 and dcInst:getIsProstEquippedGroup(group) then
            RehabProgress.Set(player, dcInst, group, Rehab.Add(value, Rehab.HourlyGain(ProsthesisHandler.GetEquippedTier(username, group)), true))
        end
    end
end

Events.EveryHours.Add(function() pcall(RehabProgress.Hourly) end)

-- A prosthesis that still has to be learnt: say it once per limb and game session. Polled and not on OnProsthesisEquipped,
-- because in multiplayer that event fires on the server.
local told = {}
function RehabProgress.Hint()
    local player = getPlayer()
    if not player or player:isDead() or not Rehab.Enabled() then return end
    local dcInst = DataController.GetReady(player:getUsername())
    if not dcInst or not dcInst:getIsAnyLimbCut() then return end
    for _, group in ipairs(StaticData.AMP_GROUPS_STR) do
        if not told[group] and dcInst:getIsProstEquippedGroup(group) and dcInst:getRehab(group) < Rehab.RUN_AT then
            told[group] = true
            Messages.Say(player, getText("IGUI_TOC_Rehab_Start"), true)
            return
        end
    end
end

Events.EveryOneMinute.Add(function() pcall(RehabProgress.Hint) end)

-- The game works out the speed of each attack right before this event (CombatManager: setCombatSpeed)
Events.OnWeaponSwing.Add(function(player, weapon)
    if not player or not instanceof(player, "IsoPlayer") or not player:isLocalPlayer() or not Rehab.Enabled() then return end
    local dcInst = DataController.GetReady(player:getUsername())
    if not dcInst or not dcInst:getIsAnyLimbCut() then return end
    if weapon and weapon.isRanged and weapon:isRanged() then return end
    local mult = Rehab.CombatMult(dcInst, weapon ~= nil and player:getSecondaryHandItem() == weapon)
    if mult < 1 then pcall(function() player:setCombatSpeed(player:getCombatSpeed() * mult) end) end
end)

return RehabProgress
