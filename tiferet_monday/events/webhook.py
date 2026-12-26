"""Tiferet Monday Webhook Events"""

# *** imports

# ** core
from typing import List, Optional, Union

# ** app
from .core import MondayEvent
from ..interfaces.webhook import WebhookService
from ..domain.webhook import Webhook
from ..mappers.webhook import WebhookMondayObject


# *** events

# ** event: query_webhooks
class QueryWebhooks(MondayEvent):
    '''
    Event to query the webhooks on a board.
    '''

    # * attribute: webhook_service
    webhook_service: WebhookService

    # * init
    def __init__(self, webhook_service: WebhookService):
        '''
        Initialize the QueryWebhooks event.

        :param webhook_service: The webhook service.
        :type webhook_service: WebhookService
        '''

        # Set the webhook service dependency.
        self.webhook_service = webhook_service

    # * method: execute
    def execute(self, board_id: str, app_webhooks_only: Optional[bool] = None, **kwargs) -> List[Webhook]:
        '''
        Query the webhooks on a board.

        :param board_id: The board ID.
        :type board_id: str
        :param app_webhooks_only: Optional flag to return only webhooks created by the calling app.
        :type app_webhooks_only: Optional[bool]
        :return: List of Webhook domain objects.
        :rtype: List[Webhook]
        '''

        # Query webhooks from the service.
        data = self.webhook_service.get_webhooks(board_id=board_id, app_webhooks_only=app_webhooks_only)

        # Return webhook domain objects.
        return [WebhookMondayObject.model_validate(w).map() for w in data]



# ** event: create_webhook
class CreateWebhook(MondayEvent):
    '''
    Event to create a webhook on a board.
    '''

    # * attribute: webhook_service
    webhook_service: WebhookService

    # * init
    def __init__(self, webhook_service: WebhookService):
        self.webhook_service = webhook_service

    # * method: execute
    def execute(self, board_id: str, url: str, event: str, config: Union[str, dict, None] = None, **kwargs) -> Webhook:
        '''
        Create a webhook.

        :param board_id: The board ID.
        :type board_id: str
        :param url: The callback URL.
        :type url: str
        :param event: The event type.
        :type event: str
        :param config: Optional config as a dict or a JSON string.
        :type config: Union[str, dict, None]
        :return: The created Webhook domain object.
        :rtype: Webhook
        '''

        # Create the webhook via the service.
        data = self.webhook_service.create_webhook(board_id=board_id, url=url, event=event, config=config)

        # Return the webhook domain object.
        return WebhookMondayObject.model_validate(data).map()


# ** event: delete_webhook
class DeleteWebhook(MondayEvent):
    '''
    Event to delete a webhook.
    '''

    # * attribute: webhook_service
    webhook_service: WebhookService

    # * init
    def __init__(self, webhook_service: WebhookService):
        self.webhook_service = webhook_service

    # * method: execute
    def execute(self, webhook_id: str, **kwargs) -> dict:
        '''
        Delete a webhook.

        :param webhook_id: The webhook ID.
        :type webhook_id: str
        :return: The deleted webhook data.
        :rtype: dict
        '''

        # Delete the webhook via the service.
        return self.webhook_service.delete_webhook(webhook_id=webhook_id)
