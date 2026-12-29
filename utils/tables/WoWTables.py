import csv
import json
import os
import pickle
import re
import warnings
from pathlib import Path

import requests
from packaging.version import Version

from . import WoWBuildUtils


class WoWTables(WoWBuildUtils):
    major: int
    wow_tools_host = os.getenv('WOW_TOOLS', None) or 'http://127.0.0.1:5000'

    def __init__(self, data_folder=None, build_number=None, locale=None, game=None):
        super().__init__(data_folder, game)
        self.build_number = build_number
        self.locale = locale or 'enUS'
        self.branch, self.major = self.translate_build(self.game_version)
        if self.locale != 'enUS':
            self.select_build()

    @staticmethod
    def translate_build(product):
        if product == 'classic':
            return 'wow_classic_era', 1
        elif product == 'forever':
            return 'wowf', 1
        elif product == 'bcc':
            return 'wow_anniversary', 2
        elif product == 'wrath':
            return 'wow_classic', 3
        elif product == 'cata':
            return 'wow_classic', 4
        elif product == 'mists':
            return 'wow_classic', 5
        elif product == 'retail':
            return 'wow', 12
        else:
            raise AttributeError('Unknown product name')

    def get_json(self, uri: str) -> dict:
        url = '%s/%s' % (self.wow_tools_host, uri)
        response = self.get(url)
        response.raise_for_status()
        return response.json()

    def select_build(self, branch=None):
        url = '%s/casc/switchProduct?product=%s' % (self.wow_tools_host, branch or self.branch)
        response = self.get(url)
        response.raise_for_status()

    def get_builds(self):
        url = '%s/casc/listManifests' % self.wow_tools_host
        return self.get(url).json()

    def select_game_version(self, game):
        super().select_game_version(game)
        if game:
            game, self.major = self.translate_build(game)

    @staticmethod
    def convert_types(table_data):
        """
        Convert types in table data
        """
        data = []
        for row in table_data:
            row_out = {}
            for field, value in row.items():
                try:
                    value = int(value)
                except ValueError:
                    pass

                matches = re.match(r'(.+)\[(\d+)]$', field)
                if matches:
                    name, pos = matches.groups()
                    row_out.setdefault(name, []).append(value)
                    pass
                else:
                    row_out[field] = value

            data.append(row_out)
        return data

    def get_table_build(self, table: str, locale: str = None):
        response = self.get_json('listfile/db2/%s/versions' % table.lower())
        for build_info in response:
            build = build_info['Item1']
            status = build_info['Item2']

            if (locale or self.locale) != 'enUS' and status != 'CASC':
                continue  # Localized data is only available from CASC

            build_obj = Version(build)
            if self.game_version == 'forever' and build_obj.minor < 60:
                continue
            if self.game_version == 'classic' and build_obj.minor >= 60:
                continue
            if build_obj.major == self.major:
                return build
        raise RuntimeError('No build found with major version %d' % self.major)

    def get_db_table(self, table, locale: str = None):
        if not locale:
            locale = self.locale

        build = self.get_table_build(table, locale)
        print('Get table %s for build %s' % (table, build))
        url = '%s/dbc/export/?name=%s&build=%s' % (self.wow_tools_host, table, build)
        if locale:
            url += '&locale=%s' % locale
        response = self.get(url)
        if response.status_code == 200:
            return csv.DictReader(response.text.splitlines())
        else:
            raise RuntimeError('Status code %d, URL %s' % (response.status_code, url))

    def get_db_table_cache(self, table_name):
        warnings.deprecated("Use WoWTablesCache class")
        build_num = self.get_table_build(table_name)
        file = '%s_%s.json' % (table_name, build_num)
        file = os.path.join(self.data_folder, file)
        if os.path.exists(file):
            try:
                with open(file, 'r') as fp:
                    return json.load(fp)
            except json.JSONDecodeError:
                pass
        table_data = list(self.get_db_table(table_name))
        with open(file, 'w') as fp:
            json.dump(table_data, fp)
        return table_data


class WowTablesCache(WoWTables):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._cache_path = Path(os.getenv('TABLE_CACHE_PATH', ''))

    def get_db_table(self, table, locale=None):
        if not locale:
            locale = self.locale

        build = self.get_table_build(table, locale)
        cache_folder = self._cache_path.joinpath(locale, build)
        cache_file = cache_folder.joinpath(table).with_suffix('.pickle')

        if cache_file.exists():
            with cache_file.open('rb') as fp:
                return pickle.load(fp)
        else:
            data = list(super().get_db_table(table, locale))
            cache_folder.mkdir(parents=True, exist_ok=True)
            with cache_file.open('wb') as fp:
                pickle.dump(data, fp)
            return data
