"""Tiferet Monday Board Interfaces"""

# *** imports

# ** core
from abc import abstractmethod
from typing import Any, Dict, List, Optional

# ** app
from .settings import MondayService
from ..domain.item import ItemPage


# *** interfaces

# ** interface: board_service
class BoardService(MondayService):
    '''
    Service interface for board-related Monday.com API operations.
    '''

    # * method: get_boards
    @abstractmethod
    def get_boards(self, ids: List[str] = None, limit: int = 25, page: int = 1) -> List[dict]:
        '''
        Retrieve boards, optionally filtered by IDs.

        :param ids: Optional list of board IDs.
        :type ids: List[str]
        :param limit: Number of boards to retrieve.
        :type limit: int
        :param page: Page number.
        :type page: int
        :return: List of board data dicts.
        :rtype: List[dict]
        '''
        raise NotImplementedError()

    # * method: create_board
    @abstractmethod
    def create_board(self, board_name: str, board_kind: str, workspace_id: str = None) -> dict:
        '''
        Create a new board.

        :param board_name: The board name.
        :type board_name: str
        :param board_kind: The board kind (public / private / share).
        :type board_kind: str
        :param workspace_id: Optional workspace ID.
        :type workspace_id: str
        :return: The created board data.
        :rtype: dict
        '''
        raise NotImplementedError()

    # * method: archive_board
    @abstractmethod
    def archive_board(self, board_id: str) -> dict:
        '''
        Archive a board.

        :param board_id: The board ID.
        :type board_id: str
        :return: The archived board data.
        :rtype: dict
        '''
        raise NotImplementedError()

    # * method: update_board
    @abstractmethod
    def update_board(self, board_id: str, board_attribute: str, new_value: str) -> Any:
        '''
        Update a single board attribute.

        :param board_id: The board ID.
        :type board_id: str
        :param board_attribute: The board attribute to update (name / description / communication / item_nickname).
        :type board_attribute: str
        :param new_value: The new attribute value.
        :type new_value: str
        :return: The update_board JSON payload (parsed object or raw value).
        :rtype: Any
        '''
        raise NotImplementedError()

    # * method: duplicate_board
    @abstractmethod
    def duplicate_board(self,
                        board_id: str,
                        duplicate_type: str,
                        board_name: str = None,
                        workspace_id: str = None,
                        folder_id: str = None,
                        keep_subscribers: bool = None) -> dict:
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
        :return: The BoardDuplication payload (board and is_async).
        :rtype: dict
        '''
        raise NotImplementedError()

    # * method: delete_board
    @abstractmethod
    def delete_board(self, board_id: str) -> dict:
        '''
        Delete a board.

        :param board_id: The board ID.
        :type board_id: str
        :return: The deleted board data.
        :rtype: dict
        '''
        raise NotImplementedError()

    # * method: query_columns
    @abstractmethod
    def query_columns(self, board_id: str) -> List[dict]:
        '''
        Query all columns in a board.

        :param board_id: The board ID.
        :type board_id: str
        :return: List of column data dicts.
        :rtype: List[dict]
        '''
        raise NotImplementedError()

    # * method: add_column
    @abstractmethod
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
        raise NotImplementedError()

    # * method: change_column_title
    @abstractmethod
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
        raise NotImplementedError()

    # * method: change_column_metadata
    @abstractmethod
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
        raise NotImplementedError()

    # * method: delete_column
    @abstractmethod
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
        raise NotImplementedError()

    # * method: query_groups
    @abstractmethod
    def query_groups(self, board_id: str) -> List[dict]:
        '''
        Query all groups in a board.

        :param board_id: The board ID.
        :type board_id: str
        :return: List of group data dicts.
        :rtype: List[dict]
        '''
        raise NotImplementedError()

    # * method: create_group
    @abstractmethod
    def create_group(self, board_id: str, group_name: str, group_color: str = None, position_relative_method: str = None, relative_to: str = None) -> dict:
        '''
        Create a new group in a board.

        :param board_id: The board ID.
        :type board_id: str
        :param group_name: The group name.
        :type group_name: str
        :return: The created group data.
        :rtype: dict
        '''
        raise NotImplementedError()

    # * method: update_group
    @abstractmethod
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
        raise NotImplementedError()

    # * method: duplicate_group
    @abstractmethod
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
        raise NotImplementedError()

    # * method: archive_group
    @abstractmethod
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
        raise NotImplementedError()

    # * method: delete_group
    @abstractmethod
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
        raise NotImplementedError()

    # * method: query_items_page
    @abstractmethod
    def query_items_page(self, board_id: str, limit: int = 25, cursor: str = None, query_params: Dict[str, Any] = None) -> ItemPage:
        '''
        Query a page of items from a board using cursor pagination.

        :param board_id: The board ID (used for the first page only).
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
        raise NotImplementedError()

    # * method: query_items_page_by_column_values
    @abstractmethod
    def query_items_page_by_column_values(self, board_id: str, columns: List[Dict[str, Any]] = None, limit: int = 25, cursor: str = None) -> ItemPage:
        '''
        Query a page of board items matching one or more column values.

        :param board_id: The board ID.
        :type board_id: str
        :param columns: Column filters, each with column_id and column_values. Required for the first page and omitted when a cursor is provided.
        :type columns: List[Dict[str, Any]]
        :param limit: Number of items per page.
        :type limit: int
        :param cursor: Optional cursor from a previous page. When provided, columns must be omitted.
        :type cursor: str
        :return: The item page (items and next cursor).
        :rtype: ItemPage
        '''
        raise NotImplementedError()

    # * method: create_item
    @abstractmethod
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
        raise NotImplementedError()

    # * method: aggregate
    @abstractmethod
    def aggregate(self, query: Dict[str, Any]) -> Optional[dict]:
        '''
        Run an aggregate query over board items.

        :param query: The AggregateQueryInput dict (from, select, optional group_by, query, limit).
        :type query: Dict[str, Any]
        :return: The aggregate query result data dict, or None.
        :rtype: Optional[dict]
        '''
        raise NotImplementedError()

    # * method: query_items_history
    @abstractmethod
    def query_items_history(self, query: Dict[str, Any]) -> Optional[dict]:
        '''
        Query historical item data from a board at specific timestamps.

        :param query: The ItemsHistoryQueryInput dict (from, at_timestamps, optional select, query, order_by, limit, after).
        :type query: Dict[str, Any]
        :return: The items history result set data dict, or None.
        :rtype: Optional[dict]
        '''
        raise NotImplementedError()

    # * method: aggregate_history
    @abstractmethod
    def aggregate_history(self, query: Dict[str, Any]) -> Optional[dict]:
        '''
        Query historical aggregated data from a board at specific timestamps.

        :param query: The AggregateHistoryQueryInput dict (from, at_timestamps, select, optional group_by, query, limit).
        :type query: Dict[str, Any]
        :return: The aggregate history result set data dict, or None.
        :rtype: Optional[dict]
        '''
        raise NotImplementedError()

    # * method: update_column
    @abstractmethod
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
        raise NotImplementedError()

    # * method: get_column_type_schema
    @abstractmethod
    def get_column_type_schema(self, column_type: str) -> dict:
        '''
        Retrieve the JSON schema definition for a column type.

        :param column_type: The column type (e.g. status, dropdown, text).
        :type column_type: str
        :return: The column type schema dict.
        :rtype: dict
        '''
        raise NotImplementedError()

    # * method: create_status_column
    @abstractmethod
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
        raise NotImplementedError()

    # * method: update_status_column
    @abstractmethod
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
        raise NotImplementedError()

    # * method: create_dropdown_column
    @abstractmethod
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
        raise NotImplementedError()

    # * method: update_dropdown_column
    @abstractmethod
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
        raise NotImplementedError()

    # * method: add_required_column
    @abstractmethod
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
        raise NotImplementedError()

    # * method: remove_required_column
    @abstractmethod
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
        raise NotImplementedError()


    # * method: get_board_dependencies
    @abstractmethod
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
        raise NotImplementedError()

    # * method: get_dependency_column_config
    @abstractmethod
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
        raise NotImplementedError()


    # * method: get_board_automations
    @abstractmethod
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
        raise NotImplementedError()

    # * method: delete_board_automation
    @abstractmethod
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
        raise NotImplementedError()


    # * method: create_board_export
    @abstractmethod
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
        raise NotImplementedError()

    # * method: get_export_job_status
    @abstractmethod
    def get_export_job_status(self, job_id: str) -> Optional[dict]:
        '''
        Query the status of an async board export job.

        :param job_id: The export job ID.
        :type job_id: str
        :return: The export job status data dict, or None.
        :rtype: Optional[dict]
        '''
        raise NotImplementedError()
