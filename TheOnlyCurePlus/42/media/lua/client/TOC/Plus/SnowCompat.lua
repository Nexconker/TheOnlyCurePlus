-- TOC+ 3.6.0: Immersive Snow cubre de nieve la ropa pintada con una capa del cuerpo entero, también sobre el brazo o la pierna que falta.
-- Mientras calcula las capas de alguien con una amputación no encuentra ninguna para la ropa pintada (la de malla no cambia). No se quitan
-- después: ese mod vería otras capas que las suyas y las reharía sin parar. Sin ese mod, o si cambia por dentro, no hace nada.

local function amputated(character)
    local worn = character.getWornItems and character:getWornItems()
    for i = 0, (worn and worn:size() or 0) - 1 do
        local item = worn:get(i):getItem()
        if item and string.find(item:getFullType(), "^TOC%.Amputation_") then return true end
    end
    -- zombis, y jugadores que acaban de aparecer en multijugador: sólo se conoce su aspecto
    local list = character.getItemVisuals and character:getItemVisuals()
    for i = 0, (list and list:size() or 0) - 1 do
        local t = list:get(i):getItemType() or ""
        if string.find(t, "^TOC%.Amputation_") or string.find(t, "^TOC%.StumpLook_") then return true end
    end
    return false
end

local function hook()
    local snow = rawget(_G, "ISnow")
    local CS = snow and snow.CharSnow
    if not CS or type(CS.clothes) ~= "function" or type(snow.CHAR_SHELLS) ~= "table" or CS.TOCHooked then return end
    local painted = {}
    for _, shell in pairs(snow.CHAR_SHELLS) do
        if type(shell) == "table" and type(shell[1]) == "table" and string.find(tostring(shell[1][1]), "^ISnow_CS_Painted") then painted[#painted + 1] = shell end
    end
    if #painted == 0 then return end
    CS.TOCHooked = true
    local og = CS.clothes
    CS.clothes = function(amount, chr, sameClothes)
        local ok, missing = pcall(amputated, chr or getPlayer())
        if not ok or not missing then return og(amount, chr, sameClothes) end
        local names = {}
        for i, shell in ipairs(painted) do names[i] = shell[1]; shell[1] = {} end
        local done, res = pcall(og, amount, chr, sameClothes)
        for i, shell in ipairs(painted) do shell[1] = names[i] end
        if not done then error(res) end
        -- toda su ropa con nieve es pintada: sin ninguna capa ese mod la rehace en cada repaso; entonces se queda como estaba
        if amount and string.find(tostring(res), "added 0", 1, true) then return og(amount, chr, sameClothes) end
        return res
    end
end

Events.OnGameStart.Add(function() pcall(hook) end)
