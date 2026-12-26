"""Tiferet Monday App Context"""

# *** imports

# ** core
from typing import Any, Callable, Dict, List, Optional

# ** infra
from tiferet.assets import TiferetError
from tiferet.contexts.app import AppSessionContext
from tiferet.contexts.cache import CacheContext
from tiferet.domain import AppSession

# ** app
from .core import SERVICE_REPOSITORIES, bind_services
from .board import BoardContext, BoardItemPage
from .item import ItemContext
from .doc import DocContext
from .workspace import WorkspaceContext
from ..assets import error
from ..domain.board import Board, Column, RequiredColumns, BoardDependencies, DependencyColumnConfigResult, AutomationsPage, BoardAutomationDeleteResult, ExportResult, ExportJobStatusInfo
from ..domain.item import Item, Update, BulkItemOperationResult, ItemDependency
from ..domain.user import Team, Account
from ..domain.workspace import Workspace, Folder
from ..domain.tag import Tag
from ..domain.webhook import Webhook
from ..domain.asset import Asset
from ..domain.doc import ImportDocFromHtmlResult, DocBlocksFromMarkdownResult
from ..domain.meta import Complexity, ApiVersion, AsyncJobStatus
from ..domain.analytics import AggregateQueryResult, ItemsHistoryResultSet, AggregateHistoryResultSet
from ..domain.search import (
    SearchItemResults,
    SearchBoardResults,
    SearchDocResults,
    SearchUpdateResults,
    SearchUserResults,
    SearchWorkspaceResults,
)
from ..interfaces.board import BoardService
from ..interfaces.item import ItemService
from ..interfaces.user import UserService
from ..interfaces.update import UpdateService
from ..interfaces.workspace import WorkspaceService
from ..interfaces.tag import TagService
from ..interfaces.webhook import WebhookService
from ..interfaces.asset import AssetService
from ..interfaces.doc import DocService
from ..interfaces.meta import MetaService
from ..interfaces.search import SearchService
from ..events.board import GetBoard, GetBoards, CreateBoard, QueryBoardItems, QueryBoardItemsByColumnValues, AggregateBoardItems, QueryItemsHistory, AggregateItemsHistory, UpdateBoardColumn, GetColumnTypeSchema, CreateStatusColumn, UpdateStatusColumn, CreateDropdownColumn, UpdateDropdownColumn, AddRequiredColumn, RemoveRequiredColumn, GetBoardDependencies, GetDependencyColumnConfig, QueryBoardAutomations, DeleteBoardAutomation, CreateBoardExport, GetExportJobStatus
from ..events.item import GetItems, BulkArchiveItems, BulkDeleteItems, SetItemDescriptionContent, GetItemDependency, UpdateDependencyColumn, BatchUpdateDependencyColumn
from ..events.user import GetUsers, GetMe, GetTeams, GetAccount
from ..events.update import CreateNotification, QueryUpdates, CreateUpdate, EditUpdate, DeleteUpdate, LikeUpdate, UnlikeUpdate, PinUpdateToTop, UnpinUpdateFromTop
from ..events.workspace import GetWorkspaces, GetWorkspace, CreateWorkspace as CreateWorkspaceEvent, UpdateWorkspace, DeleteWorkspace as DeleteWorkspaceEvent, QueryFolders, CreateFolder, UpdateFolder, DeleteFolder
from ..events.tag import GetTags, CreateOrGetTag
from ..events.webhook import CreateWebhook as CreateWebhookEvent, DeleteWebhook, QueryWebhooks
from ..events.asset import (
    AddFileToColumn,
    AddFileToUpdate,
    QueryAssets,
    QueryUpdateAssets,
    UpdateAssetsOnItem,
)
from ..events.doc import QueryDocs, GetDoc, CreateDoc, ImportDocFromHtml
from ..events.meta import GetComplexity, GetApiVersion, GetApiVersions, GetJobStatus
from ..events.search import SearchItems, SearchBoards, SearchDocs, SearchUpdates, SearchUsers, SearchWorkspaces


# *** constants

# ** constant: monday_api_session_id
MONDAY_API_SESSION_ID = 'monday_api'

# ** constant: monday_api_session_name
MONDAY_API_SESSION_NAME = 'Monday API'


# *** contexts

# ** context: monday_api_context
class MondayApiContext(AppSessionContext):
    '''
    Top-level Monday.com client context and entry point for all Monday.com
    API interactions. Extends the Tiferet AppSessionContext, so the same object
    is both a direct API client and a composable application session.

    Usage::

        from tiferet_monday import MondayApiContext

        app = MondayApiContext(api_key='your_api_key')
        board = app.get_board('12345')
        items = board.get_items()
        item = items[0]
        cvs = item.get_column_values()

    The client methods need only the API key. To run configured features, supply
    the session handlers, or let compose_session_context supply them with
    api_key as an extra keyword argument. An unwired handler fails on first use.

    domain_type is omitted so that AppSession stays mapped to AppSessionContext.
    '''

    # * attribute: _api_key
    _api_key: str

    # * attribute: _board_service
    _board_service: BoardService

    # * attribute: _item_service
    _item_service: ItemService

    # * attribute: _user_service
    _user_service: UserService

    # * attribute: _update_service
    _update_service: UpdateService

    # * attribute: _workspace_service
    _workspace_service: WorkspaceService

    # * attribute: _tag_service
    _tag_service: TagService

    # * attribute: _webhook_service
    _webhook_service: WebhookService

    # * attribute: _asset_service
    _asset_service: AssetService

    # * attribute: _doc_service
    _doc_service: DocService

    # * attribute: _meta_service
    _meta_service: MetaService

    # * attribute: _search_service
    _search_service: SearchService

    # * init
    def __init__(self,
                 api_key: str,
                 get_dependency: Callable = None,
                 cache: CacheContext = None,
                 build_logger_handler: Callable = None,
                 execute_feature_handler: Callable = None,
                 create_request_handler: Callable = None,
                 raise_error_handler: Callable = None,
                 response_handler: Callable = None,
                 **services):
        '''
        Initialize the Monday.com API context.

        :param api_key: The Monday.com API key.
        :type api_key: str
        :param get_dependency: Optional DI resolution handler. Defaults to the Monday.com services.
        :type get_dependency: Callable
        :param cache: Optional shared bootstrap cache.
        :type cache: CacheContext
        :param build_logger_handler: Optional logger-construction handler.
        :type build_logger_handler: Callable
        :param execute_feature_handler: Optional feature-execution handler.
        :type execute_feature_handler: Callable
        :param create_request_handler: Optional request-construction handler.
        :type create_request_handler: Callable
        :param raise_error_handler: Optional error-handling handler.
        :type raise_error_handler: Callable
        :param response_handler: Optional response-building handler.
        :type response_handler: Callable
        :param services: Optional pre-initialized services by service ID.
        :type services: dict
        '''

        # Initialize the app session context.
        super().__init__(
            get_dependency=get_dependency or self.get_service,
            cache=cache,
            build_logger_handler=build_logger_handler,
            execute_feature_handler=execute_feature_handler,
            create_request_handler=create_request_handler,
            raise_error_handler=raise_error_handler,
            response_handler=response_handler,
        )

        # Bind a default session. from_domain replaces it with a loaded session.
        self.domain = AppSession(
            id=MONDAY_API_SESSION_ID,
            name=MONDAY_API_SESSION_NAME,
        )

        # Bind the API key and services.
        bind_services(self, api_key, **services)

    # * method: get_service
    def get_service(self, service_id: str, *flags) -> Any:
        '''
        Resolve a Monday.com service by ID. This is the default dependency handler.

        :param service_id: The service ID, e.g. board_service.
        :type service_id: str
        :param flags: Unused. Present for compatibility with the DI resolver.
        :type flags: tuple
        :return: The bound service.
        :rtype: Any
        '''

        # Raise an error when the service is unknown.
        if service_id not in SERVICE_REPOSITORIES:
            TiferetError.raise_error(
                error.MONDAY_SERVICE_NOT_FOUND_ID,
                f'Monday.com service {service_id} was not found.',
                service_id=service_id,
            )

        # Return the bound service.
        return getattr(self, f'_{service_id}')

    # * method: get_board
    def get_board(self, board_id: str) -> Optional[BoardContext]:
        '''
        Retrieve a board by ID. Returns a BoardContext for chained operations.

        :param board_id: The board ID.
        :type board_id: str
        :return: The BoardContext, or None if not found.
        :rtype: Optional[BoardContext]
        '''

        # Execute the get board event.
        event = GetBoard(board_service=self._board_service)
        board = event.execute(board_id=board_id)

        # Return None if not found.
        if not board:
            return None

        # Wrap in BoardContext.
        return BoardContext(
            board=board,
            api_key=self._api_key,
            board_service=self._board_service,
            item_service=self._item_service,
            webhook_service=self._webhook_service,
        )


    # * method: get_boards
    def get_boards(self, ids: List[str] = None, limit: int = 25, page: int = 1) -> List[BoardContext]:
        '''
        List boards. Returns a list of BoardContext objects.

        :param ids: Optional list of board IDs.
        :type ids: List[str]
        :param limit: Number of boards to retrieve.
        :type limit: int
        :param page: Page number.
        :type page: int
        :return: List of BoardContext objects.
        :rtype: List[BoardContext]
        '''

        # Execute the get boards event.
        event = GetBoards(board_service=self._board_service)
        boards = event.execute(ids=ids, limit=limit, page=page)

        # Wrap each board in a BoardContext.
        return [
            BoardContext(
                board=board,
                api_key=self._api_key,
                board_service=self._board_service,
                item_service=self._item_service,
                webhook_service=self._webhook_service,
            )
            for board in boards
        ]

    # * method: create_board
    def create_board(self, board_name: str, board_kind: str = 'public', workspace_id: str = None) -> BoardContext:
        '''
        Create a new board. Returns a BoardContext for chained operations.

        :param board_name: The board name.
        :type board_name: str
        :param board_kind: The board kind (public / private / share).
        :type board_kind: str
        :param workspace_id: Optional workspace ID.
        :type workspace_id: str
        :return: The created BoardContext.
        :rtype: BoardContext
        '''

        # Execute the create board event.
        event = CreateBoard(board_service=self._board_service)
        board = event.execute(
            board_name=board_name,
            board_kind=board_kind,
            workspace_id=workspace_id,
        )

        # Wrap in BoardContext.
        return BoardContext(
            board=board,
            api_key=self._api_key,
            board_service=self._board_service,
            item_service=self._item_service,
            webhook_service=self._webhook_service,
        )

    # * method: get_docs
    def get_docs(self,
                 ids: List[str] = None,
                 object_ids: List[str] = None,
                 workspace_ids: List[str] = None,
                 limit: int = None,
                 page: int = None,
                 order_by: str = None) -> List[DocContext]:
        '''
        Query docs, optionally filtered by document IDs, object IDs, or workspace IDs.
        Returns a list of DocContext objects.

        :param ids: Optional document IDs.
        :type ids: List[str]
        :param object_ids: Optional object IDs (the identifiers that appear in doc URLs).
        :type object_ids: List[str]
        :param workspace_ids: Optional workspace IDs.
        :type workspace_ids: List[str]
        :param limit: Optional number of docs to retrieve.
        :type limit: int
        :param page: Optional page number.
        :type page: int
        :param order_by: Optional ordering (created_at / used_at).
        :type order_by: str
        :return: List of DocContext objects.
        :rtype: List[DocContext]
        '''

        # Execute the query docs event.
        event = QueryDocs(doc_service=self._doc_service)
        docs = event.execute(
            ids=ids,
            object_ids=object_ids,
            workspace_ids=workspace_ids,
            limit=limit,
            page=page,
            order_by=order_by,
        )

        # Wrap each document in a DocContext.
        return [
            DocContext(
                document=doc,
                api_key=self._api_key,
                doc_service=self._doc_service,
            )
            for doc in docs
        ]

    # * method: get_doc
    def get_doc(self, doc_id: str) -> Optional[DocContext]:
        '''
        Retrieve a doc by document ID. Returns a DocContext for chained operations.

        :param doc_id: The document ID.
        :type doc_id: str
        :return: The DocContext, or None if not found.
        :rtype: Optional[DocContext]
        '''

        # Execute the get doc event.
        event = GetDoc(doc_service=self._doc_service)
        doc = event.execute(doc_id=doc_id)

        # Return None if not found.
        if not doc:
            return None

        # Wrap in DocContext.
        return DocContext(
            document=doc,
            api_key=self._api_key,
            doc_service=self._doc_service,
        )


    # * method: create_doc
    def create_doc(self, location: Dict[str, Any], doc_owner_ids: List[str] = None) -> DocContext:
        '''
        Create a doc in a workspace or on a board item column. Returns a DocContext for chained operations.

        :param location: The CreateDocInput location, e.g. {'workspace': {'workspace_id': '7', 'name': 'Spec', 'kind': 'public'}} or {'board': {'item_id': '10', 'column_id': 'doc'}}.
        :type location: Dict[str, Any]
        :param doc_owner_ids: Optional user IDs to set as doc owners.
        :type doc_owner_ids: List[str]
        :return: The created DocContext.
        :rtype: DocContext
        '''

        # Execute the create doc event.
        event = CreateDoc(doc_service=self._doc_service)
        doc = event.execute(location=location, doc_owner_ids=doc_owner_ids)

        # Wrap in DocContext.
        return DocContext(
            document=doc,
            api_key=self._api_key,
            doc_service=self._doc_service,
        )


    # * method: import_doc_from_html
    def import_doc_from_html(self,
                             workspace_id: str,
                             html: str,
                             kind: str = None,
                             folder_id: str = None,
                             title: str = None) -> ImportDocFromHtmlResult:
        '''
        Import an HTML document as a new doc in a workspace.

        :param workspace_id: The destination workspace ID.
        :type workspace_id: str
        :param html: The HTML content to import.
        :type html: str
        :param kind: Optional doc kind (public / private / share).
        :type kind: str
        :param folder_id: Optional destination folder ID.
        :type folder_id: str
        :param title: Optional title for the new doc.
        :type title: str
        :return: The import doc from HTML result.
        :rtype: ImportDocFromHtmlResult
        '''

        # Execute the import doc from HTML event.
        event = ImportDocFromHtml(doc_service=self._doc_service)
        return event.execute(
            workspace_id=workspace_id,
            html=html,
            kind=kind,
            folder_id=folder_id,
            title=title,
        )


    # * method: get_items
    def get_items(self, item_ids: List[str]) -> List[ItemContext]:
        '''
        Retrieve items by their IDs. Returns ItemContext objects.

        :param item_ids: List of item IDs.
        :type item_ids: List[str]
        :return: List of ItemContext objects.
        :rtype: List[ItemContext]
        '''

        # Execute the get items event.
        event = GetItems(item_service=self._item_service)
        items_data = event.execute(item_ids=item_ids)

        # Wrap each in ItemContext.
        return [
            ItemContext.from_api_data(
                data,
                api_key=self._api_key,
                board_service=self._board_service,
                item_service=self._item_service,
            )
            for data in items_data
        ]

    # * method: get_items_page
    def get_items_page(self, board_id: str, limit: int = 25, cursor: str = None, query_params: Dict[str, Any] = None) -> BoardItemPage:
        '''
        Query a single page of items from a board using cursor pagination, optionally filtered by ItemsQuery.

        :param board_id: The board ID.
        :type board_id: str
        :param limit: Number of items per page.
        :type limit: int
        :param cursor: Optional cursor from a previous page.
        :type cursor: str
        :param query_params: Optional ItemsQuery filter (rules, operator, order_by, ids). Applied to the first page only.
        :type query_params: Dict[str, Any]
        :return: The board item page.
        :rtype: BoardItemPage
        '''

        # Import here to avoid circular dependency.
        from .item import ItemContext

        # Execute the query board items event for a single page.
        event = QueryBoardItems(board_service=self._board_service)
        page = event.execute(board_id=board_id, limit=limit, cursor=cursor, query_params=query_params)

        # Wrap each item in an ItemContext.
        return BoardItemPage(
            items=[
                ItemContext(
                    item=item,
                    api_key=self._api_key,
                    board_service=self._board_service,
                    item_service=self._item_service,
                )
                for item in page.items
            ],
            cursor=page.cursor,
        )

    # * method: get_items_page_by_column_values
    def get_items_page_by_column_values(self, board_id: str, columns: List[Dict[str, Any]] = None, limit: int = 25, cursor: str = None) -> BoardItemPage:
        '''
        Query a single page of board items matching one or more column values.
        Pass columns for the first page, then pass the returned cursor (without columns) for later pages.

        :param board_id: The board ID.
        :type board_id: str
        :param columns: Column filters, each with column_id and column_values. Required for the first page.
        :type columns: List[Dict[str, Any]]
        :param limit: Number of items per page.
        :type limit: int
        :param cursor: Optional cursor from a previous page.
        :type cursor: str
        :return: The board item page.
        :rtype: BoardItemPage
        '''

        # Import here to avoid circular dependency.
        from .item import ItemContext

        # Execute the query board items by column values event for a single page.
        event = QueryBoardItemsByColumnValues(board_service=self._board_service)
        page = event.execute(board_id=board_id, columns=columns, limit=limit, cursor=cursor)

        # Wrap each item in an ItemContext.
        return BoardItemPage(
            items=[
                ItemContext(
                    item=item,
                    api_key=self._api_key,
                    board_service=self._board_service,
                    item_service=self._item_service,
                )
                for item in page.items
            ],
            cursor=page.cursor,
        )

    # * method: get_users
    def get_users(self, ids: List[str] = None, limit: int = 50) -> list:
        '''
        Retrieve users. Returns a list of UserContext objects.

        :param ids: Optional list of user IDs.
        :type ids: List[str]
        :param limit: Number of users to retrieve.
        :type limit: int
        :return: List of UserContext objects.
        :rtype: list[UserContext]
        '''

        # Import here to avoid circular dependency.
        from .user import UserContext

        # Execute the get users event.
        event = GetUsers(user_service=self._user_service)
        users_data = event.execute(ids=ids, limit=limit)

        # Wrap each in UserContext.
        return [
            UserContext.from_api_data(
                data,
                api_key=self._api_key,
                board_service=self._board_service,
                item_service=self._item_service,
                user_service=self._user_service,
            )
            for data in users_data
        ]

    # * method: get_me
    def get_me(self) -> 'UserContext':
        '''
        Retrieve the current user (API token owner). Returns a UserContext.

        :return: The UserContext for the current user.
        :rtype: UserContext
        '''

        # Import here to avoid circular dependency.
        from .user import UserContext

        # Execute the get me event.
        event = GetMe(user_service=self._user_service)
        data = event.execute()

        # Wrap in UserContext.
        return UserContext.from_api_data(
            data,
            api_key=self._api_key,
            board_service=self._board_service,
            item_service=self._item_service,
            user_service=self._user_service,
        )

    # * method: get_teams
    def get_teams(self, ids: List[str] = None) -> List[Team]:
        '''
        Retrieve teams.

        :param ids: Optional list of team IDs.
        :type ids: List[str]
        :return: List of Team domain objects.
        :rtype: List[Team]
        '''

        # Execute the get teams event.
        event = GetTeams(user_service=self._user_service)
        return event.execute(ids=ids)

    # * method: get_account
    def get_account(self) -> Optional[Account]:
        '''
        Retrieve account information.

        :return: The Account domain object, or None.
        :rtype: Optional[Account]
        '''

        # Execute the get account event.
        event = GetAccount(user_service=self._user_service)
        return event.execute()

    # * method: create_notification
    def create_notification(self,
                            user_id: str,
                            target_id: str,
                            text: str,
                            target_type: str = 'Project') -> dict:
        '''
        Send a notification to a user.

        :param user_id: The target user ID.
        :type user_id: str
        :param target_id: The target object ID.
        :type target_id: str
        :param text: The notification text.
        :type text: str
        :param target_type: The target type (Project or Post).
        :type target_type: str
        :return: The notification response data.
        :rtype: dict
        '''

        # Execute the create notification event.
        event = CreateNotification(update_service=self._update_service)
        return event.execute(
            user_id=user_id,
            target_id=target_id,
            text=text,
            target_type=target_type,
        )

    # * method: get_workspaces
    def get_workspaces(self,
                       ids: List[str] = None,
                       kind: str = None,
                       limit: int = 25,
                       page: int = 1,
                       state: str = None,
                       order_by: str = None,
                       membership_kind: str = None,
                       query_params: Dict[str, Any] = None) -> List[WorkspaceContext]:
        '''
        Retrieve workspaces. Returns a list of WorkspaceContext objects.

        :param ids: Optional list of workspace IDs.
        :type ids: List[str]
        :param kind: Optional kind filter (open / closed / template).
        :type kind: str
        :param limit: Number of workspaces.
        :type limit: int
        :param page: Page number.
        :type page: int
        :param state: Optional state filter (all / active / archived / deleted).
        :type state: str
        :param order_by: Optional ordering (created_at).
        :type order_by: str
        :param membership_kind: Optional membership kind filter (all / member).
        :type membership_kind: str
        :param query_params: Optional WorkspacesQueryInput filter, e.g. {'account_product_kind': 'core'}.
        :type query_params: Dict[str, Any]
        :return: List of WorkspaceContext objects.
        :rtype: List[WorkspaceContext]
        '''

        # Execute the get workspaces event.
        event = GetWorkspaces(workspace_service=self._workspace_service)
        workspaces = event.execute(
            ids=ids,
            kind=kind,
            limit=limit,
            page=page,
            state=state,
            order_by=order_by,
            membership_kind=membership_kind,
            query_params=query_params,
        )

        # Wrap each workspace in a WorkspaceContext.
        return [self._wrap_workspace(workspace) for workspace in workspaces]

    # * method: get_workspace
    def get_workspace(self, workspace_id: str) -> Optional[WorkspaceContext]:
        '''
        Retrieve a workspace by ID. Returns a WorkspaceContext for chained operations.

        :param workspace_id: The workspace ID.
        :type workspace_id: str
        :return: The WorkspaceContext, or None if not found.
        :rtype: Optional[WorkspaceContext]
        '''

        # Execute the get workspace event.
        event = GetWorkspace(workspace_service=self._workspace_service)
        workspace = event.execute(workspace_id=workspace_id)

        # Return None if not found.
        if not workspace:
            return None

        # Wrap in WorkspaceContext.
        return self._wrap_workspace(workspace)

    # * method: create_workspace
    def create_workspace(self, name: str, kind: str = 'open', description: str = None, account_product_id: str = None) -> WorkspaceContext:
        '''
        Create a new workspace. Returns a WorkspaceContext for chained operations.

        :param name: The workspace name.
        :type name: str
        :param kind: The workspace kind (open / closed / template).
        :type kind: str
        :param description: Optional description.
        :type description: str
        :param account_product_id: Optional account product ID.
        :type account_product_id: str
        :return: The created WorkspaceContext.
        :rtype: WorkspaceContext
        '''

        # Execute the create workspace event.
        event = CreateWorkspaceEvent(workspace_service=self._workspace_service)
        workspace = event.execute(name=name, kind=kind, description=description, account_product_id=account_product_id)

        # Wrap in WorkspaceContext.
        return self._wrap_workspace(workspace)

    # * method: update_workspace
    def update_workspace(self, workspace_id: str, attributes: Dict[str, Any]) -> WorkspaceContext:
        '''
        Update an existing workspace. Returns a WorkspaceContext for chained operations.

        :param workspace_id: The workspace ID.
        :type workspace_id: str
        :param attributes: The UpdateWorkspaceAttributesInput attributes (name / description / kind / account_product_id).
        :type attributes: Dict[str, Any]
        :return: The updated WorkspaceContext.
        :rtype: WorkspaceContext
        '''

        # Execute the update workspace event.
        event = UpdateWorkspace(workspace_service=self._workspace_service)
        workspace = event.execute(workspace_id=workspace_id, attributes=attributes)

        # Wrap in WorkspaceContext.
        return self._wrap_workspace(workspace)

    # * method: delete_workspace
    def delete_workspace(self, workspace_id: str) -> dict:
        '''
        Delete a workspace.

        :param workspace_id: The workspace ID.
        :type workspace_id: str
        :return: The deleted workspace data (id).
        :rtype: dict
        '''

        # Execute the delete workspace event.
        event = DeleteWorkspaceEvent(workspace_service=self._workspace_service)
        return event.execute(workspace_id=workspace_id)

    # * method: _wrap_workspace
    def _wrap_workspace(self, workspace: Workspace) -> WorkspaceContext:
        '''
        Wrap a workspace domain object in a workspace context bound to this app's services.

        :param workspace: The workspace domain object.
        :type workspace: Workspace
        :return: The workspace context.
        :rtype: WorkspaceContext
        '''

        # Return a workspace context bound to this app's services.
        return WorkspaceContext(
            workspace=workspace,
            api_key=self._api_key,
            workspace_service=self._workspace_service,
        )

    # * method: get_tags
    def get_tags(self, ids: List[str] = None) -> List[Tag]:
        '''
        Retrieve tags.

        :param ids: Optional list of tag IDs.
        :type ids: List[str]
        :return: List of Tag domain objects.
        :rtype: List[Tag]
        '''

        # Execute the get tags event.
        event = GetTags(tag_service=self._tag_service)
        return event.execute(ids=ids)

    # * method: create_or_get_tag
    def create_or_get_tag(self, tag_name: str, board_id: str = None) -> Tag:
        '''
        Create a tag or get it if it already exists.

        :param tag_name: The tag name.
        :type tag_name: str
        :param board_id: Optional board ID.
        :type board_id: str
        :return: The Tag domain object.
        :rtype: Tag
        '''

        # Execute the create or get tag event.
        event = CreateOrGetTag(tag_service=self._tag_service)
        return event.execute(tag_name=tag_name, board_id=board_id)

    # * method: get_webhooks
    def get_webhooks(self, board_id: str, app_webhooks_only: Optional[bool] = None) -> List[Webhook]:
        '''
        Query the webhooks on a board.

        :param board_id: The board ID.
        :type board_id: str
        :param app_webhooks_only: Optional flag to return only webhooks created by the calling app.
        :type app_webhooks_only: Optional[bool]
        :return: List of Webhook domain objects.
        :rtype: List[Webhook]
        '''

        # Execute the query webhooks event.
        event = QueryWebhooks(webhook_service=self._webhook_service)
        return event.execute(board_id=board_id, app_webhooks_only=app_webhooks_only)

    # * method: create_webhook
    def create_webhook(self, board_id: str, url: str, event_type: str, config: Optional[Any] = None) -> Webhook:
        '''
        Create a webhook on a board.

        :param board_id: The board ID.
        :type board_id: str
        :param url: The callback URL.
        :type url: str
        :param event_type: The event type.
        :type event_type: str
        :param config: Optional config as a dict or a JSON string.
        :type config: Optional[Any]
        :return: The created Webhook domain object.
        :rtype: Webhook
        '''

        # Execute the create webhook event.
        event = CreateWebhookEvent(webhook_service=self._webhook_service)
        return event.execute(board_id=board_id, url=url, event=event_type, config=config)

    # * method: delete_webhook
    def delete_webhook(self, webhook_id: str) -> dict:
        '''
        Delete a webhook.

        :param webhook_id: The webhook ID.
        :type webhook_id: str
        :return: The deleted webhook data.
        :rtype: dict
        '''

        # Execute the delete webhook event.
        event = DeleteWebhook(webhook_service=self._webhook_service)
        return event.execute(webhook_id=webhook_id)

    # * method: add_file_to_column
    def add_file_to_column(self, item_id: str, column_id: str, file: Any, filename: str = None) -> Asset:
        '''
        Upload a file to a file column on an item.

        :param item_id: The item ID.
        :type item_id: str
        :param column_id: The file column ID.
        :type column_id: str
        :param file: The file to upload, as a file path, raw bytes, or a binary file-like object.
        :type file: Any
        :param filename: Optional file name for the upload.
        :type filename: str
        :return: The created Asset domain object.
        :rtype: Asset
        '''

        # Execute the add file to column event.
        event = AddFileToColumn(asset_service=self._asset_service)
        return event.execute(
            item_id=item_id,
            column_id=column_id,
            file=file,
            filename=filename,
        )

    # * method: add_file_to_update
    def add_file_to_update(self, update_id: str, file: Any, filename: str = None) -> Asset:
        '''
        Upload a file as an attachment on an update.

        :param update_id: The update ID.
        :type update_id: str
        :param file: The file to upload, as a file path, raw bytes, or a binary file-like object.
        :type file: Any
        :param filename: Optional file name for the upload.
        :type filename: str
        :return: The created Asset domain object.
        :rtype: Asset
        '''

        # Execute the add file to update event.
        event = AddFileToUpdate(asset_service=self._asset_service)
        return event.execute(
            update_id=update_id,
            file=file,
            filename=filename,
        )

    # * method: get_assets
    def get_assets(self, ids: List[str]) -> List[Asset]:
        '''
        Retrieve assets by their IDs.

        :param ids: The asset IDs.
        :type ids: List[str]
        :return: List of Asset domain objects.
        :rtype: List[Asset]
        '''

        # Execute the query assets event.
        event = QueryAssets(asset_service=self._asset_service)
        return event.execute(ids=ids)

    # * method: get_update_assets
    def get_update_assets(self, update_id: str) -> List[Asset]:
        '''
        Retrieve the assets attached to an update.

        :param update_id: The update ID.
        :type update_id: str
        :return: List of Asset domain objects.
        :rtype: List[Asset]
        '''

        # Execute the query update assets event.
        event = QueryUpdateAssets(asset_service=self._asset_service)
        return event.execute(update_id=update_id)

    # * method: update_assets_on_item
    def update_assets_on_item(self, board_id: str, item_id: str, column_id: str, files: List[Any]) -> Item:
        '''
        Update a file column on an item by linking existing assets, external file URLs, or Monday docs.

        :param board_id: The board ID.
        :type board_id: str
        :param item_id: The item ID.
        :type item_id: str
        :param column_id: The file column ID.
        :type column_id: str
        :param files: The file entries, as FileInput domain objects or dicts.
        :type files: List[Any]
        :return: The updated Item domain object.
        :rtype: Item
        '''

        # Execute the update assets on item event.
        event = UpdateAssetsOnItem(asset_service=self._asset_service)
        return event.execute(
            board_id=board_id,
            item_id=item_id,
            column_id=column_id,
            files=files,
        )

    # * method: bulk_archive_items
    def bulk_archive_items(self, board_id: str, item_ids: List[str]) -> BulkItemOperationResult:
        '''
        Asynchronously archive items on a board.

        :param board_id: The board ID containing the items.
        :type board_id: str
        :param item_ids: The item IDs to archive.
        :type item_ids: List[str]
        :return: The bulk operation result, including the job ID.
        :rtype: BulkItemOperationResult
        '''

        # Execute the bulk archive items event.
        event = BulkArchiveItems(item_service=self._item_service)
        return event.execute(board_id=board_id, item_ids=item_ids)

    # * method: bulk_delete_items
    def bulk_delete_items(self, board_id: str, item_ids: List[str]) -> BulkItemOperationResult:
        '''
        Asynchronously delete items on a board.

        :param board_id: The board ID containing the items.
        :type board_id: str
        :param item_ids: The item IDs to delete.
        :type item_ids: List[str]
        :return: The bulk operation result, including the job ID.
        :rtype: BulkItemOperationResult
        '''

        # Execute the bulk delete items event.
        event = BulkDeleteItems(item_service=self._item_service)
        return event.execute(board_id=board_id, item_ids=item_ids)


    # * method: get_updates
    def get_updates(self,
                    item_id: str = None,
                    limit: int = 25,
                    page: int = 1,
                    ids: List[str] = None,
                    from_date: str = None,
                    to_date: str = None) -> List[Update]:
        '''
        Query updates (comments), optionally filtered by item, update IDs, or creation date.

        :param item_id: Optional item ID to filter updates.
        :type item_id: str
        :param limit: Number of updates to retrieve.
        :type limit: int
        :param page: Page number.
        :type page: int
        :param ids: Optional update IDs to filter.
        :type ids: List[str]
        :param from_date: Optional inclusive start date (ISO 8601). Applied to the global updates query.
        :type from_date: str
        :param to_date: Optional inclusive end date (ISO 8601). Applied to the global updates query.
        :type to_date: str
        :return: List of Update domain objects.
        :rtype: List[Update]
        '''

        # Execute the query updates event.
        event = QueryUpdates(update_service=self._update_service)
        return event.execute(
            item_id=item_id,
            limit=limit,
            page=page,
            ids=ids,
            from_date=from_date,
            to_date=to_date,
        )

    # * method: create_update
    def create_update(self,
                      item_id: str,
                      body: str,
                      parent_id: str = None,
                      mentions_list: Optional[List[Dict[str, Any]]] = None,
                      original_creation_date: Optional[str] = None,
                      use_app_info: Optional[bool] = None) -> Update:
        '''
        Create an update (comment) on an item, optionally as a reply.

        :param item_id: The item ID.
        :type item_id: str
        :param body: The update body text.
        :type body: str
        :param parent_id: Optional parent update ID (for replies).
        :type parent_id: str
        :param mentions_list: Optional mentions, each with id and type.
        :type mentions_list: Optional[List[Dict[str, Any]]]
        :param original_creation_date: Optional original creation date of the update.
        :type original_creation_date: Optional[str]
        :param use_app_info: Optional flag to use app info for the post creator.
        :type use_app_info: Optional[bool]
        :return: The created Update domain object.
        :rtype: Update
        '''

        # Execute the create update event.
        event = CreateUpdate(update_service=self._update_service)
        return event.execute(
            item_id=item_id,
            body=body,
            parent_id=parent_id,
            mentions_list=mentions_list,
            original_creation_date=original_creation_date,
            use_app_info=use_app_info,
        )


    # * method: edit_update
    def edit_update(self, update_id: str, body: str) -> Update:
        '''
        Edit the body of an update.

        :param update_id: The update ID.
        :type update_id: str
        :param body: The new update body text.
        :type body: str
        :return: The edited Update domain object.
        :rtype: Update
        '''

        # Execute the edit update event.
        event = EditUpdate(update_service=self._update_service)
        return event.execute(update_id=update_id, body=body)

    # * method: delete_update
    def delete_update(self, update_id: str) -> dict:
        '''
        Delete an update.

        :param update_id: The update ID.
        :type update_id: str
        :return: The deleted update data.
        :rtype: dict
        '''

        # Execute the delete update event.
        event = DeleteUpdate(update_service=self._update_service)
        return event.execute(update_id=update_id)


    # * method: like_update
    def like_update(self, update_id: str, reaction_type: Optional[str] = None) -> Update:
        '''
        Like an update, optionally with a reaction type.

        :param update_id: The update ID.
        :type update_id: str
        :param reaction_type: Optional reaction type.
        :type reaction_type: Optional[str]
        :return: The liked Update domain object.
        :rtype: Update
        '''

        # Execute the like update event.
        event = LikeUpdate(update_service=self._update_service)
        return event.execute(update_id=update_id, reaction_type=reaction_type)

    # * method: unlike_update
    def unlike_update(self, update_id: str) -> Update:
        '''
        Remove the current user's reaction from an update.

        :param update_id: The update ID.
        :type update_id: str
        :return: The Update domain object.
        :rtype: Update
        '''

        # Execute the unlike update event.
        event = UnlikeUpdate(update_service=self._update_service)
        return event.execute(update_id=update_id)

    # * method: pin_update
    def pin_update(self, update_id: str, item_id: Optional[str] = None) -> Update:
        '''
        Pin an update to the top of an item.

        :param update_id: The update ID.
        :type update_id: str
        :param item_id: Optional item ID.
        :type item_id: Optional[str]
        :return: The pinned Update domain object.
        :rtype: Update
        '''

        # Execute the pin update to top event.
        event = PinUpdateToTop(update_service=self._update_service)
        return event.execute(update_id=update_id, item_id=item_id)

    # * method: unpin_update
    def unpin_update(self, update_id: str, item_id: Optional[str] = None) -> Update:
        '''
        Unpin an update from the top of an item.

        :param update_id: The update ID.
        :type update_id: str
        :param item_id: Optional item ID.
        :type item_id: Optional[str]
        :return: The unpinned Update domain object.
        :rtype: Update
        '''

        # Execute the unpin update from top event.
        event = UnpinUpdateFromTop(update_service=self._update_service)
        return event.execute(update_id=update_id, item_id=item_id)

    # * method: get_folders
    def get_folders(self,
                    workspace_ids: List[str] = None,
                    ids: List[str] = None,
                    limit: int = 25,
                    page: int = 1) -> List[Folder]:
        '''
        Query folders, optionally filtered by workspace IDs or folder IDs.

        :param workspace_ids: Optional list of workspace IDs.
        :type workspace_ids: List[str]
        :param ids: Optional list of folder IDs.
        :type ids: List[str]
        :param limit: Number of folders to retrieve.
        :type limit: int
        :param page: Page number.
        :type page: int
        :return: List of Folder domain objects.
        :rtype: List[Folder]
        '''

        # Execute the query folders event.
        event = QueryFolders(workspace_service=self._workspace_service)
        return event.execute(workspace_ids=workspace_ids, ids=ids, limit=limit, page=page)

    # * method: create_folder
    def create_folder(self,
                      name: str,
                      workspace_id: str = None,
                      color: str = None,
                      parent_folder_id: str = None,
                      custom_icon: str = None,
                      font_weight: str = None) -> Folder:
        '''
        Create a folder in a workspace.

        :param name: The folder name.
        :type name: str
        :param workspace_id: Optional workspace ID.
        :type workspace_id: str
        :param color: Optional folder color (FolderColor).
        :type color: str
        :param parent_folder_id: Optional parent folder ID.
        :type parent_folder_id: str
        :param custom_icon: Optional folder custom icon (FolderCustomIcon).
        :type custom_icon: str
        :param font_weight: Optional folder font weight (FolderFontWeight).
        :type font_weight: str
        :return: The created Folder domain object.
        :rtype: Folder
        '''

        # Execute the create folder event.
        event = CreateFolder(workspace_service=self._workspace_service)
        return event.execute(
            name=name,
            workspace_id=workspace_id,
            color=color,
            parent_folder_id=parent_folder_id,
            custom_icon=custom_icon,
            font_weight=font_weight,
        )

    # * method: update_folder
    def update_folder(self,
                      folder_id: str,
                      name: str = None,
                      color: str = None,
                      parent_folder_id: str = None,
                      workspace_id: str = None,
                      custom_icon: str = None,
                      font_weight: str = None,
                      position: Dict[str, Any] = None,
                      account_product_id: str = None) -> Folder:
        '''
        Update a folder.

        :param folder_id: The folder ID.
        :type folder_id: str
        :param name: Optional folder name.
        :type name: str
        :param color: Optional folder color (FolderColor).
        :type color: str
        :param parent_folder_id: Optional parent folder ID.
        :type parent_folder_id: str
        :param workspace_id: Optional destination workspace ID.
        :type workspace_id: str
        :param custom_icon: Optional folder custom icon (FolderCustomIcon).
        :type custom_icon: str
        :param font_weight: Optional folder font weight (FolderFontWeight).
        :type font_weight: str
        :param position: Optional DynamicPosition, e.g. {'object_id': '123', 'object_type': 'Folder', 'is_after': True}.
        :type position: Dict[str, Any]
        :param account_product_id: Optional target account product ID.
        :type account_product_id: str
        :return: The updated Folder domain object.
        :rtype: Folder
        '''

        # Execute the update folder event.
        event = UpdateFolder(workspace_service=self._workspace_service)
        return event.execute(
            folder_id=folder_id,
            name=name,
            color=color,
            parent_folder_id=parent_folder_id,
            workspace_id=workspace_id,
            custom_icon=custom_icon,
            font_weight=font_weight,
            position=position,
            account_product_id=account_product_id,
        )

    # * method: delete_folder
    def delete_folder(self, folder_id: str) -> Folder:
        '''
        Delete a folder.

        :param folder_id: The folder ID.
        :type folder_id: str
        :return: The deleted Folder domain object.
        :rtype: Folder
        '''

        # Execute the delete folder event.
        event = DeleteFolder(workspace_service=self._workspace_service)
        return event.execute(folder_id=folder_id)


    # * method: get_complexity
    def get_complexity(self) -> Complexity:
        '''
        Retrieve the complexity budget for the request.

        :return: The Complexity domain object.
        :rtype: Complexity
        '''

        # Execute the get complexity event.
        event = GetComplexity(meta_service=self._meta_service)
        return event.execute()

    # * method: get_api_version
    def get_api_version(self) -> ApiVersion:
        '''
        Retrieve the API version used by the request.

        :return: The ApiVersion domain object.
        :rtype: ApiVersion
        '''

        # Execute the get API version event.
        event = GetApiVersion(meta_service=self._meta_service)
        return event.execute()

    # * method: get_api_versions
    def get_api_versions(self) -> List[ApiVersion]:
        '''
        Retrieve the available API versions.

        :return: List of ApiVersion domain objects.
        :rtype: List[ApiVersion]
        '''

        # Execute the get API versions event.
        event = GetApiVersions(meta_service=self._meta_service)
        return event.execute()


    # * method: search_items
    def search_items(self,
             query: str,
             limit: Optional[int] = None,
             strategy: Optional[str] = None,
             date_range: Optional[Dict[str, Any]] = None, board_ids: Optional[List[str]] = None, workspace_ids: Optional[List[str]] = None) -> SearchItemResults:
        '''
        Search items via the Monday.com cross-entity search namespace.

        :param query: The search query string.
        :type query: str
        :param limit: Optional maximum number of results.
        :type limit: Optional[int]
        :param strategy: Optional search strategy (SPEED / BALANCED / QUALITY).
        :type strategy: Optional[str]
        :param date_range: Optional creation and last-update time window (CrossEntityDateRangeInput).
        :type date_range: Optional[Dict[str, Any]]
        :param board_ids: Optional board ids filter.
        :type board_ids: Optional[List[str]]
        :param workspace_ids: Optional workspace ids filter.
        :type workspace_ids: Optional[List[str]]
        :return: The SearchItemResults domain object.
        :rtype: SearchItemResults
        '''

        # Execute the search items event.
        event = SearchItems(search_service=self._search_service)
        return event.execute(
            query=query,
            limit=limit,
            strategy=strategy,
            date_range=date_range,
            board_ids=board_ids,
            workspace_ids=workspace_ids,
        )

    # * method: search_boards
    def search_boards(self,
             query: str,
             limit: Optional[int] = None,
             strategy: Optional[str] = None,
             date_range: Optional[Dict[str, Any]] = None, board_ids: Optional[List[str]] = None, workspace_ids: Optional[List[str]] = None) -> SearchBoardResults:
        '''
        Search boards via the Monday.com cross-entity search namespace.

        :param query: The search query string.
        :type query: str
        :param limit: Optional maximum number of results.
        :type limit: Optional[int]
        :param strategy: Optional search strategy (SPEED / BALANCED / QUALITY).
        :type strategy: Optional[str]
        :param date_range: Optional creation and last-update time window (CrossEntityDateRangeInput).
        :type date_range: Optional[Dict[str, Any]]
        :param board_ids: Optional board ids filter.
        :type board_ids: Optional[List[str]]
        :param workspace_ids: Optional workspace ids filter.
        :type workspace_ids: Optional[List[str]]
        :return: The SearchBoardResults domain object.
        :rtype: SearchBoardResults
        '''

        # Execute the search boards event.
        event = SearchBoards(search_service=self._search_service)
        return event.execute(
            query=query,
            limit=limit,
            strategy=strategy,
            date_range=date_range,
            board_ids=board_ids,
            workspace_ids=workspace_ids,
        )

    # * method: search_docs
    def search_docs(self,
             query: str,
             limit: Optional[int] = None,
             strategy: Optional[str] = None,
             date_range: Optional[Dict[str, Any]] = None, workspace_ids: Optional[List[str]] = None, ids: Optional[List[str]] = None) -> SearchDocResults:
        '''
        Search docs via the Monday.com cross-entity search namespace.

        :param query: The search query string.
        :type query: str
        :param limit: Optional maximum number of results.
        :type limit: Optional[int]
        :param strategy: Optional search strategy (SPEED / BALANCED / QUALITY).
        :type strategy: Optional[str]
        :param date_range: Optional creation and last-update time window (CrossEntityDateRangeInput).
        :type date_range: Optional[Dict[str, Any]]
        :param workspace_ids: Optional workspace ids filter.
        :type workspace_ids: Optional[List[str]]
        :param ids: Optional ids filter.
        :type ids: Optional[List[str]]
        :return: The SearchDocResults domain object.
        :rtype: SearchDocResults
        '''

        # Execute the search docs event.
        event = SearchDocs(search_service=self._search_service)
        return event.execute(
            query=query,
            limit=limit,
            strategy=strategy,
            date_range=date_range,
            workspace_ids=workspace_ids,
            ids=ids,
        )

    # * method: search_updates
    def search_updates(self,
             query: str,
             limit: Optional[int] = None,
             strategy: Optional[str] = None,
             date_range: Optional[Dict[str, Any]] = None, board_ids: Optional[List[str]] = None, workspace_ids: Optional[List[str]] = None, creator_ids: Optional[List[str]] = None) -> SearchUpdateResults:
        '''
        Search updates via the Monday.com cross-entity search namespace.

        :param query: The search query string.
        :type query: str
        :param limit: Optional maximum number of results.
        :type limit: Optional[int]
        :param strategy: Optional search strategy (SPEED / BALANCED / QUALITY).
        :type strategy: Optional[str]
        :param date_range: Optional creation and last-update time window (CrossEntityDateRangeInput).
        :type date_range: Optional[Dict[str, Any]]
        :param board_ids: Optional board ids filter.
        :type board_ids: Optional[List[str]]
        :param workspace_ids: Optional workspace ids filter.
        :type workspace_ids: Optional[List[str]]
        :param creator_ids: Optional creator ids filter.
        :type creator_ids: Optional[List[str]]
        :return: The SearchUpdateResults domain object.
        :rtype: SearchUpdateResults
        '''

        # Execute the search updates event.
        event = SearchUpdates(search_service=self._search_service)
        return event.execute(
            query=query,
            limit=limit,
            strategy=strategy,
            date_range=date_range,
            board_ids=board_ids,
            workspace_ids=workspace_ids,
            creator_ids=creator_ids,
        )

    # * method: search_users
    def search_users(self,
             query: str,
             limit: Optional[int] = None,
             strategy: Optional[str] = None,
             date_range: Optional[Dict[str, Any]] = None) -> SearchUserResults:
        '''
        Search users via the Monday.com cross-entity search namespace.

        :param query: The search query string.
        :type query: str
        :param limit: Optional maximum number of results.
        :type limit: Optional[int]
        :param strategy: Optional search strategy (SPEED / BALANCED / QUALITY).
        :type strategy: Optional[str]
        :param date_range: Optional creation and last-update time window (CrossEntityDateRangeInput).
        :type date_range: Optional[Dict[str, Any]]
        :return: The SearchUserResults domain object.
        :rtype: SearchUserResults
        '''

        # Execute the search users event.
        event = SearchUsers(search_service=self._search_service)
        return event.execute(
            query=query,
            limit=limit,
            strategy=strategy,
            date_range=date_range,
        )

    # * method: search_workspaces
    def search_workspaces(self,
             query: str,
             limit: Optional[int] = None,
             strategy: Optional[str] = None,
             date_range: Optional[Dict[str, Any]] = None, workspace_ids: Optional[List[str]] = None, kind: Optional[str] = None) -> SearchWorkspaceResults:
        '''
        Search workspaces via the Monday.com cross-entity search namespace.

        :param query: The search query string.
        :type query: str
        :param limit: Optional maximum number of results.
        :type limit: Optional[int]
        :param strategy: Optional search strategy (SPEED / BALANCED / QUALITY).
        :type strategy: Optional[str]
        :param date_range: Optional creation and last-update time window (CrossEntityDateRangeInput).
        :type date_range: Optional[Dict[str, Any]]
        :param workspace_ids: Optional workspace ids filter.
        :type workspace_ids: Optional[List[str]]
        :param kind: Optional kind filter.
        :type kind: Optional[str]
        :return: The SearchWorkspaceResults domain object.
        :rtype: SearchWorkspaceResults
        '''

        # Execute the search workspaces event.
        event = SearchWorkspaces(search_service=self._search_service)
        return event.execute(
            query=query,
            limit=limit,
            strategy=strategy,
            date_range=date_range,
            workspace_ids=workspace_ids,
            kind=kind,
        )


    # * method: set_item_description_content
    def set_item_description_content(self, item_id: str, markdown: str) -> DocBlocksFromMarkdownResult:
        '''
        Set the description content of an item from markdown.

        :param item_id: The item ID.
        :type item_id: str
        :param markdown: The markdown content to set as the item description.
        :type markdown: str
        :return: The doc blocks from markdown result.
        :rtype: DocBlocksFromMarkdownResult
        '''

        # Execute the set item description content event.
        event = SetItemDescriptionContent(item_service=self._item_service)
        return event.execute(item_id=item_id, markdown=markdown)

    # * method: get_item_dependency
    def get_item_dependency(self, board_id: str, item_id: str) -> Optional[ItemDependency]:
        '''
        Retrieve an item and its dependency predecessor edges.

        :param board_id: The board ID containing the item.
        :type board_id: str
        :param item_id: The item ID.
        :type item_id: str
        :return: The ItemDependency domain object, or None.
        :rtype: Optional[ItemDependency]
        '''

        # Execute the get item dependency event.
        event = GetItemDependency(item_service=self._item_service)
        return event.execute(board_id=board_id, item_id=item_id)

    # * method: update_dependency_column
    def update_dependency_column(self,
                                 board_id: str,
                                 item_id: str,
                                 column_id: str,
                                 value: Dict[str, Any],
                                 successor_new_date: Optional[Dict[str, Any]] = None) -> Any:
        '''
        Update a dependency column value on an item.

        :param board_id: The board ID containing the item.
        :type board_id: str
        :param item_id: The item (pulse) ID.
        :type item_id: str
        :param column_id: The dependency column ID.
        :type column_id: str
        :param value: The DependencyValueInput dict (added_pulse / removed_pulse).
        :type value: Dict[str, Any]
        :param successor_new_date: Optional TimelineDateInput dict for the successor date.
        :type successor_new_date: Optional[Dict[str, Any]]
        :return: The parsed JSON scalar payload.
        :rtype: Any
        '''

        # Execute the update dependency column event.
        event = UpdateDependencyColumn(item_service=self._item_service)
        return event.execute(
            board_id=board_id,
            item_id=item_id,
            column_id=column_id,
            value=value,
            successor_new_date=successor_new_date,
        )

    # * method: batch_update_dependency_column
    def batch_update_dependency_column(self, board_id: str, column_id: str, values: List[Dict[str, Any]]) -> Any:
        '''
        Update dependency column values for multiple items on a board.

        :param board_id: The board ID containing the items.
        :type board_id: str
        :param column_id: The dependency column ID.
        :type column_id: str
        :param values: List of DependencyPulseValueInput dicts (pulseId, value).
        :type values: List[Dict[str, Any]]
        :return: The parsed JSON scalar payload.
        :rtype: Any
        '''

        # Execute the batch update dependency column event.
        event = BatchUpdateDependencyColumn(item_service=self._item_service)
        return event.execute(board_id=board_id, column_id=column_id, values=values)


    # * method: aggregate
    def aggregate(self, query: Dict[str, Any]) -> AggregateQueryResult:
        '''
        Run an aggregate query over board items.

        :param query: The AggregateQueryInput dict (from, select, optional group_by, query, limit).
        :type query: Dict[str, Any]
        :return: The AggregateQueryResult domain object.
        :rtype: AggregateQueryResult
        '''

        # Execute the aggregate board items event.
        event = AggregateBoardItems(board_service=self._board_service)
        return event.execute(query=query)

    # * method: get_items_history
    def get_items_history(self, query: Dict[str, Any]) -> ItemsHistoryResultSet:
        '''
        Query historical item data from a board at specific timestamps.

        :param query: The ItemsHistoryQueryInput dict (from, at_timestamps, optional select, query, order_by, limit, after).
        :type query: Dict[str, Any]
        :return: The ItemsHistoryResultSet domain object.
        :rtype: ItemsHistoryResultSet
        '''

        # Execute the query items history event.
        event = QueryItemsHistory(board_service=self._board_service)
        return event.execute(query=query)

    # * method: aggregate_history
    def aggregate_history(self, query: Dict[str, Any]) -> AggregateHistoryResultSet:
        '''
        Query historical aggregated data from a board at specific timestamps.

        :param query: The AggregateHistoryQueryInput dict (from, at_timestamps, select, optional group_by, query, limit).
        :type query: Dict[str, Any]
        :return: The AggregateHistoryResultSet domain object.
        :rtype: AggregateHistoryResultSet
        '''

        # Execute the aggregate items history event.
        event = AggregateItemsHistory(board_service=self._board_service)
        return event.execute(query=query)


    # * method: update_column
    def update_column(self, board_id: str, column_id: str, column_type: str, revision: str, title: str = None, description: str = None, width: int = None, capabilities: Optional[dict] = None, settings: Any = None) -> Column:
        '''
        Update a column on a board using the generic update_column mutation.

        :param board_id: The board ID.
        :type board_id: str
        :param column_id: The column ID.
        :type column_id: str
        :param column_type: The column type. Must match the existing column type.
        :type column_type: str
        :param revision: The column revision, used for optimistic concurrency control.
        :type revision: str
        :param title: Optional new column title.
        :type title: str
        :param description: Optional new column description.
        :type description: str
        :param width: Optional new column width.
        :type width: int
        :param capabilities: Optional ColumnCapabilitiesInput dict.
        :type capabilities: Optional[dict]
        :param settings: Optional type-specific column settings.
        :type settings: Any
        :return: The updated column.
        :rtype: Column
        '''

        # Execute the update board column event.
        event = UpdateBoardColumn(board_service=self._board_service)
        return event.execute(
            board_id=board_id,
            column_id=column_id,
            column_type=column_type,
            revision=revision,
            title=title,
            description=description,
            width=width,
            capabilities=capabilities,
            settings=settings,
        )

    # * method: get_column_type_schema
    def get_column_type_schema(self, column_type: str) -> dict:
        '''
        Retrieve the JSON schema definition for a column type.

        :param column_type: The column type (e.g. status, dropdown, text).
        :type column_type: str
        :return: The column type schema dict.
        :rtype: dict
        '''

        # Execute the get column type schema event.
        event = GetColumnTypeSchema(board_service=self._board_service)
        return event.execute(column_type=column_type)


    # * method: create_status_column
    def create_status_column(self, board_id: str, title: str, column_id: str = None, description: str = None, after_column_id: str = None, capabilities: Optional[dict] = None, defaults: Optional[dict] = None) -> Column:
        '''
        Create a status column on a board with typed settings.

        :param board_id: The board ID.
        :type board_id: str
        :param title: The column title.
        :type title: str
        :param column_id: Optional column ID. Monday generates one when omitted.
        :type column_id: str
        :param description: Optional description.
        :type description: str
        :param after_column_id: Optional column ID after which the new column is inserted.
        :type after_column_id: str
        :param capabilities: Optional StatusColumnCapabilitiesInput dict.
        :type capabilities: Optional[dict]
        :param defaults: Optional CreateStatusColumnSettingsInput dict.
        :type defaults: Optional[dict]
        :return: The created column.
        :rtype: Column
        '''

        # Execute the create status column event.
        event = CreateStatusColumn(board_service=self._board_service)
        return event.execute(
            board_id=board_id,
            title=title,
            column_id=column_id,
            description=description,
            after_column_id=after_column_id,
            capabilities=capabilities,
            defaults=defaults,
        )

    # * method: update_status_column
    def update_status_column(self, board_id: str, column_id: str, revision: str, title: str = None, description: str = None, width: int = None, capabilities: Optional[dict] = None, settings: Optional[dict] = None) -> Column:
        '''
        Update a status column on a board with typed settings.

        :param board_id: The board ID.
        :type board_id: str
        :param column_id: The column ID.
        :type column_id: str
        :param revision: The column revision, used for optimistic concurrency control.
        :type revision: str
        :param title: Optional new column title.
        :type title: str
        :param description: Optional new column description.
        :type description: str
        :param width: Optional new column width.
        :type width: int
        :param capabilities: Optional StatusColumnCapabilitiesInput dict.
        :type capabilities: Optional[dict]
        :param settings: Optional UpdateStatusColumnSettingsInput dict.
        :type settings: Optional[dict]
        :return: The updated column.
        :rtype: Column
        '''

        # Execute the update status column event.
        event = UpdateStatusColumn(board_service=self._board_service)
        return event.execute(
            board_id=board_id,
            column_id=column_id,
            revision=revision,
            title=title,
            description=description,
            width=width,
            capabilities=capabilities,
            settings=settings,
        )

    # * method: create_dropdown_column
    def create_dropdown_column(self, board_id: str, title: str, column_id: str = None, description: str = None, after_column_id: str = None, defaults: Optional[dict] = None) -> Column:
        '''
        Create a dropdown column on a board with typed settings.

        :param board_id: The board ID.
        :type board_id: str
        :param title: The column title.
        :type title: str
        :param column_id: Optional column ID. Monday generates one when omitted.
        :type column_id: str
        :param description: Optional description.
        :type description: str
        :param after_column_id: Optional column ID after which the new column is inserted.
        :type after_column_id: str
        :param defaults: Optional CreateDropdownColumnSettingsInput dict.
        :type defaults: Optional[dict]
        :return: The created column.
        :rtype: Column
        '''

        # Execute the create dropdown column event.
        event = CreateDropdownColumn(board_service=self._board_service)
        return event.execute(
            board_id=board_id,
            title=title,
            column_id=column_id,
            description=description,
            after_column_id=after_column_id,
            defaults=defaults,
        )

    # * method: update_dropdown_column
    def update_dropdown_column(self, board_id: str, column_id: str, revision: str, title: str = None, description: str = None, width: int = None, settings: Optional[dict] = None) -> Column:
        '''
        Update a dropdown column on a board with typed settings.

        :param board_id: The board ID.
        :type board_id: str
        :param column_id: The column ID.
        :type column_id: str
        :param revision: The column revision, used for optimistic concurrency control.
        :type revision: str
        :param title: Optional new column title.
        :type title: str
        :param description: Optional new column description.
        :type description: str
        :param width: Optional new column width.
        :type width: int
        :param settings: Optional UpdateDropdownColumnSettingsInput dict.
        :type settings: Optional[dict]
        :return: The updated column.
        :rtype: Column
        '''

        # Execute the update dropdown column event.
        event = UpdateDropdownColumn(board_service=self._board_service)
        return event.execute(
            board_id=board_id,
            column_id=column_id,
            revision=revision,
            title=title,
            description=description,
            width=width,
            settings=settings,
        )


    # * method: add_required_column
    def add_required_column(self, board_id: str, column_id: str, entity_type: str = None) -> RequiredColumns:
        '''
        Add a required column to a board.

        :param board_id: The board ID.
        :type board_id: str
        :param column_id: The column ID to require.
        :type column_id: str
        :param entity_type: Optional ValidationsEntityType (board). Defaults to board on Monday.
        :type entity_type: str
        :return: The required columns.
        :rtype: RequiredColumns
        '''

        # Execute the add required column event.
        event = AddRequiredColumn(board_service=self._board_service)
        return event.execute(board_id=board_id, column_id=column_id, entity_type=entity_type)

    # * method: remove_required_column
    def remove_required_column(self, board_id: str, column_id: str, entity_type: str = None) -> RequiredColumns:
        '''
        Remove a required column from a board.

        :param board_id: The board ID.
        :type board_id: str
        :param column_id: The column ID to stop requiring.
        :type column_id: str
        :param entity_type: Optional ValidationsEntityType (board). Defaults to board on Monday.
        :type entity_type: str
        :return: The required columns.
        :rtype: RequiredColumns
        '''

        # Execute the remove required column event.
        event = RemoveRequiredColumn(board_service=self._board_service)
        return event.execute(board_id=board_id, column_id=column_id, entity_type=entity_type)

    # * method: get_board_dependencies
    def get_board_dependencies(self, board_id: str, limit: int = None, page: int = None, include_items_without_predecessors: bool = None) -> BoardDependencies:
        '''
        Retrieve the items on a board with their dependency predecessor edges.

        :param board_id: The board ID.
        :type board_id: str
        :param limit: Optional maximum number of items per page.
        :type limit: int
        :param page: Optional page number.
        :type page: int
        :param include_items_without_predecessors: Optional flag to include items that have no predecessors.
        :type include_items_without_predecessors: bool
        :return: The BoardDependencies domain object.
        :rtype: BoardDependencies
        '''

        # Execute the get board dependencies event.
        event = GetBoardDependencies(board_service=self._board_service)
        return event.execute(
            board_id=board_id,
            limit=limit,
            page=page,
            include_items_without_predecessors=include_items_without_predecessors,
        )

    # * method: get_dependency_column_config
    def get_dependency_column_config(self, board_id: str, account_id: str, user_id: str) -> DependencyColumnConfigResult:
        '''
        Retrieve the dependency column configurations for a board.

        :param board_id: The board ID.
        :type board_id: str
        :param account_id: The account ID.
        :type account_id: str
        :param user_id: The user ID.
        :type user_id: str
        :return: The DependencyColumnConfigResult domain object.
        :rtype: DependencyColumnConfigResult
        '''

        # Execute the get dependency column config event.
        event = GetDependencyColumnConfig(board_service=self._board_service)
        return event.execute(board_id=board_id, account_id=account_id, user_id=user_id)


    # * method: get_board_automations
    def get_board_automations(self, ids: List[str] = None, board_ids: List[str] = None, limit: int = None, cursor: str = None) -> AutomationsPage:
        '''
        Retrieve a page of board automations.

        :param ids: Optional list of automation IDs to filter by.
        :type ids: List[str]
        :param board_ids: Optional list of board IDs to filter by.
        :type board_ids: List[str]
        :param limit: Optional maximum number of automations per page.
        :type limit: int
        :param cursor: Optional cursor for the next page.
        :type cursor: str
        :return: The AutomationsPage domain object.
        :rtype: AutomationsPage
        '''

        # Execute the query board automations event.
        event = QueryBoardAutomations(board_service=self._board_service)
        return event.execute(ids=ids, board_ids=board_ids, limit=limit, cursor=cursor)

    # * method: delete_board_automation
    def delete_board_automation(self, automation_id: str, board_id: str) -> BoardAutomationDeleteResult:
        '''
        Delete a board automation.

        :param automation_id: The automation ID.
        :type automation_id: str
        :param board_id: The board ID.
        :type board_id: str
        :return: The BoardAutomationDeleteResult domain object.
        :rtype: BoardAutomationDeleteResult
        '''

        # Execute the delete board automation event.
        event = DeleteBoardAutomation(board_service=self._board_service)
        return event.execute(automation_id=automation_id, board_id=board_id)


    # * method: create_board_export
    def create_board_export(self, board_id: str, export_options: Optional[dict] = None, time_zone: str = None) -> Optional[ExportResult]:
        '''
        Create a board export, returning either a completed file or a started async job.

        :param board_id: The board ID.
        :type board_id: str
        :param export_options: Optional CreateBoardExportOptionsInput dict.
        :type export_options: Optional[dict]
        :param time_zone: Optional time zone for the export.
        :type time_zone: str
        :return: The ExportResult domain object, or None.
        :rtype: Optional[ExportResult]
        '''

        # Execute the create board export event.
        event = CreateBoardExport(board_service=self._board_service)
        return event.execute(board_id=board_id, export_options=export_options, time_zone=time_zone)

    # * method: get_export_job_status
    def get_export_job_status(self, job_id: str) -> Optional[ExportJobStatusInfo]:
        '''
        Retrieve the status of an async board export job.

        :param job_id: The export job ID.
        :type job_id: str
        :return: The ExportJobStatusInfo domain object, or None.
        :rtype: Optional[ExportJobStatusInfo]
        '''

        # Execute the get export job status event.
        event = GetExportJobStatus(board_service=self._board_service)
        return event.execute(job_id=job_id)

    # * method: get_job_status
    def get_job_status(self, job_id: str) -> AsyncJobStatus:
        '''
        Retrieve the status of an async job.

        :param job_id: The job ID.
        :type job_id: str
        :return: The AsyncJobStatus domain object.
        :rtype: AsyncJobStatus
        '''

        # Execute the get job status event.
        event = GetJobStatus(meta_service=self._meta_service)
        return event.execute(job_id=job_id)


    # * method: __repr__
    def __repr__(self) -> str:
        '''String representation.'''
        return 'MondayApiContext(authenticated=True)'
