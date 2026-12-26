"""Tiferet Monday Item Interfaces"""

# *** imports

# ** core
from abc import abstractmethod
from typing import Any, Dict, List, Optional

# ** app
from .settings import MondayService


# *** interfaces

# ** interface: item_service
class ItemService(MondayService):
    '''
    Service interface for item-related Monday.com API operations.
    '''

    # * method: query_items_by_ids
    @abstractmethod
    def query_items_by_ids(self, item_ids: List[str]) -> List[dict]:
        '''
        Query items by their IDs.

        :param item_ids: List of item IDs.
        :type item_ids: List[str]
        :return: List of item data dicts.
        :rtype: List[dict]
        '''
        raise NotImplementedError()

    # * method: query_item_detail
    @abstractmethod
    def query_item_detail(self, item_id: str) -> Optional[dict]:
        '''
        Query detailed information about an item including column values.

        :param item_id: The item ID.
        :type item_id: str
        :return: Item detail data dict, or None.
        :rtype: Optional[dict]
        '''
        raise NotImplementedError()

    # * method: query_column_values
    @abstractmethod
    def query_column_values(self, item_id: str, column_ids: List[str] = None) -> List[dict]:
        '''
        Query column values for an item.

        :param item_id: The item ID.
        :type item_id: str
        :param column_ids: Optional list of column IDs to filter.
        :type column_ids: List[str]
        :return: List of column value data dicts.
        :rtype: List[dict]
        '''
        raise NotImplementedError()

    # * method: query_subitems
    @abstractmethod
    def query_subitems(self, parent_item_id: str) -> List[dict]:
        '''
        Query subitems of a parent item.

        :param parent_item_id: The parent item ID.
        :type parent_item_id: str
        :return: List of subitem data dicts.
        :rtype: List[dict]
        '''
        raise NotImplementedError()

    # * method: change_simple_column_value
    @abstractmethod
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
        raise NotImplementedError()

    # * method: change_multiple_column_values
    @abstractmethod
    def change_multiple_column_values(self, item_id: str, board_id: str, column_values: Dict[str, Any], create_labels_if_missing: Optional[bool] = None) -> dict:
        '''
        Change multiple column values at once.

        :param item_id: The item ID.
        :type item_id: str
        :param board_id: The board ID.
        :type board_id: str
        :param column_values: Column value mappings.
        :type column_values: Dict[str, Any]
        :return: The updated item data.
        :rtype: dict
        '''
        raise NotImplementedError()

    # * method: create_subitem
    @abstractmethod
    def create_subitem(self, parent_item_id: str, item_name: str, column_values: Dict[str, Any] = None, create_labels_if_missing: Optional[bool] = None) -> dict:
        '''
        Create a subitem under a parent item.

        :param parent_item_id: The parent item ID.
        :type parent_item_id: str
        :param item_name: The subitem name.
        :type item_name: str
        :param column_values: Optional column values.
        :type column_values: Dict[str, Any]
        :return: The created subitem data.
        :rtype: dict
        '''
        raise NotImplementedError()

    # * method: archive_item
    @abstractmethod
    def archive_item(self, item_id: str) -> dict:
        '''
        Archive an item.

        :param item_id: The item ID.
        :type item_id: str
        :return: The archived item data.
        :rtype: dict
        '''
        raise NotImplementedError()

    # * method: delete_item
    @abstractmethod
    def delete_item(self, item_id: str) -> dict:
        '''
        Delete an item.

        :param item_id: The item ID.
        :type item_id: str
        :return: The deleted item data.
        :rtype: dict
        '''
        raise NotImplementedError()

    # * method: move_item_to_group
    @abstractmethod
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
        raise NotImplementedError()

    # * method: create_update
    @abstractmethod
    def create_update(self, item_id: str, body: str) -> dict:
        '''
        Create an update (comment) on an item.

        :param item_id: The item ID.
        :type item_id: str
        :param body: The update body text.
        :type body: str
        :return: The created update data.
        :rtype: dict
        '''
        raise NotImplementedError()

    # * method: duplicate_item
    @abstractmethod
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
        raise NotImplementedError()

    # * method: move_item_to_board
    @abstractmethod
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
        raise NotImplementedError()

    # * method: change_item_position
    @abstractmethod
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
        raise NotImplementedError()

    # * method: clear_item_updates
    @abstractmethod
    def clear_item_updates(self, item_id: str) -> dict:
        '''
        Clear an item's updates.

        :param item_id: The item ID.
        :type item_id: str
        :return: The item data.
        :rtype: dict
        '''
        raise NotImplementedError()

    # * method: change_column_value
    @abstractmethod
    def change_column_value(self, item_id: str, board_id: str, column_id: str, value: Any, create_labels_if_missing: Optional[bool] = None) -> dict:
        '''
        Change a column value using a full JSON column payload.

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
        raise NotImplementedError()

    # * method: bulk_archive_items
    @abstractmethod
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
        raise NotImplementedError()

    # * method: bulk_delete_items
    @abstractmethod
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
        raise NotImplementedError()

    # * method: set_item_description_content
    @abstractmethod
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
        raise NotImplementedError()

    # * method: get_item_dependency
    @abstractmethod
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
        raise NotImplementedError()

    # * method: update_dependency_column
    @abstractmethod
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
        raise NotImplementedError()

    # * method: batch_update_dependency_column
    @abstractmethod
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
        raise NotImplementedError()
