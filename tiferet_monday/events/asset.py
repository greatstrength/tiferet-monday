"""Tiferet Monday Asset Events"""

# *** imports

# ** core
from typing import Any, BinaryIO, Union

# ** app
from .settings import MondayEvent
from ..interfaces.asset import AssetService
from ..domain.asset import Asset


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
