local BaseHandler = require("TOC/UI/Interactions/HealthPanelBaseHandler")
local CommonMethods = require("TOC/CommonMethods")
local DataController = require("TOC/Controllers/DataController")
local Rehab = require("TOC/Plus/Rehab")
local RehabExerciseAction = require("TOC/TimedActions/RehabExerciseAction")
local StaticData = require("TOC/StaticData")
-------------------------

-- TOC+ (3.4.0): "Rehabilitation exercises" on an amputated limb of your own body.
---@class RehabInteractionHandler : BaseHandler
local RehabInteractionHandler = BaseHandler:derive("RehabInteractionHandler")

function RehabInteractionHandler:new(panel, bodyPart)
    local o = BaseHandler.new(self, panel, bodyPart)
    o.items.ITEMS = {}
    o.limbName = CommonMethods.GetLimbNameFromBodyPart(bodyPart)
    o.group = o.limbName and StaticData.LIMBS_TO_AMP_GROUPS_MATCH_IND_STR[o.limbName] or nil
    return o
end

function RehabInteractionHandler:checkItem(item) end

function RehabInteractionHandler:isValid()
    if not Rehab.Enabled() or not self.group or self:getDoctor() ~= self:getPatient() then return false end
    local dcInst = DataController.GetReady(self:getPatient():getUsername())
    return dcInst ~= nil and dcInst:getIsCut(self.limbName) and dcInst:getIsVisible(self.limbName) and dcInst:getRehab(self.group) < 100
end

function RehabInteractionHandler:addToMenu(context)
    if not self:isValid() then return end
    local option = context:addOption(getText("ContextMenu_TOC_Rehab"), self, self.onMenuOptionSelected)
    local key, arg = RehabExerciseAction.Blocked(self:getPatient(), self.group)
    local tip = ISToolTip:new(); tip:initialise(); tip:setVisible(false)
    tip.description = arg and getText(key, arg) or getText(key or "Tooltip_TOC_Rehab")
    option.toolTip = tip
    option.notAvailable = key ~= nil
end

function RehabInteractionHandler:perform(previousAction)
    ISTimedActionQueue.addAfter(previousAction, RehabExerciseAction:new(self:getPatient(), self.limbName, self.group, self.bodyPart))
end

return RehabInteractionHandler
