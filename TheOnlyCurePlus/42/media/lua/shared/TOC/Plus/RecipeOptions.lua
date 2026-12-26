-- TOC+ 3.6.0 (Workshop, for role play servers set in 1993): sandbox options that take the cybernetic and the chainsaw
-- prostheses out of the crafting menu. They are not found as loot, so nobody can get one that way. The pieces that already
-- exist keep working. Global on purpose: the recipes name these functions.
--  * OnAddToMenu hides the recipe from the list (client). The game looks that one up by its whole name (rawget): no dots,
--    and a name that is not found hides the recipe for everybody
--  * OnTest is asked for every ingredient, also by the server and by the menu of an item: with "no" it cannot be crafted

TOC_RecipeOptions = {}
local R = TOC_RecipeOptions

---@param name string
---@return boolean
local function allowed(name)
    return not (SandboxVars and SandboxVars.TOC and SandboxVars.TOC[name] == false)
end

---@return boolean
function R.Cyber() return allowed("CyberProstheses") end

---@return boolean
function R.Chainsaw() return allowed("ChainsawProsthesis") end

TOC_RecipeOptions_Cyber, TOC_RecipeOptions_Chainsaw = R.Cyber, R.Chainsaw

return TOC_RecipeOptions
