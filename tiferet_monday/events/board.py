"""Tiferet Monday Board Events"""

# *** imports

# ** core
from typing import Any, Dict, List, Optional

# ** app
from .core import MondayEvent
from ..assets import error
from ..interfaces.board import BoardService
from ..domain.board import Board, Column, Group, RequiredColumns, BoardDependencies, DependencyColumnConfigResult, AutomationsPage, BoardAutomationDeleteResult, ExportResult, ExportJobStatusInfo
from ..domain.item import ItemPage
from ..domain.analytics import AggregateQueryResult, ItemsHistoryResultSet, AggregateHistoryResultSet
from ..mappers.board import (
    AutomationsPageMondayObject,
    BoardAutomationDeleteResultMondayObject,
    BoardDependenciesMondayObject,
    BoardMondayObject,
    ColumnMondayObject,
    DependencyColumnConfigResultMondayObject,
    ExportJobStatusInfoMondayObject,
    ExportResultMondayObject,
    GroupMondayObject,
    RequiredColumnsMondayObject,
)
from ..mappers.analytics import AggregateHistoryResultSetMondayObject, AggregateQueryResultMondayObject, ItemsHistoryResultSetMondayObject



# *** helpers

# ** helper: drop_nulls
def _drop_nulls(data: Any, keys: tuple) -> dict:
    '''
    Drop null elements from list fields in a result payload, recursively.

    :param data: The result payload.
    :type data: Any
    :param keys: The list field names to clean.
    :type keys: tuple
    :return: The cleaned payload dict.
    :rtype: dict
    '''

    # Return an empty payload when no data is available.
    if not isinstance(data, dict):
        return {}

    # Clean list fields recursively.
    cleaned = dict(data)
    for key in keys:
        if key in cleaned and cleaned[key] is None:
            cleaned[key] = []
        elif isinstance(cleaned.get(key), list):
            cleaned[key] = [_drop_nulls(v, keys) if isinstance(v, dict) else v for v in cleaned[key] if v is not None]
    return cleaned


# *** events

# ** event: get_board
class GetBoard(MondayEvent):
    '''
    Event to retrieve a board by ID.
    '''

    # * attribute: board_service
    board_service: BoardService

    # * init
    def __init__(self, board_service: BoardService):
        '''
        Initialize the GetBoard event.

        :param board_service: The board service.
        :type board_service: BoardService
        '''

        # Set the board service dependency.
        self.board_service = board_service

    # * method: execute
    def execute(self, board_id: str, **kwargs) -> Optional[Board]:
        '''
        Retrieve a board by its ID.

        :param board_id: The board ID.
        :type board_id: str
        :return: The board, or None.
        :rtype: Optional[Board]
        '''

        # Query the board from the service.
        boards = self.board_service.get_boards(ids=[board_id], limit=1)

        # Return None if not found.
        if not boards:
            return None

        # Return the board domain object.
        return BoardMondayObject.model_validate(boards[0]).map()


# ** event: get_boards
class GetBoards(MondayEvent):
    '''
    Event to list boards.
    '''

    # * attribute: board_service
    board_service: BoardService

    # * init
    def __init__(self, board_service: BoardService):
        '''
        Initialize the GetBoards event.

        :param board_service: The board service.
        :type board_service: BoardService
        '''

        # Set the board service dependency.
        self.board_service = board_service

    # * method: execute
    def execute(self, ids: List[str] = None, limit: int = 25, page: int = 1, **kwargs) -> List[Board]:
        '''
        List boards, optionally filtered by IDs.

        :param ids: Optional list of board IDs.
        :type ids: List[str]
        :param limit: Number of boards to retrieve.
        :type limit: int
        :param page: Page number.
        :type page: int
        :return: List of boards.
        :rtype: List[Board]
        '''

        # Query boards from the service.
        data = self.board_service.get_boards(ids=ids, limit=limit, page=page)

        # Return board domain objects.
        return [BoardMondayObject.model_validate(b).map() for b in data]


# ** event: create_board
class CreateBoard(MondayEvent):
    '''
    Event to create a new board.
    '''

    # * attribute: board_service
    board_service: BoardService

    # * init
    def __init__(self, board_service: BoardService):
        '''
        Initialize the CreateBoard event.

        :param board_service: The board service.
        :type board_service: BoardService
        '''

        # Set the board service dependency.
        self.board_service = board_service

    # * method: execute
    def execute(self, board_name: str, board_kind: str = 'public', workspace_id: str = None, **kwargs) -> Board:
        '''
        Create a new board.

        :param board_name: The board name.
        :type board_name: str
        :param board_kind: The board kind.
        :type board_kind: str
        :param workspace_id: Optional workspace ID.
        :type workspace_id: str
        :return: The created board.
        :rtype: Board
        '''

        # Create the board via the service.
        data = self.board_service.create_board(
            board_name=board_name,
            board_kind=board_kind,
            workspace_id=workspace_id,
        )

        # Return the board domain object.
        return BoardMondayObject.model_validate(data).map()


# ** event: query_board_columns
class QueryBoardColumns(MondayEvent):
    '''
    Event to query all columns in a board.
    '''

    # * attribute: board_service
    board_service: BoardService

    # * init
    def __init__(self, board_service: BoardService):
        '''
        Initialize the QueryBoardColumns event.

        :param board_service: The board service.
        :type board_service: BoardService
        '''

        # Set the board service dependency.
        self.board_service = board_service

    # * method: execute
    def execute(self, board_id: str, **kwargs) -> List[Column]:
        '''
        Query all columns in a board.

        :param board_id: The board ID.
        :type board_id: str
        :return: List of columns.
        :rtype: List[Column]
        '''

        # Query columns from the service.
        data = self.board_service.query_columns(board_id=board_id)

        # Return column domain objects.
        return [ColumnMondayObject.model_validate(c).map() for c in data]


# ** event: query_board_groups
class QueryBoardGroups(MondayEvent):
    '''
    Event to query all groups in a board.
    '''

    # * attribute: board_service
    board_service: BoardService

    # * init
    def __init__(self, board_service: BoardService):
        '''
        Initialize the QueryBoardGroups event.

        :param board_service: The board service.
        :type board_service: BoardService
        '''

        # Set the board service dependency.
        self.board_service = board_service

    # * method: execute
    def execute(self, board_id: str, **kwargs) -> List[Group]:
        '''
        Query all groups in a board.

        :param board_id: The board ID.
        :type board_id: str
        :return: List of groups.
        :rtype: List[Group]
        '''

        # Query groups from the service.
        data = self.board_service.query_groups(board_id=board_id)

        # Return group domain objects.
        return [GroupMondayObject.model_validate(g).map() for g in data]


# ** event: query_board_items
class QueryBoardItems(MondayEvent):
    '''
    Event to query items from a board.
    '''

    # * attribute: board_service
    board_service: BoardService

    # * init
    def __init__(self, board_service: BoardService):
        '''
        Initialize the QueryBoardItems event.

        :param board_service: The board service.
        :type board_service: BoardService
        '''

        # Set the board service dependency.
        self.board_service = board_service

    # * method: execute
    def execute(self, board_id: str, limit: int = 25, cursor: str = None, query_params: Dict[str, Any] = None, **kwargs) -> ItemPage:
        '''
        Query a single page of items from a board using cursor pagination.
        Returns an ItemPage of Item domain objects for context wrapping.

        :param board_id: The board ID.
        :type board_id: str
        :param limit: Number of items per page.
        :type limit: int
        :param cursor: Optional cursor from a previous page. When None, the first page is queried.
        :type cursor: str
        :param query_params: Optional ItemsQuery filter (rules, operator, order_by, ids). Applied to the first page only.
        :type query_params: Dict[str, Any]
        :return: The item page (items and next cursor).
        :rtype: ItemPage
        '''

        # Query a single page of items from the service.
        kwargs = {'board_id': board_id, 'limit': limit, 'cursor': cursor}
        if query_params is not None:
            kwargs['query_params'] = query_params
        return self.board_service.query_items_page(**kwargs)


# ** event: query_board_items_by_column_values
class QueryBoardItemsByColumnValues(MondayEvent):
    '''
    Event to query board items matching one or more column values.
    '''

    # * attribute: board_service
    board_service: BoardService

    # * init
    def __init__(self, board_service: BoardService):
        '''
        Initialize the QueryBoardItemsByColumnValues event.

        :param board_service: The board service.
        :type board_service: BoardService
        '''

        # Set the board service dependency.
        self.board_service = board_service

    # * method: execute
    def execute(self, board_id: str, columns: List[Dict[str, Any]] = None, limit: int = 25, cursor: str = None, **kwargs) -> ItemPage:
        '''
        Query a single page of board items matching column values.
        Returns an ItemPage of Item domain objects for context wrapping.

        :param board_id: The board ID.
        :type board_id: str
        :param columns: Column filters, each with column_id and column_values. Required for the first page.
        :type columns: List[Dict[str, Any]]
        :param limit: Number of items per page.
        :type limit: int
        :param cursor: Optional cursor from a previous page.
        :type cursor: str
        :return: The item page (items and next cursor).
        :rtype: ItemPage
        '''

        # Query a single page of matching items from the service.
        return self.board_service.query_items_page_by_column_values(
            board_id=board_id,
            columns=columns,
            limit=limit,
            cursor=cursor,
        )


# ** event: create_board_item
class CreateBoardItem(MondayEvent):
    '''
    Event to create a new item in a board.
    '''

    # * attribute: board_service
    board_service: BoardService

    # * init
    def __init__(self, board_service: BoardService):
        '''
        Initialize the CreateBoardItem event.

        :param board_service: The board service.
        :type board_service: BoardService
        '''

        # Set the board service dependency.
        self.board_service = board_service

    # * method: execute
    def execute(self,
                board_id: str,
                item_name: str,
                group_id: str = None,
                column_values: Dict[str, Any] = None,
                create_labels_if_missing: bool = False,
                position_relative_method: str = None,
                relative_to: str = None,
                **kwargs) -> dict:
        '''
        Create a new item in a board. Returns raw dict for context wrapping.

        :param board_id: The board ID.
        :type board_id: str
        :param item_name: The item name.
        :type item_name: str
        :param group_id: Optional group ID.
        :type group_id: str
        :param column_values: Optional column values.
        :type column_values: Dict[str, Any]
        :param create_labels_if_missing: Create labels if missing.
        :type create_labels_if_missing: bool
        :return: The created item data dict.
        :rtype: dict
        '''

        # Create the item via the service.
        return self.board_service.create_item(
            board_id=board_id,
            item_name=item_name,
            group_id=group_id,
            column_values=column_values,
            create_labels_if_missing=create_labels_if_missing,
            **({'position_relative_method': position_relative_method} if position_relative_method is not None else {}),
            **({'relative_to': relative_to} if relative_to is not None else {}),
        )

# ** event: archive_board
class ArchiveBoard(MondayEvent):
    '''
    Event to archive a board.
    '''

    # * attribute: board_service
    board_service: BoardService

    # * init
    def __init__(self, board_service: BoardService):
        '''
        Initialize the ArchiveBoard event.

        :param board_service: The board service.
        :type board_service: BoardService
        '''

        # Set the board service dependency.
        self.board_service = board_service

    # * method: execute
    def execute(self, board_id: str, **kwargs) -> Board:
        '''
        Archive a board.

        :param board_id: The board ID.
        :type board_id: str
        :return: The archived board.
        :rtype: Board
        '''

        # Archive the board via the service.
        data = self.board_service.archive_board(board_id=board_id)

        # Return the board domain object.
        return BoardMondayObject.model_validate(data).map()


# ** event: update_board
class UpdateBoard(MondayEvent):
    '''
    Event to update a single board attribute.
    '''

    # * attribute: board_service
    board_service: BoardService

    # * init
    def __init__(self, board_service: BoardService):
        '''
        Initialize the UpdateBoard event.

        :param board_service: The board service.
        :type board_service: BoardService
        '''

        # Set the board service dependency.
        self.board_service = board_service

    # * method: execute
    def execute(self, board_id: str, board_attribute: str, new_value: str, **kwargs) -> Board:
        '''
        Update a single board attribute.
        update_board returns a JSON scalar. When that payload is not a board,
        the board is re-read so callers receive a Board domain object.

        :param board_id: The board ID.
        :type board_id: str
        :param board_attribute: The board attribute to update (name / description / communication / item_nickname).
        :type board_attribute: str
        :param new_value: The new attribute value.
        :type new_value: str
        :return: The updated board.
        :rtype: Board
        '''

        # Update the board via the service.
        data = self.board_service.update_board(
            board_id=board_id,
            board_attribute=board_attribute,
            new_value=new_value,
        )

        # Use the JSON payload when it already describes a board.
        candidate = data.get('board') if isinstance(data, dict) and isinstance(data.get('board'), dict) else data
        if isinstance(candidate, dict) and candidate.get('id') is not None and candidate.get('name') is not None:
            return BoardMondayObject.model_validate(candidate).map()

        # Re-read the board when the JSON payload is only a confirmation.
        boards = self.board_service.get_boards(ids=[board_id], limit=1)
        self.verify(
            bool(boards),
            error.BOARD_NOT_FOUND_ID,
            f'Board {board_id} was not found after update.',
            board_id=board_id,
        )
        return BoardMondayObject.model_validate(boards[0]).map()


# ** event: duplicate_board
class DuplicateBoard(MondayEvent):
    '''
    Event to duplicate a board.
    '''

    # * attribute: board_service
    board_service: BoardService

    # * init
    def __init__(self, board_service: BoardService):
        '''
        Initialize the DuplicateBoard event.

        :param board_service: The board service.
        :type board_service: BoardService
        '''

        # Set the board service dependency.
        self.board_service = board_service

    # * method: execute
    def execute(self,
                board_id: str,
                duplicate_type: str,
                board_name: str = None,
                workspace_id: str = None,
                folder_id: str = None,
                keep_subscribers: bool = None,
                **kwargs) -> Board:
        '''
        Duplicate a board.

        :param board_id: The board ID.
        :type board_id: str
        :param duplicate_type: The duplication type.
        :type duplicate_type: str
        :param board_name: Optional name for the duplicated board.
        :type board_name: str
        :param workspace_id: Optional destination workspace ID.
        :type workspace_id: str
        :param folder_id: Optional destination folder ID.
        :type folder_id: str
        :param keep_subscribers: Optional flag to duplicate subscribers.
        :type keep_subscribers: bool
        :return: The duplicated board.
        :rtype: Board
        '''

        # Duplicate the board via the service.
        payload = self.board_service.duplicate_board(
            board_id=board_id,
            duplicate_type=duplicate_type,
            board_name=board_name,
            workspace_id=workspace_id,
            folder_id=folder_id,
            keep_subscribers=keep_subscribers,
        )

        # Unwrap the nested board from the BoardDuplication payload.
        board_data = (payload or {}).get('board') or {}
        return BoardMondayObject.model_validate(board_data).map()


# ** event: delete_board
class DeleteBoard(MondayEvent):
    '''
    Event to delete a board.
    '''

    # * attribute: board_service
    board_service: BoardService

    # * init
    def __init__(self, board_service: BoardService):
        '''
        Initialize the DeleteBoard event.

        :param board_service: The board service.
        :type board_service: BoardService
        '''

        # Set the board service dependency.
        self.board_service = board_service

    # * method: execute
    def execute(self, board_id: str, **kwargs) -> Board:
        '''
        Delete a board.

        :param board_id: The board ID.
        :type board_id: str
        :return: The deleted board.
        :rtype: Board
        '''

        # Delete the board via the service.
        data = self.board_service.delete_board(board_id=board_id)

        # Return the board domain object.
        return BoardMondayObject.model_validate(data).map()

# ** event: create_board_group
class CreateBoardGroup(MondayEvent):
    '''
    Event to create a group in a board.
    '''

    # * attribute: board_service
    board_service: BoardService

    # * init
    def __init__(self, board_service: BoardService):
        '''
        Initialize the CreateBoardGroup event.

        :param board_service: The board service.
        :type board_service: BoardService
        '''

        # Set the board service dependency.
        self.board_service = board_service

    # * method: execute
    def execute(self, board_id: str, group_name: str, group_color: str = None, position_relative_method: str = None, relative_to: str = None, **kwargs) -> Group:
        '''
        Create a group in a board.

        :param board_id: The board ID.
        :type board_id: str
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

        # Create the group via the service.
        data = self.board_service.create_group(
            board_id=board_id,
            group_name=group_name,
            group_color=group_color,
            position_relative_method=position_relative_method,
            relative_to=relative_to,
        )

        # Return the group domain object.
        return GroupMondayObject.model_validate(data).map()


# ** event: update_board_group
class UpdateBoardGroup(MondayEvent):
    '''
    Event to update a single group attribute.
    '''

    # * attribute: board_service
    board_service: BoardService

    # * init
    def __init__(self, board_service: BoardService):
        '''
        Initialize the UpdateBoardGroup event.

        :param board_service: The board service.
        :type board_service: BoardService
        '''

        # Set the board service dependency.
        self.board_service = board_service

    # * method: execute
    def execute(self, board_id: str, group_id: str, group_attribute: str, new_value: str, **kwargs) -> Group:
        '''
        Update a single group attribute.

        :param board_id: The board ID.
        :type board_id: str
        :param group_id: The group ID.
        :type group_id: str
        :param group_attribute: The group attribute to update.
        :type group_attribute: str
        :param new_value: The new attribute value.
        :type new_value: str
        :return: The updated group.
        :rtype: Group
        '''

        # Update the group via the service.
        data = self.board_service.update_group(
            board_id=board_id,
            group_id=group_id,
            group_attribute=group_attribute,
            new_value=new_value,
        )

        # Return the group domain object.
        return GroupMondayObject.model_validate(data).map()


# ** event: duplicate_board_group
class DuplicateBoardGroup(MondayEvent):
    '''
    Event to duplicate a group in a board.
    '''

    # * attribute: board_service
    board_service: BoardService

    # * init
    def __init__(self, board_service: BoardService):
        '''
        Initialize the DuplicateBoardGroup event.

        :param board_service: The board service.
        :type board_service: BoardService
        '''

        # Set the board service dependency.
        self.board_service = board_service

    # * method: execute
    def execute(self, board_id: str, group_id: str, group_title: str = None, add_to_top: bool = None, **kwargs) -> Group:
        '''
        Duplicate a group in a board.

        :param board_id: The board ID.
        :type board_id: str
        :param group_id: The group ID.
        :type group_id: str
        :param group_title: Optional title for the duplicated group.
        :type group_title: str
        :param add_to_top: Optional flag to add the duplicated group at the top.
        :type add_to_top: bool
        :return: The duplicated group.
        :rtype: Group
        '''

        # Duplicate the group via the service.
        data = self.board_service.duplicate_group(
            board_id=board_id,
            group_id=group_id,
            group_title=group_title,
            add_to_top=add_to_top,
        )

        # Return the group domain object.
        return GroupMondayObject.model_validate(data).map()


# ** event: archive_board_group
class ArchiveBoardGroup(MondayEvent):
    '''
    Event to archive a group in a board.
    '''

    # * attribute: board_service
    board_service: BoardService

    # * init
    def __init__(self, board_service: BoardService):
        '''
        Initialize the ArchiveBoardGroup event.

        :param board_service: The board service.
        :type board_service: BoardService
        '''

        # Set the board service dependency.
        self.board_service = board_service

    # * method: execute
    def execute(self, board_id: str, group_id: str, **kwargs) -> Group:
        '''
        Archive a group in a board.

        :param board_id: The board ID.
        :type board_id: str
        :param group_id: The group ID.
        :type group_id: str
        :return: The archived group.
        :rtype: Group
        '''

        # Archive the group via the service.
        data = self.board_service.archive_group(board_id=board_id, group_id=group_id)

        # Return the group domain object.
        return GroupMondayObject.model_validate(data).map()


# ** event: delete_board_group
class DeleteBoardGroup(MondayEvent):
    '''
    Event to delete a group in a board.
    '''

    # * attribute: board_service
    board_service: BoardService

    # * init
    def __init__(self, board_service: BoardService):
        '''
        Initialize the DeleteBoardGroup event.

        :param board_service: The board service.
        :type board_service: BoardService
        '''

        # Set the board service dependency.
        self.board_service = board_service

    # * method: execute
    def execute(self, board_id: str, group_id: str, **kwargs) -> Group:
        '''
        Delete a group in a board.

        :param board_id: The board ID.
        :type board_id: str
        :param group_id: The group ID.
        :type group_id: str
        :return: The deleted group.
        :rtype: Group
        '''

        # Delete the group via the service.
        data = self.board_service.delete_group(board_id=board_id, group_id=group_id)

        # Return the group domain object.
        return GroupMondayObject.model_validate(data).map()

# ** event: create_board_column
class CreateBoardColumn(MondayEvent):
    '''
    Event to create a column on a board.
    '''

    # * attribute: board_service
    board_service: BoardService

    # * init
    def __init__(self, board_service: BoardService):
        '''
        Initialize the CreateBoardColumn event.

        :param board_service: The board service.
        :type board_service: BoardService
        '''

        # Set the board service dependency.
        self.board_service = board_service

    # * method: execute
    def execute(self, board_id: str, title: str, column_type: str, description: str = None, defaults: Any = None, after_column_id: str = None, capabilities: Optional[dict] = None, column_id: str = None, **kwargs) -> Column:
        '''
        Create a column on a board.

        :param board_id: The board ID.
        :type board_id: str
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

        # Create the column via the service.
        data = self.board_service.add_column(
            board_id=board_id,
            title=title,
            column_type=column_type,
            description=description,
            defaults=defaults,
            after_column_id=after_column_id,
            capabilities=capabilities,
            column_id=column_id,
        )

        # Return the column domain object.
        return ColumnMondayObject.model_validate(data).map()


# ** event: change_column_title
class ChangeColumnTitle(MondayEvent):
    '''
    Event to change a column title.
    '''

    # * attribute: board_service
    board_service: BoardService

    # * init
    def __init__(self, board_service: BoardService):
        '''
        Initialize the ChangeColumnTitle event.

        :param board_service: The board service.
        :type board_service: BoardService
        '''

        # Set the board service dependency.
        self.board_service = board_service

    # * method: execute
    def execute(self, board_id: str, column_id: str, title: str, **kwargs) -> Column:
        '''
        Change a column title.

        :param board_id: The board ID.
        :type board_id: str
        :param column_id: The column ID.
        :type column_id: str
        :param title: The new column title.
        :type title: str
        :return: The updated column.
        :rtype: Column
        '''

        # Change the column title via the service.
        data = self.board_service.change_column_title(
            board_id=board_id,
            column_id=column_id,
            title=title,
        )

        # Return the column domain object.
        return ColumnMondayObject.model_validate(data).map()


# ** event: change_column_metadata
class ChangeColumnMetadata(MondayEvent):
    '''
    Event to change a column metadata property.
    '''

    # * attribute: board_service
    board_service: BoardService

    # * init
    def __init__(self, board_service: BoardService):
        '''
        Initialize the ChangeColumnMetadata event.

        :param board_service: The board service.
        :type board_service: BoardService
        '''

        # Set the board service dependency.
        self.board_service = board_service

    # * method: execute
    def execute(self, board_id: str, column_id: str, column_property: str, value: str, **kwargs) -> Column:
        '''
        Change a column metadata property.

        :param board_id: The board ID.
        :type board_id: str
        :param column_id: The column ID.
        :type column_id: str
        :param column_property: The column property to change (title / description).
        :type column_property: str
        :param value: The new property value.
        :type value: str
        :return: The updated column.
        :rtype: Column
        '''

        # Change the column metadata via the service.
        data = self.board_service.change_column_metadata(
            board_id=board_id,
            column_id=column_id,
            column_property=column_property,
            value=value,
        )

        # Return the column domain object.
        return ColumnMondayObject.model_validate(data).map()


# ** event: delete_board_column
class DeleteBoardColumn(MondayEvent):
    '''
    Event to delete a column from a board.
    '''

    # * attribute: board_service
    board_service: BoardService

    # * init
    def __init__(self, board_service: BoardService):
        '''
        Initialize the DeleteBoardColumn event.

        :param board_service: The board service.
        :type board_service: BoardService
        '''

        # Set the board service dependency.
        self.board_service = board_service

    # * method: execute
    def execute(self, board_id: str, column_id: str, **kwargs) -> Column:
        '''
        Delete a column from a board.

        :param board_id: The board ID.
        :type board_id: str
        :param column_id: The column ID.
        :type column_id: str
        :return: The deleted column.
        :rtype: Column
        '''

        # Delete the column via the service.
        data = self.board_service.delete_column(board_id=board_id, column_id=column_id)

        # Return the column domain object.
        return ColumnMondayObject.model_validate(data).map()


# ** event: aggregate_board_items
class AggregateBoardItems(MondayEvent):
    '''
    Event to run an aggregate query over board items.
    '''

    # * attribute: board_service
    board_service: BoardService

    # * init
    def __init__(self, board_service: BoardService):
        '''
        Initialize the AggregateBoardItems event.

        :param board_service: The board service.
        :type board_service: BoardService
        '''

        # Set the board service dependency.
        self.board_service = board_service

    # * method: execute
    def execute(self, query: Dict[str, Any], **kwargs) -> AggregateQueryResult:
        '''
        Run an aggregate query over board items.

        :param query: The AggregateQueryInput dict.
        :type query: Dict[str, Any]
        :return: The AggregateQueryResult domain object.
        :rtype: AggregateQueryResult
        '''

        # Run the aggregate query via the service.
        data = self.board_service.aggregate(query=query)

        # Return the aggregate query result domain object.
        return AggregateQueryResultMondayObject.model_validate(_drop_nulls(data, ('results', 'entries'))).map()


# ** event: query_items_history
class QueryItemsHistory(MondayEvent):
    '''
    Event to query historical item data from a board at specific timestamps.
    '''

    # * attribute: board_service
    board_service: BoardService

    # * init
    def __init__(self, board_service: BoardService):
        '''
        Initialize the QueryItemsHistory event.

        :param board_service: The board service.
        :type board_service: BoardService
        '''

        # Set the board service dependency.
        self.board_service = board_service

    # * method: execute
    def execute(self, query: Dict[str, Any], **kwargs) -> ItemsHistoryResultSet:
        '''
        Query historical item data from a board at specific timestamps.

        :param query: The ItemsHistoryQueryInput dict.
        :type query: Dict[str, Any]
        :return: The ItemsHistoryResultSet domain object.
        :rtype: ItemsHistoryResultSet
        '''

        # Query items history via the service.
        data = self.board_service.query_items_history(query=query)

        # Return the items history result set domain object.
        return ItemsHistoryResultSetMondayObject.model_validate(_drop_nulls(data, ('results', 'entries'))).map()


# ** event: aggregate_items_history
class AggregateItemsHistory(MondayEvent):
    '''
    Event to query historical aggregated data from a board at specific timestamps.
    '''

    # * attribute: board_service
    board_service: BoardService

    # * init
    def __init__(self, board_service: BoardService):
        '''
        Initialize the AggregateItemsHistory event.

        :param board_service: The board service.
        :type board_service: BoardService
        '''

        # Set the board service dependency.
        self.board_service = board_service

    # * method: execute
    def execute(self, query: Dict[str, Any], **kwargs) -> AggregateHistoryResultSet:
        '''
        Query historical aggregated data from a board at specific timestamps.

        :param query: The AggregateHistoryQueryInput dict.
        :type query: Dict[str, Any]
        :return: The AggregateHistoryResultSet domain object.
        :rtype: AggregateHistoryResultSet
        '''

        # Query aggregate history via the service.
        data = self.board_service.aggregate_history(query=query)

        # Return the aggregate history result set domain object.
        return AggregateHistoryResultSetMondayObject.model_validate(_drop_nulls(data, ('results', 'entries', 'source_boards'))).map()


# ** event: update_board_column
class UpdateBoardColumn(MondayEvent):
    '''
    Event to update a column on a board using the generic update_column mutation.
    '''

    # * attribute: board_service
    board_service: BoardService

    # * init
    def __init__(self, board_service: BoardService):
        '''
        Initialize the UpdateBoardColumn event.

        :param board_service: The board service.
        :type board_service: BoardService
        '''

        # Set the board service dependency.
        self.board_service = board_service

    # * method: execute
    def execute(self, board_id: str, column_id: str, column_type: str, revision: str, title: str = None, description: str = None, width: int = None, capabilities: Optional[dict] = None, settings: Any = None, **kwargs) -> Column:
        '''
        Update a column on a board.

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

        # Update the column via the service.
        data = self.board_service.update_column(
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

        # Return the column domain object.
        return ColumnMondayObject.model_validate(data).map()


# ** event: get_column_type_schema
class GetColumnTypeSchema(MondayEvent):
    '''
    Event to retrieve the JSON schema definition for a column type.
    '''

    # * attribute: board_service
    board_service: BoardService

    # * init
    def __init__(self, board_service: BoardService):
        '''
        Initialize the GetColumnTypeSchema event.

        :param board_service: The board service.
        :type board_service: BoardService
        '''

        # Set the board service dependency.
        self.board_service = board_service

    # * method: execute
    def execute(self, column_type: str, **kwargs) -> dict:
        '''
        Retrieve the JSON schema definition for a column type.

        :param column_type: The column type (e.g. status, dropdown, text).
        :type column_type: str
        :return: The column type schema dict.
        :rtype: dict
        '''

        # Retrieve the column type schema via the service.
        return self.board_service.get_column_type_schema(column_type=column_type)


# ** event: create_status_column
class CreateStatusColumn(MondayEvent):
    '''
    Event to create a status column on a board with typed settings.
    '''

    # * attribute: board_service
    board_service: BoardService

    # * init
    def __init__(self, board_service: BoardService):
        '''
        Initialize the CreateStatusColumn event.

        :param board_service: The board service.
        :type board_service: BoardService
        '''

        # Set the board service dependency.
        self.board_service = board_service

    # * method: execute
    def execute(self, board_id: str, title: str, column_id: str = None, description: str = None, after_column_id: str = None, capabilities: Optional[dict] = None, defaults: Optional[dict] = None, **kwargs) -> Column:
        '''
        Create a status column on a board.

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

        # Create the status column via the service.
        data = self.board_service.create_status_column(
            board_id=board_id,
            title=title,
            column_id=column_id,
            description=description,
            after_column_id=after_column_id,
            capabilities=capabilities,
            defaults=defaults,
        )

        # Return the column domain object.
        return ColumnMondayObject.model_validate(data).map()


# ** event: update_status_column
class UpdateStatusColumn(MondayEvent):
    '''
    Event to update a status column on a board with typed settings.
    '''

    # * attribute: board_service
    board_service: BoardService

    # * init
    def __init__(self, board_service: BoardService):
        '''
        Initialize the UpdateStatusColumn event.

        :param board_service: The board service.
        :type board_service: BoardService
        '''

        # Set the board service dependency.
        self.board_service = board_service

    # * method: execute
    def execute(self, board_id: str, column_id: str, revision: str, title: str = None, description: str = None, width: int = None, capabilities: Optional[dict] = None, settings: Optional[dict] = None, **kwargs) -> Column:
        '''
        Update a status column on a board.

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

        # Update the status column via the service.
        data = self.board_service.update_status_column(
            board_id=board_id,
            column_id=column_id,
            revision=revision,
            title=title,
            description=description,
            width=width,
            capabilities=capabilities,
            settings=settings,
        )

        # Return the column domain object.
        return ColumnMondayObject.model_validate(data).map()


# ** event: create_dropdown_column
class CreateDropdownColumn(MondayEvent):
    '''
    Event to create a dropdown column on a board with typed settings.
    '''

    # * attribute: board_service
    board_service: BoardService

    # * init
    def __init__(self, board_service: BoardService):
        '''
        Initialize the CreateDropdownColumn event.

        :param board_service: The board service.
        :type board_service: BoardService
        '''

        # Set the board service dependency.
        self.board_service = board_service

    # * method: execute
    def execute(self, board_id: str, title: str, column_id: str = None, description: str = None, after_column_id: str = None, defaults: Optional[dict] = None, **kwargs) -> Column:
        '''
        Create a dropdown column on a board.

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

        # Create the dropdown column via the service.
        data = self.board_service.create_dropdown_column(
            board_id=board_id,
            title=title,
            column_id=column_id,
            description=description,
            after_column_id=after_column_id,
            defaults=defaults,
        )

        # Return the column domain object.
        return ColumnMondayObject.model_validate(data).map()


# ** event: update_dropdown_column
class UpdateDropdownColumn(MondayEvent):
    '''
    Event to update a dropdown column on a board with typed settings.
    '''

    # * attribute: board_service
    board_service: BoardService

    # * init
    def __init__(self, board_service: BoardService):
        '''
        Initialize the UpdateDropdownColumn event.

        :param board_service: The board service.
        :type board_service: BoardService
        '''

        # Set the board service dependency.
        self.board_service = board_service

    # * method: execute
    def execute(self, board_id: str, column_id: str, revision: str, title: str = None, description: str = None, width: int = None, settings: Optional[dict] = None, **kwargs) -> Column:
        '''
        Update a dropdown column on a board.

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

        # Update the dropdown column via the service.
        data = self.board_service.update_dropdown_column(
            board_id=board_id,
            column_id=column_id,
            revision=revision,
            title=title,
            description=description,
            width=width,
            settings=settings,
        )

        # Return the column domain object.
        return ColumnMondayObject.model_validate(data).map()


# ** event: add_required_column
class AddRequiredColumn(MondayEvent):
    '''
    Event to add a required column to a board.
    '''

    # * attribute: board_service
    board_service: BoardService

    # * init
    def __init__(self, board_service: BoardService):
        '''
        Initialize the AddRequiredColumn event.

        :param board_service: The board service.
        :type board_service: BoardService
        '''

        # Set the board service dependency.
        self.board_service = board_service

    # * method: execute
    def execute(self, board_id: str, column_id: str, entity_type: str = None, **kwargs) -> RequiredColumns:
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

        # Add the required column via the service.
        data = self.board_service.add_required_column(
            board_id=board_id,
            column_id=column_id,
            entity_type=entity_type,
        )

        # Return the required columns domain object.
        return RequiredColumnsMondayObject.model_validate(data or {}).map()


# ** event: remove_required_column
class RemoveRequiredColumn(MondayEvent):
    '''
    Event to remove a required column from a board.
    '''

    # * attribute: board_service
    board_service: BoardService

    # * init
    def __init__(self, board_service: BoardService):
        '''
        Initialize the RemoveRequiredColumn event.

        :param board_service: The board service.
        :type board_service: BoardService
        '''

        # Set the board service dependency.
        self.board_service = board_service

    # * method: execute
    def execute(self, board_id: str, column_id: str, entity_type: str = None, **kwargs) -> RequiredColumns:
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

        # Remove the required column via the service.
        data = self.board_service.remove_required_column(
            board_id=board_id,
            column_id=column_id,
            entity_type=entity_type,
        )

        # Return the required columns domain object.
        return RequiredColumnsMondayObject.model_validate(data or {}).map()


# ** event: get_board_dependencies
class GetBoardDependencies(MondayEvent):
    '''
    Event to retrieve the items on a board with their dependency predecessor edges.
    '''

    # * attribute: board_service
    board_service: BoardService

    # * init
    def __init__(self, board_service: BoardService):
        '''
        Initialize the GetBoardDependencies event.

        :param board_service: The board service.
        :type board_service: BoardService
        '''

        # Set the board service dependency.
        self.board_service = board_service

    # * method: execute
    def execute(self, board_id: str, limit: int = None, page: int = None, include_items_without_predecessors: bool = None, **kwargs) -> BoardDependencies:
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

        # Query the board dependencies via the service.
        data = self.board_service.get_board_dependencies(
            board_id=board_id,
            limit=limit,
            page=page,
            include_items_without_predecessors=include_items_without_predecessors,
        )

        # Drop null items and predecessor edges, then return the domain object.
        cleaned = _drop_nulls(data, ('items', 'predecessors'))
        return BoardDependenciesMondayObject.model_validate(cleaned).map()


# ** event: get_dependency_column_config
class GetDependencyColumnConfig(MondayEvent):
    '''
    Event to retrieve the dependency column configurations for a board.
    '''

    # * attribute: board_service
    board_service: BoardService

    # * init
    def __init__(self, board_service: BoardService):
        '''
        Initialize the GetDependencyColumnConfig event.

        :param board_service: The board service.
        :type board_service: BoardService
        '''

        # Set the board service dependency.
        self.board_service = board_service

    # * method: execute
    def execute(self, board_id: str, account_id: str, user_id: str, **kwargs) -> DependencyColumnConfigResult:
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

        # Query the dependency column config via the service.
        data = self.board_service.get_dependency_column_config(
            board_id=board_id,
            account_id=account_id,
            user_id=user_id,
        )

        # Drop null configuration records and return the domain object.
        cleaned = _drop_nulls(data, ('dependency_columns',))
        return DependencyColumnConfigResultMondayObject.model_validate(cleaned).map()


# ** event: query_board_automations
class QueryBoardAutomations(MondayEvent):
    '''
    Event to retrieve a page of board automations.
    '''

    # * attribute: board_service
    board_service: BoardService

    # * init
    def __init__(self, board_service: BoardService):
        '''
        Initialize the QueryBoardAutomations event.

        :param board_service: The board service.
        :type board_service: BoardService
        '''

        # Set the board service dependency.
        self.board_service = board_service

    # * method: execute
    def execute(self, ids: List[str] = None, board_ids: List[str] = None, limit: int = None, cursor: str = None, **kwargs) -> AutomationsPage:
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

        # Query the board automations via the service.
        data = self.board_service.get_board_automations(
            ids=ids,
            board_ids=board_ids,
            limit=limit,
            cursor=cursor,
        )

        # Drop null automation items and return the domain object.
        cleaned = _drop_nulls(data, ('items',))
        return AutomationsPageMondayObject.model_validate(cleaned).map()


# ** event: delete_board_automation
class DeleteBoardAutomation(MondayEvent):
    '''
    Event to delete a board automation.
    '''

    # * attribute: board_service
    board_service: BoardService

    # * init
    def __init__(self, board_service: BoardService):
        '''
        Initialize the DeleteBoardAutomation event.

        :param board_service: The board service.
        :type board_service: BoardService
        '''

        # Set the board service dependency.
        self.board_service = board_service

    # * method: execute
    def execute(self, automation_id: str, board_id: str, **kwargs) -> BoardAutomationDeleteResult:
        '''
        Delete a board automation.

        :param automation_id: The automation ID.
        :type automation_id: str
        :param board_id: The board ID.
        :type board_id: str
        :return: The BoardAutomationDeleteResult domain object.
        :rtype: BoardAutomationDeleteResult
        '''

        # Delete the board automation via the service.
        data = self.board_service.delete_board_automation(
            automation_id=automation_id,
            board_id=board_id,
        )

        # Return the delete result domain object.
        return BoardAutomationDeleteResultMondayObject.model_validate(data or {}).map()


# ** event: create_board_export
class CreateBoardExport(MondayEvent):
    '''
    Event to create a board export.
    '''

    # * attribute: board_service
    board_service: BoardService

    # * init
    def __init__(self, board_service: BoardService):
        '''
        Initialize the CreateBoardExport event.

        :param board_service: The board service.
        :type board_service: BoardService
        '''

        # Set the board service dependency.
        self.board_service = board_service

    # * method: execute
    def execute(self, board_id: str, export_options: Optional[dict] = None, time_zone: str = None, **kwargs) -> Optional[ExportResult]:
        '''
        Create a board export.

        :param board_id: The board ID.
        :type board_id: str
        :param export_options: Optional CreateBoardExportOptionsInput dict.
        :type export_options: Optional[dict]
        :param time_zone: Optional time zone for the export.
        :type time_zone: str
        :return: The ExportResult domain object, or None.
        :rtype: Optional[ExportResult]
        '''

        # Create the board export via the service.
        data = self.board_service.create_board_export(
            board_id=board_id,
            export_options=export_options,
            time_zone=time_zone,
        )

        # Return None when no export result is available.
        if not data:
            return None

        # Return the export result domain object.
        return ExportResultMondayObject.model_validate(data).map()


# ** event: get_export_job_status
class GetExportJobStatus(MondayEvent):
    '''
    Event to retrieve the status of an async board export job.
    '''

    # * attribute: board_service
    board_service: BoardService

    # * init
    def __init__(self, board_service: BoardService):
        '''
        Initialize the GetExportJobStatus event.

        :param board_service: The board service.
        :type board_service: BoardService
        '''

        # Set the board service dependency.
        self.board_service = board_service

    # * method: execute
    def execute(self, job_id: str, **kwargs) -> Optional[ExportJobStatusInfo]:
        '''
        Retrieve the status of an async board export job.

        :param job_id: The export job ID.
        :type job_id: str
        :return: The ExportJobStatusInfo domain object, or None.
        :rtype: Optional[ExportJobStatusInfo]
        '''

        # Query the export job status via the service.
        data = self.board_service.get_export_job_status(job_id=job_id)

        # Return None when no export job status is available.
        if not data:
            return None

        # Return the export job status domain object.
        return ExportJobStatusInfoMondayObject.model_validate(data).map()
