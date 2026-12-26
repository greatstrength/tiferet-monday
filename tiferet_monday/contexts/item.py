"""Tiferet Monday Item Context"""

# *** imports

# ** core
from typing import Any, Dict, List, Optional

# ** app
from .settings import MondayContext
from ..domain.item import Item, Update, ItemDependency
from ..domain.asset import Asset
from ..domain.doc import DocBlocksFromMarkdownResult
from ..domain.column_value import ColumnValue
from ..mappers.column_value import ColumnValueType
from ..events.item import (
    GetItemDetail,
    QueryColumnValues,
    ChangeColumnValue,
    CreateSubitem,
    ArchiveItem,
    DeleteItem,
    MoveItemToGroup,
    ChangeMultipleColumnValues,
    CreateItemUpdate,
    DuplicateItem,
    MoveItemToBoard,
    ChangeItemPosition,
    ClearItemUpdates,
    ChangeJsonColumnValue,
    SetItemDescriptionContent,
    GetItemDependency,
    UpdateDependencyColumn,
)
from ..events.update import QueryUpdates, CreateUpdate, EditUpdate, DeleteUpdate, LikeUpdate, UnlikeUpdate, PinUpdateToTop, UnpinUpdateFromTop
from ..events.asset import AddFileToColumn, QueryItemAssets, UpdateAssetsOnItem

# ** infra
import pydantic


# *** contexts

# ** context: item_context
class ItemContext(MondayContext):
    '''
    Context-as-client for a Monday.com item.
    Wraps an Item domain object and exposes domain behaviors as methods.
    Each method triggers a domain event via injected services.
    '''

    # * attribute: _item
    _item: Item

    # * init
    def __init__(self, item: Item, api_key: str, **kwargs):
        '''
        Initialize the item context.

        :param item: The item domain object.
        :type item: Item
        :param api_key: The Monday.com API key.
        :type api_key: str
        '''

        # Initialize the parent context.
        super().__init__(api_key, **kwargs)

        # Set the item domain object.
        self._item = item

    # * method: from_api_data (static)
    @staticmethod
    def from_api_data(data: dict, api_key: str, **kwargs) -> 'ItemContext':
        '''
        Create an ItemContext from raw Monday.com API response data.
        Normalizes nested board/group structures into flat fields.

        :param data: The raw API data dict.
        :type data: dict
        :param api_key: The Monday.com API key.
        :type api_key: str
        :return: The ItemContext.
        :rtype: ItemContext
        '''

        # Normalize nested board/group into flat fields.
        normalized = dict(data)
        if 'board' in normalized and isinstance(normalized['board'], dict):
            normalized['board_id'] = str(normalized.pop('board', {}).get('id', ''))
        if 'group' in normalized and isinstance(normalized['group'], dict):
            normalized['group_id'] = str(normalized.pop('group', {}).get('id', ''))
        if 'parent_item' in normalized and isinstance(normalized['parent_item'], dict):
            normalized['parent_item_id'] = str(normalized.pop('parent_item', {}).get('id', ''))

        # Create the item domain object.
        item = Item.model_validate(normalized)

        # Return the item context.
        return ItemContext(item=item, api_key=api_key, **kwargs)

    # * property: id
    @property
    def id(self) -> str:
        '''The item ID.'''
        return self._item.id

    # * property: name
    @property
    def name(self) -> str:
        '''The item name.'''
        return self._item.name

    # * property: board_id
    @property
    def board_id(self) -> Optional[str]:
        '''The board ID this item belongs to.'''
        return self._item.board_id

    # * property: group_id
    @property
    def group_id(self) -> Optional[str]:
        '''The group ID this item belongs to.'''
        return self._item.group_id

    # * property: state
    @property
    def state(self) -> Optional[str]:
        '''The item state.'''
        return self._item.state

    # * method: get_column_values
    def get_column_values(self, column_ids: List[str] = None) -> list:
        '''
        Query column values for this item.
        Returns typed ColumnValue subclasses via discriminated union dispatch.

        :param column_ids: Optional column IDs to filter.
        :type column_ids: List[str]
        :return: List of typed ColumnValue objects.
        :rtype: list[ColumnValue]
        '''

        # Execute the query column values event.
        event = QueryColumnValues(item_service=self._item_service)
        data_list = event.execute(item_id=self.id, column_ids=column_ids)

        # Normalize column title from nested column object.
        normalized = []
        for cv_data in data_list:
            cv = dict(cv_data)
            if 'column' in cv and isinstance(cv['column'], dict):
                col = cv.pop('column')
                cv.setdefault('name', col.get('title', ''))
                cv.setdefault('description', col.get('description'))
                cv.setdefault('settings_str', col.get('settings_str'))

            # Flatten the nested country object into the domain fields.
            if 'country' in cv and isinstance(cv['country'], dict):
                country = cv.pop('country')
                cv.setdefault('country_code', country.get('code'))
                cv.setdefault('country_name', country.get('name'))
            normalized.append(cv)

        # Use a temporary Pydantic model to leverage discriminated union dispatch.
        class _Wrapper(pydantic.BaseModel):
            model_config = pydantic.ConfigDict(extra='ignore')
            cvs: List[ColumnValueType] = []

        wrapper = _Wrapper.model_validate({'cvs': normalized})
        return list(wrapper.cvs)

    # * method: change_column_value
    def change_column_value(self, column_id: str, value: str, create_labels_if_missing: Optional[bool] = None) -> 'ItemContext':
        '''
        Change a simple column value on this item. Returns a refreshed ItemContext.

        :param column_id: The column ID.
        :type column_id: str
        :param value: The new value.
        :type value: str
        :return: The updated ItemContext.
        :rtype: ItemContext
        '''

        # Execute the change column value event.
        event = ChangeColumnValue(item_service=self._item_service)
        call_kwargs = {}
        if create_labels_if_missing is not None:
            call_kwargs['create_labels_if_missing'] = create_labels_if_missing
        data = event.execute(
            item_id=self.id,
            board_id=self.board_id,
            column_id=column_id,
            value=value,
            **call_kwargs,
        )

        # Return a refreshed ItemContext.
        return ItemContext.from_api_data(
            data, api_key=self._api_key,
            board_service=self._board_service,
            item_service=self._item_service,
        )

    # * method: create_subitem
    def create_subitem(self, item_name: str, column_values: Dict[str, Any] = None, create_labels_if_missing: Optional[bool] = None) -> 'ItemContext':
        '''
        Create a subitem under this item. Returns the new ItemContext.

        :param item_name: The subitem name.
        :type item_name: str
        :param column_values: Optional column values.
        :type column_values: Dict[str, Any]
        :return: The created ItemContext.
        :rtype: ItemContext
        '''

        # Execute the create subitem event.
        event = CreateSubitem(item_service=self._item_service)
        call_kwargs = {}
        if create_labels_if_missing is not None:
            call_kwargs['create_labels_if_missing'] = create_labels_if_missing
        data = event.execute(
            parent_item_id=self.id,
            item_name=item_name,
            column_values=column_values,
            **call_kwargs,
        )

        # Return the new ItemContext.
        return ItemContext.from_api_data(
            data, api_key=self._api_key,
            board_service=self._board_service,
            item_service=self._item_service,
        )

    # * method: get_updates
    def get_updates(self, limit: int = 25) -> List[Update]:
        '''
        Query updates (comments) for this item.

        :param limit: Number of updates to retrieve.
        :type limit: int
        :return: List of Update domain objects.
        :rtype: List[Update]
        '''

        # Execute the query updates event.
        event = QueryUpdates(update_service=self._update_service)
        return event.execute(item_id=self.id, limit=limit)

    # * method: add_update
    def add_update(self, body: str) -> Update:
        '''
        Create an update (comment) on this item.

        :param body: The update body text.
        :type body: str
        :return: The created Update domain object.
        :rtype: Update
        '''

        # Execute the create item update event.
        event = CreateItemUpdate(item_service=self._item_service)
        data = event.execute(item_id=self.id, body=body)

        # Return as Update domain object.
        return Update.model_validate(data)


    # * method: create_update
    def create_update(self,
                      body: str,
                      parent_id: str = None,
                      mentions_list: Optional[List[Dict[str, Any]]] = None,
                      original_creation_date: Optional[str] = None,
                      use_app_info: Optional[bool] = None) -> Update:
        '''
        Create an update (comment) on this item, optionally as a reply.
        Uses the update service so replies, mentions, and creation options are supported.
        Distinct from add_update, which creates a plain update through the item service.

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
            item_id=self.id,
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
    def pin_update(self, update_id: str) -> Update:
        '''
        Pin an update to the top of this item.

        :param update_id: The update ID.
        :type update_id: str
        :return: The pinned Update domain object.
        :rtype: Update
        '''

        # Execute the pin update to top event for this item.
        event = PinUpdateToTop(update_service=self._update_service)
        return event.execute(update_id=update_id, item_id=self.id)

    # * method: unpin_update
    def unpin_update(self, update_id: str) -> Update:
        '''
        Unpin an update from the top of this item.

        :param update_id: The update ID.
        :type update_id: str
        :return: The unpinned Update domain object.
        :rtype: Update
        '''

        # Execute the unpin update from top event for this item.
        event = UnpinUpdateFromTop(update_service=self._update_service)
        return event.execute(update_id=update_id, item_id=self.id)

    # * method: archive
    def archive(self) -> 'ItemContext':
        '''
        Archive this item.

        :return: The archived ItemContext.
        :rtype: ItemContext
        '''

        # Execute the archive item event.
        event = ArchiveItem(item_service=self._item_service)
        data = event.execute(item_id=self.id)

        # Return a refreshed ItemContext.
        return ItemContext.from_api_data(
            data, api_key=self._api_key,
            board_service=self._board_service,
            item_service=self._item_service,
        )


    # * method: delete
    def delete(self) -> 'ItemContext':
        '''
        Delete this item.

        :return: The deleted ItemContext.
        :rtype: ItemContext
        '''

        # Execute the delete item event.
        event = DeleteItem(item_service=self._item_service)
        data = event.execute(item_id=self.id)

        # Return a refreshed ItemContext.
        return ItemContext.from_api_data(
            data, api_key=self._api_key,
            board_service=self._board_service,
            item_service=self._item_service,
        )

    # * method: move_to_group
    def move_to_group(self, group_id: str) -> 'ItemContext':
        '''
        Move this item to a different group.

        :param group_id: The target group ID.
        :type group_id: str
        :return: The moved ItemContext.
        :rtype: ItemContext
        '''

        # Execute the move item to group event.
        event = MoveItemToGroup(item_service=self._item_service)
        data = event.execute(item_id=self.id, group_id=group_id)

        # Return a refreshed ItemContext.
        return ItemContext.from_api_data(
            data, api_key=self._api_key,
            board_service=self._board_service,
            item_service=self._item_service,
        )

    # * method: change_multiple_column_values
    def change_multiple_column_values(self, column_values: Dict[str, Any], create_labels_if_missing: Optional[bool] = None) -> 'ItemContext':
        '''
        Change multiple column values on this item.

        :param column_values: Column value mappings.
        :type column_values: Dict[str, Any]
        :return: The updated ItemContext.
        :rtype: ItemContext
        '''

        # Execute the change multiple column values event.
        event = ChangeMultipleColumnValues(item_service=self._item_service)
        call_kwargs = {}
        if create_labels_if_missing is not None:
            call_kwargs['create_labels_if_missing'] = create_labels_if_missing
        data = event.execute(
            item_id=self.id,
            board_id=self.board_id,
            column_values=column_values,
            **call_kwargs,
        )

        # Return a refreshed ItemContext.
        return ItemContext.from_api_data(
            data, api_key=self._api_key,
            board_service=self._board_service,
            item_service=self._item_service,
        )

    # * method: add_file_to_column
    def add_file_to_column(self, column_id: str, file: Any, filename: str = None) -> Asset:
        '''
        Upload a file to a file column on this item.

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
            item_id=self.id,
            column_id=column_id,
            file=file,
            filename=filename,
        )

    # * method: get_assets
    def get_assets(self, assets_source: str = None, column_ids: List[str] = None) -> List[Asset]:
        '''
        Query the assets attached to this item.

        :param assets_source: Optional asset source filter (all / columns / gallery).
        :type assets_source: str
        :param column_ids: Optional file column IDs to filter assets.
        :type column_ids: List[str]
        :return: List of Asset domain objects.
        :rtype: List[Asset]
        '''

        # Execute the query item assets event.
        event = QueryItemAssets(asset_service=self._asset_service)
        return event.execute(
            item_id=self.id,
            assets_source=assets_source,
            column_ids=column_ids,
        )

    # * method: update_assets
    def update_assets(self, column_id: str, files: List[Any]) -> 'ItemContext':
        '''
        Update a file column on this item by linking existing assets, external file URLs, or Monday docs.
        Returns a refreshed ItemContext.

        :param column_id: The file column ID.
        :type column_id: str
        :param files: The file entries, as FileInput domain objects or dicts.
        :type files: List[Any]
        :return: The updated ItemContext.
        :rtype: ItemContext
        '''

        # Execute the update assets on item event.
        event = UpdateAssetsOnItem(asset_service=self._asset_service)
        item = event.execute(
            board_id=self.board_id,
            item_id=self.id,
            column_id=column_id,
            files=files,
        )

        # Return a refreshed ItemContext.
        return ItemContext(
            item=item,
            api_key=self._api_key,
            board_service=self._board_service,
            item_service=self._item_service,
            asset_service=self._asset_service,
        )


    # * method: _refresh
    def _refresh(self, data: dict) -> 'ItemContext':
        '''
        Build a refreshed ItemContext from raw item data, sharing this context's services.

        :param data: The raw item data dict.
        :type data: dict
        :return: The refreshed ItemContext.
        :rtype: ItemContext
        '''

        # Return a refreshed ItemContext.
        return ItemContext.from_api_data(
            data, api_key=self._api_key,
            board_service=self._board_service,
            item_service=self._item_service,
            asset_service=self._asset_service,
        )

    # * method: duplicate
    def duplicate(self, with_updates: Optional[bool] = None) -> 'ItemContext':
        '''
        Duplicate this item. Returns the duplicated item as an ItemContext.

        :param with_updates: Optional flag to duplicate the item with its updates.
        :type with_updates: Optional[bool]
        :return: The duplicated ItemContext.
        :rtype: ItemContext
        '''

        # Execute the duplicate item event.
        event = DuplicateItem(item_service=self._item_service)
        data = event.execute(board_id=self.board_id, item_id=self.id, with_updates=with_updates)

        # Return the duplicated ItemContext.
        return self._refresh(data)

    # * method: move_to_board
    def move_to_board(self, board_id: str, group_id: str, columns_mapping: Optional[List[Dict[str, Any]]] = None, subitems_columns_mapping: Optional[List[Dict[str, Any]]] = None) -> 'ItemContext':
        '''
        Move this item to a different board and group.

        :param board_id: The target board ID.
        :type board_id: str
        :param group_id: The target group ID.
        :type group_id: str
        :param columns_mapping: Optional column mappings, each with source and optional target column IDs.
        :type columns_mapping: Optional[List[Dict[str, Any]]]
        :param subitems_columns_mapping: Optional subitem column mappings, each with source and optional target column IDs.
        :type subitems_columns_mapping: Optional[List[Dict[str, Any]]]
        :return: The moved ItemContext.
        :rtype: ItemContext
        '''

        # Execute the move item to board event.
        event = MoveItemToBoard(item_service=self._item_service)
        data = event.execute(
            item_id=self.id,
            board_id=board_id,
            group_id=group_id,
            columns_mapping=columns_mapping,
            subitems_columns_mapping=subitems_columns_mapping,
        )

        # Return the moved ItemContext.
        return self._refresh(data)

    # * method: change_position
    def change_position(self, group_id: Optional[str] = None, group_top: Optional[bool] = None, position_relative_method: Optional[str] = None, relative_to: Optional[str] = None) -> 'ItemContext':
        '''
        Change this item's position within its board.

        :param group_id: Optional target group ID. Mutually exclusive with relative_to.
        :type group_id: Optional[str]
        :param group_top: Optional flag to place the item at the top of the group. Only allowed with group_id.
        :type group_top: Optional[bool]
        :param position_relative_method: Optional relative position (before_at / after_at). Only allowed with relative_to.
        :type position_relative_method: Optional[str]
        :param relative_to: Optional item ID to position relative to. Mutually exclusive with group_id.
        :type relative_to: Optional[str]
        :return: The repositioned ItemContext.
        :rtype: ItemContext
        '''

        # Execute the change item position event.
        event = ChangeItemPosition(item_service=self._item_service)
        data = event.execute(
            item_id=self.id,
            group_id=group_id,
            group_top=group_top,
            position_relative_method=position_relative_method,
            relative_to=relative_to,
        )

        # Return the repositioned ItemContext.
        return self._refresh(data)

    # * method: clear_updates
    def clear_updates(self) -> 'ItemContext':
        '''
        Clear this item's updates.

        :return: The refreshed ItemContext.
        :rtype: ItemContext
        '''

        # Execute the clear item updates event.
        event = ClearItemUpdates(item_service=self._item_service)
        data = event.execute(item_id=self.id)

        # Return the refreshed ItemContext.
        return self._refresh(data)

    # * method: change_json_column_value
    def change_json_column_value(self, column_id: str, value: Any, create_labels_if_missing: Optional[bool] = None) -> 'ItemContext':
        '''
        Change a column value on this item using a full JSON column payload.
        Distinct from change_column_value, which changes a simple string column value.
        Returns a refreshed ItemContext.

        :param column_id: The column ID.
        :type column_id: str
        :param value: The new JSON column value, as a dict, list, or pre-serialized JSON string.
        :type value: Any
        :param create_labels_if_missing: Optional flag to create missing status or dropdown labels.
        :type create_labels_if_missing: Optional[bool]
        :return: The updated ItemContext.
        :rtype: ItemContext
        '''

        # Execute the change JSON column value event.
        event = ChangeJsonColumnValue(item_service=self._item_service)
        data = event.execute(
            item_id=self.id,
            board_id=self.board_id,
            column_id=column_id,
            value=value,
            create_labels_if_missing=create_labels_if_missing,
        )

        # Return a refreshed ItemContext.
        return self._refresh(data)


    # * method: set_description_content
    def set_description_content(self, markdown: str) -> DocBlocksFromMarkdownResult:
        '''
        Set this item's description content from markdown.

        :param markdown: The markdown content to set as the item description.
        :type markdown: str
        :return: The doc blocks from markdown result.
        :rtype: DocBlocksFromMarkdownResult
        '''

        # Execute the set item description content event.
        event = SetItemDescriptionContent(item_service=self._item_service)
        return event.execute(item_id=self.id, markdown=markdown)

    # * method: get_dependency
    def get_dependency(self, board_id: Optional[str] = None) -> Optional[ItemDependency]:
        '''
        Retrieve this item's dependency predecessor edges.

        :param board_id: Optional board ID. Defaults to this item's board.
        :type board_id: Optional[str]
        :return: The ItemDependency domain object, or None.
        :rtype: Optional[ItemDependency]
        '''

        # Execute the get item dependency event.
        event = GetItemDependency(item_service=self._item_service)
        return event.execute(board_id=board_id or self.board_id, item_id=self.id)

    # * method: update_dependency_column
    def update_dependency_column(self,
                                 column_id: str,
                                 value: Dict[str, Any],
                                 successor_new_date: Optional[Dict[str, Any]] = None,
                                 board_id: Optional[str] = None) -> Any:
        '''
        Update a dependency column value on this item.

        :param column_id: The dependency column ID.
        :type column_id: str
        :param value: The DependencyValueInput dict (added_pulse / removed_pulse).
        :type value: Dict[str, Any]
        :param successor_new_date: Optional TimelineDateInput dict for the successor date.
        :type successor_new_date: Optional[Dict[str, Any]]
        :param board_id: Optional board ID. Defaults to this item's board.
        :type board_id: Optional[str]
        :return: The parsed JSON scalar payload.
        :rtype: Any
        '''

        # Execute the update dependency column event.
        event = UpdateDependencyColumn(item_service=self._item_service)
        return event.execute(
            board_id=board_id or self.board_id,
            item_id=self.id,
            column_id=column_id,
            value=value,
            successor_new_date=successor_new_date,
        )

    # * method: __repr__
    def __repr__(self) -> str:
        '''String representation.'''
        return f'ItemContext(id={self.id}, name={self.name})'
