from functools import cached_property, cache
from typing import Any

from utils.tables.WoWTables import WowTablesCache


class WowTableHelpers(WowTablesCache):
    def table_list(self, table: str) -> list[dict]:
        return self.convert_types(self.get_db_table(table))

    def table_dict(self, table: str, key: str = 'ID') -> dict:
        return {row[key]: row for row in self.convert_types(self.get_db_table(table))}

    @cached_property
    def area(self):
        return self.table_dict('AreaTable')

    @cached_property
    def character_classes(self):
        return self.table_list('ChrClasses')

    @cached_property
    def creature_families(self):
        return self.table_list('CreatureFamily')

    @cached_property
    def pet_food(self) -> list[dict]:
        return self.table_list('ItemPetFood')

    @cached_property
    def skill_line(self) -> dict[int, dict]:
        return self.table_dict('SkillLine')

    @cached_property
    def skill_line_ability(self):
        return self.table_list('SkillLineAbility')

    @cached_property
    def spell(self) -> dict[int, dict]:
        return self.table_dict('Spell')

    @cached_property
    def spell_categories(self):
        categories = {}
        for row in self.table_list('SpellCategories'):
            categories.setdefault(row['SpellID'], []).append(row)
        return categories

    @cached_property
    def spell_class_options(self):
        return self.table_dict('SpellClassOptions', 'SpellID')

    @cached_property
    def spell_levels(self) -> dict[int, dict[str, Any]]:
        return self.table_dict('SpellLevels', 'SpellID')

    @cache
    def spell_misc(self, key='ID'):
        return self.table_dict('SpellMisc', key)

    @cached_property
    def spell_misc_spell_id(self):
        return self.spell_misc('SpellID')

    @cached_property
    def spell_icon(self):
        return {row['SpellID']: row['SpellIconFileDataID'] for row in self.spell_misc().values()}

    @cached_property
    def spell_name(self):
        return {row['ID']: row['Name_lang'] for row in self.table_list('SpellName')}

    @cached_property
    def map(self):
        return self.table_dict('UiMap')

    @cached_property
    def map_assignment(self):
        return self.table_list('UiMapAssignment')
