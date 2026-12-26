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

    # * method: get_assets
    @abstractmethod
    def get_assets(self, ids: List[str]) -> List[dict]:
        '''
        Retrieve assets by their IDs.

        :param ids: The asset IDs.
        :type ids: List[str]
        :return: List of asset data dicts.
        :rtype: List[dict]
        '''
        raise NotImplementedError()

    # * method: get_item_assets
    @abstractmethod
    def get_item_assets(self,
                        item_id: str,
                        assets_source: str = None,
                        column_ids: List[str] = None) -> List[dict]:
        '''
        Retrieve the assets attached to an item.

        :param item_id: The item ID.
        :type item_id: str
        :param assets_source: Optional asset source filter (all / columns / gallery).
        :type assets_source: str
        :param column_ids: Optional file column IDs to filter assets.
        :type column_ids: List[str]
        :return: List of asset data dicts.
        :rtype: List[dict]
        '''
        raise NotImplementedError()

    # * method: get_update_assets
    @abstractmethod
    def get_update_assets(self, update_id: str) -> List[dict]:
        '''
        Retrieve the assets attached to an update.

        :param update_id: The update ID.
        :type update_id: str
        :return: List of asset data dicts.
        :rtype: List[dict]
        '''
        raise NotImplementedError()

    # * method: update_assets_on_item
    @abstractmethod
    def update_assets_on_item(self,
                              board_id: str,
                              item_id: str,
                              column_id: str,
                              files: List[Any]) -> dict:
        '''
        Update a file column on an item by linking existing assets, external file URLs, or Monday docs.

        :param board_id: The board ID.
        :type board_id: str
        :param item_id: The item ID.
        :type item_id: str
        :param column_id: The file column ID.
        :type column_id: str
        :param files: The file entries, as FileInput domain objects or dicts.
        :type files: List[Any]
        :return: The updated item data.
        :rtype: dict
        '''
        raise NotImplementedError()
