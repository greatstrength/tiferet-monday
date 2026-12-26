"""Tiferet Monday Board Repos"""

# *** imports

# ** core
import json
from typing import Any, Dict, List, Optional

# ** app
from .settings import MondayApiV2Repository
from ..interfaces.board import BoardService
from ..mappers.column_value import get_column_value_fragments
from ..domain.item import Item, ItemPage


# *** repos

# ** repo: board_v2_repository
class BoardV2Repository(BoardService, MondayApiV2Repository):
    '''
    Concrete BoardService implementation using the Monday.com GraphQL API.
    '''

    # * init
    def __init__(self, monday_api_key: str):
        '''
        Initialize the board repository.

        :param monday_api_key: The Monday.com API key.
        :type monday_api_key: str
        '''

        # Initialize the parent repository.
        MondayApiV2Repository.__init__(self, monday_api_key)

    # * method: get_boards
    def get_boards(self, ids: List[str] = None, limit: int = 25, page: int = 1) -> List[dict]:
        '''
        Retrieve boards from the Monday.com API.

        :param ids: Optional list of board IDs.
        :type ids: List[str]
        :param limit: Number of boards to retrieve.
        :type limit: int
        :param page: Page number.
        :type page: int
        :return: List of board data dicts.
        :rtype: List[dict]
        '''

        # Build variables.
        variables = {'limit': limit, 'page': page}
        id_param = ''
        if ids:
            variables['ids'] = [int(i) for i in ids]
            id_param = ', $ids: [ID!]'

        # Execute the query.
        return self.execute_query(
            query=f"""
                query ($limit: Int!, $page: Int!{id_param}) {{
                    boards (limit: $limit, page: $page{', ids: $ids' if ids else ''}) {{
                        id
                        name
                        description
                        board_kind
                        state
                        workspace_id
                        permissions
                        updated_at
                    }}
                }}
            """,
            variables=variables,
            start_node=lambda data: data.get('boards', []),
        )

    # * method: create_board
    def create_board(self, board_name: str, board_kind: str, workspace_id: str = None) -> dict:
        '''
        Create a new board.

        :param board_name: The board name.
        :type board_name: str
        :param board_kind: The board kind.
        :type board_kind: str
        :param workspace_id: Optional workspace ID.
        :type workspace_id: str
        :return: The created board data.
        :rtype: dict
        '''

        # Build variables.
        variables = {
            'boardName': board_name,
            'boardKind': board_kind,
        }
        if workspace_id:
            variables['workspaceId'] = int(workspace_id)

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($boardName: String!, $boardKind: BoardKind!, $workspaceId: ID) {
                    create_board (board_name: $boardName, board_kind: $boardKind, workspace_id: $workspaceId) {
                        id
                        name
                        board_kind
                        state
                    }
                }
            """,
            variables=variables,
            start_node=lambda data: data.get('create_board', {}),
        )

    # * method: archive_board
    def archive_board(self, board_id: str) -> dict:
        '''
        Archive a board.

        :param board_id: The board ID.
        :type board_id: str
        :return: The archived board data.
        :rtype: dict
        '''

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($boardId: ID!) {
                    archive_board (board_id: $boardId) {
                        id
                        name
                        description
                        board_kind
                        state
                        workspace_id
                        permissions
                        updated_at
                    }
                }
            """,
            variables={'boardId': int(board_id)},
            start_node=lambda data: data.get('archive_board', {}),
        )

    # * method: _parse_json_scalar (static)
    @staticmethod
    def _parse_json_scalar(value: Any) -> Any:
        '''
        Parse a Monday JSON scalar.
        Monday may return the scalar as an encoded JSON string or as an already-decoded object.

        :param value: The raw JSON scalar.
        :type value: Any
        :return: The parsed value.
        :rtype: Any
        '''

        # Decode encoded JSON strings.
        if isinstance(value, str):
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return value

        # Return already-decoded values.
        return value

    # * method: update_board
    def update_board(self, board_id: str, board_attribute: str, new_value: str) -> Any:
        '''
        Update a single board attribute.
        update_board returns a JSON scalar, so no selection set is requested.

        :param board_id: The board ID.
        :type board_id: str
        :param board_attribute: The board attribute to update (name / description / communication / item_nickname).
        :type board_attribute: str
        :param new_value: The new attribute value.
        :type new_value: str
        :return: The parsed update_board JSON payload.
        :rtype: Any
        '''

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($boardId: ID!, $boardAttribute: BoardAttributes!, $newValue: String!) {
                    update_board (board_id: $boardId, board_attribute: $boardAttribute, new_value: $newValue)
                }
            """,
            variables={
                'boardId': int(board_id),
                'boardAttribute': board_attribute,
                'newValue': new_value,
            },
            start_node=lambda data: self._parse_json_scalar(data.get('update_board')),
        )

    # * method: duplicate_board
    def duplicate_board(self,
                        board_id: str,
                        duplicate_type: str,
                        board_name: str = None,
                        workspace_id: str = None,
                        folder_id: str = None,
                        keep_subscribers: bool = None) -> dict:
        '''
        Duplicate a board.
        duplicate_board returns BoardDuplication with a nested board and is_async.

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
        :return: The BoardDuplication payload (board and is_async).
        :rtype: dict
        '''

        # Build variables, omitting unset optional arguments.
        variables = {
            'boardId': int(board_id),
            'duplicateType': duplicate_type,
        }
        if board_name is not None:
            variables['boardName'] = board_name
        if workspace_id is not None:
            variables['workspaceId'] = int(workspace_id)
        if folder_id is not None:
            variables['folderId'] = int(folder_id)
        if keep_subscribers is not None:
            variables['keepSubscribers'] = keep_subscribers

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($boardId: ID!, $duplicateType: DuplicateBoardType!, $boardName: String, $workspaceId: ID, $folderId: ID, $keepSubscribers: Boolean) {
                    duplicate_board (board_id: $boardId, duplicate_type: $duplicateType, board_name: $boardName, workspace_id: $workspaceId, folder_id: $folderId, keep_subscribers: $keepSubscribers) {
                        is_async
                        board {
                            id
                            name
                            description
                            board_kind
                            state
                            workspace_id
                            permissions
                            updated_at
                        }
                    }
                }
            """,
            variables=variables,
            start_node=lambda data: data.get('duplicate_board') or {},
        )

    # * method: delete_board
    def delete_board(self, board_id: str) -> dict:
        '''
        Delete a board.

        :param board_id: The board ID.
        :type board_id: str
        :return: The deleted board data.
        :rtype: dict
        '''

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($boardId: ID!) {
                    delete_board (board_id: $boardId) {
                        id
                        name
                        description
                        board_kind
                        state
                        workspace_id
                        permissions
                        updated_at
                    }
                }
            """,
            variables={'boardId': int(board_id)},
            start_node=lambda data: data.get('delete_board', {}),
        )

    # * method: query_columns
    def query_columns(self, board_id: str) -> List[dict]:
        '''
        Query columns in a board.

        :param board_id: The board ID.
        :type board_id: str
        :return: List of column data dicts.
        :rtype: List[dict]
        '''

        # Execute the query.
        return self.execute_query(
            query="""
                query ($boardId: [ID!]) {
                    boards (ids: $boardId) {
                        columns {
                            id
                            title
                            type
                            description
                            settings_str
                            settings
                            revision
                        }
                    }
                }
            """,
            variables={'boardId': int(board_id)},
            start_node=lambda data: data.get('boards', [{}])[0].get('columns', []),
        )

    # * method: add_column
    def add_column(self, board_id: str, title: str, column_type: str, description: str = None, defaults: Any = None, after_column_id: str = None, capabilities: Optional[dict] = None, column_id: str = None) -> dict:
        '''
        Add a column to a board.

        :param board_id: The board ID.
        :type board_id: str
        :param title: The column title.
        :type title: str
        :param column_type: The column type.
        :type column_type: str
        :param description: Optional description.
        :type description: str
        :return: The created column data.
        :rtype: dict
        '''

        # Build variables, omitting unset optional arguments.
        variables = {
            'boardId': int(board_id),
            'title': title,
            'columnType': column_type,
        }
        if description is not None:
            variables['description'] = description
        if defaults is not None:
            variables['defaults'] = json.dumps(defaults) if isinstance(defaults, (dict, list)) else defaults
        if after_column_id is not None:
            variables['afterColumnId'] = after_column_id
        if capabilities is not None:
            variables['capabilities'] = capabilities
        if column_id is not None:
            variables['id'] = column_id

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($boardId: ID!, $title: String!, $columnType: ColumnType!, $description: String, $defaults: JSON, $afterColumnId: ID, $capabilities: ColumnCapabilitiesInput, $id: String) {
                    create_column (board_id: $boardId, title: $title, column_type: $columnType, description: $description, defaults: $defaults, after_column_id: $afterColumnId, capabilities: $capabilities, id: $id) {
                        id
                        title
                        type
                        description
                        settings_str
                            settings
                            revision
                    }
                }
            """,
            variables=variables,
            start_node=lambda data: data.get('create_column', {}),
        )

    # * method: change_column_title
    def change_column_title(self, board_id: str, column_id: str, title: str) -> dict:
        '''
        Change a column title.

        :param board_id: The board ID.
        :type board_id: str
        :param column_id: The column ID.
        :type column_id: str
        :param title: The new column title.
        :type title: str
        :return: The updated column data.
        :rtype: dict
        '''

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($boardId: ID!, $columnId: String!, $title: String!) {
                    change_column_title (board_id: $boardId, column_id: $columnId, title: $title) {
                        id
                        title
                        type
                        description
                        settings_str
                            settings
                            revision
                    }
                }
            """,
            variables={
                'boardId': int(board_id),
                'columnId': column_id,
                'title': title,
            },
            start_node=lambda data: data.get('change_column_title', {}),
        )

    # * method: change_column_metadata
    def change_column_metadata(self, board_id: str, column_id: str, column_property: str, value: str) -> dict:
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
        :return: The updated column data.
        :rtype: dict
        '''

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($boardId: ID!, $columnId: String!, $columnProperty: ColumnProperty, $value: String) {
                    change_column_metadata (board_id: $boardId, column_id: $columnId, column_property: $columnProperty, value: $value) {
                        id
                        title
                        type
                        description
                        settings_str
                            settings
                            revision
                    }
                }
            """,
            variables={
                'boardId': int(board_id),
                'columnId': column_id,
                'columnProperty': column_property,
                'value': value,
            },
            start_node=lambda data: data.get('change_column_metadata', {}),
        )

    # * method: delete_column
    def delete_column(self, board_id: str, column_id: str) -> dict:
        '''
        Delete a column from a board.

        :param board_id: The board ID.
        :type board_id: str
        :param column_id: The column ID.
        :type column_id: str
        :return: The deleted column data.
        :rtype: dict
        '''

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($boardId: ID!, $columnId: String!) {
                    delete_column (board_id: $boardId, column_id: $columnId) {
                        id
                        title
                        type
                        description
                        settings_str
                            settings
                            revision
                    }
                }
            """,
            variables={
                'boardId': int(board_id),
                'columnId': column_id,
            },
            start_node=lambda data: data.get('delete_column', {}),
        )

    # * method: query_groups
    def query_groups(self, board_id: str) -> List[dict]:
        '''
        Query groups in a board.

        :param board_id: The board ID.
        :type board_id: str
        :return: List of group data dicts.
        :rtype: List[dict]
        '''

        # Execute the query.
        return self.execute_query(
            query="""
                query ($boardId: [ID!]) {
                    boards (ids: $boardId) {
                        groups {
                            id
                            title
                            position
                            color
                        }
                    }
                }
            """,
            variables={'boardId': int(board_id)},
            start_node=lambda data: data.get('boards', [{}])[0].get('groups', []),
        )

    # * method: create_group
    def create_group(self, board_id: str, group_name: str, group_color: str = None, position_relative_method: str = None, relative_to: str = None) -> dict:
        '''
        Create a group in a board.

        :param board_id: The board ID.
        :type board_id: str
        :param group_name: The group name.
        :type group_name: str
        :return: The created group data.
        :rtype: dict
        '''

        # Build variables, omitting unset optional arguments.
        variables = {
            'boardId': int(board_id),
            'groupName': group_name,
        }
        if group_color is not None:
            variables['groupColor'] = group_color
        if position_relative_method is not None:
            variables['positionRelativeMethod'] = position_relative_method
        if relative_to is not None:
            variables['relativeTo'] = relative_to

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($boardId: ID!, $groupName: String!, $groupColor: String, $positionRelativeMethod: PositionRelative, $relativeTo: String) {
                    create_group (board_id: $boardId, group_name: $groupName, group_color: $groupColor, position_relative_method: $positionRelativeMethod, relative_to: $relativeTo) {
                        id
                        title
                        position
                        color
                        archived
                        deleted
                    }
                }
            """,
            variables=variables,
            start_node=lambda data: data.get('create_group', {}),
        )

    # * method: update_group
    def update_group(self, board_id: str, group_id: str, group_attribute: str, new_value: str) -> dict:
        '''
        Update a single group attribute.

        :param board_id: The board ID.
        :type board_id: str
        :param group_id: The group ID.
        :type group_id: str
        :param group_attribute: The group attribute to update (title / color / position / relative_position_after / relative_position_before).
        :type group_attribute: str
        :param new_value: The new attribute value.
        :type new_value: str
        :return: The updated group data.
        :rtype: dict
        '''

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($boardId: ID!, $groupId: String!, $groupAttribute: GroupAttributes!, $newValue: String!) {
                    update_group (board_id: $boardId, group_id: $groupId, group_attribute: $groupAttribute, new_value: $newValue) {
                        id
                        title
                        position
                        color
                        archived
                        deleted
                    }
                }
            """,
            variables={
                'boardId': int(board_id),
                'groupId': group_id,
                'groupAttribute': group_attribute,
                'newValue': new_value,
            },
            start_node=lambda data: data.get('update_group', {}),
        )

    # * method: duplicate_group
    def duplicate_group(self, board_id: str, group_id: str, group_title: str = None, add_to_top: bool = None) -> dict:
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
        :return: The duplicated group data.
        :rtype: dict
        '''

        # Build variables, omitting unset optional arguments.
        variables = {
            'boardId': int(board_id),
            'groupId': group_id,
        }
        if group_title is not None:
            variables['groupTitle'] = group_title
        if add_to_top is not None:
            variables['addToTop'] = add_to_top

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($boardId: ID!, $groupId: String!, $groupTitle: String, $addToTop: Boolean) {
                    duplicate_group (board_id: $boardId, group_id: $groupId, group_title: $groupTitle, add_to_top: $addToTop) {
                        id
                        title
                        position
                        color
                        archived
                        deleted
                    }
                }
            """,
            variables=variables,
            start_node=lambda data: data.get('duplicate_group', {}),
        )

    # * method: archive_group
    def archive_group(self, board_id: str, group_id: str) -> dict:
        '''
        Archive a group in a board.

        :param board_id: The board ID.
        :type board_id: str
        :param group_id: The group ID.
        :type group_id: str
        :return: The archived group data.
        :rtype: dict
        '''

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($boardId: ID!, $groupId: String!) {
                    archive_group (board_id: $boardId, group_id: $groupId) {
                        id
                        title
                        position
                        color
                        archived
                        deleted
                    }
                }
            """,
            variables={
                'boardId': int(board_id),
                'groupId': group_id,
            },
            start_node=lambda data: data.get('archive_group', {}),
        )

    # * method: delete_group
    def delete_group(self, board_id: str, group_id: str) -> dict:
        '''
        Delete a group in a board.

        :param board_id: The board ID.
        :type board_id: str
        :param group_id: The group ID.
        :type group_id: str
        :return: The deleted group data.
        :rtype: dict
        '''

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($boardId: ID!, $groupId: String!) {
                    delete_group (board_id: $boardId, group_id: $groupId) {
                        id
                        title
                        position
                        color
                        archived
                        deleted
                    }
                }
            """,
            variables={
                'boardId': int(board_id),
                'groupId': group_id,
            },
            start_node=lambda data: data.get('delete_group', {}),
        )

    # * method: _build_item_page (static)
    @staticmethod
    def _build_item_page(page: dict) -> ItemPage:
        '''
        Build an ItemPage from a raw items_page / next_items_page payload.
        Normalizes nested board/group structures into flat fields.

        :param page: The raw page payload dict.
        :type page: dict
        :return: The item page.
        :rtype: ItemPage
        '''

        # Normalize each item.
        items = []
        for data in (page or {}).get('items') or []:
            normalized = dict(data)
            if isinstance(normalized.get('board'), dict):
                normalized['board_id'] = str(normalized.pop('board').get('id', ''))
            if isinstance(normalized.get('group'), dict):
                normalized['group_id'] = str(normalized.pop('group').get('id', ''))
            items.append(Item.model_validate(normalized))

        # Return the item page.
        return ItemPage(items=items, cursor=(page or {}).get('cursor') or None)

    # * method: query_items_page
    def query_items_page(self, board_id: str, limit: int = 25, cursor: str = None, query_params: Dict[str, Any] = None) -> ItemPage:
        '''
        Query a page of items from a board using cursor pagination.
        Queries boards { items_page } for the first page, and the root
        next_items_page field when a cursor is provided.
        query_params is applied to the first page only, because next_items_page
        accepts only cursor and limit (the cursor carries the filter forward).

        :param board_id: The board ID (used for the first page only).
        :type board_id: str
        :param limit: Number of items.
        :type limit: int
        :param cursor: Optional cursor from a previous page.
        :type cursor: str
        :param query_params: Optional ItemsQuery filter (rules, operator, order_by, ids). Applied to the first page only.
        :type query_params: Dict[str, Any]
        :return: The item page (items and next cursor).
        :rtype: ItemPage
        '''

        # Query the next page when a cursor is provided.
        if cursor:
            return self.execute_query(
                query="""
                    query ($limit: Int!, $cursor: String!) {
                        next_items_page (limit: $limit, cursor: $cursor) {
                            cursor
                            items {
                                id
                                name
                                state
                                group { id }
                                board { id }
                            }
                        }
                    }
                """,
                variables={
                    'limit': limit,
                    'cursor': cursor,
                },
                start_node=lambda data: self._build_item_page(data.get('next_items_page', {})),
            )

        # Build variables, adding the filter only when provided.
        variables = {
            'boardId': int(board_id),
            'limit': limit,
        }
        query_params_decl = ''
        query_params_arg = ''
        if query_params is not None:
            variables['queryParams'] = query_params
            query_params_decl = ', $queryParams: ItemsQuery'
            query_params_arg = ', query_params: $queryParams'

        # Query the first page of the board.
        return self.execute_query(
            query=f"""
                query ($boardId: [ID!], $limit: Int!{query_params_decl}) {{
                    boards (ids: $boardId) {{
                        items_page (limit: $limit{query_params_arg}) {{
                            cursor
                            items {{
                                id
                                name
                                state
                                group {{ id }}
                                board {{ id }}
                            }}
                        }}
                    }}
                }}
            """,
            variables=variables,
            start_node=lambda data: self._build_item_page((data.get('boards') or [{}])[0].get('items_page', {})),
        )

    # * method: query_items_page_by_column_values
    def query_items_page_by_column_values(self, board_id: str, columns: List[Dict[str, Any]] = None, limit: int = 25, cursor: str = None) -> ItemPage:
        '''
        Query a page of board items matching one or more column values.
        Monday requires either columns (first page) or cursor (later pages), but not both,
        and board_id is always required.

        :param board_id: The board ID.
        :type board_id: str
        :param columns: Column filters, each with column_id and column_values. Required for the first page.
        :type columns: List[Dict[str, Any]]
        :param limit: Number of items per page.
        :type limit: int
        :param cursor: Optional cursor from a previous page. When provided, columns are omitted.
        :type cursor: str
        :return: The item page (items and next cursor).
        :rtype: ItemPage
        '''

        # Continue from the cursor when one is provided, omitting columns.
        if cursor:
            return self.execute_query(
                query="""
                    query ($boardId: ID!, $limit: Int!, $cursor: String) {
                        items_page_by_column_values (board_id: $boardId, limit: $limit, cursor: $cursor) {
                            cursor
                            items {
                                id
                                name
                                state
                                group { id }
                                board { id }
                            }
                        }
                    }
                """,
                variables={
                    'boardId': int(board_id),
                    'limit': limit,
                    'cursor': cursor,
                },
                start_node=lambda data: self._build_item_page(data.get('items_page_by_column_values', {})),
            )

        # Query the first page by column values.
        return self.execute_query(
            query="""
                query ($boardId: ID!, $columns: [ItemsPageByColumnValuesQuery!], $limit: Int!) {
                    items_page_by_column_values (board_id: $boardId, columns: $columns, limit: $limit) {
                        cursor
                        items {
                            id
                            name
                            state
                            group { id }
                            board { id }
                        }
                    }
                }
            """,
            variables={
                'boardId': int(board_id),
                'columns': columns,
                'limit': limit,
            },
            start_node=lambda data: self._build_item_page(data.get('items_page_by_column_values', {})),
        )

    # * method: create_item
    def create_item(self,
                    board_id: str,
                    item_name: str,
                    group_id: str = None,
                    column_values: Dict[str, Any] = None,
                    create_labels_if_missing: bool = False,
                    position_relative_method: str = None,
                    relative_to: str = None) -> dict:
        '''
        Create a new item in a board.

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
        :return: The created item data.
        :rtype: dict
        '''

        # Build variables, omitting unset positioning arguments.
        variables = {
            'boardId': int(board_id),
            'itemName': item_name,
            'groupId': group_id,
            'columnValues': json.dumps(column_values) if column_values else None,
            'createLabels': create_labels_if_missing,
        }
        decls = []
        args = []
        if position_relative_method is not None:
            variables['positionRelativeMethod'] = position_relative_method
            decls.append('$positionRelativeMethod: PositionRelative')
            args.append('position_relative_method: $positionRelativeMethod')
        if relative_to is not None:
            variables['relativeTo'] = relative_to
            decls.append('$relativeTo: ID')
            args.append('relative_to: $relativeTo')
        decl = (', ' + ', '.join(decls)) if decls else ''
        arg = (', ' + ', '.join(args)) if args else ''

        # Execute the mutation.
        return self.execute_query(
            query=f"""
                mutation ($boardId: ID!, $itemName: String!, $groupId: String, $columnValues: JSON, $createLabels: Boolean{decl}) {{
                    create_item (board_id: $boardId, item_name: $itemName, group_id: $groupId, column_values: $columnValues, create_labels_if_missing: $createLabels{arg}) {{
                        id
                        name
                        group {{ id }}
                        board {{ id }}
                    }}
                }}
            """,
            variables=variables,
            start_node=lambda data: data.get('create_item', {}),
        )

    # * method: aggregate
    def aggregate(self, query: Dict[str, Any]) -> Optional[dict]:
        '''
        Run an aggregate query over board items.

        :param query: The AggregateQueryInput dict (from, select, optional group_by, query, limit).
        :type query: Dict[str, Any]
        :return: The aggregate query result data dict, or None.
        :rtype: Optional[dict]
        '''

        # Execute the query.
        return self.execute_query(
            query="""
                query ($query: AggregateQueryInput!) {
                    aggregate (query: $query) {
                        results {
                            entries {
                                alias
                                value {
                                    __typename
                                    ... on AggregateBasicAggregationResult {
                                        result
                                    }
                                    ... on AggregateGroupByResult {
                                        value
                                    }
                                }
                            }
                        }
                    }
                }
            """,
            variables={'query': query},
            start_node=lambda data: data.get('aggregate'),
        )

    # * method: query_items_history
    def query_items_history(self, query: Dict[str, Any]) -> Optional[dict]:
        '''
        Query historical item data from a board at specific timestamps.

        :param query: The ItemsHistoryQueryInput dict (from, at_timestamps, optional select, query, order_by, limit, after).
        :type query: Dict[str, Any]
        :return: The items history result set data dict, or None.
        :rtype: Optional[dict]
        '''

        # Execute the query.
        return self.execute_query(
            query="""
                query ($query: ItemsHistoryQueryInput!) {
                    items_history (query: $query) {
                        results {
                            item_id
                            name
                            timestamp
                            entries {
                                alias
                                value {
                                    __typename
                                    ... on ItemsHistoryFunctionResult {
                                        value
                                    }
                                    ... on ItemsHistoryColumnResult {
                                        value
                                    }
                                }
                            }
                        }
                        after
                        earliest_available
                        range_limit_reason
                    }
                }
            """,
            variables={'query': query},
            start_node=lambda data: data.get('items_history'),
        )

    # * method: aggregate_history
    def aggregate_history(self, query: Dict[str, Any]) -> Optional[dict]:
        '''
        Query historical aggregated data from a board at specific timestamps.

        :param query: The AggregateHistoryQueryInput dict (from, at_timestamps, select, optional group_by, query, limit).
        :type query: Dict[str, Any]
        :return: The aggregate history result set data dict, or None.
        :rtype: Optional[dict]
        '''

        # Execute the query.
        return self.execute_query(
            query="""
                query ($query: AggregateHistoryQueryInput!) {
                    aggregate_history (query: $query) {
                        results {
                            timestamp
                            entries {
                                alias
                                value {
                                    __typename
                                    ... on AggregateHistoryBasicAggregationResult {
                                        result
                                    }
                                    ... on AggregateHistoryGroupByResult {
                                        value_string
                                        value_int
                                        value_float
                                        value_boolean
                                    }
                                }
                            }
                        }
                        source_boards {
                            board_id
                        }
                        earliest_available
                        range_limit_reason
                    }
                }
            """,
            variables={'query': query},
            start_node=lambda data: data.get('aggregate_history'),
        )

    # * method: update_column
    def update_column(self, board_id: str, column_id: str, column_type: str, revision: str, title: str = None, description: str = None, width: int = None, capabilities: Optional[dict] = None, settings: Any = None) -> dict:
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
        :return: The updated column data.
        :rtype: dict
        '''

        # Build variables, omitting unset optional arguments.
        variables = {
            'boardId': int(board_id),
            'id': column_id,
            'columnType': column_type,
            'revision': revision,
        }
        if title is not None:
            variables['title'] = title
        if description is not None:
            variables['description'] = description
        if width is not None:
            variables['width'] = width
        if capabilities is not None:
            variables['capabilities'] = capabilities
        if settings is not None:
            variables['settings'] = json.dumps(settings) if isinstance(settings, (dict, list)) else settings

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($boardId: ID!, $id: String!, $columnType: ColumnType!, $revision: String!, $title: String, $description: String, $width: Int, $capabilities: ColumnCapabilitiesInput, $settings: JSON) {
                    update_column (board_id: $boardId, id: $id, column_type: $columnType, revision: $revision, title: $title, description: $description, width: $width, capabilities: $capabilities, settings: $settings) {
                        id
                        title
                        type
                        description
                        settings_str
                            settings
                            revision
                    }
                }
            """,
            variables=variables,
            start_node=lambda data: data.get('update_column', {}),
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

        # Execute the query.
        data = self.execute_query(
            query="""
                query ($type: ColumnType!) {
                    get_column_type_schema (type: $type)
                }
            """,
            variables={'type': column_type},
            start_node=lambda data: data.get('get_column_type_schema'),
        )

        # Parse the JSON scalar and return a dict.
        parsed = self._parse_json_scalar(data)
        if parsed is None:
            return {}
        if isinstance(parsed, dict):
            return parsed
        return {'schema': parsed}

    # * method: create_status_column
    def create_status_column(self, board_id: str, title: str, column_id: str = None, description: str = None, after_column_id: str = None, capabilities: Optional[dict] = None, defaults: Optional[dict] = None) -> dict:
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
        :return: The created column data.
        :rtype: dict
        '''

        # Build variables, omitting unset optional arguments.
        variables = {'boardId': int(board_id), 'title': title}
        if column_id is not None:
            variables['id'] = column_id
        if description is not None:
            variables['description'] = description
        if after_column_id is not None:
            variables['afterColumnId'] = after_column_id
        if capabilities is not None:
            variables['capabilities'] = capabilities
        if defaults is not None:
            variables['defaults'] = defaults

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($boardId: ID!, $title: String!, $id: String, $description: String, $afterColumnId: ID, $capabilities: StatusColumnCapabilitiesInput, $defaults: CreateStatusColumnSettingsInput) {
                    create_status_column (board_id: $boardId, title: $title, id: $id, description: $description, after_column_id: $afterColumnId, capabilities: $capabilities, defaults: $defaults) {
                        id
                        title
                        type
                        description
                        settings_str
                        settings
                        revision
                    }
                }
            """,
            variables=variables,
            start_node=lambda data: data.get('create_status_column', {}),
        )

    # * method: update_status_column
    def update_status_column(self, board_id: str, column_id: str, revision: str, title: str = None, description: str = None, width: int = None, capabilities: Optional[dict] = None, settings: Optional[dict] = None) -> dict:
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
        :return: The updated column data.
        :rtype: dict
        '''

        # Build variables, omitting unset optional arguments.
        variables = {'boardId': int(board_id), 'id': column_id, 'revision': revision}
        if title is not None:
            variables['title'] = title
        if description is not None:
            variables['description'] = description
        if width is not None:
            variables['width'] = width
        if capabilities is not None:
            variables['capabilities'] = capabilities
        if settings is not None:
            variables['settings'] = settings

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($boardId: ID!, $id: String!, $revision: String!, $title: String, $description: String, $width: Int, $capabilities: StatusColumnCapabilitiesInput, $settings: UpdateStatusColumnSettingsInput) {
                    update_status_column (board_id: $boardId, id: $id, revision: $revision, title: $title, description: $description, width: $width, capabilities: $capabilities, settings: $settings) {
                        id
                        title
                        type
                        description
                        settings_str
                        settings
                        revision
                    }
                }
            """,
            variables=variables,
            start_node=lambda data: data.get('update_status_column', {}),
        )

    # * method: create_dropdown_column
    def create_dropdown_column(self, board_id: str, title: str, column_id: str = None, description: str = None, after_column_id: str = None, defaults: Optional[dict] = None) -> dict:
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
        :return: The created column data.
        :rtype: dict
        '''

        # Build variables, omitting unset optional arguments.
        variables = {'boardId': int(board_id), 'title': title}
        if column_id is not None:
            variables['id'] = column_id
        if description is not None:
            variables['description'] = description
        if after_column_id is not None:
            variables['afterColumnId'] = after_column_id
        if defaults is not None:
            variables['defaults'] = defaults

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($boardId: ID!, $title: String!, $id: String, $description: String, $afterColumnId: ID, $defaults: CreateDropdownColumnSettingsInput) {
                    create_dropdown_column (board_id: $boardId, title: $title, id: $id, description: $description, after_column_id: $afterColumnId, defaults: $defaults) {
                        id
                        title
                        type
                        description
                        settings_str
                        settings
                        revision
                    }
                }
            """,
            variables=variables,
            start_node=lambda data: data.get('create_dropdown_column', {}),
        )

    # * method: update_dropdown_column
    def update_dropdown_column(self, board_id: str, column_id: str, revision: str, title: str = None, description: str = None, width: int = None, settings: Optional[dict] = None) -> dict:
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
        :return: The updated column data.
        :rtype: dict
        '''

        # Build variables, omitting unset optional arguments.
        variables = {'boardId': int(board_id), 'id': column_id, 'revision': revision}
        if title is not None:
            variables['title'] = title
        if description is not None:
            variables['description'] = description
        if width is not None:
            variables['width'] = width
        if settings is not None:
            variables['settings'] = settings

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($boardId: ID!, $id: String!, $revision: String!, $title: String, $description: String, $width: Int, $settings: UpdateDropdownColumnSettingsInput) {
                    update_dropdown_column (board_id: $boardId, id: $id, revision: $revision, title: $title, description: $description, width: $width, settings: $settings) {
                        id
                        title
                        type
                        description
                        settings_str
                        settings
                        revision
                    }
                }
            """,
            variables=variables,
            start_node=lambda data: data.get('update_dropdown_column', {}),
        )

    # * method: add_required_column
    def add_required_column(self, board_id: str, column_id: str, entity_type: str = None) -> dict:
        '''
        Add a required column to a board.

        :param board_id: The board ID.
        :type board_id: str
        :param column_id: The column ID to require.
        :type column_id: str
        :param entity_type: Optional ValidationsEntityType (board). Defaults to board on Monday.
        :type entity_type: str
        :return: The required columns data.
        :rtype: dict
        '''

        # Build variables, omitting the unset entity type.
        variables = {'id': int(board_id), 'columnId': column_id}
        if entity_type is not None:
            variables['type'] = entity_type

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($id: ID!, $columnId: String!, $type: ValidationsEntityType) {
                    add_required_column (id: $id, column_id: $columnId, type: $type) {
                        required_column_ids
                    }
                }
            """,
            variables=variables,
            start_node=lambda data: data.get('add_required_column', {}),
        )

    # * method: remove_required_column
    def remove_required_column(self, board_id: str, column_id: str, entity_type: str = None) -> dict:
        '''
        Remove a required column from a board.

        :param board_id: The board ID.
        :type board_id: str
        :param column_id: The column ID to stop requiring.
        :type column_id: str
        :param entity_type: Optional ValidationsEntityType (board). Defaults to board on Monday.
        :type entity_type: str
        :return: The required columns data.
        :rtype: dict
        '''

        # Build variables, omitting the unset entity type.
        variables = {'id': int(board_id), 'columnId': column_id}
        if entity_type is not None:
            variables['type'] = entity_type

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($id: ID!, $columnId: String!, $type: ValidationsEntityType) {
                    remove_required_column (id: $id, column_id: $columnId, type: $type) {
                        required_column_ids
                    }
                }
            """,
            variables=variables,
            start_node=lambda data: data.get('remove_required_column', {}),
        )


    # * method: get_board_dependencies
    def get_board_dependencies(self, board_id: str, limit: int = None, page: int = None, include_items_without_predecessors: bool = None) -> Optional[dict]:
        '''
        Query the items on a board with their dependency predecessor edges.

        :param board_id: The board ID.
        :type board_id: str
        :param limit: Optional maximum number of items per page.
        :type limit: int
        :param page: Optional page number.
        :type page: int
        :param include_items_without_predecessors: Optional flag to include items that have no predecessors.
        :type include_items_without_predecessors: bool
        :return: The board dependencies data dict, or None.
        :rtype: Optional[dict]
        '''

        # Build variables, omitting unset optional arguments.
        variables = {'boardId': str(board_id)}
        if limit is not None:
            variables['limit'] = limit
        if page is not None:
            variables['page'] = page
        if include_items_without_predecessors is not None:
            variables['includeItemsWithoutPredecessors'] = include_items_without_predecessors

        # Execute the query.
        return self.execute_query(
            query="""
                query ($boardId: ID!, $limit: Int, $page: Int, $includeItemsWithoutPredecessors: Boolean) {
                    board_dependencies (board_id: $boardId, limit: $limit, page: $page, include_items_without_predecessors: $includeItemsWithoutPredecessors) {
                        items {
                            item_id
                            predecessors {
                                source_item_id
                                dependency_type
                                lag
                            }
                        }
                        total_count
                    }
                }
            """,
            variables=variables,
            start_node=lambda data: data.get('board_dependencies'),
        )

    # * method: get_dependency_column_config
    def get_dependency_column_config(self, board_id: str, account_id: str, user_id: str) -> Optional[dict]:
        '''
        Query the dependency column configurations for a board.

        :param board_id: The board ID.
        :type board_id: str
        :param account_id: The account ID.
        :type account_id: str
        :param user_id: The user ID.
        :type user_id: str
        :return: The dependency column config result data dict, or None.
        :rtype: Optional[dict]
        '''

        # Execute the query.
        return self.execute_query(
            query="""
                query ($boardId: ID!, $accountId: ID!, $userId: ID!) {
                    dependency_column_config (board_id: $boardId, account_id: $accountId, user_id: $userId) {
                        board_id
                        dependency_columns {
                            id
                            account_id
                            board_id
                            data
                            created_at
                            updated_at
                            config_type
                        }
                    }
                }
            """,
            variables={'boardId': str(board_id), 'accountId': str(account_id), 'userId': str(user_id)},
            start_node=lambda data: data.get('dependency_column_config'),
        )


    # * method: get_board_automations
    def get_board_automations(self, ids: List[str] = None, board_ids: List[str] = None, limit: int = None, cursor: str = None) -> dict:
        '''
        Query a page of board automations.

        :param ids: Optional list of automation IDs to filter by.
        :type ids: List[str]
        :param board_ids: Optional list of board IDs to filter by.
        :type board_ids: List[str]
        :param limit: Optional maximum number of automations per page.
        :type limit: int
        :param cursor: Optional cursor for the next page.
        :type cursor: str
        :return: The automations page data dict.
        :rtype: dict
        '''

        # Build variables, omitting unset optional arguments.
        variables = {}
        if ids is not None:
            variables['ids'] = [str(i) for i in ids]
        if board_ids is not None:
            variables['boardIds'] = [str(b) for b in board_ids]
        if limit is not None:
            variables['limit'] = limit
        if cursor is not None:
            variables['cursor'] = cursor

        # Execute the query.
        return self.execute_query(
            query="""
                query ($ids: [ID!], $boardIds: [ID!], $limit: Int, $cursor: String) {
                    board_automations (ids: $ids, board_ids: $boardIds, limit: $limit, cursor: $cursor) {
                        cursor
                        items {
                            id
                            user_id
                            active
                            title
                            description
                            created_at
                            updated_at
                            workflow_host_data
                            workflow_blocks
                            workflow_variables
                            importance
                            notice_message
                            template_reference_id
                        }
                        legacy_automations
                    }
                }
            """,
            variables=variables,
            start_node=lambda data: data.get('board_automations') or {},
        )

    # * method: delete_board_automation
    def delete_board_automation(self, automation_id: str, board_id: str) -> dict:
        '''
        Delete a board automation.

        :param automation_id: The automation ID.
        :type automation_id: str
        :param board_id: The board ID.
        :type board_id: str
        :return: The board automation delete result data dict.
        :rtype: dict
        '''

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($id: ID!, $boardId: ID!) {
                    delete_board_automation (id: $id, board_id: $boardId) {
                        is_success
                    }
                }
            """,
            variables={'id': str(automation_id), 'boardId': str(board_id)},
            start_node=lambda data: data.get('delete_board_automation') or {},
        )


    # * method: create_board_export
    def create_board_export(self, board_id: str, export_options: Optional[dict] = None, time_zone: str = None) -> Optional[dict]:
        '''
        Create a board export, returning either a completed file or a started async job.

        :param board_id: The board ID.
        :type board_id: str
        :param export_options: Optional CreateBoardExportOptionsInput dict.
        :type export_options: Optional[dict]
        :param time_zone: Optional time zone for the export.
        :type time_zone: str
        :return: The export result data dict, or None.
        :rtype: Optional[dict]
        '''

        # Build variables, omitting unset optional arguments.
        variables = {'boardId': str(board_id)}
        if export_options is not None:
            variables['exportOptions'] = export_options
        if time_zone is not None:
            variables['timeZone'] = time_zone

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($boardId: ID!, $exportOptions: CreateBoardExportOptionsInput, $timeZone: String) {
                    create_board_export (board_id: $boardId, export_options: $exportOptions, time_zone: $timeZone) {
                        __typename
                        ... on ExportFile {
                            download_url
                            expires_at
                        }
                        ... on ExportAsyncJob {
                            job_id
                        }
                    }
                }
            """,
            variables=variables,
            start_node=lambda data: data.get('create_board_export'),
        )

    # * method: get_export_job_status
    def get_export_job_status(self, job_id: str) -> Optional[dict]:
        '''
        Query the status of an async board export job.

        :param job_id: The export job ID.
        :type job_id: str
        :return: The export job status data dict, or None.
        :rtype: Optional[dict]
        '''

        # Execute the query.
        return self.execute_query(
            query="""
                query ($jobId: ID!) {
                    export_job_status (job_id: $jobId) {
                        status
                        download_url
                        failure_reason
                        failure_message
                    }
                }
            """,
            variables={'jobId': str(job_id)},
            start_node=lambda data: data.get('export_job_status'),
        )
