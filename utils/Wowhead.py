import json
import os
import re
import subprocess

import requests

from . import WoWBuildUtils


class Wowhead(WoWBuildUtils):
    paths = {
        'classic': 'classic',
        'bcc': 'tbc',
        'wrath': 'wotlk',
        'cata': 'cata',
        'mists': 'mop-classic',
        'forever': 'forever',
        'retail': ''
    }

    def query(self, url=None, game=None, element=None, key=None, language: str = None, uri=None):
        url = self._get_url(url, game, element, key, language, uri)
        return self.session.get(url)

    def _get_url(self, url=None, game=None, element=None, key=None, language: str = None, uri=None):
        if not game:
            game = self.game_version or os.getenv('GAME_VERSION') or 'tbc'

        if game not in self.paths:
            raise ValueError('Unknown game version %s' % game)
        else:
            domain = self.paths[game]

        if not url:
            url = 'https://www.wowhead.com'
            if domain != '':
                url += '/%s' % domain
            if language:
                url += '/%s' % language
            if element and key:
                url += '/%s=%d' % (element, key)
            elif element:
                url += '/%s' % element

            if uri:
                url += uri
        return url

    @staticmethod
    def clean_json(json_string):
        # Fix unquoted keys
        # json_string = re.sub(r',(\s*)([^"]+?):', r',\1"\2":', json_string)
        json_string = re.sub(r',(\s*)([^"]+?):(\s?(?:\[.+?]|["a-zA-Z0-9]+))', r',\1"\2":\3', json_string)
        # Pattern matches too much when two keys missing quotes
        json_string = re.sub(r',(\s*)([^"]+?):(\s?(?:\[.+?]|["a-zA-Z0-9]+))', r',\1"\2":\3', json_string)
        # json = str_replace("'", '',json) # Remove single quotes
        json_string = re.sub(r'/"([0-9]+],)(pctstack":{)([0-9]+)/', '$1"$2"$3"', json_string)
        return json_string

    @staticmethod
    def get_js_variable(js, variable):
        matches = re.search(r'(?:var|let|const)\s?%s\s?=\s?(.+?);' % variable, js)
        return matches.group(1)

    @staticmethod
    def parse_js_array_variable(js, variable):
        js_array = Wowhead.get_js_variable(js, variable)
        js = 'var data = ' + js_array
        return Wowhead.js_array_to_json(js, 'data')

    @staticmethod
    def js_array_to_json(array, name=None):
        if not name:
            matches = re.search(r'var (\w+)\s?=', array)
            name = matches.group(1)
        js = array
        js += ';\nconsole.log(JSON.stringify(%s))' % name
        p = subprocess.Popen(['node'], stdout=subprocess.PIPE, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
        response = p.communicate(input=js.encode())
        if p.returncode == 0:
            return json.loads(response[0])
        else:
            raise RuntimeError(response[1].decode())

    @staticmethod
    def get_list_view(response: requests.Response, list_id):
        pattern = r'new Listview\(({.+id\W+[\'"]%s[\'"].+})' % list_id
        match = re.search(pattern, response.text)
        if not match:
            raise ValueError('No list with id %s' % list_id)
        try:
            js = '''const Listview = {extraCols:{}};
            const listview = ''' + match[1]
            return Wowhead.js_array_to_json(js, 'listview')['data']
        except json.decoder.JSONDecodeError as e:
            print(match[1])
            raise e

    @staticmethod
    def get_json_listview(response: requests.Response, list_id: str):
        match = re.search(r'id="data\.page\.listPage\.listviews">(.+)<', response.text)
        data = json.loads(match.group(1))
        for listview in data:
            if listview['id'] == list_id:
                return listview['data']
        raise ValueError('No list with id %s' % list_id)

    @staticmethod
    def get_list_data(response: requests.Response, name):
        matches = re.search(r'var %s\s?=\s?(\[.+])' % name, response.text)
        return Wowhead.js_array_to_json(matches.group(0), name)

    @staticmethod
    def get_gatherer_data(response: requests.Response):
        matches = re.search(r'WH\.Gatherer\.addData\(.+?({.+})\);', response.text)
        return json.loads(matches.group(1))
