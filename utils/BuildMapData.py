from functools import cached_property

try:
    from tables.helpers import WowTableHelpers
except ImportError:
    from .tables.helpers import WowTableHelpers


class BuildMapData(WowTableHelpers):
    @cached_property
    def map_to_area(self):
        return {row['UiMapID']: row['AreaID'] for row in self.map_assignment}

    def map_info(self):
        table = self.get_db_table('uimap')
        maps = {}
        for row in table:
            maps[int(row['ID'])] = dict(row)
        return maps

    def area_info(self):
        import json
        with open(self.file_name('MapToZone', 'json')) as fp:
            map_to_zone = json.load(fp)
            zone_to_map = dict(zip(map_to_zone.values(), map_to_zone.keys()))
        table = self.get_db_table('areatable')
        map_info = {}
        for row in table:
            zone_id = int(row['ID'])
            row['zoneID'] = zone_id
            if zone_id not in zone_to_map:
                if int(row['ParentAreaID']) in zone_to_map:
                    map_id = zone_to_map[int(row['ParentAreaID'])]
                    if map_id in map_info:
                        continue
                else:
                    # print('No map for Zone %d %s' % (zone_id, row['ZoneName']))
                    continue
            else:
                map_id = int(zone_to_map[zone_id])
            map_info[map_id] = dict(row)

        return map_info


if __name__ == "__main__":
    build = BuildMapData()
    print('Game version', build.game_version)

    build.save(build.map_to_area, 'MapToZone')
    build.save(build.map_info(), 'MapInfo')
    build.save(build.area_info(), 'AreaInfo')
