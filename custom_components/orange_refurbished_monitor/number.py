from homeassistant.components.number import NumberEntity, NumberMode
from .entity import MonitorEntity
async def async_setup_entry(hass,entry,async_add_entities): async_add_entities([Interval(entry.runtime_data)])
class Interval(MonitorEntity,NumberEntity):
    _attr_native_min_value=10
    _attr_native_max_value=600
    _attr_native_step=1
    _attr_native_unit_of_measurement='s'
    _attr_mode=NumberMode.BOX
    def __init__(self,m): super().__init__(m,'interval','Orange controle-interval','number.orange_refurbished_monitor_interval','mdi:timer-outline')
    @property
    def native_value(self): return self.monitor.config['interval']
    async def async_set_native_value(self,value): self.monitor.update(interval=int(value))
