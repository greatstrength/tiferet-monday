"""Tiferet Monday Workspace Events"""

# *** imports

# ** core
from typing import Any, Dict, List, Optional

# ** app
from .settings import MondayEvent
from ..interfaces.workspace import WorkspaceService
from ..domain.workspace import Workspace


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
        return [Workspace.model_validate(w) for w in data]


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
        return Workspace.model_validate(workspaces[0])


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
        return Workspace.model_validate(data)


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
        return Workspace.model_validate(data)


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
