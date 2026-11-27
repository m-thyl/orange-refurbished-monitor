import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers import selector
from .const import DOMAIN, NAME, MODELS, MODEL_IDS, settings

def choices(hass, current):
    notify = sorted('notify.'+s for s in hass.services.async_services().get('notify',{}) if s.startswith('mobile_app_'))
    scenes = sorted(s.entity_id for s in hass.states.async_all('scene'))
    def options(items, selected):
        return [{'value':'', 'label':'Geen / None'}] + [{'value':s,'label':s} for s in sorted(set(items + ([selected] if selected else [])))]
    return options(notify,current['notify']), options(scenes,current['scene'])

def schema(hass, current):
    n,s = choices(hass,current)
    def select(options, multiple=False):
        return selector.SelectSelector(selector.SelectSelectorConfig(options=options,multiple=multiple,mode=selector.SelectSelectorMode.DROPDOWN))
    return vol.Schema({
        vol.Required('notify',default=current['notify']):select(n),
        vol.Required('notify_enabled',default=current['notify_enabled']):bool,
        vol.Required('scene',default=current['scene']):select(s),
        vol.Required('scene_enabled',default=current['scene_enabled']):bool,
        vol.Required('interval',default=current['interval']):selector.NumberSelector(selector.NumberSelectorConfig(min=10,max=600,step=1,unit_of_measurement='s',mode=selector.NumberSelectorMode.BOX)),
        vol.Required('models',default=current['models']):select([{'value':slug,'label':name} for name,slug,_ in MODELS],True),
    })

def validate(data):
    errors={}
    if data['notify_enabled'] and not data['notify']: errors['notify']='invalid_notify'
    if data['scene_enabled'] and not data['scene']: errors['scene']='invalid_scene'
    return errors

class OrangeFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION=1
    async def async_step_user(self,user_input=None):
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        current={'notify':'','scene':'','notify_enabled':False,'scene_enabled':False,'interval':30,'models':MODEL_IDS}
        errors={}
        if user_input is not None:
            current=user_input; errors=validate(current)
            if not errors: return self.async_create_entry(title=NAME,data=current)
        return self.async_show_form(step_id='user',data_schema=schema(self.hass,current),errors=errors)
    @staticmethod
    def async_get_options_flow(config_entry):
        return OrangeOptions()

class OrangeOptions(config_entries.OptionsFlow):
    async def async_step_init(self,user_input=None):
        current=settings(self.config_entry); errors={}
        if user_input is not None:
            current=user_input; errors=validate(current)
            if not errors: return self.async_create_entry(title='',data=current)
        return self.async_show_form(step_id='init',data_schema=schema(self.hass,current),errors=errors)
