"""Tiferet Monday Item Repos"""

# *** imports

# ** core
import json
from typing import Any, Dict, List, Optional

# ** app
from .settings import MondayApiV2Repository
from ..interfaces.item import ItemService
from ..mappers.column_value import get_column_value_fragments


# *** repos

# ** repo: item_v2_repository
class ItemV2Repository(ItemService, MondayApiV2Repository):
    '''
    Concrete ItemService implementation using the Monday.com GraphQL API.
    '''

    # * init
    def __init__(self, monday_api_key: str):
        '''
        Initialize the item repository.

        :param monday_api_key: The Monday.com API key.
        :type monday_api_key: str
        '''

        # Initialize the parent repository.
        MondayApiV2Repository.__init__(self, monday_api_key)

    # * method: _build_column_value_fragments
    def _build_column_value_fragments(self) -> str:
        '''
        Build the column_values field with all registered inline fragments.

        :return: The GraphQL column_values field string.
        :rtype: str
        '''

        # Collect all registered fragments.
        fragments = get_column_value_fragments()
        fragments_str = '\n                            '.join(fragments)

        # Return the column_values field with fragments.
        return f"""
                        column_values {{
                            id
                            column {{ title description settings_str }}
                            type
                            text
                            value
                            {fragments_str}
                        }}"""

    # * method: query_items_by_ids
    def query_items_by_ids(self, item_ids: List[str]) -> List[dict]:
        '''
        Query items by their IDs.

        :param item_ids: List of item IDs.
        :type item_ids: List[str]
        :return: List of item data dicts.
        :rtype: List[dict]
        '''

        # Execute the query.
        return self.execute_query(
            query="""
                query ($itemIds: [ID!]) {
                    items (ids: $itemIds) {
                        id
                        name
                        board { id }
                        group { id }
                        state
                        created_at
                        updated_at
                    }
                }
            """,
            variables={'itemIds': [int(i) for i in item_ids]},
            start_node=lambda data: data.get('items', []),
        )

    # * method: query_item_detail
    def query_item_detail(self, item_id: str) -> Optional[dict]:
        '''
        Query detailed item information including column values.

        :param item_id: The item ID.
        :type item_id: str
        :return: Item detail data dict, or None.
        :rtype: Optional[dict]
        '''

        # Build the column values fragment.
        cv_field = self._build_column_value_fragments()

        # Execute the query.
        data = self.execute_query(
            query=f"""
                query ($itemId: ID!) {{
                    items (ids: [$itemId]) {{
                        id
                        name
                        board {{ id }}
                        group {{ id }}
                        parent_item {{ id }}
                        state
                        created_at
                        updated_at
                        {cv_field}
                    }}
                }}
            """,
            variables={'itemId': int(item_id)},
            start_node=lambda data: data.get('items', []),
        )

        # Return None if not found.
        if not data:
            return None

        # Return the first item.
        return data[0]

    # * method: query_column_values
    def query_column_values(self, item_id: str, column_ids: List[str] = None) -> List[dict]:
        '''
        Query column values for an item.

        :param item_id: The item ID.
        :type item_id: str
        :param column_ids: Optional column IDs to filter.
        :type column_ids: List[str]
        :return: List of column value data dicts.
        :rtype: List[dict]
        '''

        # Build the column values fragment with all registered inline fragments.
        fragments_str = '\n                            '.join(get_column_value_fragments())

        # Execute the query.
        return self.execute_query(
            query=f"""
                query ($itemId: ID!, $columnIds: [String!]) {{
                    items (ids: [$itemId]) {{
                        column_values (ids: $columnIds) {{
                            id
                            column {{ title description settings_str }}
                            type
                            text
                            value
                            {fragments_str}
                        }}
                    }}
                }}
            """,
            variables={
                'itemId': int(item_id),
                'columnIds': column_ids,
            },
            start_node=lambda data: data.get('items', [{}])[0].get('column_values', []),
        )

    # * method: query_subitems
    def query_subitems(self, parent_item_id: str) -> List[dict]:
        '''
        Query subitems of a parent item.

        :param parent_item_id: The parent item ID.
        :type parent_item_id: str
        :return: List of subitem data dicts.
        :rtype: List[dict]
        '''

        # Execute the query.
        return self.execute_query(
            query="""
                query ($parentItemId: [ID!]!) {
                    items (ids: $parentItemId) {
                        subitems {
                            id
                            name
                            board { id }
                            group { id }
                        }
                    }
                }
            """,
            variables={'parentItemId': int(parent_item_id)},
            start_node=lambda data: data.get('items', [{}])[0].get('subitems', []),
        )

    # * method: change_simple_column_value
    def change_simple_column_value(self, item_id: str, board_id: str, column_id: str, value: str, create_labels_if_missing: Optional[bool] = None) -> dict:
        '''
        Change a simple column value.

        :param item_id: The item ID.
        :type item_id: str
        :param board_id: The board ID.
        :type board_id: str
        :param column_id: The column ID.
        :type column_id: str
        :param value: The new value.
        :type value: str
        :return: The updated item data.
        :rtype: dict
        '''

        # Build variables, omitting the label flag when unset.
        variables = {
            'itemId': int(item_id),
            'boardId': int(board_id),
            'columnId': column_id,
            'value': value,
        }
        decl = ''
        arg = ''
        if create_labels_if_missing is not None:
            variables['createLabels'] = create_labels_if_missing
            decl = ', $createLabels: Boolean'
            arg = ', create_labels_if_missing: $createLabels'

        # Execute the mutation.
        return self.execute_query(
            query=f"""
                mutation ($itemId: ID!, $boardId: ID!, $columnId: String!, $value: String!{decl}) {{
                    change_simple_column_value (item_id: $itemId, board_id: $boardId, column_id: $columnId, value: $value{arg}) {{
                        id
                        name
                        board {{ id }}
                    }}
                }}
            """,
            variables=variables,
            start_node=lambda data: data.get('change_simple_column_value', {}),
        )

    # * method: change_multiple_column_values
    def change_multiple_column_values(self, item_id: str, board_id: str, column_values: Dict[str, Any], create_labels_if_missing: Optional[bool] = None) -> dict:
        '''
        Change multiple column values.

        :param item_id: The item ID.
        :type item_id: str
        :param board_id: The board ID.
        :type board_id: str
        :param column_values: Column value mappings.
        :type column_values: Dict[str, Any]
        :return: The updated item data.
        :rtype: dict
        '''

        # Build variables, omitting the label flag when unset.
        variables = {
            'itemId': int(item_id),
            'boardId': int(board_id),
            'columnValues': json.dumps(column_values),
        }
        decl = ''
        arg = ''
        if create_labels_if_missing is not None:
            variables['createLabels'] = create_labels_if_missing
            decl = ', $createLabels: Boolean'
            arg = ', create_labels_if_missing: $createLabels'

        # Execute the mutation.
        return self.execute_query(
            query=f"""
                mutation ($itemId: ID!, $boardId: ID!, $columnValues: JSON!{decl}) {{
                    change_multiple_column_values (item_id: $itemId, board_id: $boardId, column_values: $columnValues{arg}) {{
                        id
                        name
                        board {{ id }}
                    }}
                }}
            """,
            variables=variables,
            start_node=lambda data: data.get('change_multiple_column_values', {}),
        )

    # * method: create_subitem
    def create_subitem(self, parent_item_id: str, item_name: str, column_values: Dict[str, Any] = None, create_labels_if_missing: Optional[bool] = None) -> dict:
        '''
        Create a subitem.

        :param parent_item_id: The parent item ID.
        :type parent_item_id: str
        :param item_name: The subitem name.
        :type item_name: str
        :param column_values: Optional column values.
        :type column_values: Dict[str, Any]
        :return: The created subitem data.
        :rtype: dict
        '''

        # Build variables, omitting the label flag when unset.
        variables = {
            'parentItemId': int(parent_item_id),
            'itemName': item_name,
            'columnValues': json.dumps(column_values) if column_values else None,
        }
        decl = ''
        arg = ''
        if create_labels_if_missing is not None:
            variables['createLabels'] = create_labels_if_missing
            decl = ', $createLabels: Boolean'
            arg = ', create_labels_if_missing: $createLabels'

        # Execute the mutation.
        return self.execute_query(
            query=f"""
                mutation ($parentItemId: ID!, $itemName: String!, $columnValues: JSON{decl}) {{
                    create_subitem (parent_item_id: $parentItemId, item_name: $itemName, column_values: $columnValues{arg}) {{
                        id
                        name
                        board {{ id }}
                    }}
                }}
            """,
            variables=variables,
            start_node=lambda data: data.get('create_subitem', {}),
        )

    # * method: archive_item
    def archive_item(self, item_id: str) -> dict:
        '''
        Archive an item.

        :param item_id: The item ID.
        :type item_id: str
        :return: The archived item data.
        :rtype: dict
        '''

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($itemId: ID!) {
                    archive_item (item_id: $itemId) { id }
                }
            """,
            variables={'itemId': int(item_id)},
            start_node=lambda data: data.get('archive_item', {}),
        )

    # * method: delete_item
    def delete_item(self, item_id: str) -> dict:
        '''
        Delete an item.

        :param item_id: The item ID.
        :type item_id: str
        :return: The deleted item data.
        :rtype: dict
        '''

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($itemId: ID!) {
                    delete_item (item_id: $itemId) {
                        id
                        name
                        state
                        board { id }
                        group { id }
                    }
                }
            """,
            variables={'itemId': int(item_id)},
            start_node=lambda data: data.get('delete_item', {}),
        )

    # * method: move_item_to_group
    def move_item_to_group(self, item_id: str, group_id: str) -> dict:
        '''
        Move an item to a different group.

        :param item_id: The item ID.
        :type item_id: str
        :param group_id: The target group ID.
        :type group_id: str
        :return: The moved item data.
        :rtype: dict
        '''

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($itemId: ID!, $groupId: String!) {
                    move_item_to_group (item_id: $itemId, group_id: $groupId) {
                        id
                        name
                        group { id }
                    }
                }
            """,
            variables={
                'itemId': int(item_id),
                'groupId': group_id,
            },
            start_node=lambda data: data.get('move_item_to_group', {}),
        )

    # * method: create_update
    def create_update(self, item_id: str, body: str) -> dict:
        '''
        Create an update on an item.

        :param item_id: The item ID.
        :type item_id: str
        :param body: The update body.
        :type body: str
        :return: The created update data.
        :rtype: dict
        '''

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($itemId: ID!, $body: String!) {
                    create_update (item_id: $itemId, body: $body) {
                        id
                        body
                        creator_id
                    }
                }
            """,
            variables={
                'itemId': int(item_id),
                'body': body,
            },
            start_node=lambda data: data.get('create_update', {}),
        )

    # * method: duplicate_item
    def duplicate_item(self, board_id: str, item_id: str, with_updates: Optional[bool] = None) -> dict:
        '''
        Duplicate an item.

        :param board_id: The board ID.
        :type board_id: str
        :param item_id: The item ID.
        :type item_id: str
        :param with_updates: Optional flag to duplicate the item with its updates.
        :type with_updates: Optional[bool]
        :return: The duplicated item data.
        :rtype: dict
        '''

        # Build variables, omitting unset optional arguments.
        variables = {
            'boardId': int(board_id),
            'itemId': int(item_id),
        }
        decl = ''
        arg = ''
        if with_updates is not None:
            variables['withUpdates'] = with_updates
            decl = ', $withUpdates: Boolean'
            arg = ', with_updates: $withUpdates'

        # Execute the mutation.
        return self.execute_query(
            query=f"""
                mutation ($boardId: ID!, $itemId: ID!{decl}) {{
                    duplicate_item (board_id: $boardId, item_id: $itemId{arg}) {{
                        id
                        name
                        state
                        board {{ id }}
                        group {{ id }}
                    }}
                }}
            """,
            variables=variables,
            start_node=lambda data: data.get('duplicate_item', {}),
        )

    # * method: move_item_to_board
    def move_item_to_board(self, item_id: str, board_id: str, group_id: str, columns_mapping: Optional[List[Dict[str, Any]]] = None, subitems_columns_mapping: Optional[List[Dict[str, Any]]] = None) -> dict:
        '''
        Move an item to a different board.

        :param item_id: The item ID.
        :type item_id: str
        :param board_id: The target board ID.
        :type board_id: str
        :param group_id: The target group ID.
        :type group_id: str
        :param columns_mapping: Optional column mappings, each with source and optional target column IDs.
        :type columns_mapping: Optional[List[Dict[str, Any]]]
        :param subitems_columns_mapping: Optional subitem column mappings, each with source and optional target column IDs.
        :type subitems_columns_mapping: Optional[List[Dict[str, Any]]]
        :return: The moved item data.
        :rtype: dict
        '''

        # Build variables, omitting unset optional arguments.
        variables = {
            'itemId': int(item_id),
            'boardId': int(board_id),
            'groupId': group_id,
        }
        decls = []
        args = []
        if columns_mapping is not None:
            variables['columnsMapping'] = columns_mapping
            decls.append('$columnsMapping: [ColumnMappingInput!]')
            args.append('columns_mapping: $columnsMapping')
        if subitems_columns_mapping is not None:
            variables['subitemsColumnsMapping'] = subitems_columns_mapping
            decls.append('$subitemsColumnsMapping: [ColumnMappingInput!]')
            args.append('subitems_columns_mapping: $subitemsColumnsMapping')
        decl = (', ' + ', '.join(decls)) if decls else ''
        arg = (', ' + ', '.join(args)) if args else ''

        # Execute the mutation.
        return self.execute_query(
            query=f"""
                mutation ($itemId: ID!, $boardId: ID!, $groupId: ID!{decl}) {{
                    move_item_to_board (item_id: $itemId, board_id: $boardId, group_id: $groupId{arg}) {{
                        id
                        name
                        state
                        board {{ id }}
                        group {{ id }}
                    }}
                }}
            """,
            variables=variables,
            start_node=lambda data: data.get('move_item_to_board', {}),
        )

    # * method: change_item_position
    def change_item_position(self, item_id: str, group_id: Optional[str] = None, group_top: Optional[bool] = None, position_relative_method: Optional[str] = None, relative_to: Optional[str] = None) -> dict:
        '''
        Change an item's position within its board.

        :param item_id: The item ID.
        :type item_id: str
        :param group_id: Optional target group ID. Mutually exclusive with relative_to.
        :type group_id: Optional[str]
        :param group_top: Optional flag to place the item at the top of the group. Only allowed with group_id.
        :type group_top: Optional[bool]
        :param position_relative_method: Optional relative position (before_at / after_at). Only allowed with relative_to.
        :type position_relative_method: Optional[str]
        :param relative_to: Optional item ID to position relative to. Mutually exclusive with group_id.
        :type relative_to: Optional[str]
        :return: The repositioned item data.
        :rtype: dict
        '''

        # Build variables, omitting unset optional arguments.
        variables = {'itemId': int(item_id)}
        decls = []
        args = []
        if group_id is not None:
            variables['groupId'] = group_id
            decls.append('$groupId: ID')
            args.append('group_id: $groupId')
        if group_top is not None:
            variables['groupTop'] = group_top
            decls.append('$groupTop: Boolean')
            args.append('group_top: $groupTop')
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
                mutation ($itemId: ID!{decl}) {{
                    change_item_position (item_id: $itemId{arg}) {{
                        id
                        name
                        state
                        board {{ id }}
                        group {{ id }}
                    }}
                }}
            """,
            variables=variables,
            start_node=lambda data: data.get('change_item_position', {}),
        )

    # * method: clear_item_updates
    def clear_item_updates(self, item_id: str) -> dict:
        '''
        Clear an item's updates.

        :param item_id: The item ID.
        :type item_id: str
        :return: The item data.
        :rtype: dict
        '''

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($itemId: ID!) {
                    clear_item_updates (item_id: $itemId) {
                        id
                        name
                        state
                        board { id }
                        group { id }
                    }
                }
            """,
            variables={'itemId': int(item_id)},
            start_node=lambda data: data.get('clear_item_updates', {}),
        )

    # * method: change_column_value
    def change_column_value(self, item_id: str, board_id: str, column_id: str, value: Any, create_labels_if_missing: Optional[bool] = None) -> dict:
        '''
        Change a column value using a full JSON column payload.
        Serializes dict or list values with json.dumps; passes strings through unchanged.

        :param item_id: The item ID.
        :type item_id: str
        :param board_id: The board ID.
        :type board_id: str
        :param column_id: The column ID.
        :type column_id: str
        :param value: The new JSON column value, as a dict, list, or pre-serialized JSON string.
        :type value: Any
        :param create_labels_if_missing: Optional flag to create missing status or dropdown labels.
        :type create_labels_if_missing: Optional[bool]
        :return: The updated item data.
        :rtype: dict
        '''

        # Serialize non-string values to a JSON string.
        serialized = value if isinstance(value, str) else json.dumps(value)

        # Build variables, omitting the label flag when unset.
        variables = {
            'itemId': int(item_id),
            'boardId': int(board_id),
            'columnId': column_id,
            'value': serialized,
        }
        decl = ''
        arg = ''
        if create_labels_if_missing is not None:
            variables['createLabels'] = create_labels_if_missing
            decl = ', $createLabels: Boolean'
            arg = ', create_labels_if_missing: $createLabels'

        # Execute the mutation.
        return self.execute_query(
            query=f"""
                mutation ($itemId: ID!, $boardId: ID!, $columnId: String!, $value: JSON!{decl}) {{
                    change_column_value (item_id: $itemId, board_id: $boardId, column_id: $columnId, value: $value{arg}) {{
                        id
                        name
                        board {{ id }}
                    }}
                }}
            """,
            variables=variables,
            start_node=lambda data: data.get('change_column_value', {}),
        )

    # * method: bulk_archive_items
    def bulk_archive_items(self, board_id: str, item_ids: List[str]) -> dict:
        '''
        Asynchronously archive items on a board.

        :param board_id: The board ID containing the items.
        :type board_id: str
        :param item_ids: The item IDs to archive.
        :type item_ids: List[str]
        :return: The bulk operation initialization data (job_id).
        :rtype: dict
        '''

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($boardId: ID!, $itemIds: [ID!]!) {
                    bulk_archive_items (board_id: $boardId, item_ids: $itemIds) {
                        job_id
                    }
                }
            """,
            variables={
                'boardId': int(board_id),
                'itemIds': [int(i) for i in item_ids],
            },
            start_node=lambda data: data.get('bulk_archive_items') or {},
        )

    # * method: bulk_delete_items
    def bulk_delete_items(self, board_id: str, item_ids: List[str]) -> dict:
        '''
        Asynchronously delete items on a board.

        :param board_id: The board ID containing the items.
        :type board_id: str
        :param item_ids: The item IDs to delete.
        :type item_ids: List[str]
        :return: The bulk operation initialization data (job_id).
        :rtype: dict
        '''

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($boardId: ID!, $itemIds: [ID!]!) {
                    bulk_delete_items (board_id: $boardId, item_ids: $itemIds) {
                        job_id
                    }
                }
            """,
            variables={
                'boardId': int(board_id),
                'itemIds': [int(i) for i in item_ids],
            },
            start_node=lambda data: data.get('bulk_delete_items') or {},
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

    # * method: set_item_description_content
    def set_item_description_content(self, item_id: str, markdown: str) -> dict:
        '''
        Set the description content of an item from markdown.

        :param item_id: The item ID.
        :type item_id: str
        :param markdown: The markdown content to set as the item description.
        :type markdown: str
        :return: The doc blocks from markdown result data (success, block_ids, error).
        :rtype: dict
        '''

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($itemId: ID!, $markdown: String!) {
                    set_item_description_content (item_id: $itemId, markdown: $markdown) {
                        success
                        block_ids
                        error
                    }
                }
            """,
            variables={'itemId': str(item_id), 'markdown': markdown},
            start_node=lambda data: data.get('set_item_description_content') or {},
        )

    # * method: get_item_dependency
    def get_item_dependency(self, board_id: str, item_id: str) -> Optional[dict]:
        '''
        Query an item and its dependency predecessor edges.

        :param board_id: The board ID containing the item.
        :type board_id: str
        :param item_id: The item ID.
        :type item_id: str
        :return: The item dependency data dict, or None.
        :rtype: Optional[dict]
        '''

        # Execute the query.
        return self.execute_query(
            query="""
                query ($boardId: ID!, $itemId: ID!) {
                    item_dependency (board_id: $boardId, item_id: $itemId) {
                        item_id
                        predecessors {
                            source_item_id
                            dependency_type
                            lag
                        }
                    }
                }
            """,
            variables={'boardId': str(board_id), 'itemId': str(item_id)},
            start_node=lambda data: data.get('item_dependency'),
        )

    # * method: update_dependency_column
    def update_dependency_column(self,
                                 board_id: str,
                                 item_id: str,
                                 column_id: str,
                                 value: Dict[str, Any],
                                 successor_new_date: Optional[Dict[str, Any]] = None) -> Any:
        '''
        Update a dependency column value on an item.
        update_dependency_column returns a JSON scalar, so no selection set is requested.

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

        # Build variables, omitting successor_new_date when unset.
        variables = {
            'boardId': str(board_id),
            'pulseId': str(item_id),
            'columnId': str(column_id),
            'value': value,
        }
        decl = ''
        arg = ''
        if successor_new_date is not None:
            variables['successorNewDate'] = successor_new_date
            decl = ', $successorNewDate: TimelineDateInput'
            arg = ', successor_new_date: $successorNewDate'

        # Execute the mutation.
        return self.execute_query(
            query=f"""
                mutation ($boardId: String!, $pulseId: String!, $columnId: String!, $value: DependencyValueInput!{decl}) {{
                    update_dependency_column (boardId: $boardId, pulseId: $pulseId, columnId: $columnId, value: $value{arg})
                }}
            """,
            variables=variables,
            start_node=lambda data: self._parse_json_scalar(data.get('update_dependency_column')),
        )

    # * method: batch_update_dependency_column
    def batch_update_dependency_column(self, board_id: str, column_id: str, values: List[Dict[str, Any]]) -> Any:
        '''
        Update dependency column values for multiple items on a board.
        batch_update_dependency_column returns a JSON scalar, so no selection set is requested.

        :param board_id: The board ID containing the items.
        :type board_id: str
        :param column_id: The dependency column ID.
        :type column_id: str
        :param values: List of DependencyPulseValueInput dicts (pulseId, value).
        :type values: List[Dict[str, Any]]
        :return: The parsed JSON scalar payload.
        :rtype: Any
        '''

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($boardId: String!, $columnId: String!, $values: [DependencyPulseValueInput!]!) {
                    batch_update_dependency_column (boardId: $boardId, columnId: $columnId, values: $values)
                }
            """,
            variables={'boardId': str(board_id), 'columnId': str(column_id), 'values': values},
            start_node=lambda data: self._parse_json_scalar(data.get('batch_update_dependency_column')),
        )
