_G.C_Spell = {}

local spell_data = {
    [186257] = {
        castTime = 0,
        name = "Aspect of the Cheetah",
        minRange = 0,
        originalIconId = nil,
        iconID = 132242,
        maxRange = 0,
        spellId = 186257,
    },
    [17257] = {
        castTime = 0,
        name = "Bite",
        minRange = 0,
        originalIconId = nil,
        iconID = 132278,
        maxRange = 0,
        spellId = 17257,
    },
    [24497] = {
        castTime = 0,
        name = "Arcane Resistance",
        minRange = 0,
        originalIconId = nil,
        iconID = 136096,
        maxRange = 0,
        spellId = 24497,
    }
}

function _G.C_Spell.GetSpellInfo(spell)
    return spell_data[spell]
end
