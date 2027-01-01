# type: ignore[unused]
import re
from pathlib import Path
import os


def wow_project_id():
    """
    Parse lua code and get WOW_PROJECT_ID
    :return:
    """

    def error(text):
        raise RuntimeError(text)

    file = Path(__file__).parent.parent.joinpath('wow_api', 'constants.lua')

    data = file.read_text()
    matches = re.findall(r'(WOW_PROJECT_\w+)\s*=\s*(\d+)', data)
    assignments = {value: int(key) for value, key in matches}

    matches = re.search(r"if os.getenv\('GAME_VERSION'\).+?end", data, re.DOTALL)
    logic = matches.group(0).replace(' then', ':').replace('_G.', '').replace('elseif', 'elif').replace('end',
                                                                                                        '').replace(
        'else', 'else:')
    assignments['WOW_PROJECT_ID'] = None

    exec(logic, locals=assignments)
    return assignments['WOW_PROJECT_ID']


if __name__ == '__main__':
    print(wow_project_id())
