"""Tiferet Monday Workspace Interfaces"""

# *** imports

# ** core
from abc import abstractmethod
from typing import Any, Dict, List, Optional

# ** app
from .settings import MondayService


# *** interfaces

# ** interface: workspace_service
class WorkspaceService(MondayService):
    '''
    Service interface for workspace-related Monday.com API operations.
    '''

    # * method: get_workspaces
    @abstractmethod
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
        Query workspaces, optionally filtered by IDs or kind.

        :param ids: Optional list of workspace IDs.
        :type ids: List[str]
        :param kind: Optional workspace kind filter (open / closed / template).
        :type kind: str
        :param limit: Number of workspaces to retrieve.
        :type limit: int
        :param page: Page number.
        :type page: int
        :param state: Optional workspace state filter (all / active / archived / deleted).
        :type state: str
        :param order_by: Optional ordering (created_at).
        :type order_by: str
        :param membership_kind: Optional membership kind filter (all / member).
        :type membership_kind: str
        :param query_params: Optional WorkspacesQueryInput filter, e.g. {'account_product_kind': 'core'}.
        :type query_params: Dict[str, Any]
        :return: List of workspace data dicts.
        :rtype: List[dict]
        '''
        raise NotImplementedError()

    # * method: create_workspace
    @abstractmethod
    def create_workspace(self, name: str, kind: str = 'open', description: str = None, account_product_id: str = None) -> dict:
        '''
        Create a new workspace.

        :param name: The workspace name.
        :type name: str
        :param kind: The workspace kind (open / closed / template).
        :type kind: str
        :param description: Optional workspace description.
        :type description: str
        :param account_product_id: Optional account product ID.
        :type account_product_id: str
        :return: The created workspace data.
        :rtype: dict
        '''
        raise NotImplementedError()

    # * method: update_workspace
    @abstractmethod
    def update_workspace(self, workspace_id: str, attributes: Dict[str, Any]) -> dict:
        '''
        Update an existing workspace.

        :param workspace_id: The workspace ID.
        :type workspace_id: str
        :param attributes: The UpdateWorkspaceAttributesInput attributes (name / description / kind / account_product_id).
        :type attributes: Dict[str, Any]
        :return: The updated workspace data.
        :rtype: dict
        '''
        raise NotImplementedError()

    # * method: delete_workspace
    @abstractmethod
    def delete_workspace(self, workspace_id: str) -> dict:
        '''
        Delete a workspace.

        :param workspace_id: The workspace ID.
        :type workspace_id: str
        :return: The deleted workspace data.
        :rtype: dict
        '''
        raise NotImplementedError()
