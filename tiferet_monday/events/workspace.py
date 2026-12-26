"""Tiferet Monday Workspace Events"""

# *** imports

# ** core
from typing import Any, Dict, List, Optional

# ** app
from .core import MondayEvent
from ..interfaces.workspace import WorkspaceService
from ..domain.workspace import Workspace, Folder
from ..mappers.workspace import FolderMondayObject, WorkspaceMondayObject


# *** events

# ** event: get_workspaces
class GetWorkspaces(MondayEvent):
    '''
    Event to retrieve workspaces from Monday.com.
    '''

    # * attribute: workspace_service
    workspace_service: WorkspaceService

    # * init
    def __init__(self, workspace_service: WorkspaceService):
        self.workspace_service = workspace_service

    # * method: execute
    def execute(self,
                ids: List[str] = None,
                kind: str = None,
                limit: int = 25,
                page: int = 1,
                state: str = None,
                order_by: str = None,
                membership_kind: str = None,
                query_params: Dict[str, Any] = None,
                **kwargs) -> List[Workspace]:
        '''
        Retrieve workspaces.

        :param ids: Optional list of workspace IDs.
        :type ids: List[str]
        :param kind: Optional workspace kind filter.
        :type kind: str
        :param limit: Number of workspaces.
        :type limit: int
        :param page: Page number.
        :type page: int
        :param state: Optional workspace state filter (all / active / archived / deleted).
        :type state: str
        :param order_by: Optional ordering (created_at).
        :type order_by: str
        :param membership_kind: Optional membership kind filter (all / member).
        :type membership_kind: str
        :param query_params: Optional WorkspacesQueryInput filter.
        :type query_params: Dict[str, Any]
        :return: List of Workspace domain objects.
        :rtype: List[Workspace]
        '''

        # Query workspaces from the service.
        data = self.workspace_service.get_workspaces(
            ids=ids,
            kind=kind,
            limit=limit,
            page=page,
            state=state,
            order_by=order_by,
            membership_kind=membership_kind,
            query_params=query_params,
        )

        # Return workspace domain objects.
        return [WorkspaceMondayObject.model_validate(w).map() for w in data]


# ** event: get_workspace
class GetWorkspace(MondayEvent):
    '''
    Event to retrieve a workspace by ID.
    '''

    # * attribute: workspace_service
    workspace_service: WorkspaceService

    # * init
    def __init__(self, workspace_service: WorkspaceService):
        '''
        Initialize the GetWorkspace event.

        :param workspace_service: The workspace service.
        :type workspace_service: WorkspaceService
        '''

        # Set the workspace service dependency.
        self.workspace_service = workspace_service

    # * method: execute
    def execute(self, workspace_id: str, **kwargs) -> Optional[Workspace]:
        '''
        Retrieve a workspace by its ID.

        :param workspace_id: The workspace ID.
        :type workspace_id: str
        :return: The workspace, or None.
        :rtype: Optional[Workspace]
        '''

        # Query the workspace from the service across all states.
        workspaces = self.workspace_service.get_workspaces(ids=[workspace_id], limit=1, state='all')

        # Return None if not found.
        if not workspaces:
            return None

        # Return the workspace domain object.
        return WorkspaceMondayObject.model_validate(workspaces[0]).map()


# ** event: create_workspace
class CreateWorkspace(MondayEvent):
    '''
    Event to create a new workspace.
    '''

    # * attribute: workspace_service
    workspace_service: WorkspaceService

    # * init
    def __init__(self, workspace_service: WorkspaceService):
        self.workspace_service = workspace_service

    # * method: execute
    def execute(self, name: str, kind: str = 'open', description: str = None, account_product_id: str = None, **kwargs) -> Workspace:
        '''
        Create a new workspace.

        :param name: The workspace name.
        :type name: str
        :param kind: The workspace kind.
        :type kind: str
        :param description: Optional description.
        :type description: str
        :param account_product_id: Optional account product ID.
        :type account_product_id: str
        :return: The created Workspace domain object.
        :rtype: Workspace
        '''

        # Create the workspace via the service.
        data = self.workspace_service.create_workspace(
            name=name,
            kind=kind,
            description=description,
            account_product_id=account_product_id,
        )

        # Return the workspace domain object.
        return WorkspaceMondayObject.model_validate(data).map()


# ** event: update_workspace
class UpdateWorkspace(MondayEvent):
    '''
    Event to update an existing workspace.
    '''

    # * attribute: workspace_service
    workspace_service: WorkspaceService

    # * init
    def __init__(self, workspace_service: WorkspaceService):
        '''
        Initialize the UpdateWorkspace event.

        :param workspace_service: The workspace service.
        :type workspace_service: WorkspaceService
        '''

        # Set the workspace service dependency.
        self.workspace_service = workspace_service

    # * method: execute
    def execute(self, workspace_id: str, attributes: Dict[str, Any], **kwargs) -> Workspace:
        '''
        Update an existing workspace.

        :param workspace_id: The workspace ID.
        :type workspace_id: str
        :param attributes: The UpdateWorkspaceAttributesInput attributes (name / description / kind / account_product_id).
        :type attributes: Dict[str, Any]
        :return: The updated Workspace domain object.
        :rtype: Workspace
        '''

        # Update the workspace via the service.
        data = self.workspace_service.update_workspace(workspace_id=workspace_id, attributes=attributes)

        # Return the workspace domain object.
        return WorkspaceMondayObject.model_validate(data).map()


# ** event: delete_workspace
class DeleteWorkspace(MondayEvent):
    '''
    Event to delete a workspace.
    '''

    # * attribute: workspace_service
    workspace_service: WorkspaceService

    # * init
    def __init__(self, workspace_service: WorkspaceService):
        self.workspace_service = workspace_service

    # * method: execute
    def execute(self, workspace_id: str, **kwargs) -> dict:
        '''
        Delete a workspace.

        :param workspace_id: The workspace ID.
        :type workspace_id: str
        :return: The deleted workspace data.
        :rtype: dict
        '''

        # Delete the workspace via the service.
        return self.workspace_service.delete_workspace(workspace_id=workspace_id)


# ** event: query_folders
class QueryFolders(MondayEvent):
    '''
    Event to query folders from Monday.com.
    '''

    # * attribute: workspace_service
    workspace_service: WorkspaceService

    # * init
    def __init__(self, workspace_service: WorkspaceService):
        '''
        Initialize the QueryFolders event.

        :param workspace_service: The workspace service.
        :type workspace_service: WorkspaceService
        '''

        # Set the workspace service dependency.
        self.workspace_service = workspace_service

    # * method: execute
    def execute(self,
                workspace_ids: Optional[List[str]] = None,
                ids: Optional[List[str]] = None,
                limit: int = 25,
                page: int = 1,
                **kwargs) -> List[Folder]:
        '''
        Query folders, optionally filtered by workspace IDs or folder IDs.

        :param workspace_ids: Optional list of workspace IDs.
        :type workspace_ids: Optional[List[str]]
        :param ids: Optional list of folder IDs.
        :type ids: Optional[List[str]]
        :param limit: Number of folders to retrieve.
        :type limit: int
        :param page: Page number.
        :type page: int
        :return: List of Folder domain objects.
        :rtype: List[Folder]
        '''

        # Query folders from the service.
        data = self.workspace_service.get_folders(
            workspace_ids=workspace_ids,
            ids=ids,
            limit=limit,
            page=page,
        )

        # Return folder domain objects.
        return [FolderMondayObject.model_validate(f).map() for f in data]


# ** event: create_folder
class CreateFolder(MondayEvent):
    '''
    Event to create a folder in a workspace.
    '''

    # * attribute: workspace_service
    workspace_service: WorkspaceService

    # * init
    def __init__(self, workspace_service: WorkspaceService):
        '''
        Initialize the CreateFolder event.

        :param workspace_service: The workspace service.
        :type workspace_service: WorkspaceService
        '''

        # Set the workspace service dependency.
        self.workspace_service = workspace_service

    # * method: execute
    def execute(self,
                name: str,
                workspace_id: Optional[str] = None,
                color: Optional[str] = None,
                parent_folder_id: Optional[str] = None,
                custom_icon: Optional[str] = None,
                font_weight: Optional[str] = None,
                **kwargs) -> Folder:
        '''
        Create a folder in a workspace.

        :param name: The folder name.
        :type name: str
        :param workspace_id: Optional workspace ID.
        :type workspace_id: Optional[str]
        :param color: Optional folder color (FolderColor).
        :type color: Optional[str]
        :param parent_folder_id: Optional parent folder ID.
        :type parent_folder_id: Optional[str]
        :param custom_icon: Optional folder custom icon (FolderCustomIcon).
        :type custom_icon: Optional[str]
        :param font_weight: Optional folder font weight (FolderFontWeight).
        :type font_weight: Optional[str]
        :return: The created Folder domain object.
        :rtype: Folder
        '''

        # Create the folder via the service.
        data = self.workspace_service.create_folder(
            name=name,
            workspace_id=workspace_id,
            color=color,
            parent_folder_id=parent_folder_id,
            custom_icon=custom_icon,
            font_weight=font_weight,
        )

        # Return the folder domain object.
        return FolderMondayObject.model_validate(data).map()


# ** event: update_folder
class UpdateFolder(MondayEvent):
    '''
    Event to update a folder.
    '''

    # * attribute: workspace_service
    workspace_service: WorkspaceService

    # * init
    def __init__(self, workspace_service: WorkspaceService):
        '''
        Initialize the UpdateFolder event.

        :param workspace_service: The workspace service.
        :type workspace_service: WorkspaceService
        '''

        # Set the workspace service dependency.
        self.workspace_service = workspace_service

    # * method: execute
    def execute(self,
                folder_id: str,
                name: Optional[str] = None,
                color: Optional[str] = None,
                parent_folder_id: Optional[str] = None,
                workspace_id: Optional[str] = None,
                custom_icon: Optional[str] = None,
                font_weight: Optional[str] = None,
                position: Optional[Dict[str, Any]] = None,
                account_product_id: Optional[str] = None,
                **kwargs) -> Folder:
        '''
        Update a folder.

        :param folder_id: The folder ID.
        :type folder_id: str
        :param name: Optional folder name.
        :type name: Optional[str]
        :param color: Optional folder color (FolderColor).
        :type color: Optional[str]
        :param parent_folder_id: Optional parent folder ID.
        :type parent_folder_id: Optional[str]
        :param workspace_id: Optional workspace ID.
        :type workspace_id: Optional[str]
        :param custom_icon: Optional folder custom icon (FolderCustomIcon).
        :type custom_icon: Optional[str]
        :param font_weight: Optional folder font weight (FolderFontWeight).
        :type font_weight: Optional[str]
        :param position: Optional DynamicPosition input.
        :type position: Optional[Dict[str, Any]]
        :param account_product_id: Optional target account product ID.
        :type account_product_id: Optional[str]
        :return: The updated Folder domain object.
        :rtype: Folder
        '''

        # Update the folder via the service.
        data = self.workspace_service.update_folder(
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

        # Return the folder domain object.
        return FolderMondayObject.model_validate(data).map()


# ** event: delete_folder
class DeleteFolder(MondayEvent):
    '''
    Event to delete a folder.
    '''

    # * attribute: workspace_service
    workspace_service: WorkspaceService

    # * init
    def __init__(self, workspace_service: WorkspaceService):
        '''
        Initialize the DeleteFolder event.

        :param workspace_service: The workspace service.
        :type workspace_service: WorkspaceService
        '''

        # Set the workspace service dependency.
        self.workspace_service = workspace_service

    # * method: execute
    def execute(self, folder_id: str, **kwargs) -> Folder:
        '''
        Delete a folder.

        :param folder_id: The folder ID.
        :type folder_id: str
        :return: The deleted Folder domain object.
        :rtype: Folder
        '''

        # Delete the folder via the service.
        data = self.workspace_service.delete_folder(folder_id=folder_id)

        # Return the folder domain object.
        return FolderMondayObject.model_validate(data).map()
