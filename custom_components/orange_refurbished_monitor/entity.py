from homeassistant.helpers.entity import Entity
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.device_registry import DeviceInfo
from .const import DOMAIN, NAME

class MonitorEntity(Entity):
    _attr_should_poll=False
    def __init__(self,monitor,key,name,entity_id,icon):
        self.monitor=monitor; self._attr_unique_id=DOMAIN+'_'+key
        self._attr_name=name; self.entity_id=entity_id; self._attr_icon=icon
    @property
    def device_info(self):
        return DeviceInfo(identifiers={(DOMAIN, self.monitor.entry.entry_id)}, name=NAME, manufacturer="Community integration", model="Orange Belgium stock monitor")
    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.async_on_remove(async_dispatcher_connect(self.hass,self.monitor.signal,self.async_write_ha_state))
