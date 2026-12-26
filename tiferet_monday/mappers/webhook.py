"""Tiferet Monday Webhook Mappers"""

# *** imports

# ** app
from .core import MondayObject
from ..domain.webhook import Webhook

# *** mappers

# ** mapper: webhook_monday_object
class WebhookMondayObject(Webhook, MondayObject):
    '''
    MondayObject for webhook payloads.
    '''

    pass
