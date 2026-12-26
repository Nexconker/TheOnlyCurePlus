local CommandsData = require("TOC/CommandsData")
local AmputationHandler = require("TOC/Handlers/AmputationHandler")
local DataController = require("TOC/Controllers/DataController")
local Messages = require("TOC/Plus/Messages")
--------------------------------------------

local ClientRelayCommands = {}

local function InitAmputationHandler(limbName, surgeonNum)
    local surgeonPl = getSpecificPlayer(surgeonNum)
    return AmputationHandler:new(surgeonPl, getPlayer(), limbName)
end

---@param args receiveDamageDuringAmputationParams
function ClientRelayCommands.ReceiveDamageDuringAmputation(args)
    AmputationHandler.ApplyDamageDuringAmputation(getPlayer(), args.limbName)
end

---@param args receiveExecuteAmputationActionParams
function ClientRelayCommands.ReceiveExecuteAmputationAction(args)
    local dcInst = DataController.GetReady(getPlayer():getUsername())
    if not dcInst or dcInst:getIsCut(args.limbName) then return end
    local handler = InitAmputationHandler(args.limbName, args.surgeonNum)
    handler:execute(args.damagePlayer)
end

function ClientRelayCommands.FinalizeAmputationAction(args)
    ClientRelayCommands.ReceiveCache(args)
end

--* APPLY RELAY *--
function ClientRelayCommands.ReceiveApplyFromServer(args)
    if not args or not args.patientUsername then return end
    local key = CommandsData.GetKey(args.patientUsername)
    ModData.request(key)
end

function ClientRelayCommands.ReceiveCache(args)
    if not args or not args.patientUsername then return end
    local CachedDataHandler = require("TOC/Handlers/CachedDataHandler")
    CachedDataHandler.ApplyFromServer(args.patientUsername, args.cache)
    if getPlayer() and getPlayer():getUsername() == args.patientUsername then
        CachedDataHandler.OverrideInteractionsKey()
    end
end

--* WEAR AMPUTATION ITEM *--
function ClientRelayCommands.ReceiveWearAmputation(args)
    if not args or not args.itemName then return end
    AmputationHandler.WearAmputationItem(getPlayer(), args.itemName)
end

--* TOC+ *--

---@param args receiveSurgeryResultParams
function ClientRelayCommands.ReceiveSurgeryResult(args)
    if not args or not args.limbName then return end
    Messages.SurgeryResult(getPlayer(), args.limbName, args.severity or 0, args.cure)
end

---@param args receivePlusMessageParams
function ClientRelayCommands.ReceivePlusMessage(args)
    if not args or not (args.text or args.key) then return end
    Messages.Say(getPlayer(), args.key and getText(args.key) or args.text, args.bad)       -- key: translated here (3.5.0)
end

---3.5.0: someone signed the prosthesis you wear
---@param args receiveSignatureParams
function ClientRelayCommands.ReceiveSignature(args)
    if not args or not args.itemId or not getPlayer() then return end
    local Decor = require("TOC/Plus/ProsthesisDecor")
    local item = getPlayer():getInventory():getItemWithIDRecursiv(args.itemId)
    if not item or not Decor.IsDecorable(item) or type(args.signs) ~= "table" then return end
    item:getModData().TOCSigns = args.signs
    if Decor.Refresh(item) then getPlayer():resetModelNextFrame() end
    Messages.Say(getPlayer(), getText("IGUI_TOC_SignedYou", args.name or "?"), false)
end

---@param args receiveZombieCrawlerParams
function ClientRelayCommands.ReceiveZombieCrawler(args)
    if not args or not args.zombieID then return end
    pcall(function()
        local list = getCell():getZombieList()
        for i = 0, list:size() - 1 do
            local z = list:get(i)
            if z and z:getOnlineID() == args.zombieID then
                require("TOC/Plus/ZombieCrawl").Make(z)                -- 3.3.11
                return
            end
        end
    end)
end

---3.6.0: paint, stickers or shoe/foot choice changed on a piece somebody is wearing
---@param args receiveLookParams
function ClientRelayCommands.ReceiveLook(args)
    require("TOC/Plus/LookSync").Receive(args)
end

--* TRIGGERED BY ADMINS *--
function ClientRelayCommands.ReceiveExecuteInitialization()
    local LocalPlayerController = require("TOC/Controllers/LocalPlayerController")
    LocalPlayerController.InitializePlayer(true)
end

-------------------------

local function OnServerRelayCommand(module, command, args)
    if module == CommandsData.modules.TOC_RELAY and ClientRelayCommands[command] then
        local ok, err = pcall(ClientRelayCommands[command], args)
        if not ok then print("[TOC+] client relay '" .. tostring(command) .. "' failed: " .. tostring(err)) end
    end
end

Events.OnServerCommand.Add(OnServerRelayCommand)

return ClientRelayCommands
