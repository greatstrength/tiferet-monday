"""Tiferet Monday Contexts Core"""

# *** imports

# ** core
from typing import Any, Dict

# ** infra
from tiferet.contexts import BaseContext

# ** app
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


# *** constants

# ** constant: service_repositories
SERVICE_REPOSITORIES: Dict[str, type] = {
    'board_service': BoardV2Repository,
    'item_service': ItemV2Repository,
    'user_service': UserV2Repository,
    'update_service': UpdateV2Repository,
    'workspace_service': WorkspaceV2Repository,
    'tag_service': TagV2Repository,
    'webhook_service': WebhookV2Repository,
    'asset_service': AssetV2Repository,
    'doc_service': DocV2Repository,
    'meta_service': MetaV2Repository,
    'search_service': SearchV2Repository,
}


# *** functions

# ** function: bind_services
def bind_services(context: BaseContext, api_key: str, **services) -> None:
    '''
    Bind the API key and every Monday.com service to a context.
    MondayContext and MondayApiContext share this wiring because each
    extends a different Tiferet base context.

    :param context: The context to bind.
    :type context: BaseContext
    :param api_key: The Monday.com API key.
    :type api_key: str
    :param services: Pre-initialized services by service ID. Omitted services use the default repositories.
    :type services: dict
    '''

    # Reject a missing API key and unknown services at construction.
    if api_key is None:
        raise TypeError('api_key is required.')
    unknown = sorted(set(services) - set(SERVICE_REPOSITORIES))
    if unknown:
        raise TypeError(f'Unknown services: {", ".join(unknown)}.')

    # Set the API key.
    context._api_key = api_key

    # Set each service, falling back to its default repository.
    for service_id, repository in SERVICE_REPOSITORIES.items():
        setattr(context, f'_{service_id}', services.get(service_id) or repository(api_key))


# *** contexts

# ** context: monday_context
class MondayContext(BaseContext):
    '''
    Base context for Monday.com context-as-client objects.
    Extends the Tiferet BaseContext, which owns the bound domain object, and
    adds the API key and the service proxies.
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

        # Initialize the base context.
        super().__init__()

        # Bind the API key and services.
        bind_services(
            self,
            api_key,
            board_service=board_service,
            item_service=item_service,
            user_service=user_service,
            update_service=update_service,
            workspace_service=workspace_service,
            tag_service=tag_service,
            webhook_service=webhook_service,
            asset_service=asset_service,
            doc_service=doc_service,
            meta_service=meta_service,
            search_service=search_service,
        )
