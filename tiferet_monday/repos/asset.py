"""Tiferet Monday Asset Repos"""

# *** imports

# ** core
from typing import Any, BinaryIO, List, Optional, Union

# ** app
from .settings import MondayApiV2Repository
from ..interfaces.asset import AssetService


# *** constants

# ** constant: asset_fields
ASSET_FIELDS = """
    id
    name
    url
    public_url
    url_thumbnail
    file_extension
    file_size
    created_at
    original_geometry
    uploaded_by {
        id
        name
    }
"""


# *** repos

# ** repo: asset_v2_repository
class AssetV2Repository(AssetService, MondayApiV2Repository):
    '''
    Concrete AssetService implementation using the Monday.com GraphQL API.
    '''

    # * init
    def __init__(self, monday_api_key: str):
        '''
        Initialize the asset repository.

        :param monday_api_key: The Monday.com API key.
        :type monday_api_key: str
        '''

        # Initialize the parent repository.
        MondayApiV2Repository.__init__(self, monday_api_key)

    # * method: add_file_to_column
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

        # Execute the multipart upload mutation.
        return self.execute_file_upload(
            query=f"""
                mutation ($file: File!, $itemId: ID!, $columnId: String!) {{
                    add_file_to_column (item_id: $itemId, column_id: $columnId, file: $file) {{
                        {ASSET_FIELDS}
                    }}
                }}
            """,
            file=file,
            filename=filename,
            variables={
                'itemId': int(item_id),
                'columnId': column_id,
            },
            start_node=lambda data: data.get('add_file_to_column') or {},
        )

    # * method: add_file_to_update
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

        # Execute the multipart upload mutation.
        return self.execute_file_upload(
            query=f"""
                mutation ($file: File!, $updateId: ID!) {{
                    add_file_to_update (update_id: $updateId, file: $file) {{
                        {ASSET_FIELDS}
                    }}
                }}
            """,
            file=file,
            filename=filename,
            variables={
                'updateId': int(update_id),
            },
            start_node=lambda data: data.get('add_file_to_update') or {},
        )
