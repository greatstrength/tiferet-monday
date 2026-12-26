"""Tiferet Monday Asset Events"""

# *** imports

# ** core
from typing import Any, BinaryIO, List, Union

# ** app
from .settings import MondayEvent
from ..interfaces.asset import AssetService
from ..domain.asset import Asset
from ..domain.item import Item


# *** events

# ** event: add_file_to_column
class AddFileToColumn(MondayEvent):
    '''
    Event to upload a file to a file column on an item.
    '''

    # * attribute: asset_service
    asset_service: AssetService

    # * init
    def __init__(self, asset_service: AssetService):
        '''
        Initialize the AddFileToColumn event.

        :param asset_service: The asset service.
        :type asset_service: AssetService
        '''

        # Set the asset service dependency.
        self.asset_service = asset_service

    # * method: execute
    def execute(self,
                item_id: str,
                column_id: str,
                file: Union[str, BinaryIO, bytes],
                filename: str = None,
                **kwargs) -> Asset:
        '''
        Upload a file to a file column on an item.

        :param item_id: The item ID.
        :type item_id: str
        :param column_id: The file column ID.
        :type column_id: str
        :param file: The file to upload, as a file path, raw bytes, or a binary file-like object.
        :type file: Union[str, BinaryIO, bytes]
        :param filename: Optional file name for the upload.
        :type filename: str
        :return: The created asset.
        :rtype: Asset
        '''

        # Upload the file via the service.
        data = self.asset_service.add_file_to_column(
            item_id=item_id,
            column_id=column_id,
            file=file,
            filename=filename,
        )

        # Return the asset domain object.
        return Asset.model_validate(data)


# ** event: add_file_to_update
class AddFileToUpdate(MondayEvent):
    '''
    Event to upload a file as an attachment on an update.
    '''

    # * attribute: asset_service
    asset_service: AssetService

    # * init
    def __init__(self, asset_service: AssetService):
        '''
        Initialize the AddFileToUpdate event.

        :param asset_service: The asset service.
        :type asset_service: AssetService
        '''

        # Set the asset service dependency.
        self.asset_service = asset_service

    # * method: execute
    def execute(self,
                update_id: str,
                file: Union[str, BinaryIO, bytes],
                filename: str = None,
                **kwargs) -> Asset:
        '''
        Upload a file as an attachment on an update.

        :param update_id: The update ID.
        :type update_id: str
        :param file: The file to upload, as a file path, raw bytes, or a binary file-like object.
        :type file: Union[str, BinaryIO, bytes]
        :param filename: Optional file name for the upload.
        :type filename: str
        :return: The created asset.
        :rtype: Asset
        '''

        # Upload the file via the service.
        data = self.asset_service.add_file_to_update(
            update_id=update_id,
            file=file,
            filename=filename,
        )

        # Return the asset domain object.
        return Asset.model_validate(data)


# ** event: query_assets
class QueryAssets(MondayEvent):
    '''
    Event to query assets by their IDs.
    '''

    # * attribute: asset_service
    asset_service: AssetService

    # * init
    def __init__(self, asset_service: AssetService):
        '''
        Initialize the QueryAssets event.

        :param asset_service: The asset service.
        :type asset_service: AssetService
        '''

        # Set the asset service dependency.
        self.asset_service = asset_service

    # * method: execute
    def execute(self, ids: List[str], **kwargs) -> List[Asset]:
        '''
        Query assets by their IDs.

        :param ids: The asset IDs.
        :type ids: List[str]
        :return: List of assets.
        :rtype: List[Asset]
        '''

        # Query the assets via the service.
        data = self.asset_service.get_assets(ids=ids)

        # Return the asset domain objects.
        return [Asset.model_validate(asset) for asset in data]


# ** event: query_item_assets
class QueryItemAssets(MondayEvent):
    '''
    Event to query the assets attached to an item.
    '''

    # * attribute: asset_service
    asset_service: AssetService

    # * init
    def __init__(self, asset_service: AssetService):
        '''
        Initialize the QueryItemAssets event.

        :param asset_service: The asset service.
        :type asset_service: AssetService
        '''

        # Set the asset service dependency.
        self.asset_service = asset_service

    # * method: execute
    def execute(self,
                item_id: str,
                assets_source: str = None,
                column_ids: List[str] = None,
                **kwargs) -> List[Asset]:
        '''
        Query the assets attached to an item.

        :param item_id: The item ID.
        :type item_id: str
        :param assets_source: Optional asset source filter (all / columns / gallery).
        :type assets_source: str
        :param column_ids: Optional file column IDs to filter assets.
        :type column_ids: List[str]
        :return: List of assets.
        :rtype: List[Asset]
        '''

        # Query the item assets via the service.
        data = self.asset_service.get_item_assets(
            item_id=item_id,
            assets_source=assets_source,
            column_ids=column_ids,
        )

        # Return the asset domain objects.
        return [Asset.model_validate(asset) for asset in data]


# ** event: query_update_assets
class QueryUpdateAssets(MondayEvent):
    '''
    Event to query the assets attached to an update.
    '''

    # * attribute: asset_service
    asset_service: AssetService

    # * init
    def __init__(self, asset_service: AssetService):
        '''
        Initialize the QueryUpdateAssets event.

        :param asset_service: The asset service.
        :type asset_service: AssetService
        '''

        # Set the asset service dependency.
        self.asset_service = asset_service

    # * method: execute
    def execute(self, update_id: str, **kwargs) -> List[Asset]:
        '''
        Query the assets attached to an update.

        :param update_id: The update ID.
        :type update_id: str
        :return: List of assets.
        :rtype: List[Asset]
        '''

        # Query the update assets via the service.
        data = self.asset_service.get_update_assets(update_id=update_id)

        # Return the asset domain objects.
        return [Asset.model_validate(asset) for asset in data]


# ** event: update_assets_on_item
class UpdateAssetsOnItem(MondayEvent):
    '''
    Event to update a file column on an item by linking existing assets, external file URLs, or Monday docs.
    '''

    # * attribute: asset_service
    asset_service: AssetService

    # * init
    def __init__(self, asset_service: AssetService):
        '''
        Initialize the UpdateAssetsOnItem event.

        :param asset_service: The asset service.
        :type asset_service: AssetService
        '''

        # Set the asset service dependency.
        self.asset_service = asset_service

    # * method: execute
    def execute(self,
                board_id: str,
                item_id: str,
                column_id: str,
                files: List[Any],
                **kwargs) -> Item:
        '''
        Update a file column on an item.

        :param board_id: The board ID.
        :type board_id: str
        :param item_id: The item ID.
        :type item_id: str
        :param column_id: The file column ID.
        :type column_id: str
        :param files: The file entries, as FileInput domain objects or dicts.
        :type files: List[Any]
        :return: The updated item.
        :rtype: Item
        '''

        # Update the assets via the service.
        data = self.asset_service.update_assets_on_item(
            board_id=board_id,
            item_id=item_id,
            column_id=column_id,
            files=files,
        )

        # Normalize nested board/group into flat fields.
        normalized = dict(data)
        if 'board' in normalized and isinstance(normalized['board'], dict):
            normalized['board_id'] = str(normalized.pop('board', {}).get('id', ''))
        if 'group' in normalized and isinstance(normalized['group'], dict):
            normalized['group_id'] = str(normalized.pop('group', {}).get('id', ''))

        # Return the item domain object.
        return Item.model_validate(normalized)
