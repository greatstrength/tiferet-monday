"""Tiferet Monday Workspace Context"""

# *** imports

# ** core
from typing import Any, Dict, Optional

# ** app
from .settings import MondayContext
from ..domain.workspace import Workspace
from ..events.workspace import UpdateWorkspace, DeleteWorkspace


# *** contexts

# ** context: workspace_context
class WorkspaceContext(MondayContext):
    '''
    Context-as-client for a Monday.com workspace.
    Wraps a Workspace domain object and exposes domain behaviors as methods.
    Each method triggers a domain event via injected services.
    '''

    # * attribute: _workspace
    _workspace: Workspace

    # * init
    def __init__(self, workspace: Workspace, api_key: str, **kwargs):
        '''
        Initialize the workspace context.

        :param workspace: The workspace domain object.
        :type workspace: Workspace
        :param api_key: The Monday.com API key.
        :type api_key: str
        '''

        # Initialize the parent context.
        super().__init__(api_key, **kwargs)

        # Set the workspace domain object.
        self._workspace = workspace

    # * property: id
    @property
    def id(self) -> str:
        '''The workspace ID.'''
        return self._workspace.id

    # * property: name
    @property
    def name(self) -> str:
        '''The workspace name.'''
        return self._workspace.name

    # * property: kind
    @property
    def kind(self) -> Optional[str]:
        '''The workspace kind (open / closed / template).'''
        return self._workspace.kind

    # * property: description
    @property
    def description(self) -> Optional[str]:
        '''The workspace description.'''
        return self._workspace.description

    # * property: state
    @property
    def state(self) -> Optional[str]:
        '''The workspace state (active / archived / deleted).'''
        return self._workspace.state

    # * property: created_at
    @property
    def created_at(self) -> Optional[str]:
        '''The workspace creation date.'''
        return self._workspace.created_at

    # * property: is_default_workspace
    @property
    def is_default_workspace(self) -> Optional[bool]:
        '''Whether this is the default workspace of the product or account.'''
        return self._workspace.is_default_workspace

    # * property: workspace
    @property
    def workspace(self) -> Workspace:
        '''The wrapped workspace domain object.'''
        return self._workspace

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
