#!/usr/bin/env python3
"""Offline regression tests with saved real HTML and mocked HA actions."""
import asyncio, importlib, pathlib, sys, types
from unittest.mock import AsyncMock, Mock
root=pathlib.Path(__file__).parent/'custom_components'
sys.path.insert(0,str(root))
# Stub only the HA imports; no running HA instance or requests.
for name in ('homeassistant','homeassistant.helpers','homeassistant.helpers.aiohttp_client','homeassistant.helpers.storage','homeassistant.helpers.dispatcher'):
    sys.modules[name]=types.ModuleType(name)
sys.modules['homeassistant.helpers.aiohttp_client'].async_get_clientsession=Mock()
sys.modules['homeassistant.helpers.storage'].Store=Mock()
sys.modules['homeassistant.helpers.dispatcher'].async_dispatcher_send=Mock()
try: import aiohttp
except ImportError: sys.modules['aiohttp']=types.ModuleType('aiohttp')
mod=importlib.import_module('orange_refurbished_monitor')
from orange_refurbished_monitor.const import MODELS, TEST_GROUPS
from orange_refurbished_monitor.parser import parse
if len(sys.argv)>1:
    folder=pathlib.Path(sys.argv[1])
    html={name:(folder/(name+'.html')).read_text(encoding='utf-8') for name in ('playstation','xbox','switch-lite','iphone-13')}
else:
    def fixture(models, available=()):
        return '<ul>'+''.join(f'<li class="product-item"><a href="/nl{slug}">{name}</a><span>{"" if slug in available else "Uitverkocht"}</span></li>' for name,slug,_ in models)+'</ul>'
    html={'playstation':fixture(MODELS[:4]),'xbox':fixture(MODELS[4:]),'switch-lite':fixture(TEST_GROUPS[0][2],('/switch-lite-32gb-groen',)), 'iphone-13':fixture(TEST_GROUPS[1][2],('/iphone-13-128gb-roze','/iphone-13-128gb-wit'))}
assert parse(html['playstation'],MODELS[:4])==[]
assert parse(html['xbox'],MODELS[4:])==[]
switch=parse(html['switch-lite'],TEST_GROUPS[0][2]); phone=parse(html['iphone-13'],TEST_GROUPS[1][2])
assert [p['slug'] for p in switch]==['/switch-lite-32gb-groen']
assert {p['slug'] for p in phone}=={'/iphone-13-128gb-roze','/iphone-13-128gb-wit'}
# Explicit class signals independently of visible text.
for marker in ('outofstock','etiquette-oos'):
    name,slug,_=MODELS[0]
    assert parse(f'<li class="product-item {marker}"><a href="/nl{slug}">{name}</a></li>',MODELS[:1])==[]
print('OK: HTML (5 doelconsoles uitverkocht, 3 positieve testproducten), CSS-signalen')
async def run():
    entry=types.SimpleNamespace(entry_id='test',data={'notify':'notify.mobile_app_test','scene':'scene.test'},options={})
    m=mod.Monitor(Mock(),entry)
    m.active={'existing'}; m.pending=[{'test':True}]; m.checks=42; m.enabled=False
    m.publish=Mock(); m.notify=AsyncMock(); m.activate_scene=AsyncMock()
    m.fetch=AsyncMock(return_value=switch)
    await m.live_test()
    assert m.live_test_status=='geslaagd' and m.live_test_product=='Switch Lite 32GB Groen'
    assert m.notify.await_args.args[1]==switch[0]['url'] and m.notify.await_args.args[2]=='orange-live-test'
    m.activate_scene.assert_awaited_once_with('scene.test')
    assert m.active=={'existing'} and m.pending==[{'test':True}] and m.checks==42 and not m.enabled
    m.fetch=AsyncMock(side_effect=[[],phone]); await m.live_test(); assert m.live_test_product=='iPhone 13 128GB Roze'
    m.fetch=AsyncMock(side_effect=[[],[]]); m.notify.reset_mock(); m.activate_scene.reset_mock(); await m.live_test()
    assert m.live_test_status=='geen testvoorraad'; m.notify.assert_not_awaited(); m.activate_scene.assert_not_awaited()
    m.fetch=AsyncMock(side_effect=[ValueError('onderhoud'),[]]); await m.live_test(); assert m.live_test_status=='onbeslist: controlefout'
    entry.options={'notify_enabled':False,'scene_enabled':False}; m.fetch=AsyncMock(return_value=switch); await m.live_test()
    assert m.live_test_status=='voorraad herkend; actie(s) overgeslagen'; m.notify.assert_not_awaited(); m.activate_scene.assert_not_awaited()
    entry.options={}; m.notify.side_effect=RuntimeError('offline'); await m.live_test(); assert m.live_test_status=='actiefout' and m.live_test_scene=='aanroep geslaagd'
    print('OK: live-test met gesimuleerde HA-acties, fallback, geen voorraad, fout, uitgeschakelde acties, onafhankelijke scene en behoud productiegegevens')
asyncio.run(run())
