"""Tiferet Monday Workspace Repos"""

# *** imports

# ** core
from typing import Any, Dict, List, Optional

# ** app
from .settings import MondayApiV2Repository
from ..interfaces.workspace import WorkspaceService


# *** constants

# ** constant: workspace_fields
WORKSPACE_FIELDS = """
    id
    name
    kind
    description
    state
    created_at
    is_default_workspace
"""

# ** constant: folder_fields
FOLDER_FIELDS = """
    id
    name
    color
    custom_icon
    font_weight
    created_at
    owner_id
    workspace { id name kind }
    parent { id name }
    sub_folders { id name }
    children { id name }
"""


# *** repos

# ** repo: workspace_v2_repository
class WorkspaceV2Repository(WorkspaceService, MondayApiV2Repository):
    '''
    Concrete WorkspaceService implementation using the Monday.com GraphQL API.
    '''

    # * init
    def __init__(self, monday_api_key: str):
        MondayApiV2Repository.__init__(self, monday_api_key)

    # * method: get_workspaces
    def get_workspaces(self,
                       ids: List[str] = None,
                       kind: str = None,
                       limit: int = 25,
                       page: int = 1,
                       state: str = None,
                       order_by: str = None,
                       membership_kind: str = None,
                       query_params: Dict[str, Any] = None) -> List[dict]:
        '''
        Query workspaces from the Monday.com API.
        '''

        # Build variables and dynamic params.
        variables = {'limit': limit, 'page': page}
        params = ['$limit: Int!', '$page: Int!']
        args = ['limit: $limit', 'page: $page']

        if ids:
            variables['ids'] = [int(i) for i in ids]
            params.append('$ids: [ID!]')
            args.append('ids: $ids')

        if kind:
            variables['kind'] = kind
            params.append('$kind: WorkspaceKind')
            args.append('kind: $kind')

        # Include optional filters only when set.
        if state:
            variables['state'] = state
            params.append('$state: State')
            args.append('state: $state')

        if order_by:
            variables['order_by'] = order_by
            params.append('$orderBy: WorkspacesOrderBy')
            args.append('order_by: $orderBy')

        if membership_kind:
            variables['membership_kind'] = membership_kind
            params.append('$membershipKind: WorkspaceMembershipKind')
            args.append('membership_kind: $membershipKind')

        if query_params:
            variables['query_params'] = query_params
            params.append('$queryParams: WorkspacesQueryInput')
            args.append('query_params: $queryParams')

        params_str = ', '.join(params)
        args_str = ', '.join(args)

        return self.execute_query(
            query=f"""
                query ({params_str}) {{
                    workspaces ({args_str}) {{
                        {WORKSPACE_FIELDS}
                    }}
                }}
            """,
            variables=variables,
            start_node=lambda data: [w for w in (data.get('workspaces') or []) if w],
        )

    # * method: create_workspace
    def create_workspace(self, name: str, kind: str = 'open', description: str = None, account_product_id: str = None) -> dict:
        '''
        Create a new workspace.
        '''

        variables = {'name': name, 'kind': kind}
        params = ['$name: String!', '$kind: WorkspaceKind!']
        args = ['name: $name', 'kind: $kind']
        if description:
            variables['description'] = description
            params.append('$description: String')
            args.append('description: $description')

        # Include the account product only when set.
        if account_product_id is not None:
            variables['accountProductId'] = int(account_product_id)
            params.append('$accountProductId: ID')
            args.append('account_product_id: $accountProductId')

        params_str = ', '.join(params)
        args_str = ', '.join(args)

        return self.execute_query(
            query=f"""
                mutation ({params_str}) {{
                    create_workspace ({args_str}) {{
                        {WORKSPACE_FIELDS}
                    }}
                }}
            """,
            variables=variables,
            start_node=lambda data: data.get('create_workspace', {}),
        )

    # * method: update_workspace
    def update_workspace(self, workspace_id: str, attributes: Dict[str, Any]) -> dict:
        '''
        Update an existing workspace.
        '''

        return self.execute_query(
            query=f"""
                mutation ($id: ID, $attributes: UpdateWorkspaceAttributesInput!) {{
                    update_workspace (id: $id, attributes: $attributes) {{
                        {WORKSPACE_FIELDS}
                    }}
                }}
            """,
            variables={'id': int(workspace_id), 'attributes': attributes},
            start_node=lambda data: data.get('update_workspace') or {},
        )

    # * method: delete_workspace
    def delete_workspace(self, workspace_id: str) -> dict:
        '''
        Delete a workspace.
        '''

        return self.execute_query(
            query="""
                mutation ($workspaceId: ID!) {
                    delete_workspace (workspace_id: $workspaceId) { id }
                }
            """,
            variables={'workspaceId': int(workspace_id)},
            start_node=lambda data: data.get('delete_workspace', {}),
        )

    # * method: get_folders
    def get_folders(self,
                    workspace_ids: Optional[List[str]] = None,
                    ids: Optional[List[str]] = None,
                    limit: int = 25,
                    page: int = 1) -> List[dict]:
        '''
        Query folders from the Monday.com API.
        '''

        # Build variables and dynamic params.
        variables = {'limit': limit, 'page': page}
        params = ['$limit: Int!', '$page: Int!']
        args = ['limit: $limit', 'page: $page']

        # Include optional filters only when provided.
        if ids is not None:
            variables['ids'] = [int(i) for i in ids]
            params.append('$ids: [ID!]')
            args.append('ids: $ids')

        if workspace_ids is not None:
            variables['workspaceIds'] = [int(i) for i in workspace_ids]
            params.append('$workspaceIds: [ID]')
            args.append('workspace_ids: $workspaceIds')

        params_str = ', '.join(params)
        args_str = ', '.join(args)

        return self.execute_query(
            query=f"""
                query ({params_str}) {{
                    folders ({args_str}) {{
                        {FOLDER_FIELDS}
                    }}
                }}
            """,
            variables=variables,
            start_node=lambda data: [f for f in (data.get('folders') or []) if f],
        )

    # * method: create_folder
    def create_folder(self,
                      name: str,
                      workspace_id: Optional[str] = None,
                      color: Optional[str] = None,
                      parent_folder_id: Optional[str] = None,
                      custom_icon: Optional[str] = None,
                      font_weight: Optional[str] = None) -> dict:
        '''
        Create a folder in a workspace.
        '''

        # Build variables, omitting unset optional arguments.
        variables = {'name': name}
        params = ['$name: String!']
        args = ['name: $name']

        if workspace_id is not None:
            variables['workspaceId'] = int(workspace_id)
            params.append('$workspaceId: ID')
            args.append('workspace_id: $workspaceId')

        if color is not None:
            variables['color'] = color
            params.append('$color: FolderColor')
            args.append('color: $color')

        if parent_folder_id is not None:
            variables['parentFolderId'] = int(parent_folder_id)
            params.append('$parentFolderId: ID')
            args.append('parent_folder_id: $parentFolderId')

        if custom_icon is not None:
            variables['customIcon'] = custom_icon
            params.append('$customIcon: FolderCustomIcon')
            args.append('custom_icon: $customIcon')

        if font_weight is not None:
            variables['fontWeight'] = font_weight
            params.append('$fontWeight: FolderFontWeight')
            args.append('font_weight: $fontWeight')

        params_str = ', '.join(params)
        args_str = ', '.join(args)

        return self.execute_query(
            query=f"""
                mutation ({params_str}) {{
                    create_folder ({args_str}) {{
                        {FOLDER_FIELDS}
                    }}
                }}
            """,
            variables=variables,
            start_node=lambda data: data.get('create_folder') or {},
        )

    # * method: update_folder
    def update_folder(self,
                      folder_id: str,
                      name: Optional[str] = None,
                      color: Optional[str] = None,
                      parent_folder_id: Optional[str] = None,
                      workspace_id: Optional[str] = None,
                      custom_icon: Optional[str] = None,
                      font_weight: Optional[str] = None,
                      position: Optional[Dict[str, Any]] = None,
                      account_product_id: Optional[str] = None) -> dict:
        '''
        Update a folder.
        '''

        # Build variables, omitting unset optional arguments.
        variables = {'folderId': int(folder_id)}
        params = ['$folderId: ID!']
        args = ['folder_id: $folderId']

        if name is not None:
            variables['name'] = name
            params.append('$name: String')
            args.append('name: $name')

        if color is not None:
            variables['color'] = color
            params.append('$color: FolderColor')
            args.append('color: $color')

        if parent_folder_id is not None:
            variables['parentFolderId'] = int(parent_folder_id)
            params.append('$parentFolderId: ID')
            args.append('parent_folder_id: $parentFolderId')

        if workspace_id is not None:
            variables['workspaceId'] = int(workspace_id)
            params.append('$workspaceId: ID')
            args.append('workspace_id: $workspaceId')

        if custom_icon is not None:
            variables['customIcon'] = custom_icon
            params.append('$customIcon: FolderCustomIcon')
            args.append('custom_icon: $customIcon')

        if font_weight is not None:
            variables['fontWeight'] = font_weight
            params.append('$fontWeight: FolderFontWeight')
            args.append('font_weight: $fontWeight')

        if position is not None:
            variables['position'] = position
            params.append('$position: DynamicPosition')
            args.append('position: $position')

        if account_product_id is not None:
            variables['accountProductId'] = int(account_product_id)
            params.append('$accountProductId: ID')
            args.append('account_product_id: $accountProductId')

        params_str = ', '.join(params)
        args_str = ', '.join(args)

        return self.execute_query(
            query=f"""
                mutation ({params_str}) {{
                    update_folder ({args_str}) {{
                        {FOLDER_FIELDS}
                    }}
                }}
            """,
            variables=variables,
            start_node=lambda data: data.get('update_folder') or {},
        )

    # * method: delete_folder
    def delete_folder(self, folder_id: str) -> dict:
        '''
        Delete a folder.
        '''

        return self.execute_query(
            query=f"""
                mutation ($folderId: ID!) {{
                    delete_folder (folder_id: $folderId) {{
                        {FOLDER_FIELDS}
                    }}
                }}
            """,
            variables={'folderId': int(folder_id)},
            start_node=lambda data: data.get('delete_folder') or {},
        )
