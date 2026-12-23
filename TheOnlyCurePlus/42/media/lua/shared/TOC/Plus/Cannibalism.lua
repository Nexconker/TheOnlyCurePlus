-- TOC+ 3.5.0: severed limbs can be cooked, eaten and butchered. Global on purpose: the scripts name these functions
-- (OnEat, OnTest, OnCreate). The game runs them on the server in multiplayer.
--  * a limb cut off because of a bite carries the infection (modData TOC_Infected), and so does the meat it gives and
--    any dish it goes into. Raw: it will very likely infect whoever eats it. Cooked: a small risk.
--  * it is hard on the mind at first; whoever keeps doing it gets used to it.

require "TimedActions/ISEatFoodAction"
require "TimedActions/ISAddItemInRecipe"
------------------

TOC_Cannibalism = {}
local C = TOC_Cannibalism

C.MEAT = "TOC.HumanMeat"
-- limb -> pieces of meat
C.CUTS = { ["TOC.SeveredHand"] = 1, ["TOC.SeveredFoot"] = 1, ["TOC.SeveredForeArm"] = 2, ["TOC.SeveredUpperArm"] = 4, ["TOC.SeveredLowerLeg"] = 4, ["TOC.SeveredUpperLeg"] = 7 }
C.RAW_RISK, C.COOKED_RISK = 80, 5           -- % for a whole portion of infected meat
C.HABIT = 8                                 -- portions until it stops hurting
C.UNHAPPY, C.STRESS = 20, 0.25              -- extra for a whole portion the first time

---@return boolean
function C.Enabled()
    return not (SandboxVars and SandboxVars.TOC and SandboxVars.TOC.Cannibalism == false)
end

---Translated on the client of the player who has to read it
local function say(player, key, bad)
    if isServer() then
        local CommandsData = require("TOC/CommandsData")
        sendServerCommand(player, CommandsData.modules.TOC_RELAY, CommandsData.client.Relay.ReceivePlusMessage, { key = key, bad = bad })
    else
        require("TOC/Plus/Messages").Say(player, getText(key), bad)
    end
end

---What each character has eaten { eaten, infected }. World data and not the mod data of the player: in multiplayer the
---server is the one that counts, and the client overwrites the mod data of its player
---@param character IsoPlayer
---@return table
function C.Record(character)
    local all = ModData.getOrCreate("TOCPlus_HumanMeat")
    local key = character:getUsername() or "?"
    pcall(function() local d = character:getDescriptor(); key = key .. "|" .. d:getForename() .. " " .. d:getSurname() end)
    all[key] = all[key] or { eaten = 0 }
    return all[key]
end

---The infection came in through the mouth: cutting a limb off does not take it away
---@param character IsoPlayer
---@return boolean
function C.InfectedByEating(character)
    local r = C.Record(character)
    if r.infected and not character:getBodyDamage():isInfected() then r.infected = nil end
    return r.infected == true
end

---The infection takes hold as with a bite (BodyDamage works out the times by itself), unless the sandbox has it off
---@param character IsoPlayer
---@return boolean
function C.Infect(character)
    if SandboxVars.ZombieLore and SandboxVars.ZombieLore.Transmission == 4 then return false end
    local bd = character:getBodyDamage()
    if bd:isInfected() then return false end
    bd:setInfected(true)
    C.Record(character).infected = true
    return true
end

---@param character IsoPlayer
---@param portion number 0..1
---@param infected boolean
---@param cooked boolean
---@param own boolean? it was a part of the eater
function C.Ate(character, portion, infected, cooked, own)
    if not character or portion <= 0 then return end
    local record = C.Record(character)
    local before = tonumber(record.eaten) or 0
    local after = before + portion
    record.eaten = after
    local shock = math.max(0, 1 - before / C.HABIT) * portion
    local stats = character:getStats()
    if shock > 0 then
        stats:add(CharacterStat.UNHAPPINESS, C.UNHAPPY * shock)
        stats:add(CharacterStat.STRESS, C.STRESS * shock)
    end
    if infected and ZombRandFloat(0, 100) < (cooked and C.COOKED_RISK or C.RAW_RISK) * portion then C.Infect(character) end
    if own then say(character, "IGUI_TOC_AteSelf", true)
    elseif before == 0 then say(character, "IGUI_TOC_AteFirst", true)
    elseif before < C.HABIT and after >= C.HABIT then say(character, "IGUI_TOC_AteHabit", false) end
end

---OnEat of limbs and human meat
---@param item InventoryItem
---@param character IsoPlayer
---@param percentage number
function C.OnEat(item, character, percentage)
    local ok, err = pcall(function()
        local md = item:getModData()
        C.Ate(character, math.min(1, tonumber(percentage) or 1), md.TOC_Infected == true, item:isCooked() or item:isBurnt(), md.TOC_Owner ~= nil and md.TOC_Owner == character:getUsername())
    end)
    if not ok then print("[TOC+] OnEat: " .. tostring(err)) end
end

---OnTest of the butchering recipe: asked for every input, the knife too
---@param item InventoryItem
---@return boolean
function C.OnTest(item)
    return C.CUTS[item:getFullType()] == nil or C.Enabled()
end

local function inherit(from, to)
    local a, b = from:getModData(), to:getModData()
    b.TOC_Infected, b.TOC_Owner = a.TOC_Infected, a.TOC_Owner
end

---OnCreate of the butchering recipe: the recipe gives one piece; the rest of the limb comes from here
---@param data CraftRecipeData
---@param character IsoPlayer
function C.OnButcher(data, character)
    local ok, err = pcall(function()
        local limb, meat
        local used, made = data:getAllConsumedItems(), data:getAllCreatedItems()
        for i = 0, used:size() - 1 do if C.CUTS[used:get(i):getFullType()] then limb = used:get(i) end end
        for i = 0, made:size() - 1 do if made:get(i):getFullType() == C.MEAT then meat = made:get(i) end end
        if not limb or not meat then return end
        inherit(limb, meat)
        -- a limb somebody has already eaten from gives less
        local left = 1
        local base = limb:getScriptItem() and limb:getScriptItem():getHungerChange() or 0
        if base ~= 0 then left = math.max(0, math.min(1, math.abs(limb:getHungChange() * 100 / base))) end
        local cuts = math.max(1, math.floor(C.CUTS[limb:getFullType()] * left + 0.5))
        local inv = character:getInventory()
        for _ = 2, cuts do
            local extra = instanceItem(C.MEAT)
            extra:copyAgeFrom(limb)
            extra:copyCookedBurntFrom(limb)
            inherit(limb, extra)
            inv:AddItem(extra)
            sendAddItemToContainer(inv, extra)
        end
    end)
    if not ok then print("[TOC+] OnButcher: " .. tostring(err)) end
end

---Tags a limb that has just been cut off
---@param item InventoryItem
---@param infected boolean
---@param username string
function C.TagLimb(item, infected, username)
    local md = item:getModData()
    md.TOC_Infected = infected or nil
    md.TOC_Owner = username
end

---@param item InventoryItem?
---@return boolean dish made with human meat
function C.IsDish(item)
    if not item or not instanceof(item, "Food") or item:getFullType() == C.MEAT or C.CUTS[item:getFullType()] then return false end
    local extra = item:haveExtraItems() and item:getExtraItems()
    return extra ~= nil and extra ~= false and extra:contains(C.MEAT)
end

--* Dishes: the ingredient disappears into them, so what it carried is kept on the dish *--
local og_add_complete = ISAddItemInRecipe.complete
---@diagnostic disable-next-line: duplicate-set-field
function ISAddItemInRecipe:complete()
    local infected = false
    pcall(function() infected = self.usedItem:getFullType() == C.MEAT and self.usedItem:getModData().TOC_Infected == true or self.baseItem:getModData().TOC_Infected == true end)
    local r = og_add_complete(self)
    if infected then pcall(function() self.baseItem:getModData().TOC_Infected = true end) end
    return r
end

---Runs the eating with the state the dish had before (it may be gone afterwards)
local function withDish(item, character, percentage, eat)
    local dish, infected, cooked = false, false, false
    pcall(function()
        dish = C.IsDish(item)
        if dish then infected, cooked = item:getModData().TOC_Infected == true, item:isCooked() or item:isBurnt() end
    end)
    local r = eat()
    if dish then
        local ok, err = pcall(C.Ate, character, math.min(1, percentage or 1) * 0.6, infected, cooked)
        if not ok then print("[TOC+] dish: " .. tostring(err)) end
    end
    return r
end
local og_eat_complete = ISEatFoodAction.complete
---@diagnostic disable-next-line: duplicate-set-field
function ISEatFoodAction:complete()
    return withDish(self.item, self.character, self.percentage, function() return og_eat_complete(self) end)
end
local og_eat = ISEatFoodAction.eat
---@diagnostic disable-next-line: duplicate-set-field
function ISEatFoodAction:eat(food, percentage)
    return withDish(self.item, self.character, (percentage > 0.95 and 1 or percentage) * self.percentage, function() return og_eat(self, food, percentage) end)
end

---With the sandbox option off the limbs are what they were before: they rot, and nothing else
function C.ApplySandbox()
    local v = C.Enabled() and "false" or "true"
    for _, t in ipairs({ C.MEAT, "TOC.SeveredHand", "TOC.SeveredFoot", "TOC.SeveredForeArm", "TOC.SeveredUpperArm", "TOC.SeveredLowerLeg", "TOC.SeveredUpperLeg" }) do
        local s = getScriptManager():FindItem(t)
        if s then pcall(function() s:DoParam("CantEat = " .. v) end) end
    end
end
Events.OnGameStart.Add(C.ApplySandbox)
Events.OnServerStarted.Add(C.ApplySandbox)

return TOC_Cannibalism
