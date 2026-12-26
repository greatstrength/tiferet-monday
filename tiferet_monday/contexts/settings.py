"""Tiferet Monday Contexts Settings"""

# *** imports

# ** core
from typing import Any

# ** app
from ..repos.settings import MondayApiV2Repository
from ..repos.board import BoardV2Repository
from ..repos.item import ItemV2Repository
from ..repos.user import UserV2Repository
from ..repos.update import UpdateV2Repository
from ..repos.workspace import WorkspaceV2Repository
from ..repos.tag import TagV2Repository
from ..repos.webhook import WebhookV2Repository
from ..repos.asset import AssetV2Repository
from ..repos.doc import DocV2Repository
from ..repos.meta import MetaV2Repository
from ..repos.search import SearchV2Repository


# *** contexts

# ** context: monday_context
class MondayContext:
    '''
    Base context for Monday.com context-as-client objects.
    Holds a reference to the API key and lazily-initialized service proxies.
    '''

    # * attribute: _api_key
    _api_key: str

    # * attribute: _board_service
    _board_service: BoardV2Repository

    # * attribute: _item_service
    _item_service: ItemV2Repository

    # * attribute: _user_service
    _user_service: UserV2Repository

    # * attribute: _update_service
    _update_service: UpdateV2Repository

    # * attribute: _workspace_service
    _workspace_service: WorkspaceV2Repository

    # * attribute: _tag_service
    _tag_service: TagV2Repository

    # * attribute: _webhook_service
    _webhook_service: WebhookV2Repository

    # * attribute: _asset_service
    _asset_service: AssetV2Repository

    # * attribute: _doc_service
    _doc_service: DocV2Repository

    # * attribute: _meta_service
    _meta_service: MetaV2Repository

    # * attribute: _search_service
    _search_service: SearchV2Repository

    # * init
    def __init__(self,
                 api_key: str,
                 board_service: BoardV2Repository = None,
                 item_service: ItemV2Repository = None,
                 user_service: UserV2Repository = None,
                 update_service: UpdateV2Repository = None,
                 workspace_service: WorkspaceV2Repository = None,
                 tag_service: TagV2Repository = None,
                 webhook_service: WebhookV2Repository = None,
                 asset_service: AssetV2Repository = None,
                 doc_service: DocV2Repository = None,
                 meta_service: MetaV2Repository = None,
                 search_service: SearchV2Repository = None):
        '''
        Initialize the Monday context.

        :param api_key: The Monday.com API key.
        :type api_key: str
        :param board_service: Optional pre-initialized board service.
        :type board_service: BoardV2Repository
        :param item_service: Optional pre-initialized item service.
        :type item_service: ItemV2Repository
        :param user_service: Optional pre-initialized user service.
        :type user_service: UserV2Repository
        :param update_service: Optional pre-initialized update service.
        :type update_service: UpdateV2Repository
        :param workspace_service: Optional pre-initialized workspace service.
        :type workspace_service: WorkspaceV2Repository
        :param tag_service: Optional pre-initialized tag service.
        :type tag_service: TagV2Repository
        :param webhook_service: Optional pre-initialized webhook service.
        :type webhook_service: WebhookV2Repository
        :param asset_service: Optional pre-initialized asset service.
        :type asset_service: AssetV2Repository
        :param doc_service: Optional pre-initialized doc service.
        :type doc_service: DocV2Repository
        :param meta_service: Optional pre-initialized meta service.
        :type meta_service: MetaV2Repository
        :param search_service: Optional pre-initialized search service.
        :type search_service: SearchV2Repository
        '''

        # Set the API key.
        self._api_key = api_key

        # Set or lazily initialize services.
        self._board_service = board_service or BoardV2Repository(api_key)
        self._item_service = item_service or ItemV2Repository(api_key)
        self._user_service = user_service or UserV2Repository(api_key)
        self._update_service = update_service or UpdateV2Repository(api_key)
        self._workspace_service = workspace_service or WorkspaceV2Repository(api_key)
        self._tag_service = tag_service or TagV2Repository(api_key)
        self._webhook_service = webhook_service or WebhookV2Repository(api_key)
        self._asset_service = asset_service or AssetV2Repository(api_key)
        self._doc_service = doc_service or DocV2Repository(api_key)
        self._meta_service = meta_service or MetaV2Repository(api_key)
        self._search_service = search_service or SearchV2Repository(api_key)
