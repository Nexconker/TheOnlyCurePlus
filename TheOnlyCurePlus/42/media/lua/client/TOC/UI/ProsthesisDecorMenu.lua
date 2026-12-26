-- TOC+ 3.5.0: "Stickers and signatures" menu of a prosthesis (right click on it, worn or carried) and "Sign their
-- prosthesis" (right click on another player). The signatures can be read in the tooltip of the piece.

require "ISUI/ISToolTipInv"
require "ISUI/ISTextBox"
local Decor = require("TOC/Plus/ProsthesisDecor")
local DecorAction = require("TOC/TimedActions/DecorateProsthesisAction")
------------------

local DecorMenu = {}

local function blocked(option, tipKey)
    option.notAvailable = true
    if tipKey then
        local tip = ISInventoryPaneContextMenu.addToolTip(); tip.description = getText(tipKey); option.toolTip = tip
    end
end

local function queue(player, item, kind, value, sheet, patient)
    if not patient and not player:isEquippedClothing(item) then ISInventoryPaneContextMenu.transferIfNeeded(player, item) end
    if sheet then ISInventoryPaneContextMenu.transferIfNeeded(player, sheet) end
    if patient and not (player:DistTo(patient) < 1.6) then ISTimedActionQueue.add(ISWalkToTimedAction:new(player, patient:getSquare())) end
    ISTimedActionQueue.add(DecorAction:new(player, item, kind, value, sheet, patient))
end

---@param target any
---@param button table
---@param item InventoryItem
---@param patient IsoPlayer?
local function onSignText(target, button, item, patient)
    if button.internal ~= "OK" then return end
    local player = getSpecificPlayer(button.parent.player)
    if not player then return end
    queue(player, item, "sign", Decor.Clean(button.parent.entry:getText(), Decor.MAX_TEXT), nil, patient)
end

---@param player IsoPlayer
---@param item InventoryItem
---@param patient IsoPlayer? wearer, when it is someone else
function DecorMenu.AskText(player, item, patient)
    local num = player:getPlayerNum()
    local box = ISTextBox:new(0, 0, 320, 180, getText("IGUI_TOC_SignText"), "", nil, onSignText, num, item, patient)
    box.maxChars = Decor.MAX_TEXT
    box:initialise()
    box:addToUIManager()
    if JoypadState and JoypadState.players[num + 1] then setJoypadFocus(num, box) end
end

---@param player IsoPlayer
---@param item InventoryItem
---@param option table
local function signState(player, item, option)
    if #Decor.GetSigns(item) >= Decor.MAX_SIGNS then blocked(option, "Tooltip_TOC_SignFull")
    elseif not Decor.HasPen(player) then blocked(option, "Tooltip_TOC_NeedPen") end
end

---@param player IsoPlayer
---@param context ISContextMenu
---@param item InventoryItem
function DecorMenu.Fill(player, context, item)
    local main = context:addOption(getText("ContextMenu_TOC_Decor"), nil, nil)
    local menu = ISContextMenu:getNew(context)
    context:addSubMenu(main, menu)
    signState(player, item, menu:addOption(getText("ContextMenu_TOC_Sign"), player, DecorMenu.AskText, item))
    local sheet, current = Decor.FindSheet(player), Decor.GetSticker(item)
    local so = menu:addOption(getText("ContextMenu_TOC_Sticker"), nil, nil)
    if sheet then
        local sub = ISContextMenu:getNew(menu)
        menu:addSubMenu(so, sub)
        local places, at = Decor.GetPlaces(item), Decor.GetPlace(item)
        local function fill(into, place)
            for _, name in ipairs(Decor.STICKERS) do
                local o = into:addOption(getText("ContextMenu_TOC_Sticker_" .. name), player, queue, item, "sticker", place and (name .. ":" .. place) or name, sheet)
                o.iconTexture = getTexture("media/ui/TOC/Sticker_" .. name .. ".png")
                if name == current and place == at then blocked(o) end
            end
        end
        if #places == 0 then fill(sub, nil) else
            local function placeMenu(key, place)
                local inner = ISContextMenu:getNew(sub)
                sub:addSubMenu(sub:addOption(getText("ContextMenu_TOC_Place_" .. key), nil, nil), inner)
                fill(inner, place)
            end
            placeMenu("Socket", nil)
            for _, p in ipairs(places) do placeMenu(p, p) end
        end
    else
        blocked(so, "Tooltip_TOC_NeedStickers")
    end
    if current then menu:addOption(getText("ContextMenu_TOC_PeelSticker"), player, queue, item, "peel") end
    if #Decor.GetSigns(item) > 0 then menu:addOption(getText("ContextMenu_TOC_WipeSigns"), player, queue, item, "wipe") end
end

local function OnFillInventoryObjectContextMenu(playerNum, context, items)
    local player = getSpecificPlayer(playerNum)
    if not player then return end
    for i = 1, #items do
        local it = items[i]
        if type(it) == "table" and it.items then it = it.items[1] end
        if Decor.IsDecorable(it) then DecorMenu.Fill(player, context, it); return end
    end
end
Events.OnFillInventoryObjectContextMenu.Add(OnFillInventoryObjectContextMenu)

---Another player on or next to the clicked square
---@param player IsoPlayer
---@param worldobjects table
---@return IsoPlayer?
function DecorMenu.FindOther(player, worldobjects)
    local sq = worldobjects[1] and worldobjects[1]:getSquare()
    if not sq then return nil end
    for x = -1, 1 do
        for y = -1, 1 do
            local s = getCell():getGridSquare(sq:getX() + x, sq:getY() + y, sq:getZ())
            local list = s and s:getMovingObjects()
            for i = 0, (list and list:size() or 0) - 1 do
                local o = list:get(i)
                if o ~= player and instanceof(o, "IsoPlayer") and not o:isDead() and #Decor.Worn(o) > 0 then return o end
            end
        end
    end
    return nil
end

local function OnFillWorldObjectContextMenu(playerNum, context, worldobjects, test)
    if not isClient() then return end
    local player = getSpecificPlayer(playerNum)
    if not player or player:getVehicle() then return end
    local other = DecorMenu.FindOther(player, worldobjects)
    if not other then return end
    if test then return true end
    for _, item in ipairs(Decor.Worn(other)) do
        signState(player, item, context:addOption(getText("ContextMenu_TOC_SignOther", item:getDisplayName(), other:getDisplayName() or other:getUsername()), player, DecorMenu.AskText, item, other))
    end
end
Events.OnFillWorldObjectContextMenu.Add(OnFillWorldObjectContextMenu)

-- signatures in the tooltip
local og_setItem = ISToolTipInv.setItem
---@diagnostic disable-next-line: duplicate-set-field
function ISToolTipInv:setItem(item)
    pcall(function()
        if Decor.IsDecorable(item) then
            Decor.Refresh(item)
            item:setTooltip(Decor.TooltipText(item))
        end
    end)
    return og_setItem(self, item)
end

return DecorMenu
