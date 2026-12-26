-- TOC+ 3.6.0: que los demás jugadores vean al momento un cambio de aspecto en una pieza YA puesta (pintura, stickers, zapato o pie).
-- SyncClothing del juego sólo aplica el textureChoice cuando la prenda es nueva para ese cliente (en una que ya veía puesta lo ignora hasta
-- que se la quite y se la vuelva a poner) y nunca lleva el decal. El servidor avisa a todos con los dos valores.
local CommandsData = require("TOC/CommandsData")
------------------

local LookSync = {}

---Servidor: manda a todos el aspecto actual de una pieza puesta
---@param character IsoPlayer
---@param item InventoryItem
function LookSync.Send(character, item)
    if not isServer() then return end
    local vis = item:getVisual()
    if not vis then return end
    local tex = vis:getTextureChoice()
    if tex and tex < 0 then tex = nil end      -- pierna de antes de la pintura: sin color guardado; mandar -1 haría que cada cliente sortee uno
    sendServerCommand(CommandsData.modules.TOC_RELAY, CommandsData.client.Relay.ReceiveLook,
        { player = character:getOnlineID(), item = item:getID(), tex = tex, decal = vis:getDecal(item:getClothingItem()) })
end

---Servidor: repaso de las piezas con sticker o firma, para quien haya entrado después
---@param character IsoPlayer
function LookSync.SendDecals(character)
    local worn = character:getWornItems()
    for i = 0, (worn and worn:size() or 0) - 1 do
        local item = worn:get(i):getItem()
        local data = item and string.find(item:getFullType(), "^TOC%.Prost_") and item:getModData()
        if data and (data.TOCSticker or data.TOCSigns) then
            -- partidas de versiones anteriores guardaron otro nombre de dibujo: ponerlo al día antes de mandarlo (require aquí dentro: se cargan mutuamente)
            require("TOC/Plus/ProsthesisDecor").Refresh(item)
            LookSync.Send(character, item)
        end
    end
end

---Cliente
---@param args receiveLookParams
function LookSync.Receive(args)
    local character = args and args.player and getPlayerByOnlineID(args.player)
    local worn = character and character:getWornItems()
    if not worn then return end
    for i = 0, worn:size() - 1 do
        local item = worn:get(i):getItem()
        if item and item:getID() == args.item then
            local vis = item:getVisual()
            if not vis then return end
            if (not args.tex or vis:getTextureChoice() == args.tex) and vis:getDecal(item:getClothingItem()) == args.decal then return end
            if args.tex then vis:setTextureChoice(args.tex) end
            vis:setDecal(args.decal)
            character:resetModelNextFrame()
            triggerEvent("OnClothingUpdated", character)
            return
        end
    end
end

return LookSync
