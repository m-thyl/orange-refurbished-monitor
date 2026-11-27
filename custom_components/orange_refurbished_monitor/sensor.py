from homeassistant.components.sensor import SensorEntity
from .entity import MonitorEntity

async def async_setup_entry(hass,entry,async_add_entities):
    async_add_entities([Status(entry.runtime_data)])

class Status(MonitorEntity,SensorEntity):
    def __init__(self,m): super().__init__(m,'status','Orange Refurbished status','sensor.orange_refurbished_monitor_status','mdi:gamepad-variant')
    @property
    def native_value(self): return self.monitor.status
    @property
    def extra_state_attributes(self):
        m=self.monitor
        return {'detail':m.detail,'last_check':m.last_check,'last_success':m.last_success,'next_check':m.next_check,'checks':m.checks,'errors':m.errors,'available_products':m.products,'last_product':m.last_product,'product_url':m.last_url,'last_hit':m.last_hit,'pending_notify':sum(not q['notify'] for q in m.pending),'pending_scene':sum(not q['scene'] for q in m.pending),'notification_error':m.notify_error,'test_error':m.test_error,'live_test_status':m.live_test_status,'live_test_at':m.live_test_at,'live_test_product':m.live_test_product,'live_test_url':m.live_test_url,'live_test_push':m.live_test_push,'live_test_scene':m.live_test_scene,'live_test_detail':m.live_test_detail}
