DOMAIN = 'orange_refurbished_monitor'
URL = 'https://refurbished.orange.be/nl/onze-refurbished-spelconsoles?model%5B0%5D=PlayStation+5&model%5B1%5D=PlayStation+5+Slim&model%5B2%5D=PlayStation+5+Slim+Digital+Edition'
MODELS = (
    ('PlayStation 5 Slim 1TB', '/playstation-5-slim-1tb-wit', '1TB'),
    ('PlayStation 5 Slim Digital Edition 1TB', '/playstation-5-slim-digital-edition-1tb-wit', '1TB'),
    ('PlayStation 5 Slim Digital Edition 825GB', '/playstation-5-slim-digital-edition-825gb-wit', '825GB'),
    ('PlayStation 5 825GB', '/playstation-5-825gb-wit', '825GB'),
)
XBOX_URL = 'https://refurbished.orange.be/nl/onze-refurbished-spelconsoles/xbox'
MODELS += (('Xbox Series X 1TB Zwart (discdrive)', '/xbox-series-x-1tb-zwart', '1TB'),)
NAME = 'Orange Refurbished Monitor'
MODEL_KEYS = ('ps5_slim','ps5_slim_digital_1tb','ps5_slim_digital_825gb','ps5','xbox_series_x')
MODEL_IDS = [m[1] for m in MODELS]

def settings(entry):
    data = {**entry.data, **entry.options}
    return {'notify': data.get('notify',''), 'scene': data.get('scene',''),
            'notify_enabled': data.get('notify_enabled',bool(data.get('notify'))),
            'scene_enabled': data.get('scene_enabled',bool(data.get('scene'))),
            'interval': int(data.get('interval',30)),
            'models': [s for s in data.get('models',MODEL_IDS) if s in MODEL_IDS]}

# Read-only catalogues for manually requested diagnostics, never normal monitoring.
TEST_GROUPS = (
    ('Nintendo Switch Lite', 'https://refurbished.orange.be/nl/onze-refurbished-spelconsoles/nintendo/switch-lite',
     tuple(('Switch Lite 32GB', '/switch-lite-32gb-'+c, '32GB') for c in ('groen','geel','grijs','rood','blauw'))),
    ('iPhone 13', 'https://refurbished.orange.be/nl/onze-refurbished-smartphones/apple/iphone-13',
     tuple(('iPhone 13 128GB', '/iphone-13-128gb-'+c, '128GB') for c in ('roze','wit'))),
)
