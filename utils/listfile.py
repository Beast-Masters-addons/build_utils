import csv
import datetime
import os.path
from pathlib import Path

import requests

url = 'https://github.com/wowdev/wow-listfile/releases/latest/download/community-listfile.csv'


def download_listfile(path: Path = None):
    if not path:
        path = Path('community-listfile.csv')

    headers = {}
    time_format = '%a, %d %b %Y %H:%M:%S GMT'
    if path.exists():
        timestamp = os.path.getmtime(path)
        mtime_obj = datetime.datetime.fromtimestamp(timestamp)
        time_str = mtime_obj.strftime(time_format)
        headers['If-Modified-Since'] = time_str

    with requests.get(url, stream=True, headers=headers) as response:
        if response.status_code == 304:
            exit(0)
        response.raise_for_status()
        with path.open('wb') as fp:
            for chunk in response.iter_content(chunk_size=8192):
                fp.write(chunk)
        modified = response.headers.get('Last-Modified')
        modified_obj = datetime.datetime.strptime(modified, time_format)
        os.utime(path, (modified_obj.timestamp(), modified_obj.timestamp()))


def files(path: Path = None, file_filter=None):
    if not path:
        path = Path('community-listfile.csv')
    file = {}
    with path.open(newline='\r\n') as fp:
        data = csv.reader(fp, delimiter=';')
        for line in data:
            file_id, file_path = line
            if file_filter and file_filter not in file_path:
                continue
            file[int(file_id)] = file_path
    return file


def icons(path: Path = None):
    data = files(path, 'icons')
    return {file_id: os.path.basename(file_name).replace('.blp', '') for file_id, file_name in data.items()}


if __name__ == '__main__':
    download_listfile()
