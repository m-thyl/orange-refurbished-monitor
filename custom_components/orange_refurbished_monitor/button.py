from homeassistant.components.button import ButtonEntity
from .entity import MonitorEntity

async def async_setup_entry(hass,entry,async_add_entities):
    m=entry.runtime_data
    async_add_entities([MonitorButton(m,'check','Nu controleren','mdi:refresh'),MonitorButton(m,'reset','Reset','mdi:restart'),MonitorButton(m,'test','Testmelding','mdi:bell-ring'),MonitorButton(m,'live_test','Test volledige voorraadmonitor','mdi:flask-outline')])
class MonitorButton(MonitorEntity,ButtonEntity):
    def __init__(self,m,key,label,icon):
        super().__init__(m,key,'Orange Refurbished '+label,'button.orange_refurbished_monitor_'+key,icon); self.key=key
    async def async_press(self):
        if self.key=='test': await self.monitor.test()
        elif self.key=='live_test': await self.monitor.live_test()
        else: self.monitor.request(reset=self.key=='reset')
