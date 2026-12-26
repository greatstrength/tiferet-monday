"""Tiferet Monday Webhook Repos"""

# *** imports

# ** core
import json
from typing import List, Optional, Union

# ** app
from .settings import MondayApiV2Repository
from ..interfaces.webhook import WebhookService


# *** repos

# ** repo: webhook_v2_repository
class WebhookV2Repository(WebhookService, MondayApiV2Repository):
    '''
    Concrete WebhookService implementation using the Monday.com GraphQL API.
    '''

    # * init
    def __init__(self, monday_api_key: str):
        MondayApiV2Repository.__init__(self, monday_api_key)

    # * method: get_webhooks
    def get_webhooks(self, board_id: str, app_webhooks_only: Optional[bool] = None) -> List[dict]:
        '''
        Query the webhooks on a board.
        '''

        # Build variables and dynamic params.
        variables = {'boardId': int(board_id)}
        params = ['$boardId: ID!']
        args = ['board_id: $boardId']

        # Include the app filter only when provided.
        if app_webhooks_only is not None:
            variables['appWebhooksOnly'] = app_webhooks_only
            params.append('$appWebhooksOnly: Boolean')
            args.append('app_webhooks_only: $appWebhooksOnly')

        params_str = ', '.join(params)
        args_str = ', '.join(args)

        return self.execute_query(
            query=f"""
                query ({params_str}) {{
                    webhooks ({args_str}) {{
                        id
                        board_id
                        event
                        config
                    }}
                }}
            """,
            variables=variables,
            start_node=lambda data: [w for w in (data.get('webhooks') or []) if w],
        )

    # * method: create_webhook
    def create_webhook(self, board_id: str, url: str, event: str, config: Union[str, dict, None] = None) -> dict:
        '''
        Create a webhook on a board.
        '''

        variables = {
            'boardId': int(board_id),
            'url': url,
            'event': event,
        }
        config_param = ''
        config_arg = ''
        if config:
            # Serialize dict configs to JSON; pass JSON strings through unchanged.
            variables['config'] = json.dumps(config) if isinstance(config, dict) else config
            config_param = ', $config: JSON'
            config_arg = ', config: $config'

        return self.execute_query(
            query=f"""
                mutation ($boardId: ID!, $url: String!, $event: WebhookEventType!{config_param}) {{
                    create_webhook (board_id: $boardId, url: $url, event: $event{config_arg}) {{
                        id
                        board_id
                        event
                        config
                    }}
                }}
            """,
            variables=variables,
            start_node=lambda data: data.get('create_webhook', {}),
        )

    # * method: delete_webhook
    def delete_webhook(self, webhook_id: str) -> dict:
        '''
        Delete a webhook.
        '''

        return self.execute_query(
            query="""
                mutation ($webhookId: ID!) {
                    delete_webhook (id: $webhookId) {
                        id
                        board_id
                        event
                        config
                    }
                }
            """,
            variables={'webhookId': int(webhook_id)},
            start_node=lambda data: data.get('delete_webhook', {}),
        )
