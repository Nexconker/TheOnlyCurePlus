-- TOC+ Rehab (3.4.0): a new prosthesis is clumsy at first; wearing it and exercising bring it back to normal.
-- One percentage per amputation group (Top_L, Top_R, Bottom_L, Bottom_R), stored in tocData.prostheses[group].rehab.
--   arms : actions up to +25 % slower and attacks up to -15 % slower at 0 %, nothing at 100 %
--   legs : < 25 % limps and cannot run; 25-60 % runs but does not sprint; >= 60 % whatever the prosthesis allows
-- Pure rules, no UI: shared by the client (progress), the server (action times) and the tests.
local StaticData = require("TOC/StaticData")
----------------

local Rehab = {}

Rehab.RUN_AT = 25
Rehab.SPRINT_AT = 60
Rehab.STUMP_CAP = 30              -- exercises without a prosthesis on: the stump gets ready, up to here
Rehab.ACTION_PENALTY = 0.25
Rehab.COMBAT_PENALTY = 0.15
Rehab.AWAKE_HOURS = 16            -- RehabDays = days wearing it all day long
Rehab.SESSIONS_PER_DAY = 3        -- this many sessions a day double the speed
Rehab.SESSION_GAP = 6             -- world hours between sessions of the same limb

---Days to get used to a prosthesis just by wearing it (sandbox). 0 = system off
function Rehab.Days()
    local v = SandboxVars.TOC and SandboxVars.TOC.RehabDays
    if v == nil then return 7 end
    return v
end

function Rehab.Enabled() return Rehab.Days() > 0 end

---@param dcInst DataController
---@param group string
---@return number 0..100 (100 when the system is off)
function Rehab.Get(dcInst, group)
    if not Rehab.Enabled() or not dcInst then return 100 end
    return dcInst:getRehab(group)
end

---Hourly progress while the prosthesis is worn and the character is awake. Better prostheses are a bit easier to learn.
---@param tier table?
---@return number
function Rehab.HourlyGain(tier)
    if not Rehab.Enabled() then return 0 end
    local t = tier and tier.tier or 1
    return 100 / (Rehab.Days() * Rehab.AWAKE_HOURS) * (1 + 0.1 * (t - 1))
end

---Progress of one exercise session
---@return number
function Rehab.SessionGain()
    if not Rehab.Enabled() then return 0 end
    return 100 / (Rehab.Days() * Rehab.SESSIONS_PER_DAY)
end

---New value after adding `gain`; without a prosthesis on it never goes past STUMP_CAP (nor takes away what was there)
function Rehab.Add(value, gain, hasProsthesis)
    local top = hasProsthesis and 100 or math.max(Rehab.STUMP_CAP, value)
    if value + gain > top - 0.001 then return top end          -- 112 hourly steps add up to 99.9999
    return math.max(0, value + gain)
end

---The group of a limb was amputated (again): from zero, or half of it when the old stump was already trained
function Rehab.AfterAmputation(value, hadStump)
    return hadStump and math.floor((value or 0) / 2) or 0
end

---Action time multiplier of an arm prosthesis (1 = no penalty)
function Rehab.ActionMult(dcInst, group)
    if string.sub(group, 1, 3) ~= "Top" or not dcInst:getIsProstEquippedGroup(group) then return 1 end
    return 1 + Rehab.ACTION_PENALTY * (1 - Rehab.Get(dcInst, group) / 100)
end

---Attack speed multiplier. The weapon is in the right hand; the left one only counts with two-handed grips.
---@param twoHanded boolean
function Rehab.CombatMult(dcInst, twoHanded)
    local worst = 1
    for _, side in ipairs(StaticData.SIDES_STR) do
        local group = "Top_" .. side
        if (side == "R" or twoHanded) and dcInst:getIsProstEquippedGroup(group) then
            worst = math.min(worst, 1 - Rehab.COMBAT_PENALTY * (1 - Rehab.Get(dcInst, group) / 100))
        end
    end
    return worst
end

---Legs: the least trained prosthetic leg decides
---@return number value 0..100, string? side
function Rehab.LegValue(dcInst)
    local worst, where = 100, nil
    for _, side in ipairs(StaticData.SIDES_STR) do
        local group = "Bottom_" .. side
        if dcInst:getIsProstEquippedGroup(group) then
            local v = Rehab.Get(dcInst, group)
            if v < worst then worst, where = v, side end
        end
    end
    return worst, where
end

---Message key when a milestone is crossed (nil = none)
function Rehab.Milestone(group, before, after)
    local leg = string.sub(group, 1, 6) == "Bottom"
    if before < 100 and after >= 100 then return "IGUI_TOC_Rehab_Done" end
    if leg and before < Rehab.SPRINT_AT and after >= Rehab.SPRINT_AT then return "IGUI_TOC_Rehab_LegSprint" end
    if leg and before < Rehab.RUN_AT and after >= Rehab.RUN_AT then return "IGUI_TOC_Rehab_LegRun" end
    if not leg and before < 50 and after >= 50 then return "IGUI_TOC_Rehab_ArmHalf" end
    return nil
end

return Rehab
