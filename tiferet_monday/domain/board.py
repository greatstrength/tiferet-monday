"""Tiferet Monday Board Domain Objects"""

# *** imports

# ** core
from typing import Any, List, Optional

# ** infra
from pydantic import AliasChoices, Field

# ** app
from .settings import MondayDomainObject
from .item import ItemDependency


# *** models

# ** model: column
class Column(MondayDomainObject):
    '''
    Represents a column in a Monday.com board.
    '''

    # * attribute: id
    id: str = Field(
        ...,
        description='The unique identifier of the column.'
    )

    # * attribute: name
    name: str = Field(
        ...,
        validation_alias=AliasChoices('name', 'title'),
        description='The title of the column.'
    )

    # * attribute: type
    type: str = Field(
        ...,
        description='The type of the column.'
    )

    # * attribute: description
    description: Optional[str] = Field(
        default=None,
        description='A description of the column.'
    )

    # * attribute: settings_str
    settings_str: Optional[str] = Field(
        default=None,
        description='A JSON string representing the settings of the column.'
    )

    # * attribute: settings
    settings: Optional[Any] = Field(
        default=None,
        description='The settings of the column as a JSON object.'
    )

    # * attribute: revision
    revision: Optional[str] = Field(
        default=None,
        description='The revision of the column, used for optimistic concurrency control.'
    )


# ** model: group
class Group(MondayDomainObject):
    '''
    Represents a group in a Monday.com board.
    '''

    # * attribute: id
    id: str = Field(
        ...,
        description='The unique identifier of the group.'
    )

    # * attribute: name
    name: str = Field(
        ...,
        validation_alias=AliasChoices('name', 'title'),
        description='The title of the group.'
    )

    # * attribute: position
    position: Optional[str] = Field(
        default=None,
        description='The position of the group in the board.'
    )

    # * attribute: color
    color: Optional[str] = Field(
        default=None,
        description='The color of the group.'
    )


# ** model: board
class Board(MondayDomainObject):
    '''
    Represents a board in Monday.com.
    '''

    # * attribute: id
    id: str = Field(
        ...,
        description='The unique identifier of the board.'
    )

    # * attribute: name
    name: str = Field(
        ...,
        description='The name of the board.'
    )

    # * attribute: description
    description: Optional[str] = Field(
        default=None,
        description='The description of the board.'
    )

    # * attribute: board_kind
    board_kind: Optional[str] = Field(
        default=None,
        description='The kind of the board (public / private / share).'
    )

    # * attribute: state
    state: Optional[str] = Field(
        default=None,
        description='The state of the board (active / archived / deleted).'
    )

    # * attribute: workspace_id
    workspace_id: Optional[str] = Field(
        default=None,
        description='The workspace unique identifier.'
    )

    # * attribute: permissions
    permissions: Optional[str] = Field(
        default=None,
        description='The board permissions.'
    )

    # * attribute: updated_at
    updated_at: Optional[str] = Field(
        default=None,
        description='The last time the board was updated (ISO8601).'
    )


# ** model: required_columns
class RequiredColumns(MondayDomainObject):
    '''
    Represents the required columns configured on a Monday.com board.
    '''

    # * attribute: required_column_ids
    required_column_ids: List[str] = Field(
        default_factory=list,
        description='The IDs of the columns required on the board.'
    )


# ** model: board_dependencies
class BoardDependencies(MondayDomainObject):
    '''
    Represents a paginated list of items with their dependency predecessor edges for a board.
    '''

    # * attribute: items
    items: List[ItemDependency] = Field(
        default_factory=list,
        description='The items with their predecessor edges for the current page.'
    )

    # * attribute: total_count
    total_count: Optional[int] = Field(
        default=None,
        description='The total number of items across all pages.'
    )


# ** model: dependency_column_config
class DependencyColumnConfig(MondayDomainObject):
    '''
    Represents a configuration record for a dependency column.
    '''

    # * attribute: id
    id: Optional[str] = Field(
        default=None,
        description='The ID of the configuration record.'
    )

    # * attribute: account_id
    account_id: Optional[str] = Field(
        default=None,
        description='The account ID.'
    )

    # * attribute: board_id
    board_id: Optional[str] = Field(
        default=None,
        description='The board ID.'
    )

    # * attribute: data
    data: Optional[Any] = Field(
        default=None,
        description='The configuration data containing mode and is_new_dependency.'
    )

    # * attribute: created_at
    created_at: Optional[str] = Field(
        default=None,
        description='The creation timestamp.'
    )

    # * attribute: updated_at
    updated_at: Optional[str] = Field(
        default=None,
        description='The last update timestamp.'
    )

    # * attribute: config_type
    config_type: Optional[str] = Field(
        default=None,
        description='The type of configuration (always dependency).'
    )


# ** model: dependency_column_config_result
class DependencyColumnConfigResult(MondayDomainObject):
    '''
    Represents the dependency column configurations for a board.
    '''

    # * attribute: board_id
    board_id: Optional[str] = Field(
        default=None,
        description='The ID of the board.'
    )

    # * attribute: dependency_columns
    dependency_columns: List[DependencyColumnConfig] = Field(
        default_factory=list,
        description='The dependency column configurations.'
    )


# ** model: board_automation
class BoardAutomation(MondayDomainObject):
    '''
    Represents a board automation.
    '''

    # * attribute: id
    id: Optional[str] = Field(
        default=None,
        description='The automation ID.'
    )

    # * attribute: user_id
    user_id: Optional[str] = Field(
        default=None,
        description='The creator user ID.'
    )

    # * attribute: active
    active: Optional[bool] = Field(
        default=None,
        description='Whether the automation is active.'
    )

    # * attribute: title
    title: Optional[str] = Field(
        default=None,
        description='The automation title.'
    )

    # * attribute: description
    description: Optional[str] = Field(
        default=None,
        description='The automation description.'
    )

    # * attribute: created_at
    created_at: Optional[str] = Field(
        default=None,
        description='The creation timestamp.'
    )

    # * attribute: updated_at
    updated_at: Optional[str] = Field(
        default=None,
        description='The last update timestamp.'
    )

    # * attribute: workflow_host_data
    workflow_host_data: Optional[Any] = Field(
        default=None,
        description='The host data (board ID and type).'
    )

    # * attribute: workflow_blocks
    workflow_blocks: Optional[Any] = Field(
        default=None,
        description='The workflow block definitions.'
    )

    # * attribute: workflow_variables
    workflow_variables: Optional[Any] = Field(
        default=None,
        description='The workflow variable definitions.'
    )

    # * attribute: importance
    importance: Optional[int] = Field(
        default=None,
        description='The automation importance level.'
    )

    # * attribute: notice_message
    notice_message: Optional[str] = Field(
        default=None,
        description='The notice message for the automation.'
    )

    # * attribute: template_reference_id
    template_reference_id: Optional[str] = Field(
        default=None,
        description='The template reference ID if created from a template.'
    )


# ** model: automations_page
class AutomationsPage(MondayDomainObject):
    '''
    Represents a page of automations with a cursor for pagination.
    '''

    # * attribute: cursor
    cursor: Optional[str] = Field(
        default=None,
        description='The opaque cursor for fetching the next page, or None if there are no more results.'
    )

    # * attribute: items
    items: List[BoardAutomation] = Field(
        default_factory=list,
        description='The automations in this page.'
    )

    # * attribute: legacy_automations
    legacy_automations: Optional[Any] = Field(
        default=None,
        description='The read-only automations on the board that were set up in an older way.'
    )


# ** model: board_automation_delete_result
class BoardAutomationDeleteResult(MondayDomainObject):
    '''
    Represents the result of deleting a board automation.
    '''

    # * attribute: is_success
    is_success: Optional[bool] = Field(
        default=None,
        description='Whether the deletion was successful.'
    )


# ** model: export_result
class ExportResult(MondayDomainObject):
    '''
    Represents the result of create_board_export (ExportResult union).
    ExportFile carries download_url and expires_at; ExportAsyncJob carries job_id.
    '''

    # * attribute: typename
    typename: Optional[str] = Field(
        default=None,
        alias='__typename',
        description='The concrete union member type name (ExportFile or ExportAsyncJob).'
    )

    # * attribute: download_url
    download_url: Optional[str] = Field(
        default=None,
        description='The presigned URL to download the exported file (ExportFile).'
    )

    # * attribute: expires_at
    expires_at: Optional[str] = Field(
        default=None,
        description='When download_url stops working, ISO 8601 (ExportFile).'
    )

    # * attribute: job_id
    job_id: Optional[str] = Field(
        default=None,
        description='The opaque export job identifier to pass to export_job_status (ExportAsyncJob).'
    )


# ** model: export_job_status_info
class ExportJobStatusInfo(MondayDomainObject):
    '''
    Represents the status of an async board export job, including the download URL when completed.
    '''

    # * attribute: status
    status: Optional[str] = Field(
        default=None,
        description='The current job status (RUNNING / COMPLETED / FAILED / CANCELLED).'
    )

    # * attribute: download_url
    download_url: Optional[str] = Field(
        default=None,
        description='The presigned download URL, available only when the job completed successfully and the URL has not expired.'
    )

    # * attribute: failure_reason
    failure_reason: Optional[str] = Field(
        default=None,
        description='The structured reason for failure, populated only when the job failed.'
    )

    # * attribute: failure_message
    failure_message: Optional[str] = Field(
        default=None,
        description='The human-readable error detail, populated only when the job failed and the reason exposes safe text.'
    )
