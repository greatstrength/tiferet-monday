"""Tiferet Monday Board Context"""

# *** imports

# ** core
from typing import Any, Dict, Iterator, List, Optional

# ** infra
from pydantic import Field

# ** app
from .core import MondayContext
from ..domain.board import Board, Column, Group, RequiredColumns, BoardDependencies, DependencyColumnConfigResult, AutomationsPage, BoardAutomationDeleteResult, ExportResult
from ..domain.analytics import AggregateQueryResult, ItemsHistoryResultSet, AggregateHistoryResultSet
from ..domain.item import ItemPage, BulkItemOperationResult, ItemDependency
from ..domain.core import MondayDomainObject
from ..events.board import (
    GetBoard,
    CreateBoard,
    QueryBoardColumns,
    QueryBoardGroups,
    QueryBoardItems,
    QueryBoardItemsByColumnValues,
    CreateBoardItem,
    ArchiveBoard,
    UpdateBoard,
    DuplicateBoard,
    DeleteBoard,
    CreateBoardGroup,
    UpdateBoardGroup,
    DuplicateBoardGroup,
    ArchiveBoardGroup,
    DeleteBoardGroup,
    CreateBoardColumn,
    UpdateBoardColumn,
    GetColumnTypeSchema,
    CreateStatusColumn,
    UpdateStatusColumn,
    CreateDropdownColumn,
    UpdateDropdownColumn,
    AddRequiredColumn,
    RemoveRequiredColumn,
    GetBoardDependencies,
    GetDependencyColumnConfig,
    QueryBoardAutomations,
    DeleteBoardAutomation,
    CreateBoardExport,
    ChangeColumnTitle,
    ChangeColumnMetadata,
    DeleteBoardColumn,
)
from ..events.item import BulkArchiveItems, BulkDeleteItems, GetItemDependency, BatchUpdateDependencyColumn
from ..events.board import AggregateBoardItems, QueryItemsHistory, AggregateItemsHistory
from ..domain.webhook import Webhook
from ..events.webhook import QueryWebhooks, CreateWebhook, DeleteWebhook


# *** contexts

# ** model: board_item_page
class BoardItemPage(MondayDomainObject):
    '''
    A single page of board items exposed as ItemContext objects.
    Mirrors the ItemPage domain object at the context (client) layer.
    '''

    # * attribute: items
    items: List[Any] = Field(
        default_factory=list,
        description='The ItemContext objects on this page.'
    )

    # * attribute: cursor
    cursor: Optional[str] = Field(
        default=None,
        description='The cursor for the next page, or None when there are no more pages.'
    )

    # * property: has_more
    @property
    def has_more(self) -> bool:
        '''Whether another page of items is available.'''
        return bool(self.cursor)


# ** context: board_context
class BoardContext(MondayContext):
    '''
    Context-as-client for a Monday.com board.
    Wraps a Board domain object and exposes domain behaviors as methods.
    Each method triggers a domain event via injected services.
    '''

    # * attribute: domain_type
    domain_type = Board

    # * attribute: domain
    domain: Board

    # * init
    def __init__(self, board: Board = None, api_key: str = None, **kwargs):
        '''
        Initialize the board context.

        :param board: The board domain object. Omit it only when from_domain binds the object.
        :type board: Board
        :param api_key: The Monday.com API key. Required.
        :type api_key: str
        '''

        # Initialize the parent context.
        super().__init__(api_key, **kwargs)

        # Bind the board domain object.
        self.domain = board

    # * property: id
    @property
    def id(self) -> str:
        '''The board ID.'''
        return self.domain.id

    # * property: name
    @property
    def name(self) -> str:
        '''The board name.'''
        return self.domain.name

    # * property: description
    @property
    def description(self) -> Optional[str]:
        '''The board description.'''
        return self.domain.description

    # * property: board_kind
    @property
    def board_kind(self) -> Optional[str]:
        '''The board kind.'''
        return self.domain.board_kind

    # * property: state
    @property
    def state(self) -> Optional[str]:
        '''The board state.'''
        return self.domain.state

    # * method: get_items_page
    def get_items_page(self, limit: int = 25, cursor: str = None, query_params: Dict[str, Any] = None) -> BoardItemPage:
        '''
        Query a single page of items from this board using cursor pagination.
        Returns a BoardItemPage holding ItemContext objects, the next cursor, and has_more.

        :param limit: Number of items per page.
        :type limit: int
        :param cursor: Optional cursor from a previous page. When None, the first page is queried.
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
        if query_params is None:
            page = event.execute(board_id=self.id, limit=limit, cursor=cursor)
        else:
            page = event.execute(board_id=self.id, limit=limit, cursor=cursor, query_params=query_params)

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

    # * method: get_items
    def get_items(self, limit: int = 25, cursor: str = None) -> list:
        '''
        Query a single page of items from this board. Returns a list of ItemContext objects.

        :param limit: Number of items to retrieve.
        :type limit: int
        :param cursor: Optional cursor from a previous page. When None, the first page is queried.
        :type cursor: str
        :return: List of ItemContext objects.
        :rtype: List[ItemContext]
        '''

        # Return the items from a single page.
        return self.get_items_page(limit=limit, cursor=cursor).items

    # * method: iter_items
    def iter_items(self, page_size: int = 25, max_items: int = None, query_params: Dict[str, Any] = None) -> Iterator['ItemContext']:
        '''
        Lazily iterate items from this board across cursor-paginated pages.
        Fetches one page at a time via QueryBoardItems and stops when the cursor
        is exhausted, a page returns no items, or max_items items have been yielded.

        :param page_size: Number of items requested per page.
        :type page_size: int
        :param max_items: Optional maximum number of items to yield.
        :type max_items: int
        :param query_params: Optional ItemsQuery filter (rules, operator, order_by, ids). Applied to the first page only.
        :type query_params: Dict[str, Any]
        :return: Iterator of ItemContext objects.
        :rtype: Iterator[ItemContext]
        '''

        # Yield nothing when the cap is zero or negative.
        if max_items is not None and max_items <= 0:
            return

        # Walk pages until the cursor is exhausted or the cap is reached.
        yielded = 0
        cursor = None
        seen_cursors = set()
        while True:

            # Request only as many items as are still needed.
            limit = page_size
            if max_items is not None:
                limit = min(page_size, max_items - yielded)

            # Fetch a single page.
            if cursor is None and query_params is not None:
                page = self.get_items_page(limit=limit, cursor=cursor, query_params=query_params)
            else:
                page = self.get_items_page(limit=limit, cursor=cursor)

            # Yield items from the page, stopping at the cap.
            for item in page.items:
                yield item
                yielded += 1
                if max_items is not None and yielded >= max_items:
                    return

            # Stop when there is no next page, the page was empty, or the cursor repeated.
            if not page.items or not page.has_more or page.cursor in seen_cursors:
                return
            seen_cursors.add(page.cursor)
            cursor = page.cursor

    # * method: _wrap_item_page
    def _wrap_item_page(self, page: ItemPage) -> BoardItemPage:
        '''
        Wrap an ItemPage of Item domain objects in a BoardItemPage of ItemContext objects.

        :param page: The item page.
        :type page: ItemPage
        :return: The board item page.
        :rtype: BoardItemPage
        '''

        # Import here to avoid circular dependency.
        from .item import ItemContext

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
    def get_items_page_by_column_values(self, columns: List[Dict[str, Any]] = None, limit: int = 25, cursor: str = None) -> BoardItemPage:
        '''
        Query a single page of items on this board matching one or more column values.
        Pass columns for the first page, then pass the returned cursor (without columns) for later pages.

        :param columns: Column filters, each with column_id and column_values. Required for the first page.
        :type columns: List[Dict[str, Any]]
        :param limit: Number of items per page.
        :type limit: int
        :param cursor: Optional cursor from a previous page.
        :type cursor: str
        :return: The board item page.
        :rtype: BoardItemPage
        '''

        # Execute the query board items by column values event for a single page.
        event = QueryBoardItemsByColumnValues(board_service=self._board_service)
        page = event.execute(board_id=self.id, columns=columns, limit=limit, cursor=cursor)

        # Wrap each item in an ItemContext.
        return self._wrap_item_page(page)

    # * method: iter_items_by_column_values
    def iter_items_by_column_values(self, columns: List[Dict[str, Any]], page_size: int = 25, max_items: int = None) -> Iterator['ItemContext']:
        '''
        Lazily iterate items on this board matching one or more column values across cursor-paginated pages.
        Stops when the cursor is exhausted, a page returns no items, or max_items items have been yielded.

        :param columns: Column filters, each with column_id and column_values.
        :type columns: List[Dict[str, Any]]
        :param page_size: Number of items requested per page.
        :type page_size: int
        :param max_items: Optional maximum number of items to yield.
        :type max_items: int
        :return: Iterator of ItemContext objects.
        :rtype: Iterator[ItemContext]
        '''

        # Yield nothing when the cap is zero or negative.
        if max_items is not None and max_items <= 0:
            return

        # Walk pages until the cursor is exhausted or the cap is reached.
        yielded = 0
        cursor = None
        seen_cursors = set()
        while True:

            # Request only as many items as are still needed.
            limit = page_size
            if max_items is not None:
                limit = min(page_size, max_items - yielded)

            # Fetch a single page, passing columns only on the first page.
            if cursor is None:
                page = self.get_items_page_by_column_values(columns=columns, limit=limit)
            else:
                page = self.get_items_page_by_column_values(limit=limit, cursor=cursor)

            # Yield items from the page, stopping at the cap.
            for item in page.items:
                yield item
                yielded += 1
                if max_items is not None and yielded >= max_items:
                    return

            # Stop when there is no next page, the page was empty, or the cursor repeated.
            if not page.items or not page.has_more or page.cursor in seen_cursors:
                return
            seen_cursors.add(page.cursor)
            cursor = page.cursor

    # * method: get_columns
    def get_columns(self) -> List[Column]:
        '''
        Query all columns in this board.

        :return: List of Column domain objects.
        :rtype: List[Column]
        '''

        # Execute the query board columns event.
        event = QueryBoardColumns(board_service=self._board_service)
        return event.execute(board_id=self.id)

    # * method: get_groups
    def get_groups(self) -> List[Group]:
        '''
        Query all groups in this board.

        :return: List of Group domain objects.
        :rtype: List[Group]
        '''

        # Execute the query board groups event.
        event = QueryBoardGroups(board_service=self._board_service)
        return event.execute(board_id=self.id)

    # * method: create_item
    def create_item(self, item_name: str, group_id: str = None, column_values: Dict[str, Any] = None, create_labels_if_missing: bool = False, position_relative_method: str = None, relative_to: str = None, **kwargs):
        '''
        Create a new item in this board. Returns an ItemContext.

        :param item_name: The item name.
        :type item_name: str
        :param group_id: Optional group ID.
        :type group_id: str
        :param column_values: Optional column values.
        :type column_values: Dict[str, Any]
        :return: The created ItemContext.
        :rtype: ItemContext
        '''

        # Import here to avoid circular dependency.
        from .item import ItemContext

        # Execute the create board item event.
        event = CreateBoardItem(board_service=self._board_service)
        data = event.execute(
            board_id=self.id,
            item_name=item_name,
            group_id=group_id,
            column_values=column_values,
            create_labels_if_missing=create_labels_if_missing,
            position_relative_method=position_relative_method,
            relative_to=relative_to,
            **kwargs,
        )

        # Wrap in ItemContext.
        return ItemContext.from_api_data(data, api_key=self._api_key, board_service=self._board_service, item_service=self._item_service)


    # * method: _wrap_board
    def _wrap_board(self, board: Board) -> 'BoardContext':
        '''
        Wrap a board domain object in a BoardContext that shares this context's services.

        :param board: The board domain object.
        :type board: Board
        :return: The board context.
        :rtype: BoardContext
        '''

        # Return a board context bound to the same services.
        return BoardContext(
            board=board,
            api_key=self._api_key,
            board_service=self._board_service,
            item_service=self._item_service,
            webhook_service=self._webhook_service,
        )

    # * method: archive
    def archive(self) -> 'BoardContext':
        '''
        Archive this board.

        :return: The archived board context.
        :rtype: BoardContext
        '''

        # Execute the archive board event.
        event = ArchiveBoard(board_service=self._board_service)
        board = event.execute(board_id=self.id)

        # Return the archived board context.
        return self._wrap_board(board)

    # * method: update
    def update(self, board_attribute: str, new_value: str) -> 'BoardContext':
        '''
        Update a single attribute on this board.

        :param board_attribute: The board attribute to update (name / description / communication / item_nickname).
        :type board_attribute: str
        :param new_value: The new attribute value.
        :type new_value: str
        :return: The updated board context.
        :rtype: BoardContext
        '''

        # Execute the update board event.
        event = UpdateBoard(board_service=self._board_service)
        board = event.execute(
            board_id=self.id,
            board_attribute=board_attribute,
            new_value=new_value,
        )

        # Return the updated board context.
        return self._wrap_board(board)

    # * method: duplicate
    def duplicate(self,
                  duplicate_type: str,
                  board_name: str = None,
                  workspace_id: str = None,
                  folder_id: str = None,
                  keep_subscribers: bool = None) -> 'BoardContext':
        '''
        Duplicate this board.

        :param duplicate_type: The duplication type (duplicate_board_with_structure / duplicate_board_with_pulses / duplicate_board_with_pulses_and_updates).
        :type duplicate_type: str
        :param board_name: Optional name for the duplicated board.
        :type board_name: str
        :param workspace_id: Optional destination workspace ID.
        :type workspace_id: str
        :param folder_id: Optional destination folder ID.
        :type folder_id: str
        :param keep_subscribers: Optional flag to duplicate subscribers.
        :type keep_subscribers: bool
        :return: The duplicated board context.
        :rtype: BoardContext
        '''

        # Execute the duplicate board event.
        event = DuplicateBoard(board_service=self._board_service)
        board = event.execute(
            board_id=self.id,
            duplicate_type=duplicate_type,
            board_name=board_name,
            workspace_id=workspace_id,
            folder_id=folder_id,
            keep_subscribers=keep_subscribers,
        )

        # Return the duplicated board context.
        return self._wrap_board(board)

    # * method: delete
    def delete(self) -> 'BoardContext':
        '''
        Delete this board.

        :return: The deleted board context.
        :rtype: BoardContext
        '''

        # Execute the delete board event.
        event = DeleteBoard(board_service=self._board_service)
        board = event.execute(board_id=self.id)

        # Return the deleted board context.
        return self._wrap_board(board)


    # * method: create_group
    def create_group(self, group_name: str, group_color: str = None, position_relative_method: str = None, relative_to: str = None) -> Group:
        '''
        Create a group in this board.

        :param group_name: The group name.
        :type group_name: str
        :param group_color: Optional group color.
        :type group_color: str
        :param position_relative_method: Optional relative position method (before_at / after_at).
        :type position_relative_method: str
        :param relative_to: Optional group ID to position next to.
        :type relative_to: str
        :return: The created group.
        :rtype: Group
        '''

        # Execute the create board group event.
        event = CreateBoardGroup(board_service=self._board_service)
        return event.execute(
            board_id=self.id,
            group_name=group_name,
            group_color=group_color,
            position_relative_method=position_relative_method,
            relative_to=relative_to,
        )

    # * method: update_group
    def update_group(self, group_id: str, group_attribute: str, new_value: str) -> Group:
        '''
        Update a single attribute on a group in this board.

        :param group_id: The group ID.
        :type group_id: str
        :param group_attribute: The group attribute to update (title / color / position / relative_position_after / relative_position_before).
        :type group_attribute: str
        :param new_value: The new attribute value.
        :type new_value: str
        :return: The updated group.
        :rtype: Group
        '''

        # Execute the update board group event.
        event = UpdateBoardGroup(board_service=self._board_service)
        return event.execute(
            board_id=self.id,
            group_id=group_id,
            group_attribute=group_attribute,
            new_value=new_value,
        )

    # * method: duplicate_group
    def duplicate_group(self, group_id: str, group_title: str = None, add_to_top: bool = None) -> Group:
        '''
        Duplicate a group in this board.

        :param group_id: The group ID.
        :type group_id: str
        :param group_title: Optional title for the duplicated group.
        :type group_title: str
        :param add_to_top: Optional flag to add the duplicated group at the top.
        :type add_to_top: bool
        :return: The duplicated group.
        :rtype: Group
        '''

        # Execute the duplicate board group event.
        event = DuplicateBoardGroup(board_service=self._board_service)
        return event.execute(
            board_id=self.id,
            group_id=group_id,
            group_title=group_title,
            add_to_top=add_to_top,
        )

    # * method: archive_group
    def archive_group(self, group_id: str) -> Group:
        '''
        Archive a group in this board.

        :param group_id: The group ID.
        :type group_id: str
        :return: The archived group.
        :rtype: Group
        '''

        # Execute the archive board group event.
        event = ArchiveBoardGroup(board_service=self._board_service)
        return event.execute(board_id=self.id, group_id=group_id)

    # * method: delete_group
    def delete_group(self, group_id: str) -> Group:
        '''
        Delete a group in this board.

        :param group_id: The group ID.
        :type group_id: str
        :return: The deleted group.
        :rtype: Group
        '''

        # Execute the delete board group event.
        event = DeleteBoardGroup(board_service=self._board_service)
        return event.execute(board_id=self.id, group_id=group_id)


    # * method: create_column
    def create_column(self, title: str, column_type: str, description: str = None, defaults: Any = None, after_column_id: str = None, capabilities: Optional[dict] = None, column_id: str = None) -> Column:
        '''
        Create a column on this board.

        :param title: The column title.
        :type title: str
        :param column_type: The column type.
        :type column_type: str
        :param description: Optional description.
        :type description: str
        :param defaults: Optional type-specific column defaults.
        :type defaults: Any
        :param after_column_id: Optional column ID after which the new column is inserted.
        :type after_column_id: str
        :return: The created column.
        :rtype: Column
        '''

        # Execute the create board column event.
        event = CreateBoardColumn(board_service=self._board_service)
        return event.execute(
            board_id=self.id,
            title=title,
            column_type=column_type,
            description=description,
            defaults=defaults,
            after_column_id=after_column_id,
            capabilities=capabilities,
            column_id=column_id,
        )

    # * method: change_column_title
    def change_column_title(self, column_id: str, title: str) -> Column:
        '''
        Change a column title on this board.

        :param column_id: The column ID.
        :type column_id: str
        :param title: The new column title.
        :type title: str
        :return: The updated column.
        :rtype: Column
        '''

        # Execute the change column title event.
        event = ChangeColumnTitle(board_service=self._board_service)
        return event.execute(board_id=self.id, column_id=column_id, title=title)

    # * method: change_column_metadata
    def change_column_metadata(self, column_id: str, column_property: str, value: str) -> Column:
        '''
        Change a column metadata property on this board.

        :param column_id: The column ID.
        :type column_id: str
        :param column_property: The column property to change (title / description).
        :type column_property: str
        :param value: The new property value.
        :type value: str
        :return: The updated column.
        :rtype: Column
        '''

        # Execute the change column metadata event.
        event = ChangeColumnMetadata(board_service=self._board_service)
        return event.execute(
            board_id=self.id,
            column_id=column_id,
            column_property=column_property,
            value=value,
        )

    # * method: delete_column
    def delete_column(self, column_id: str) -> Column:
        '''
        Delete a column from this board.

        :param column_id: The column ID.
        :type column_id: str
        :return: The deleted column.
        :rtype: Column
        '''

        # Execute the delete board column event.
        event = DeleteBoardColumn(board_service=self._board_service)
        return event.execute(board_id=self.id, column_id=column_id)

    # * method: bulk_archive_items
    def bulk_archive_items(self, item_ids: List[str]) -> BulkItemOperationResult:
        '''
        Asynchronously archive items on this board.

        :param item_ids: The item IDs to archive.
        :type item_ids: List[str]
        :return: The bulk operation result, including the job ID.
        :rtype: BulkItemOperationResult
        '''

        # Execute the bulk archive items event.
        event = BulkArchiveItems(item_service=self._item_service)
        return event.execute(board_id=self.id, item_ids=item_ids)

    # * method: bulk_delete_items
    def bulk_delete_items(self, item_ids: List[str]) -> BulkItemOperationResult:
        '''
        Asynchronously delete items on this board.

        :param item_ids: The item IDs to delete.
        :type item_ids: List[str]
        :return: The bulk operation result, including the job ID.
        :rtype: BulkItemOperationResult
        '''

        # Execute the bulk delete items event.
        event = BulkDeleteItems(item_service=self._item_service)
        return event.execute(board_id=self.id, item_ids=item_ids)

    # * method: get_webhooks
    def get_webhooks(self, app_webhooks_only: Optional[bool] = None) -> List[Webhook]:
        '''
        Query the webhooks on this board.

        :param app_webhooks_only: Optional flag to return only webhooks created by the calling app.
        :type app_webhooks_only: Optional[bool]
        :return: List of Webhook domain objects.
        :rtype: List[Webhook]
        '''

        # Execute the query webhooks event for this board.
        event = QueryWebhooks(webhook_service=self._webhook_service)
        return event.execute(board_id=self.id, app_webhooks_only=app_webhooks_only)

    # * method: create_webhook
    def create_webhook(self, url: str, event: str, config: Optional[Any] = None) -> Webhook:
        '''
        Create a webhook on this board.

        :param url: The callback URL.
        :type url: str
        :param event: The event type.
        :type event: str
        :param config: Optional config as a dict or a JSON string.
        :type config: Optional[Any]
        :return: The created Webhook domain object.
        :rtype: Webhook
        '''

        # Execute the create webhook event for this board.
        create_event = CreateWebhook(webhook_service=self._webhook_service)
        return create_event.execute(board_id=self.id, url=url, event=event, config=config)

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


    # * method: get_item_dependency
    def get_item_dependency(self, item_id: str) -> Optional[ItemDependency]:
        '''
        Retrieve an item's dependency predecessor edges on this board.

        :param item_id: The item ID.
        :type item_id: str
        :return: The ItemDependency domain object, or None.
        :rtype: Optional[ItemDependency]
        '''

        # Execute the get item dependency event for this board.
        event = GetItemDependency(item_service=self._item_service)
        return event.execute(board_id=self.id, item_id=item_id)

    # * method: batch_update_dependency_column
    def batch_update_dependency_column(self, column_id: str, values: List[Dict[str, Any]]) -> Any:
        '''
        Update dependency column values for multiple items on this board.

        :param column_id: The dependency column ID.
        :type column_id: str
        :param values: List of DependencyPulseValueInput dicts (pulseId, value).
        :type values: List[Dict[str, Any]]
        :return: The parsed JSON scalar payload.
        :rtype: Any
        '''

        # Execute the batch update dependency column event for this board.
        event = BatchUpdateDependencyColumn(item_service=self._item_service)
        return event.execute(board_id=self.id, column_id=column_id, values=values)


    # * method: _with_board_source (helper)
    def _with_board_source(self, query: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        '''
        Copy a query input dict, defaulting its from source to this board (TABLE) when omitted.

        :param query: The query input dict, or None.
        :type query: Optional[Dict[str, Any]]
        :return: The query input dict with a from source.
        :rtype: Dict[str, Any]
        '''

        # Copy the query and default the source to this board.
        prepared = dict(query or {})
        if 'from' not in prepared:
            prepared['from'] = {'type': 'TABLE', 'id': self.id}
        return prepared

    # * method: aggregate
    def aggregate(self, query: Optional[Dict[str, Any]] = None) -> AggregateQueryResult:
        '''
        Run an aggregate query over this board's items.

        :param query: The AggregateQueryInput dict. Its from source defaults to this board when omitted.
        :type query: Optional[Dict[str, Any]]
        :return: The AggregateQueryResult domain object.
        :rtype: AggregateQueryResult
        '''

        # Execute the aggregate board items event.
        event = AggregateBoardItems(board_service=self._board_service)
        return event.execute(query=self._with_board_source(query))

    # * method: get_items_history
    def get_items_history(self, query: Optional[Dict[str, Any]] = None) -> ItemsHistoryResultSet:
        '''
        Query historical item data for this board at specific timestamps.

        :param query: The ItemsHistoryQueryInput dict. Its from source defaults to this board when omitted.
        :type query: Optional[Dict[str, Any]]
        :return: The ItemsHistoryResultSet domain object.
        :rtype: ItemsHistoryResultSet
        '''

        # Execute the query items history event.
        event = QueryItemsHistory(board_service=self._board_service)
        return event.execute(query=self._with_board_source(query))

    # * method: aggregate_history
    def aggregate_history(self, query: Optional[Dict[str, Any]] = None) -> AggregateHistoryResultSet:
        '''
        Query historical aggregated data for this board at specific timestamps.

        :param query: The AggregateHistoryQueryInput dict. Its from source defaults to this board when omitted.
        :type query: Optional[Dict[str, Any]]
        :return: The AggregateHistoryResultSet domain object.
        :rtype: AggregateHistoryResultSet
        '''

        # Execute the aggregate items history event.
        event = AggregateItemsHistory(board_service=self._board_service)
        return event.execute(query=self._with_board_source(query))


    # * method: update_column
    def update_column(self, column_id: str, column_type: str, revision: str, title: str = None, description: str = None, width: int = None, capabilities: Optional[dict] = None, settings: Any = None) -> Column:
        '''
        Update a column on this board using the generic update_column mutation.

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
            board_id=self.id,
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
    def create_status_column(self, title: str, column_id: str = None, description: str = None, after_column_id: str = None, capabilities: Optional[dict] = None, defaults: Optional[dict] = None) -> Column:
        '''
        Create a status column on this board with typed settings.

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
            board_id=self.id,
            title=title,
            column_id=column_id,
            description=description,
            after_column_id=after_column_id,
            capabilities=capabilities,
            defaults=defaults,
        )

    # * method: update_status_column
    def update_status_column(self, column_id: str, revision: str, title: str = None, description: str = None, width: int = None, capabilities: Optional[dict] = None, settings: Optional[dict] = None) -> Column:
        '''
        Update a status column on this board with typed settings.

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
            board_id=self.id,
            column_id=column_id,
            revision=revision,
            title=title,
            description=description,
            width=width,
            capabilities=capabilities,
            settings=settings,
        )

    # * method: create_dropdown_column
    def create_dropdown_column(self, title: str, column_id: str = None, description: str = None, after_column_id: str = None, defaults: Optional[dict] = None) -> Column:
        '''
        Create a dropdown column on this board with typed settings.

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
            board_id=self.id,
            title=title,
            column_id=column_id,
            description=description,
            after_column_id=after_column_id,
            defaults=defaults,
        )

    # * method: update_dropdown_column
    def update_dropdown_column(self, column_id: str, revision: str, title: str = None, description: str = None, width: int = None, settings: Optional[dict] = None) -> Column:
        '''
        Update a dropdown column on this board with typed settings.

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
            board_id=self.id,
            column_id=column_id,
            revision=revision,
            title=title,
            description=description,
            width=width,
            settings=settings,
        )


    # * method: add_required_column
    def add_required_column(self, column_id: str, entity_type: str = None) -> RequiredColumns:
        '''
        Add a required column to this board.

        :param column_id: The column ID to require.
        :type column_id: str
        :param entity_type: Optional ValidationsEntityType (board). Defaults to board on Monday.
        :type entity_type: str
        :return: The required columns.
        :rtype: RequiredColumns
        '''

        # Execute the add required column event.
        event = AddRequiredColumn(board_service=self._board_service)
        return event.execute(board_id=self.id, column_id=column_id, entity_type=entity_type)

    # * method: remove_required_column
    def remove_required_column(self, column_id: str, entity_type: str = None) -> RequiredColumns:
        '''
        Remove a required column from this board.

        :param column_id: The column ID to stop requiring.
        :type column_id: str
        :param entity_type: Optional ValidationsEntityType (board). Defaults to board on Monday.
        :type entity_type: str
        :return: The required columns.
        :rtype: RequiredColumns
        '''

        # Execute the remove required column event.
        event = RemoveRequiredColumn(board_service=self._board_service)
        return event.execute(board_id=self.id, column_id=column_id, entity_type=entity_type)

    # * method: get_dependencies
    def get_dependencies(self, limit: int = None, page: int = None, include_items_without_predecessors: bool = None) -> BoardDependencies:
        '''
        Retrieve the items on this board with their dependency predecessor edges.

        :param limit: Optional maximum number of items per page.
        :type limit: int
        :param page: Optional page number.
        :type page: int
        :param include_items_without_predecessors: Optional flag to include items that have no predecessors.
        :type include_items_without_predecessors: bool
        :return: The BoardDependencies domain object.
        :rtype: BoardDependencies
        '''

        # Execute the get board dependencies event for this board.
        event = GetBoardDependencies(board_service=self._board_service)
        return event.execute(
            board_id=self.id,
            limit=limit,
            page=page,
            include_items_without_predecessors=include_items_without_predecessors,
        )

    # * method: get_dependency_column_config
    def get_dependency_column_config(self, account_id: str, user_id: str) -> DependencyColumnConfigResult:
        '''
        Retrieve the dependency column configurations for this board.

        :param account_id: The account ID.
        :type account_id: str
        :param user_id: The user ID.
        :type user_id: str
        :return: The DependencyColumnConfigResult domain object.
        :rtype: DependencyColumnConfigResult
        '''

        # Execute the get dependency column config event for this board.
        event = GetDependencyColumnConfig(board_service=self._board_service)
        return event.execute(board_id=self.id, account_id=account_id, user_id=user_id)


    # * method: get_automations
    def get_automations(self, ids: List[str] = None, limit: int = None, cursor: str = None) -> AutomationsPage:
        '''
        Retrieve a page of automations for this board.

        :param ids: Optional list of automation IDs to filter by.
        :type ids: List[str]
        :param limit: Optional maximum number of automations per page.
        :type limit: int
        :param cursor: Optional cursor for the next page.
        :type cursor: str
        :return: The AutomationsPage domain object.
        :rtype: AutomationsPage
        '''

        # Execute the query board automations event for this board.
        event = QueryBoardAutomations(board_service=self._board_service)
        return event.execute(ids=ids, board_ids=[self.id], limit=limit, cursor=cursor)

    # * method: delete_automation
    def delete_automation(self, automation_id: str) -> BoardAutomationDeleteResult:
        '''
        Delete an automation on this board.

        :param automation_id: The automation ID.
        :type automation_id: str
        :return: The BoardAutomationDeleteResult domain object.
        :rtype: BoardAutomationDeleteResult
        '''

        # Execute the delete board automation event for this board.
        event = DeleteBoardAutomation(board_service=self._board_service)
        return event.execute(automation_id=automation_id, board_id=self.id)


    # * method: create_export
    def create_export(self, export_options: Optional[dict] = None, time_zone: str = None) -> Optional[ExportResult]:
        '''
        Create an export of this board.

        :param export_options: Optional CreateBoardExportOptionsInput dict.
        :type export_options: Optional[dict]
        :param time_zone: Optional time zone for the export.
        :type time_zone: str
        :return: The ExportResult domain object, or None.
        :rtype: Optional[ExportResult]
        '''

        # Execute the create board export event for this board.
        event = CreateBoardExport(board_service=self._board_service)
        return event.execute(board_id=self.id, export_options=export_options, time_zone=time_zone)


    # * method: __repr__
    def __repr__(self) -> str:
        '''String representation.'''
        return f'BoardContext(id={self.id}, name={self.name})'
