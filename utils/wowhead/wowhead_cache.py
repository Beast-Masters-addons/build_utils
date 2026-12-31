import requests_cache

from ..Wowhead import Wowhead


class WowheadCache(Wowhead):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.session = requests_cache.CachedSession('wowhead')
        self.session.headers['User-Agent'] = self.user_agent
