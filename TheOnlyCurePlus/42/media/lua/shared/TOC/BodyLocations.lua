--Based on RabenRabo's bodylocation solution from their mod "Fantasy Bodyparts" and "Fantasy Legs" sub-mod.
--Modified by GanydeBielovzki with permission for batch use for the Frockin' Splendor franchise and spin-offs.
--To copy, further modify or otherwise use this code the original creator and the modifier must be credited.
--TOC+: adds the leg locations.

local function copyBodyLocationProperties(oldGroup, oldLocID, newGroup)
	for k = 0, oldGroup:size()-1 do
		local otherLocID = oldGroup:getLocationByIndex(k):getId()
		if oldGroup:isExclusive(oldLocID, otherLocID)
		then
			newGroup:setExclusive(oldLocID, otherLocID)
		end
		if oldGroup:isHideModel(oldLocID, otherLocID)
		then
			newGroup:setHideModel(oldLocID, otherLocID)
		end
		if oldGroup:isAltModel(oldLocID, otherLocID)
		then
			newGroup:setAltModel(oldLocID, otherLocID)
		end
	end
end

-- TOC+: moved = ubicaciones vanilla que se recrean en otra posición (aparecen en locationList con su nueva referencia)
local function addBodyLocationsAt(groupName, locationList, moved)
	local results = {}
	moved = moved or {}

	-- get list (!!actually a view!!) of all groups and copy to array (BodyLocations.reset() will also clear the view)
	local allGroupsList = BodyLocations.getAllGroups()
	local allGroups = {}
	for i = 0, allGroupsList:size()-1 do
		allGroups[i + 1] = allGroupsList:get(i)
	end

	BodyLocations.reset()

	-- recreate all groups/bodylocations and insert new bodylocations
	for i = 1, #allGroups do
		local oldGroup = allGroups[i]
		local newGroup = BodyLocations.getGroup(oldGroup:getId())

		for j = 0, oldGroup:size()-1 do
			local oldLoc = oldGroup:getLocationByIndex(j)
			local oldLocID = oldLoc:getId()

			for _, locDef in ipairs(locationList) do
				if oldGroup:getId() == groupName then
					local newLocID = type(locDef.name) ~= "string" and locDef.name or
								   ItemBodyLocation.get(ResourceLocation.of(locDef.name))
					local refLocID = type(locDef.reference) ~= "string" and locDef.reference or
								   ResourceLocation.of(locDef.reference)
					if refLocID == oldLocID and locDef.before then
						results[locDef.name] = newGroup:getOrCreateLocation(newLocID)
					end
				end
			end

			if not (oldGroup:getId() == groupName and moved[tostring(oldLocID)]) then
				newGroup:getOrCreateLocation(oldLocID)
			end

			for _, locDef in ipairs(locationList) do
				if oldGroup:getId() == groupName then
					local newLocID = type(locDef.name) ~= "string" and locDef.name or
								   ItemBodyLocation.get(ResourceLocation.of(locDef.name))
					local refLocID = type(locDef.reference) ~= "string" and locDef.reference or
								   ResourceLocation.of(locDef.reference)
					if refLocID == oldLocID and not locDef.before then
						results[locDef.name] = newGroup:getOrCreateLocation(newLocID)
					end
				end
			end
		end

		for j = 0, oldGroup:size()-1 do
			local oldLocID = oldGroup:getLocationByIndex(j):getId()
			newGroup:setMultiItem(oldLocID, oldGroup:isMultiItem(oldLocID))
			copyBodyLocationProperties(oldGroup, oldLocID, newGroup)
		end
	end

	return results
end

-- TOC+ 3.1.0: POSICIÓN de las ubicaciones. El juego aplica las máscaras de cada prenda a la textura de las que van
-- DEBAJO (ModelInstanceTextureCreator). Antes todo iba tras FULL_TOP, encima de casi toda la ropa: las máscaras de los
-- muñones se comían la pernera de los vaqueros y la manga de las chaquetas, y la prótesis (en modelo "bajo la ropa")
-- quedaba con la espinilla / el antebrazo invisibles. Ahora los muñones van por encima de la ropa PINTADA sobre el
-- cuerpo (camisetas, mallas, calcetines, faldas y vestidos de textura: tienen que quedar enmascaradas o repintarían el
-- miembro que falta) y por debajo de la ropa de MALLA que los cubre (vaqueros, jerséis, chaquetas, monos).
--   piernas: tras LONG_DRESS (la última textura de pierna), y PANTS (malla) se mueve justo detrás de ellas;
--   brazos: tras VEST_TEXTURE (la última textura con manga), antes de JERSEY / SWEATER / JACKET.
-- Si falta alguna referencia (otra versión del juego), todo vuelve a FULL_TOP como antes.
local LEG_NAMES = { "toc:Leg_L", "toc:Leg_R", "toc:LegProst_L", "toc:LegProst_R", "toc:LegAccessory_L", "toc:LegAccessory_R" }
-- 3.3: toc:ArmHead_X (cabezal de la prótesis modular) justo después de la base; sin modelo alternativo bajo la manga
-- (el cabezal asoma siempre por el puño)
local ARM_NAMES = { "toc:Arm_L", "toc:Arm_R", "toc:ArmProst_L", "toc:ArmProst_R", "toc:ArmHead_L", "toc:ArmHead_R", "toc:ArmAccessory_L", "toc:ArmAccessory_R" }
local names = {}
for _, n in ipairs(ARM_NAMES) do table.insert(names, n) end
for _, n in ipairs(LEG_NAMES) do table.insert(names, n) end

local function hasLocation(groupName, loc)
    if not loc then return false end
    local ok, found = pcall(function()
        local g = BodyLocations.getGroup(groupName)
        for k = 0, g:size() - 1 do
            if g:getLocationByIndex(k):getId() == loc then return true end
        end
        return false
    end)
    return ok and found
end

local BLV = ItemBodyLocation
local defs, moved = {}, {}
local legRef = hasLocation("Human", BLV.LONG_DRESS) and hasLocation("Human", BLV.PANTS) and BLV.LONG_DRESS or nil
local armRef = hasLocation("Human", BLV.VEST_TEXTURE) and BLV.VEST_TEXTURE or nil
for _, n in ipairs(LEG_NAMES) do table.insert(defs, {name = n, reference = legRef or BLV.FULL_TOP, before = false}) end
if legRef then
    -- 3.6.0: también los pantalones cortos: la máscara del muñón les borraba la pernera y el encaje atravesaba la tela
    for _, loc in ipairs({ BLV.SHORTS_SHORT, BLV.SHORT_PANTS, BLV.PANTS }) do
        if hasLocation("Human", loc) then
            table.insert(defs, {name = loc, reference = legRef, before = false})
            moved[tostring(loc)] = true
        end
    end
end
for _, n in ipairs(ARM_NAMES) do table.insert(defs, {name = n, reference = armRef or BLV.FULL_TOP, before = false}) end

local results = addBodyLocationsAt("Human", defs, moved)

-- red de seguridad: una ubicación que no se creara dejaría el ítem imposible de vestir
pcall(function()
    local group = BodyLocations.getGroup("Human")
    for _, n in ipairs(names) do
        if not results[n] then
            results[n] = group:getOrCreateLocation(ItemBodyLocation.get(ResourceLocation.of(n)))
            print("TOC+ BodyLocations: " .. n .. " creada al final (no se encontró su referencia)")
        end
    end
    for _, loc in ipairs({ BLV.SHORTS_SHORT, BLV.SHORT_PANTS, BLV.PANTS }) do
        if moved[tostring(loc)] and not hasLocation("Human", loc) then group:getOrCreateLocation(loc) end
    end
end)

for _, n in ipairs(names) do
    if results[n] then results[n]:setMultiItem(false) end
end

-- TOC+: bajo pantalones / mangas las prótesis usan su modelo alternativo (m_AltMaleModel: sólo lo que
-- asoma por el bajo o por el puño), igual que el juego hace con las armaduras de pantorrilla y antebrazo.
-- Sólo ubicaciones cuyas prendas vanilla son MALLA (tela de verdad que tapa la prótesis). Camisas, mallas
-- largas (Legs1), vaqueros ajustados (PantsSkinny) y vestidos largos son sólo textura sobre el cuerpo:
-- con ellas el modelo recortado dejaba el miembro vacío ("brazo invisible con camisa").
local BL = ItemBodyLocation
local LEG_COVER = { BL.PANTS, BL.PANTS_EXTRA, BL.BOILERSUIT, BL.FULL_SUIT, BL.FULL_SUIT_HEAD, BL.FULL_ROBE }      -- 3.3.12: sin BATH_ROBE (llega a la rodilla)
-- Las prendas de estas ubicaciones que en realidad son de manga corta (ponchos, camiseta de fútbol, chalecos de punto...) las
-- resuelve prenda por prenda TOC/Plus/StumpLook.lua (3.3.12); antes la prótesis perdía el antebrazo con ellas.
local ARM_COVER = { BL.JERSEY, BL.JACKET_SUIT, BL.JACKET, BL.JACKET_DOWN, BL.SWEATER, BL.SWEATER_HAT, BL.JACKET_BULKY, BL.JACKET_HAT,
                    BL.JACKET_HAT_BULKY, BL.BOILERSUIT, BL.FULL_SUIT_HEAD, BL.FULL_SUIT, BL.BATH_ROBE, BL.FULL_ROBE }

pcall(function() require("TOC/StaticData").ARM_COVER_LOCATIONS = ARM_COVER end)

local function tocId(name) return ItemBodyLocation.get(ResourceLocation.of(name)) end

---Relaciones de modelo alternativo (idempotente: setAltModel no duplica).
local function applyRelations(group)
    for _, side in ipairs({ "L", "R" }) do
        local legProst, armProst = tocId("toc:LegProst_" .. side), tocId("toc:ArmProst_" .. side)
        for _, covering in ipairs(LEG_COVER) do
            if covering and group:getLocation(covering) then group:setAltModel(covering, legProst) end
        end
        for _, covering in ipairs(ARM_COVER) do
            if covering and group:getLocation(covering) then group:setAltModel(covering, armProst) end
        end
        -- 3.1.0: con una prótesis de brazo puesta, el muñón (antebrazo / brazo) usa su modelo alternativo: el brazo
        -- cortado bajo el borde del encaje, sin piel dentro que pueda asomar al moverse (tools/make_arm_stumps.py).
        group:setAltModel(armProst, tocId("toc:Arm_" .. side))
    end
end

---Comprueba que las ubicaciones TOC siguen en el grupo y vuelve a poner las relaciones. Otros mods de ranuras
---(p. ej. Medieval Makeshiftery) recrean el grupo "Human" con BodyLocations.reset(); si alguno lo hace después que
---nosotros sin copiar las ubicaciones existentes, los ítems TOC quedarían sin ubicación y la partida no cargaría.
---Si falta alguna se añade al final (orden antiguo: funciona, sólo cambia qué ropa la tapa).
local function ensureLocations(when)
    local ok, err = pcall(function()
        local group = BodyLocations.getGroup("Human")
        local readded = {}
        for _, n in ipairs(names) do
            local id = tocId(n)
            if not group:getLocation(id) then
                group:getOrCreateLocation(id)
                table.insert(readded, n)
            end
            local loc = group:getLocation(id)
            if loc then loc:setMultiItem(false) end
        end
        applyRelations(group)
        if #readded > 0 then print("TOC+ BodyLocations (" .. when .. "): otro mod borró " .. table.concat(readded, ", ") .. "; añadidas de nuevo") end
    end)
    if not ok then print("TOC+ BodyLocations (" .. when .. "): " .. tostring(err)) end
end

---3.6.0: prendas PINTADAS que quedarían por encima del muñón (manga o pernera "fantasma" en el miembro que falta).
---  1) en ubicaciones de pantalón (pantalones de fútbol del juego, mallas de otros mods): pasan a PANTS_SKINNY, que va debajo;
---  2) ubicaciones propias de otros mods (siempre al final de la lista) cuyas prendas son todas pintadas: se bajan justo antes del muñón.
---Mira el aspecto de cada prenda, no listas de mods. Mismo resultado en cliente y servidor.
local COVERS_LIMB = { "arm", "leg", "sleeve", "jacket", "shirt", "trousers", "shorts", "hand", "foot", "shoes", "full", "sweater", "jumper" }
local function coversLimb(script)
    local types = script:getBloodClothingType()
    for i = 0, (types and types:size() or 0) - 1 do
        local t = string.lower(tostring(types:get(i)))
        for _, k in ipairs(COVERS_LIMB) do if string.find(t, k, 1, true) and not string.find(t, "nosleeves", 1, true) then return true end end
    end
    return false
end

local function lowerPainted()
    if not legRef then return end
    local group = BodyLocations.getGroup("Human")
    local first = group:getLocation(tocId("toc:Leg_L"))
    if not first or not group:getLocation(BLV.PANTS_SKINNY) then return end
    local trouser = { [tostring(BLV.PANTS)] = true, [tostring(BLV.SHORT_PANTS)] = true, [tostring(BLV.SHORTS_SHORT)] = true }
    local own = {}                                                          -- ubicación de otro mod -> { loc, painted, limb }
    local all = getScriptManager():getAllItems()
    for i = 0, all:size() - 1 do
        local script = all:get(i)
        local loc = script:getBodyLocation()
        local ci = loc and script:getClothingItemAsset()
        if ci then
            local key = tostring(loc)
            local male, female = ci:getModel(false), ci:getModel(true)
            local bases = ci:getBaseTextures()
            local painted = (male == nil or male == "") and (female == nil or female == "") and bases ~= nil and bases:size() > 0
            if trouser[key] then
                if painted then script:setBodyLocation(BLV.PANTS_SKINNY) end
            elseif not string.find(key, "^base:") and not string.find(key, "^toc:") and string.find(key, ":", 1, true) then
                local o = own[key] or { loc = loc, painted = true, limb = false }
                own[key] = o
                if not painted then o.painted = false end
                if painted and coversLimb(script) then o.limb = true end
            end
        end
    end
    -- en el orden que ya tenían entre ellas
    local list = {}
    for i = 0, group:size() - 1 do
        local o = own[tostring(group:getLocationByIndex(i):getId())]
        if o and o.painted and o.limb then list[#list + 1] = o.loc end
    end
    local legL = tocId("toc:Leg_L")
    for _, loc in ipairs(list) do
        local at = group:indexOf(legL)
        if group:indexOf(loc) > at then group:moveLocationToIndex(loc, at) end
    end
end

local function safeLower()
    local ok, err = pcall(lowerPainted)
    if not ok then print("TOC+ BodyLocations (ropa pintada): " .. tostring(err)) end
end

ensureLocations("carga")
if Events then
    if Events.OnGameBoot then Events.OnGameBoot.Add(safeLower) end
    if Events.OnGameBoot then Events.OnGameBoot.Add(function() ensureLocations("OnGameBoot") end) end
    -- otra vez al entrar al mundo: tras recargar el Lua (unirse a un servidor, "Continuar") OnGameBoot llega antes de que el juego
    -- termine de leer los XML de ropa y las prendas de mods aún no tienen aspecto. Repetirlo no cambia nada.
    if Events.OnInitWorld then Events.OnInitWorld.Add(safeLower) end
    if Events.OnInitWorld then Events.OnInitWorld.Add(function() ensureLocations("OnInitWorld") end) end
end
