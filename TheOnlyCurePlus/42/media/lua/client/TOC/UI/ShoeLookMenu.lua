-- TOC+ 3.6.0: with shoes on, a prosthesis with a foot can show the shoe (default) or its own foot. Right click on the piece, worn or carried.
local LegWear = require("TOC/Plus/LegWear")
local Paint = require("TOC/Plus/ProsthesisPaint")
------------------

---@param player IsoPlayer
---@param item InventoryItem
---@param show boolean
local function choose(player, item, show)
    if not player:getInventory():containsRecursive(item) then return end
    if not Paint.SetShowFoot(player, item, show) then return end
    if isClient() then sendClientCommand("TOC_ITEMS", "SetShowFoot", { itemId = item:getID(), show = show }) end
    triggerEvent("OnClothingUpdated", player)
    ISInventoryPage.renderDirty = true
end

local function OnFillInventoryObjectContextMenu(playerNum, context, items)
    local player = getSpecificPlayer(playerNum)
    if not player then return end
    for i = 1, #items do
        local it = items[i]
        if type(it) == "table" and it.items then it = it.items[1] end
        if LegWear.HasFoot(it) and player:getInventory():containsRecursive(it) then
            local shown = it:getModData().TOCShowFoot == true
            local option = context:addOption(getText(shown and "ContextMenu_TOC_ShowShoe" or "ContextMenu_TOC_ShowFoot"), player, choose, it, not shown)
            local tip = ISInventoryPaneContextMenu.addToolTip()
            tip.description = getText("Tooltip_TOC_ShoeLook")
            option.toolTip = tip
            return
        end
    end
end
Events.OnFillInventoryObjectContextMenu.Add(OnFillInventoryObjectContextMenu)
