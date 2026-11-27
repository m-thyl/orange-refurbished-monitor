from homeassistant.components.select import SelectEntity
from .entity import MonitorEntity
from .config_flow import choices
async def async_setup_entry(hass,entry,async_add_entities): async_add_entities([Target(entry.runtime_data,'notify','Meldingsapparaat'),Target(entry.runtime_data,'scene','Scene')])
class Target(MonitorEntity,SelectEntity):
    def __init__(self,m,key,label):
        super().__init__(m,key,'Orange '+label,'select.orange_refurbished_monitor_'+key,'mdi:cellphone' if key=='notify' else 'mdi:palette'); self.key=key
    @property
    def options(self):
        opts=choices(self.hass,self.monitor.config)[0 if self.key=='notify' else 1]
        return [o['value'] or 'Geen' for o in opts]
    @property
    def current_option(self): return self.monitor.config[self.key] or 'Geen'
    async def async_select_option(self,option):
        if option=='Geen': self.monitor.update(**{self.key:'',self.key+'_enabled':False})
        else: self.monitor.update(**{self.key:option})
