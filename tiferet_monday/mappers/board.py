"""Tiferet Monday Board Mappers"""

# *** imports

# ** core
from typing import List

# ** infra
from pydantic import Field

# ** app
from .core import MondayObject
from .item import ItemDependencyMondayObject
from ..domain.board import (
    Column,
    Group,
    Board,
    RequiredColumns,
    BoardDependencies,
    DependencyColumnConfig,
    DependencyColumnConfigResult,
    BoardAutomation,
    AutomationsPage,
    BoardAutomationDeleteResult,
    ExportResult,
    ExportJobStatusInfo,
)

# *** mappers

# ** mapper: column_monday_object
class ColumnMondayObject(Column, MondayObject):
    '''
    MondayObject for column payloads.
    '''

    pass

# ** mapper: group_monday_object
class GroupMondayObject(Group, MondayObject):
    '''
    MondayObject for group payloads.
    '''

    pass

# ** mapper: board_monday_object
class BoardMondayObject(Board, MondayObject):
    '''
    MondayObject for board payloads.
    '''

    pass

# ** mapper: required_columns_monday_object
class RequiredColumnsMondayObject(RequiredColumns, MondayObject):
    '''
    MondayObject for required columns payloads.
    '''

    pass

# ** mapper: board_dependencies_monday_object
class BoardDependenciesMondayObject(BoardDependencies, MondayObject):
    '''
    MondayObject for board dependencies payloads.
    '''

    # * attribute: items
    items: List[ItemDependencyMondayObject] = Field(
        default_factory=list,
        description='The items with their predecessor edges for the current page.'
    )

# ** mapper: dependency_column_config_monday_object
class DependencyColumnConfigMondayObject(DependencyColumnConfig, MondayObject):
    '''
    MondayObject for dependency column config payloads.
    '''

    pass

# ** mapper: dependency_column_config_result_monday_object
class DependencyColumnConfigResultMondayObject(DependencyColumnConfigResult, MondayObject):
    '''
    MondayObject for dependency column config result payloads.
    '''

    # * attribute: dependency_columns
    dependency_columns: List[DependencyColumnConfigMondayObject] = Field(
        default_factory=list,
        description='The dependency column configurations.'
    )

# ** mapper: board_automation_monday_object
class BoardAutomationMondayObject(BoardAutomation, MondayObject):
    '''
    MondayObject for board automation payloads.
    '''

    pass

# ** mapper: automations_page_monday_object
class AutomationsPageMondayObject(AutomationsPage, MondayObject):
    '''
    MondayObject for automations page payloads.
    '''

    # * attribute: items
    items: List[BoardAutomationMondayObject] = Field(
        default_factory=list,
        description='The automations in this page.'
    )

# ** mapper: board_automation_delete_result_monday_object
class BoardAutomationDeleteResultMondayObject(BoardAutomationDeleteResult, MondayObject):
    '''
    MondayObject for board automation delete result payloads.
    '''

    pass

# ** mapper: export_result_monday_object
class ExportResultMondayObject(ExportResult, MondayObject):
    '''
    MondayObject for export result payloads.
    '''

    pass

# ** mapper: export_job_status_info_monday_object
class ExportJobStatusInfoMondayObject(ExportJobStatusInfo, MondayObject):
    '''
    MondayObject for export job status info payloads.
    '''

    pass
