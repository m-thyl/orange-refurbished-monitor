import asyncio
import logging
import time
from datetime import datetime, timezone
from urllib.parse import urlsplit
from contextlib import suppress
import aiohttp
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.storage import Store
from homeassistant.helpers.dispatcher import async_dispatcher_send
from .const import DOMAIN, URL, XBOX_URL, MODELS, NAME, settings, TEST_GROUPS
from .parser import parse

_LOG = logging.getLogger(__name__)
PLATFORMS = ['sensor','switch','button','number','select']

def now(): return datetime.now(timezone.utc).isoformat()

async def async_setup_entry(hass, entry):
    if entry.title != NAME: hass.config_entries.async_update_entry(entry,title=NAME)
    monitor = Monitor(hass,entry)
    await monitor.load()
    entry.runtime_data = monitor
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(options_updated))
    monitor.task = entry.async_create_background_task(hass, monitor.run(), NAME)
    return True

async def async_unload_entry(hass, entry):
    if not await hass.config_entries.async_unload_platforms(entry, PLATFORMS): return False
    task = entry.runtime_data.task
    if task:
        task.cancel()
        with suppress(asyncio.CancelledError): await task
    return True

async def async_remove_entry(hass, entry):
    await Store(hass, 1, DOMAIN + "_" + entry.entry_id).async_remove()

async def options_updated(hass,entry):
    m=entry.runtime_data
    m.next_retry=0; m.wake.set(); m.publish()

class Monitor:
    def __init__(self,hass,entry):
        self.hass, self.entry = hass,entry
        self.signal = DOMAIN + '_' + entry.entry_id
        self.store = Store(hass,1,DOMAIN+'_'+entry.entry_id)
        self.session = async_get_clientsession(hass)
        self.wake = asyncio.Event(); self.task = None
        self.enabled = False; self.manual = False; self.errors = 0; self.checks = 0
        self.status = 'gepauzeerd'; self.detail = ''; self.last_success = None; self.last_check = None
        self.last_hit = None; self.last_product = None; self.last_url = None
        self.active = set(); self.products = []; self.pending = []; self.next_retry = 0; self.next_check = None
        self.test_error = None; self.notify_error = None; self.save_lock = asyncio.Lock()
        self.live_test_lock = asyncio.Lock(); self.live_test_status = "nog niet getest"
        self.live_test_at = None; self.live_test_product = None; self.live_test_url = None
        self.live_test_push = "niet uitgevoerd"; self.live_test_scene = "niet uitgevoerd"; self.live_test_detail = ""
    @property
    def config(self): return settings(self.entry)
    def update(self, **changes):
        self.hass.config_entries.async_update_entry(self.entry,options={**self.config,**changes})
        self.next_retry=0; self.wake.set(); self.publish()
    async def reconcile(self):
        cfg=self.config; selected=set(cfg['models']); changed=False
        if self.active-selected:
            self.active.intersection_update(selected); changed=True
        self.products=[p for p in self.products if p['slug'] in selected]
        for q in list(self.pending):
            if q['slug'] not in selected:
                self.pending.remove(q); changed=True; continue
            for key in ('notify','scene'):
                if not cfg[key+'_enabled'] and not q[key]: q[key]=True; changed=True
            if q['notify'] and q['scene']: self.pending.remove(q); changed=True
        if changed: await self.save()
    async def load(self):
        d = await self.store.async_load() or {}
        self.enabled = d.get('enabled',False); self.active = set(d.get('active',[])); self.pending = d.get('pending',[])
        self.last_hit = d.get('last_hit'); self.last_product = d.get('last_product'); self.last_url = d.get('last_url')
        self.status = 'opstarten' if self.enabled else 'gepauzeerd'
    async def save(self):
        async with self.save_lock:
            await self.store.async_save({'enabled':self.enabled,'active':sorted(self.active),'pending':[dict(q) for q in self.pending],'last_hit':self.last_hit,'last_product':self.last_product,'last_url':self.last_url})
    def publish(self): async_dispatcher_send(self.hass,self.signal)
    async def set_enabled(self,value):
        self.enabled=value
        if not value: self.status='gepauzeerd'; self.next_check=None
        await self.save(); self.wake.set(); self.publish()
    def request(self,reset=False):
        if reset: self.errors=0; self.next_retry=0
        self.manual=True; self.wake.set(); self.publish()
    async def notify(self,name,url,tag):
        service=self.config['notify'].split('.',1)[1]
        async with asyncio.timeout(12):
            await self.hass.services.async_call('notify',service,{'title':('Orange Refurbished LIVE-TEST' if tag == 'orange-live-test' else 'Orange Refurbished testmelding' if tag == 'orange-test' else '🎮 Console op voorraad bij Orange'),'message':name,'data':{'url':url,'tag':tag}},blocking=True)
    async def test(self):
        try:
            if not self.config['notify']: raise ValueError('Kies eerst een meldingsapparaat')
            await self.notify('Test: tik om Orange te openen',URL,'orange-test'); self.test_error=None
        except Exception as exc: self.test_error=str(exc)[:300]; _LOG.warning('Testmelding mislukt: %s',exc)
        self.publish()
    async def activate_scene(self, scene):
        async with asyncio.timeout(12):
            await self.hass.services.async_call('scene','turn_on',{'entity_id':scene},blocking=True)
    async def live_test(self):
        # Independent from stock history, production queue, counters and pause state.
        if self.live_test_lock.locked(): return
        async with self.live_test_lock:
            self.live_test_at=now(); self.live_test_status='bezig'
            self.live_test_product=None; self.live_test_url=None
            self.live_test_push='niet uitgevoerd'; self.live_test_scene='niet uitgevoerd'
            self.live_test_detail=''; self.publish()
            problems=[]; checked=0; hit=None
            try:
                for label,url,models in TEST_GROUPS:
                    try:
                        products=await self.fetch(url,models); checked+=1
                    except Exception as exc:
                        problems.append(f'{label}: {type(exc).__name__}: {exc}'[:300]); continue
                    if products:
                        hit=products[0]; break
                if not hit:
                    self.live_test_status='geen testvoorraad' if checked==len(TEST_GROUPS) else 'onbeslist: controlefout'
                    self.live_test_detail='Geen positief testproduct gevonden. '+ '; '.join(problems)
                    return
                color=hit['slug'].rsplit('-',1)[-1].capitalize()
                name=hit['name']+' '+color
                self.live_test_product=name; self.live_test_url=hit['url']; self.publish()
                cfg=self.config
                if cfg['notify_enabled']:
                    try:
                        if not cfg['notify']: raise ValueError('Geen meldingsapparaat gekozen')
                        await self.notify('TEST: '+name+' is volgens Orange beschikbaar. Dit is geen PS5/Xbox-voorraadmelding.',hit['url'],'orange-live-test')
                        self.live_test_push='aanroep geslaagd'
                    except Exception as exc:
                        self.live_test_push='mislukt'; problems.append('Push: '+str(exc)[:250])
                else: self.live_test_push='overgeslagen (uitgeschakeld)'
                cfg=self.config
                if cfg['scene_enabled']:
                    try:
                        if not cfg['scene']: raise ValueError('Geen scene gekozen')
                        await self.activate_scene(cfg['scene']); self.live_test_scene='aanroep geslaagd'
                    except Exception as exc:
                        self.live_test_scene='mislukt'; problems.append('Scene: '+str(exc)[:250])
                else: self.live_test_scene='overgeslagen (uitgeschakeld)'
                if 'mislukt' in (self.live_test_push,self.live_test_scene):
                    self.live_test_status='actiefout'
                elif self.live_test_push.startswith('overgeslagen') or self.live_test_scene.startswith('overgeslagen'):
                    self.live_test_status='voorraad herkend; actie(s) overgeslagen'
                else: self.live_test_status='geslaagd'
                self.live_test_detail='Positieve voorraaddetectie. '+ '; '.join(problems)
            except asyncio.CancelledError:
                self.live_test_status='afgebroken'; raise
            except Exception as exc:
                self.live_test_status='testfout'; self.live_test_detail=str(exc)[:500]
                _LOG.exception('Orange live-test fout')
            finally:
                self.publish()
    async def flush(self):
        await self.reconcile()
        if time.monotonic() < self.next_retry or not self.pending: return
        self.next_retry=time.monotonic()+60
        failures=[]
        # Every new product gets its own push, even if a different product's scene fails.
        for q in list(self.pending):
            if q not in self.pending: continue
            cfg=self.config
            if q['slug'] not in cfg['models']:
                self.pending.remove(q); await self.save(); continue
            if not q['notify']:
                try:
                    if cfg['notify_enabled']: await self.notify(q['name'],q['url'],q['tag'])
                    q['notify']=True; await self.save()
                except Exception as exc: failures.append(str(exc)[:300]); _LOG.warning('Orange push mislukt: %s',exc)
            cfg=self.config
            if not q['scene']:
                try:
                    if cfg['scene_enabled'] and q['slug'] in cfg['models']:
                        await self.activate_scene(cfg['scene'])
                    q['scene']=True; await self.save()
                except Exception as exc: failures.append(str(exc)[:300]); _LOG.warning('Orange scene mislukt: %s',exc)
            if q['notify'] and q['scene']: self.pending.remove(q); await self.save()
        self.notify_error='; '.join(failures)[:500] or None
        self.publish()
    async def fetch(self,url,models):
        async with asyncio.timeout(20):
            async with self.session.get(url,headers={'Accept':'text/html','User-Agent':'OrangeRefurbishedMonitor/3.0','Cache-Control':'no-cache'},timeout=aiohttp.ClientTimeout(total=18)) as r:
                r.raise_for_status()
                if r.url.scheme!='https' or r.url.host!='refurbished.orange.be' or r.url.path.rstrip('/')!=urlsplit(url).path.rstrip('/'): raise ValueError('Onverwachte redirect')
                chunks=[]; size=0
                async for chunk in r.content.iter_chunked(65536):
                    size+=len(chunk)
                    if size>5_000_000: raise ValueError('Pagina te groot')
                    chunks.append(chunk)
                html=b''.join(chunks).decode(r.charset or 'utf-8',errors='replace')
            return await self.hass.async_add_executor_job(parse,html,models)
    async def scan(self):
        await self.reconcile()
        selected=set(self.config['models'])
        if not selected:
            self.status='geen modellen'; self.detail='Selecteer minstens één console'; self.errors=0; self.publish(); return
        self.checks+=1; self.last_check=now(); self.status='controleren'; self.publish()
        problems=[]; good=0
        for label,url,group in [('PlayStation',URL,MODELS[:4]),('Xbox',XBOX_URL,MODELS[4:])]:
            models=tuple(m for m in group if m[1] in selected)
            if not models: continue
            try: products=await self.fetch(url,models)
            except Exception as exc:
                problems.append(f'{label}: {type(exc).__name__}: {exc}'[:350]); continue
            cfg=self.config; current=set(cfg['models']); checked={m[1] for m in models}&current
            products=[p for p in products if p['slug'] in checked]
            self.products=[p for p in self.products if p['slug'] not in checked and p['slug'] in current]+products
            active={p['slug'] for p in products}; new=[p for p in products if p['slug'] not in self.active]
            self.active=(self.active-checked)|active
            for p in new:
                self.pending.append({**p,'tag':'orange-refurbished-'+p['slug'].strip('/'),'notify':not cfg['notify_enabled'],'scene':not cfg['scene_enabled']})
                self.last_product=p['name']; self.last_url=p['url']; self.last_hit=now(); self.next_retry=0
            good+=1; await self.save()
        await self.reconcile()
        if problems:
            self.errors+=1; self.status='gedeeltelijke storing' if good else 'herstel'; self.detail='; '.join(problems)[:500]; _LOG.warning('Orange controle: %s',self.detail)
        else:
            self.errors=0; self.last_success=now(); self.status='voorraad' if self.products else 'uitverkocht'; self.detail=', '.join(p['name'] for p in self.products) or 'Alle geselecteerde modellen uitverkocht'
        self.publish()
    async def run(self):
        delay=0
        while True:
            self.wake.clear()
            try: await self.reconcile()
            except Exception: _LOG.exception("Orange instellingen opslaan mislukt")
            manual=self.manual; self.manual=False
            if self.enabled or manual:
                try:
                    await self.scan()
                except Exception as exc:
                    self.errors+=1; self.status='herstel'; self.detail=f'Interne fout: {exc}'[:500]; _LOG.exception('Orange monitor interne fout')
                if not self.enabled: self.status='gepauzeerd'
            else: self.status='gepauzeerd'
            # A paused monitor does not deliver queued alerts until restarted.
            if self.enabled or manual:
                try: await self.flush()
                except Exception as exc:
                    self.notify_error=str(exc)[:300]; _LOG.exception('Orange wachtrij fout')
            delay=(max(self.config['interval'], min(300,15*2**min(self.errors-1,5))) if self.errors and self.status!='gedeeltelijke storing' else self.config['interval'])
            self.next_check=datetime.fromtimestamp(time.time()+delay,timezone.utc).isoformat() if self.enabled else None
            self.publish()
            if self.wake.is_set() or self.manual: continue
            try:
                if self.enabled: await asyncio.wait_for(self.wake.wait(),delay)
                else: await self.wake.wait()
            except TimeoutError: pass
