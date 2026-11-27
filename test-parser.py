#!/usr/bin/env python3
"""Standalone: python3 test-parser.py [path-to-real-orange.html]. No HA needed."""
import importlib, pathlib, sys, types
root=pathlib.Path(__file__).parent/'custom_components'/'orange_refurbished_monitor'
pkg=types.ModuleType('orange_refurbished_monitor'); pkg.__path__=[str(root)]; sys.modules[pkg.__name__]=pkg
parse=importlib.import_module('orange_refurbished_monitor.parser').parse
MODELS=importlib.import_module('orange_refurbished_monitor.const').MODELS

def fixture(available=(),missing=()):
    return '<ul>'+''.join(f'<li class="product-item"><a href="/nl{s}">{name}</a><span>{"" if i in available else "Uitverkocht"}</span></li>' for i,(name,s,_) in enumerate(MODELS) if i not in missing)+'</ul>'
if len(sys.argv)>1:
    print('Beschikbaar:',parse(pathlib.Path(sys.argv[1]).read_text(encoding='utf-8',errors='replace')))
else:
    assert parse(fixture())==[]
    assert [p['name'] for p in parse(fixture((0,2)))]==[MODELS[0][0],MODELS[2][0]]
    for html in ('<html>503 onderhoud</html>', fixture(missing=(2,)),fixture()+fixture((0,))):
        try: parse(html)
        except ValueError: pass
        else: raise AssertionError('Onbetrouwbare pagina geaccepteerd')
    xbox = MODELS[4:]
    digital = '<li class="product-item"><a href="/nl/xbox-series-x-digital-edition-1tb-wit">Xbox Series X Digital Edition 1TB</a></li>'
    assert parse(fixture((4,))+digital,xbox)[0]['slug']==xbox[0][1]
    assert parse(fixture()+digital,xbox)==[]
    assert parse(fixture((0,4),missing=(1,2,3)),(MODELS[0],MODELS[4]))==[{'name':m[0],'url':'https://refurbished.orange.be/nl'+m[1],'slug':m[1]} for m in (MODELS[0],MODELS[4])]
    try: parse(digital,xbox)
    except ValueError: pass
    else: raise AssertionError('Digital Edition accepted as disc')
    print('OK: uitverkocht, meerdere hits, onderhoud, ontbrekende kaart, tegenstrijdige kaarten')
