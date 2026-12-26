"""Tiferet Monday Asset Interfaces"""

# *** imports

# ** core
from abc import abstractmethod
from typing import Any, BinaryIO, List, Optional, Union

# ** app
from .settings import MondayService


# *** interfaces

# ** interface: asset_service
class AssetService(MondayService):
    '''
    Service interface for file upload and asset Monday.com API operations.
    '''

    # * method: add_file_to_column
    @abstractmethod
    def add_file_to_column(self,
                           item_id: str,
                           column_id: str,
                           file: Union[str, BinaryIO, bytes],
                           filename: str = None) -> dict:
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
        :return: The created asset data.
        :rtype: dict
        '''
        raise NotImplementedError()

    # * method: add_file_to_update
    @abstractmethod
    def add_file_to_update(self,
                           update_id: str,
                           file: Union[str, BinaryIO, bytes],
                           filename: str = None) -> dict:
        '''
        Upload a file as an attachment on an update.

        :param update_id: The update ID.
        :type update_id: str
        :param file: The file to upload, as a file path, raw bytes, or a binary file-like object.
        :type file: Union[str, BinaryIO, bytes]
        :param filename: Optional file name for the upload.
        :type filename: str
        :return: The created asset data.
        :rtype: dict
        '''
        raise NotImplementedError()
