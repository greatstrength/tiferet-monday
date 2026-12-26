"""Tiferet Monday Item Events"""

# *** imports

# ** core
from typing import Any, Dict, List, Optional

# ** app
from .core import MondayEvent
from ..interfaces.item import ItemService
from ..domain.item import Item, BulkItemOperationResult, ItemDependency
from ..domain.doc import DocBlocksFromMarkdownResult
from ..mappers.item import BulkItemOperationResultMondayObject, ItemDependencyMondayObject
from ..mappers.doc import DocBlocksFromMarkdownResultMondayObject


# *** events

# ** event: get_items
class GetItems(MondayEvent):
    '''
    Event to retrieve items by IDs.
    '''

    # * attribute: item_service
    item_service: ItemService

    # * init
    def __init__(self, item_service: ItemService):
        '''
        Initialize the GetItems event.

        :param item_service: The item service.
        :type item_service: ItemService
        '''

        # Set the item service dependency.
        self.item_service = item_service

    # * method: execute
    def execute(self, item_ids: List[str], **kwargs) -> List[dict]:
        '''
        Retrieve items by their IDs. Returns raw dicts for context wrapping.

        :param item_ids: List of item IDs.
        :type item_ids: List[str]
        :return: List of item data dicts.
        :rtype: List[dict]
        '''

        # Query items from the service.
        return self.item_service.query_items_by_ids(item_ids=item_ids)


# ** event: get_item_detail
class GetItemDetail(MondayEvent):
    '''
    Event to retrieve detailed item information including column values.
    '''

    # * attribute: item_service
    item_service: ItemService

    # * init
    def __init__(self, item_service: ItemService):
        '''
        Initialize the GetItemDetail event.

        :param item_service: The item service.
        :type item_service: ItemService
        '''

        # Set the item service dependency.
        self.item_service = item_service

    # * method: execute
    def execute(self, item_id: str, **kwargs) -> Optional[dict]:
        '''
        Retrieve item detail. Returns raw dict for context wrapping.

        :param item_id: The item ID.
        :type item_id: str
        :return: The item detail data, or None.
        :rtype: Optional[dict]
        '''

        # Query item detail from the service.
        return self.item_service.query_item_detail(item_id=item_id)


# ** event: query_column_values
class QueryColumnValues(MondayEvent):
    '''
    Event to query column values for an item.
    '''

    # * attribute: item_service
    item_service: ItemService

    # * init
    def __init__(self, item_service: ItemService):
        '''
        Initialize the QueryColumnValues event.

        :param item_service: The item service.
        :type item_service: ItemService
        '''

        # Set the item service dependency.
        self.item_service = item_service

    # * method: execute
    def execute(self, item_id: str, column_ids: List[str] = None, **kwargs) -> List[dict]:
        '''
        Query column values for an item.

        :param item_id: The item ID.
        :type item_id: str
        :param column_ids: Optional column IDs to filter.
        :type column_ids: List[str]
        :return: List of column value data dicts.
        :rtype: List[dict]
        '''

        # Query column values from the service.
        return self.item_service.query_column_values(
            item_id=item_id,
            column_ids=column_ids,
        )


# ** event: change_column_value
class ChangeColumnValue(MondayEvent):
    '''
    Event to change a simple column value on an item.
    '''

    # * attribute: item_service
    item_service: ItemService

    # * init
    def __init__(self, item_service: ItemService):
        '''
        Initialize the ChangeColumnValue event.

        :param item_service: The item service.
        :type item_service: ItemService
        '''

        # Set the item service dependency.
        self.item_service = item_service

    # * method: execute
    def execute(self, item_id: str, board_id: str, column_id: str, value: str, create_labels_if_missing: Optional[bool] = None, **kwargs) -> dict:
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

        # Change the column value via the service, forwarding the label flag only when set.
        call_kwargs = {}
        if create_labels_if_missing is not None:
            call_kwargs['create_labels_if_missing'] = create_labels_if_missing
        return self.item_service.change_simple_column_value(
            item_id=item_id,
            board_id=board_id,
            column_id=column_id,
            value=value,
            **call_kwargs,
        )


# ** event: create_subitem
class CreateSubitem(MondayEvent):
    '''
    Event to create a subitem under a parent item.
    '''

    # * attribute: item_service
    item_service: ItemService

    # * init
    def __init__(self, item_service: ItemService):
        '''
        Initialize the CreateSubitem event.

        :param item_service: The item service.
        :type item_service: ItemService
        '''

        # Set the item service dependency.
        self.item_service = item_service

    # * method: execute
    def execute(self, parent_item_id: str, item_name: str, column_values: Dict[str, Any] = None, create_labels_if_missing: Optional[bool] = None, **kwargs) -> dict:
        '''
        Create a subitem. Returns raw dict for context wrapping.

        :param parent_item_id: The parent item ID.
        :type parent_item_id: str
        :param item_name: The subitem name.
        :type item_name: str
        :param column_values: Optional column values.
        :type column_values: Dict[str, Any]
        :return: The created subitem data.
        :rtype: dict
        '''

        # Create the subitem via the service, forwarding the label flag only when set.
        call_kwargs = {}
        if create_labels_if_missing is not None:
            call_kwargs['create_labels_if_missing'] = create_labels_if_missing
        return self.item_service.create_subitem(
            parent_item_id=parent_item_id,
            item_name=item_name,
            column_values=column_values,
            **call_kwargs,
        )


# ** event: archive_item
class ArchiveItem(MondayEvent):
    '''
    Event to archive an item.
    '''

    # * attribute: item_service
    item_service: ItemService

    # * init
    def __init__(self, item_service: ItemService):
        '''
        Initialize the ArchiveItem event.

        :param item_service: The item service.
        :type item_service: ItemService
        '''

        # Set the item service dependency.
        self.item_service = item_service

    # * method: execute
    def execute(self, item_id: str, **kwargs) -> dict:
        '''
        Archive an item.

        :param item_id: The item ID.
        :type item_id: str
        :return: The archived item data.
        :rtype: dict
        '''

        # Archive the item via the service.
        return self.item_service.archive_item(item_id=item_id)


# ** event: delete_item
class DeleteItem(MondayEvent):
    '''
    Event to delete an item.
    '''

    # * attribute: item_service
    item_service: ItemService

    # * init
    def __init__(self, item_service: ItemService):
        '''
        Initialize the DeleteItem event.

        :param item_service: The item service.
        :type item_service: ItemService
        '''

        # Set the item service dependency.
        self.item_service = item_service

    # * method: execute
    def execute(self, item_id: str, **kwargs) -> dict:
        '''
        Delete an item.

        :param item_id: The item ID.
        :type item_id: str
        :return: The deleted item data.
        :rtype: dict
        '''

        # Delete the item via the service.
        return self.item_service.delete_item(item_id=item_id)


# ** event: move_item_to_group
class MoveItemToGroup(MondayEvent):
    '''
    Event to move an item to a different group.
    '''

    # * attribute: item_service
    item_service: ItemService

    # * init
    def __init__(self, item_service: ItemService):
        '''
        Initialize the MoveItemToGroup event.

        :param item_service: The item service.
        :type item_service: ItemService
        '''

        # Set the item service dependency.
        self.item_service = item_service

    # * method: execute
    def execute(self, item_id: str, group_id: str, **kwargs) -> dict:
        '''
        Move an item to a different group.

        :param item_id: The item ID.
        :type item_id: str
        :param group_id: The target group ID.
        :type group_id: str
        :return: The moved item data.
        :rtype: dict
        '''

        # Move the item via the service.
        return self.item_service.move_item_to_group(
            item_id=item_id,
            group_id=group_id,
        )


# ** event: change_multiple_column_values
class ChangeMultipleColumnValues(MondayEvent):
    '''
    Event to change multiple column values on an item.
    '''

    # * attribute: item_service
    item_service: ItemService

    # * init
    def __init__(self, item_service: ItemService):
        '''
        Initialize the ChangeMultipleColumnValues event.

        :param item_service: The item service.
        :type item_service: ItemService
        '''

        # Set the item service dependency.
        self.item_service = item_service

    # * method: execute
    def execute(self, item_id: str, board_id: str, column_values: Dict[str, Any], create_labels_if_missing: Optional[bool] = None, **kwargs) -> dict:
        '''
        Change multiple column values on an item.

        :param item_id: The item ID.
        :type item_id: str
        :param board_id: The board ID.
        :type board_id: str
        :param column_values: Column value mappings.
        :type column_values: Dict[str, Any]
        :return: The updated item data.
        :rtype: dict
        '''

        # Change the column values via the service, forwarding the label flag only when set.
        call_kwargs = {}
        if create_labels_if_missing is not None:
            call_kwargs['create_labels_if_missing'] = create_labels_if_missing
        return self.item_service.change_multiple_column_values(
            item_id=item_id,
            board_id=board_id,
            column_values=column_values,
            **call_kwargs,
        )


# ** event: create_item_update
class CreateItemUpdate(MondayEvent):
    '''
    Event to create an update (comment) on an item.
    '''

    # * attribute: item_service
    item_service: ItemService

    # * init
    def __init__(self, item_service: ItemService):
        '''
        Initialize the CreateItemUpdate event.

        :param item_service: The item service.
        :type item_service: ItemService
        '''

        # Set the item service dependency.
        self.item_service = item_service

    # * method: execute
    def execute(self, item_id: str, body: str, **kwargs) -> dict:
        '''
        Create an update on an item.

        :param item_id: The item ID.
        :type item_id: str
        :param body: The update body text.
        :type body: str
        :return: The created update data.
        :rtype: dict
        '''

        # Create the update via the service.
        return self.item_service.create_update(item_id=item_id, body=body)


# ** event: duplicate_item
class DuplicateItem(MondayEvent):
    '''
    Event to duplicate an item.
    '''

    # * attribute: item_service
    item_service: ItemService

    # * init
    def __init__(self, item_service: ItemService):
        '''
        Initialize the DuplicateItem event.

        :param item_service: The item service.
        :type item_service: ItemService
        '''

        # Set the item service dependency.
        self.item_service = item_service

    # * method: execute
    def execute(self, board_id: str, item_id: str, with_updates: Optional[bool] = None, **kwargs) -> dict:
        '''
        Event to duplicate an item. Returns raw dict for context wrapping.

        :param board_id: The board ID.
        :type board_id: str
        :param item_id: The item ID.
        :type item_id: str
        :param with_updates: Optional flag to duplicate the item with its updates.
        :type with_updates: Optional[bool]
        :return: The item data.
        :rtype: dict
        '''

        # Call the item service.
        return self.item_service.duplicate_item(
            board_id=board_id,
            item_id=item_id,
            with_updates=with_updates,
        )


# ** event: move_item_to_board
class MoveItemToBoard(MondayEvent):
    '''
    Event to move an item to a different board.
    '''

    # * attribute: item_service
    item_service: ItemService

    # * init
    def __init__(self, item_service: ItemService):
        '''
        Initialize the MoveItemToBoard event.

        :param item_service: The item service.
        :type item_service: ItemService
        '''

        # Set the item service dependency.
        self.item_service = item_service

    # * method: execute
    def execute(self, item_id: str, board_id: str, group_id: str, columns_mapping: Optional[List[Dict[str, Any]]] = None, subitems_columns_mapping: Optional[List[Dict[str, Any]]] = None, **kwargs) -> dict:
        '''
        Event to move an item to a different board. Returns raw dict for context wrapping.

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
        :return: The item data.
        :rtype: dict
        '''

        # Call the item service.
        return self.item_service.move_item_to_board(
            item_id=item_id,
            board_id=board_id,
            group_id=group_id,
            columns_mapping=columns_mapping,
            subitems_columns_mapping=subitems_columns_mapping,
        )


# ** event: change_item_position
class ChangeItemPosition(MondayEvent):
    '''
    Event to change an item's position within its board.
    '''

    # * attribute: item_service
    item_service: ItemService

    # * init
    def __init__(self, item_service: ItemService):
        '''
        Initialize the ChangeItemPosition event.

        :param item_service: The item service.
        :type item_service: ItemService
        '''

        # Set the item service dependency.
        self.item_service = item_service

    # * method: execute
    def execute(self, item_id: str, group_id: Optional[str] = None, group_top: Optional[bool] = None, position_relative_method: Optional[str] = None, relative_to: Optional[str] = None, **kwargs) -> dict:
        '''
        Event to change an item's position within its board. Returns raw dict for context wrapping.

        :param item_id: The item ID.
        :type item_id: str
        :param group_id: Optional target group ID. Mutually exclusive with relative_to.
        :type group_id: Optional[str]
        :param group_top: Optional flag to place the item at the top of the group.
        :type group_top: Optional[bool]
        :param position_relative_method: Optional relative position (before_at / after_at).
        :type position_relative_method: Optional[str]
        :param relative_to: Optional item ID to position relative to.
        :type relative_to: Optional[str]
        :return: The item data.
        :rtype: dict
        '''

        # Call the item service.
        return self.item_service.change_item_position(
            item_id=item_id,
            group_id=group_id,
            group_top=group_top,
            position_relative_method=position_relative_method,
            relative_to=relative_to,
        )


# ** event: clear_item_updates
class ClearItemUpdates(MondayEvent):
    '''
    Event to clear an item's updates.
    '''

    # * attribute: item_service
    item_service: ItemService

    # * init
    def __init__(self, item_service: ItemService):
        '''
        Initialize the ClearItemUpdates event.

        :param item_service: The item service.
        :type item_service: ItemService
        '''

        # Set the item service dependency.
        self.item_service = item_service

    # * method: execute
    def execute(self, item_id: str, **kwargs) -> dict:
        '''
        Event to clear an item's updates. Returns raw dict for context wrapping.

        :param item_id: The item ID.
        :type item_id: str
        :return: The item data.
        :rtype: dict
        '''

        # Call the item service.
        return self.item_service.clear_item_updates(
            item_id=item_id,
        )

# ** event: change_json_column_value
class ChangeJsonColumnValue(MondayEvent):
    '''
    Event to change a column value on an item using a full JSON column payload.
    Distinct from ChangeColumnValue, which changes a simple string column value.
    '''

    # * attribute: item_service
    item_service: ItemService

    # * init
    def __init__(self, item_service: ItemService):
        '''
        Initialize the ChangeJsonColumnValue event.

        :param item_service: The item service.
        :type item_service: ItemService
        '''

        # Set the item service dependency.
        self.item_service = item_service

    # * method: execute
    def execute(self, item_id: str, board_id: str, column_id: str, value: Any, create_labels_if_missing: Optional[bool] = None, **kwargs) -> dict:
        '''
        Change a JSON column value. Returns raw dict for context wrapping.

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

        # Change the JSON column value via the service.
        return self.item_service.change_column_value(
            item_id=item_id,
            board_id=board_id,
            column_id=column_id,
            value=value,
            create_labels_if_missing=create_labels_if_missing,
        )


# ** event: bulk_archive_items
class BulkArchiveItems(MondayEvent):
    '''
    Event to asynchronously archive items on a board.
    '''

    # * attribute: item_service
    item_service: ItemService

    # * init
    def __init__(self, item_service: ItemService):
        '''
        Initialize the BulkArchiveItems event.

        :param item_service: The item service.
        :type item_service: ItemService
        '''

        # Set the item service dependency.
        self.item_service = item_service

    # * method: execute
    def execute(self, board_id: str, item_ids: List[str], **kwargs) -> BulkItemOperationResult:
        '''
        Asynchronously archive items on a board.

        :param board_id: The board ID containing the items.
        :type board_id: str
        :param item_ids: The item IDs to archive.
        :type item_ids: List[str]
        :return: The bulk operation result.
        :rtype: BulkItemOperationResult
        '''

        # Archive the items via the service.
        data = self.item_service.bulk_archive_items(board_id=board_id, item_ids=item_ids)

        # Return the bulk operation result domain object.
        return BulkItemOperationResultMondayObject.model_validate(data or {}).map()


# ** event: bulk_delete_items
class BulkDeleteItems(MondayEvent):
    '''
    Event to asynchronously delete items on a board.
    '''

    # * attribute: item_service
    item_service: ItemService

    # * init
    def __init__(self, item_service: ItemService):
        '''
        Initialize the BulkDeleteItems event.

        :param item_service: The item service.
        :type item_service: ItemService
        '''

        # Set the item service dependency.
        self.item_service = item_service

    # * method: execute
    def execute(self, board_id: str, item_ids: List[str], **kwargs) -> BulkItemOperationResult:
        '''
        Asynchronously delete items on a board.

        :param board_id: The board ID containing the items.
        :type board_id: str
        :param item_ids: The item IDs to delete.
        :type item_ids: List[str]
        :return: The bulk operation result.
        :rtype: BulkItemOperationResult
        '''

        # Delete the items via the service.
        data = self.item_service.bulk_delete_items(board_id=board_id, item_ids=item_ids)

        # Return the bulk operation result domain object.
        return BulkItemOperationResultMondayObject.model_validate(data or {}).map()


# ** event: set_item_description_content
class SetItemDescriptionContent(MondayEvent):
    '''
    Event to set the description content of an item from markdown.
    '''

    # * attribute: item_service
    item_service: ItemService

    # * init
    def __init__(self, item_service: ItemService):
        '''
        Initialize the SetItemDescriptionContent event.

        :param item_service: The item service.
        :type item_service: ItemService
        '''

        # Set the item service dependency.
        self.item_service = item_service

    # * method: execute
    def execute(self, item_id: str, markdown: str, **kwargs) -> DocBlocksFromMarkdownResult:
        '''
        Set the description content of an item from markdown.

        :param item_id: The item ID.
        :type item_id: str
        :param markdown: The markdown content to set as the item description.
        :type markdown: str
        :return: The doc blocks from markdown result.
        :rtype: DocBlocksFromMarkdownResult
        '''

        # Set the description content via the service.
        data = self.item_service.set_item_description_content(item_id=item_id, markdown=markdown)

        # Return the doc blocks from markdown result domain object.
        return DocBlocksFromMarkdownResultMondayObject.model_validate(data or {'success': False}).map()


# ** event: get_item_dependency
class GetItemDependency(MondayEvent):
    '''
    Event to retrieve an item and its dependency predecessor edges.
    '''

    # * attribute: item_service
    item_service: ItemService

    # * init
    def __init__(self, item_service: ItemService):
        '''
        Initialize the GetItemDependency event.

        :param item_service: The item service.
        :type item_service: ItemService
        '''

        # Set the item service dependency.
        self.item_service = item_service

    # * method: execute
    def execute(self, board_id: str, item_id: str, **kwargs) -> Optional[ItemDependency]:
        '''
        Retrieve an item and its dependency predecessor edges.

        :param board_id: The board ID containing the item.
        :type board_id: str
        :param item_id: The item ID.
        :type item_id: str
        :return: The ItemDependency domain object, or None.
        :rtype: Optional[ItemDependency]
        '''

        # Query the item dependency via the service.
        data = self.item_service.get_item_dependency(board_id=board_id, item_id=item_id)

        # Return None when no dependency data is available.
        if not data:
            return None

        # Drop null predecessor edges and return the domain object.
        data = dict(data)
        data['predecessors'] = [p for p in (data.get('predecessors') or []) if p]
        return ItemDependencyMondayObject.model_validate(data).map()


# ** event: update_dependency_column
class UpdateDependencyColumn(MondayEvent):
    '''
    Event to update a dependency column value on an item.
    '''

    # * attribute: item_service
    item_service: ItemService

    # * init
    def __init__(self, item_service: ItemService):
        '''
        Initialize the UpdateDependencyColumn event.

        :param item_service: The item service.
        :type item_service: ItemService
        '''

        # Set the item service dependency.
        self.item_service = item_service

    # * method: execute
    def execute(self,
                board_id: str,
                item_id: str,
                column_id: str,
                value: Dict[str, Any],
                successor_new_date: Optional[Dict[str, Any]] = None,
                **kwargs) -> Any:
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

        # Update the dependency column via the service.
        return self.item_service.update_dependency_column(
            board_id=board_id,
            item_id=item_id,
            column_id=column_id,
            value=value,
            successor_new_date=successor_new_date,
        )


# ** event: batch_update_dependency_column
class BatchUpdateDependencyColumn(MondayEvent):
    '''
    Event to update dependency column values for multiple items on a board.
    '''

    # * attribute: item_service
    item_service: ItemService

    # * init
    def __init__(self, item_service: ItemService):
        '''
        Initialize the BatchUpdateDependencyColumn event.

        :param item_service: The item service.
        :type item_service: ItemService
        '''

        # Set the item service dependency.
        self.item_service = item_service

    # * method: execute
    def execute(self, board_id: str, column_id: str, values: List[Dict[str, Any]], **kwargs) -> Any:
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

        # Batch update the dependency column via the service.
        return self.item_service.batch_update_dependency_column(
            board_id=board_id,
            column_id=column_id,
            values=values,
        )
