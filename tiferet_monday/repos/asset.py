"""Tiferet Monday Asset Repos"""

# *** imports

# ** core
from typing import Any, BinaryIO, List, Optional, Union

# ** app
from .settings import MondayApiV2Repository
from ..interfaces.asset import AssetService
from ..domain.asset import FileInput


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


# *** helpers

# ** helper: serialize_file_input
def serialize_file_input(entry: Any) -> dict:
    '''
    Serialize a file entry to the Monday.com FileInput shape.
    Accepts a FileInput domain object or a dict using snake_case or Monday.com camelCase keys.

    :param entry: The file entry.
    :type entry: Any
    :return: The FileInput dict using Monday.com field names.
    :rtype: dict
    '''

    # Serialize a FileInput domain object.
    if isinstance(entry, FileInput):
        return entry.to_api()

    # Normalize dict keys to the Monday.com FileInput field names.
    key_map = {
        'name': 'name',
        'file_type': 'fileType',
        'fileType': 'fileType',
        'asset_id': 'assetId',
        'assetId': 'assetId',
        'link_to_file': 'linkToFile',
        'linkToFile': 'linkToFile',
        'object_id': 'objectId',
        'objectId': 'objectId',
    }
    return {
        key_map.get(key, key): value
        for key, value in dict(entry).items()
        if value is not None
    }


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

    # * method: get_assets
    def get_assets(self, ids: List[str]) -> List[dict]:
        '''
        Retrieve assets by their IDs.

        :param ids: The asset IDs.
        :type ids: List[str]
        :return: List of asset data dicts.
        :rtype: List[dict]
        '''

        # Execute the query.
        return self.execute_query(
            query=f"""
                query ($ids: [ID!]!) {{
                    assets (ids: $ids) {{
                        {ASSET_FIELDS}
                    }}
                }}
            """,
            variables={'ids': [int(asset_id) for asset_id in ids]},
            start_node=lambda data: [asset for asset in (data.get('assets') or []) if asset],
        )

    # * method: get_item_assets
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

        # Build variables.
        variables = {'itemId': int(item_id)}

        # Build dynamic params for optional filters.
        params = '$itemId: ID!'
        args = []
        if assets_source:
            variables['assetsSource'] = assets_source
            params += ', $assetsSource: AssetsSource'
            args.append('assets_source: $assetsSource')
        if column_ids:
            variables['columnIds'] = list(column_ids)
            params += ', $columnIds: [String]'
            args.append('column_ids: $columnIds')
        asset_args = f" ({', '.join(args)})" if args else ''

        # Navigate to the first item's assets, tolerating a missing item.
        def _item_assets(data):
            items = data.get('items') or []
            if not items or not items[0]:
                return []
            return [asset for asset in (items[0].get('assets') or []) if asset]

        # Execute the query.
        return self.execute_query(
            query=f"""
                query ({params}) {{
                    items (ids: [$itemId]) {{
                        assets{asset_args} {{
                            {ASSET_FIELDS}
                        }}
                    }}
                }}
            """,
            variables=variables,
            start_node=_item_assets,
        )

    # * method: get_update_assets
    def get_update_assets(self, update_id: str) -> List[dict]:
        '''
        Retrieve the assets attached to an update.

        :param update_id: The update ID.
        :type update_id: str
        :return: List of asset data dicts.
        :rtype: List[dict]
        '''

        # Navigate to the first update's assets, tolerating a missing update.
        def _update_assets(data):
            updates = data.get('updates') or []
            if not updates or not updates[0]:
                return []
            return [asset for asset in (updates[0].get('assets') or []) if asset]

        # Execute the query.
        return self.execute_query(
            query=f"""
                query ($ids: [ID!]) {{
                    updates (ids: $ids) {{
                        id
                        assets {{
                            {ASSET_FIELDS}
                        }}
                    }}
                }}
            """,
            variables={'ids': [int(update_id)]},
            start_node=_update_assets,
        )

    # * method: update_assets_on_item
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

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($boardId: ID!, $itemId: ID!, $columnId: String!, $files: [FileInput!]!) {
                    update_assets_on_item (board_id: $boardId, item_id: $itemId, column_id: $columnId, files: $files) {
                        id
                        name
                        state
                        board {
                            id
                        }
                        group {
                            id
                        }
                    }
                }
            """,
            variables={
                'boardId': int(board_id),
                'itemId': int(item_id),
                'columnId': column_id,
                'files': [serialize_file_input(entry) for entry in files],
            },
            start_node=lambda data: data.get('update_assets_on_item') or {},
        )
