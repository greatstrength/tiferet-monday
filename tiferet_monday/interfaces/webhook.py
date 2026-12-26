"""Tiferet Monday Webhook Interfaces"""

# *** imports

# ** core
from abc import abstractmethod
from typing import List, Optional, Union

# ** app
from .settings import MondayService


# *** interfaces

# ** interface: webhook_service
class WebhookService(MondayService):
    '''
    Service interface for webhook-related Monday.com API operations.
    '''

    # * method: get_webhooks
    @abstractmethod
    def get_webhooks(self, board_id: str, app_webhooks_only: Optional[bool] = None) -> List[dict]:
        '''
        Query the webhooks on a board.

        :param board_id: The board ID.
        :type board_id: str
        :param app_webhooks_only: Optional flag to return only webhooks created by the calling app.
        :type app_webhooks_only: Optional[bool]
        :return: The webhook data list.
        :rtype: List[dict]
        '''
        raise NotImplementedError()

    # * method: create_webhook
    @abstractmethod
    def create_webhook(self, board_id: str, url: str, event: str, config: Union[str, dict, None] = None) -> dict:
        '''
        Create a webhook on a board.

        :param board_id: The board ID.
        :type board_id: str
        :param url: The webhook callback URL.
        :type url: str
        :param event: The event type.
        :type event: str
        :param config: Optional config as a dict (serialized to JSON) or a JSON string.
        :type config: Union[str, dict, None]
        :return: The created webhook data.
        :rtype: dict
        '''
        raise NotImplementedError()

    # * method: delete_webhook
    @abstractmethod
    def delete_webhook(self, webhook_id: str) -> dict:
        '''
        Delete a webhook.

        :param webhook_id: The webhook ID.
        :type webhook_id: str
        :return: The deleted webhook data.
        :rtype: dict
        '''
        raise NotImplementedError()
