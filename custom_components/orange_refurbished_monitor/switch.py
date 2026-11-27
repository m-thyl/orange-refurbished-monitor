from homeassistant.components.switch import SwitchEntity
from .entity import MonitorEntity
from homeassistant.exceptions import HomeAssistantError

async def async_setup_entry(hass,entry,async_add_entities): async_add_entities([MonitorSwitch(entry.runtime_data), SettingSwitch(entry.runtime_data,'notify_enabled','Pushmeldingen'), SettingSwitch(entry.runtime_data,'scene_enabled','Scene activeren'), *[SettingSwitch(entry.runtime_data,key,model[0],model[1]) for key,model in zip(MODEL_KEYS,MODELS)]])
class MonitorSwitch(MonitorEntity,SwitchEntity):
    def __init__(self,m): super().__init__(m,'enabled','Orange Refurbished Monitor','switch.orange_refurbished_monitor','mdi:radar')
    @property
    def is_on(self): return self.monitor.enabled
    async def async_turn_on(self,**kwargs): await self.monitor.set_enabled(True)
    async def async_turn_off(self,**kwargs): await self.monitor.set_enabled(False)

from .const import MODELS, MODEL_KEYS
class SettingSwitch(MonitorEntity,SwitchEntity):
    def __init__(self,m,key,label,slug=None):
        super().__init__(m,key,'Orange '+label,'switch.orange_refurbished_monitor_'+key,'mdi:gamepad-variant' if slug else 'mdi:toggle-switch'); self.key=key; self.slug=slug
    @property
    def is_on(self): return self.slug in self.monitor.config['models'] if self.slug else self.monitor.config[self.key]
    async def set_value(self,value):
        if self.slug:
            models=set(self.monitor.config['models']); models.add(self.slug) if value else models.discard(self.slug)
            self.monitor.update(models=[m[1] for m in MODELS if m[1] in models])
        else:
            if value and not self.monitor.config[self.key.removesuffix('_enabled')]:
                raise HomeAssistantError('Kies eerst een meldingsapparaat of scene')
            self.monitor.update(**{self.key:value})
    async def async_turn_on(self,**kwargs): await self.set_value(True)
    async def async_turn_off(self,**kwargs): await self.set_value(False)
