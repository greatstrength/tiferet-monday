"""Tiferet Monday Workspace Context"""

# *** imports

# ** core
from typing import Any, Dict, List, Optional

# ** app
from .core import MondayContext
from ..domain.workspace import Workspace, Folder
from ..events.workspace import UpdateWorkspace, DeleteWorkspace, QueryFolders, CreateFolder, UpdateFolder, DeleteFolder


# *** contexts

# ** context: workspace_context
class WorkspaceContext(MondayContext):
    '''
    Context-as-client for a Monday.com workspace.
    Wraps a Workspace domain object and exposes domain behaviors as methods.
    Each method triggers a domain event via injected services.
    '''

    # * attribute: domain_type
    domain_type = Workspace

    # * attribute: domain
    domain: Workspace

    # * init
    def __init__(self, workspace: Workspace = None, api_key: str = None, **kwargs):
        '''
        Initialize the workspace context.

        :param workspace: The workspace domain object. Omit it only when from_domain binds the object.
        :type workspace: Workspace
        :param api_key: The Monday.com API key. Required.
        :type api_key: str
        '''

        # Initialize the parent context.
        super().__init__(api_key, **kwargs)

        # Bind the workspace domain object.
        self.domain = workspace

    # * property: id
    @property
    def id(self) -> str:
        '''The workspace ID.'''
        return self.domain.id

    # * property: name
    @property
    def name(self) -> str:
        '''The workspace name.'''
        return self.domain.name

    # * property: kind
    @property
    def kind(self) -> Optional[str]:
        '''The workspace kind (open / closed / template).'''
        return self.domain.kind

    # * property: description
    @property
    def description(self) -> Optional[str]:
        '''The workspace description.'''
        return self.domain.description

    # * property: state
    @property
    def state(self) -> Optional[str]:
        '''The workspace state (active / archived / deleted).'''
        return self.domain.state

    # * property: created_at
    @property
    def created_at(self) -> Optional[str]:
        '''The workspace creation date.'''
        return self.domain.created_at

    # * property: is_default_workspace
    @property
    def is_default_workspace(self) -> Optional[bool]:
        '''Whether this is the default workspace of the product or account.'''
        return self.domain.is_default_workspace

    # * property: workspace
    @property
    def workspace(self) -> Workspace:
        '''The wrapped workspace domain object.'''
        return self.domain

    # * method: _wrap_workspace
    def _wrap_workspace(self, workspace: Workspace) -> 'WorkspaceContext':
        '''
        Wrap a workspace domain object in a workspace context bound to the same services.

        :param workspace: The workspace domain object.
        :type workspace: Workspace
        :return: The workspace context.
        :rtype: WorkspaceContext
        '''

        # Return a workspace context bound to the same services.
        return WorkspaceContext(
            workspace=workspace,
            api_key=self._api_key,
            workspace_service=self._workspace_service,
        )

    # * method: update
    def update(self, attributes: Dict[str, Any]) -> 'WorkspaceContext':
        '''
        Update attributes on this workspace.

        :param attributes: The UpdateWorkspaceAttributesInput attributes (name / description / kind / account_product_id).
        :type attributes: Dict[str, Any]
        :return: The updated workspace context.
        :rtype: WorkspaceContext
        '''

        # Execute the update workspace event.
        event = UpdateWorkspace(workspace_service=self._workspace_service)
        workspace = event.execute(workspace_id=self.id, attributes=attributes)

        # Return the updated workspace context.
        return self._wrap_workspace(workspace)

    # * method: delete
    def delete(self) -> 'WorkspaceContext':
        '''
        Delete this workspace.

        :return: This workspace context (the delete payload only confirms the ID).
        :rtype: WorkspaceContext
        '''

        # Execute the delete workspace event.
        event = DeleteWorkspace(workspace_service=self._workspace_service)
        event.execute(workspace_id=self.id)

        # Return this workspace context.
        return self


    # * method: get_folders
    def get_folders(self, ids: List[str] = None, limit: int = 25, page: int = 1) -> List[Folder]:
        '''
        Query the folders in this workspace.

        :param ids: Optional list of folder IDs.
        :type ids: List[str]
        :param limit: Number of folders to retrieve.
        :type limit: int
        :param page: Page number.
        :type page: int
        :return: List of folders in this workspace.
        :rtype: List[Folder]
        '''

        # Execute the query folders event scoped to this workspace.
        event = QueryFolders(workspace_service=self._workspace_service)
        return event.execute(workspace_ids=[self.id], ids=ids, limit=limit, page=page)

    # * method: create_folder
    def create_folder(self,
                      name: str,
                      color: str = None,
                      parent_folder_id: str = None,
                      custom_icon: str = None,
                      font_weight: str = None) -> Folder:
        '''
        Create a folder in this workspace.

        :param name: The folder name.
        :type name: str
        :param color: Optional folder color (FolderColor).
        :type color: str
        :param parent_folder_id: Optional parent folder ID.
        :type parent_folder_id: str
        :param custom_icon: Optional folder custom icon (FolderCustomIcon).
        :type custom_icon: str
        :param font_weight: Optional folder font weight (FolderFontWeight).
        :type font_weight: str
        :return: The created folder.
        :rtype: Folder
        '''

        # Execute the create folder event in this workspace.
        event = CreateFolder(workspace_service=self._workspace_service)
        return event.execute(
            name=name,
            workspace_id=self.id,
            color=color,
            parent_folder_id=parent_folder_id,
            custom_icon=custom_icon,
            font_weight=font_weight,
        )

    # * method: update_folder
    def update_folder(self,
                      folder_id: str,
                      name: str = None,
                      color: str = None,
                      parent_folder_id: str = None,
                      workspace_id: str = None,
                      custom_icon: str = None,
                      font_weight: str = None,
                      position: Dict[str, Any] = None,
                      account_product_id: str = None) -> Folder:
        '''
        Update a folder.

        :param folder_id: The folder ID.
        :type folder_id: str
        :param name: Optional folder name.
        :type name: str
        :param color: Optional folder color (FolderColor).
        :type color: str
        :param parent_folder_id: Optional parent folder ID.
        :type parent_folder_id: str
        :param workspace_id: Optional destination workspace ID.
        :type workspace_id: str
        :param custom_icon: Optional folder custom icon (FolderCustomIcon).
        :type custom_icon: str
        :param font_weight: Optional folder font weight (FolderFontWeight).
        :type font_weight: str
        :param position: Optional DynamicPosition, e.g. {'object_id': '123', 'object_type': 'Folder', 'is_after': True}.
        :type position: Dict[str, Any]
        :param account_product_id: Optional target account product ID.
        :type account_product_id: str
        :return: The updated folder.
        :rtype: Folder
        '''

        # Execute the update folder event.
        event = UpdateFolder(workspace_service=self._workspace_service)
        return event.execute(
            folder_id=folder_id,
            name=name,
            color=color,
            parent_folder_id=parent_folder_id,
            workspace_id=workspace_id,
            custom_icon=custom_icon,
            font_weight=font_weight,
            position=position,
            account_product_id=account_product_id,
        )

    # * method: delete_folder
    def delete_folder(self, folder_id: str) -> Folder:
        '''
        Delete a folder.

        :param folder_id: The folder ID.
        :type folder_id: str
        :return: The deleted folder.
        :rtype: Folder
        '''

        # Execute the delete folder event.
        event = DeleteFolder(workspace_service=self._workspace_service)
        return event.execute(folder_id=folder_id)
