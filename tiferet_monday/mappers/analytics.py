"""Tiferet Monday Analytics Mappers"""

# *** imports

# ** core
from typing import List, Optional

# ** infra
from pydantic import Field

# ** app
from .core import MondayObject
from ..domain.analytics import (
    AggregateResult,
    AggregateResultEntry,
    AggregateResultSet,
    AggregateQueryResult,
    ItemsHistoryResultValue,
    ItemsHistoryResultEntry,
    ItemsHistoryItem,
    ItemsHistoryResultSet,
    AggregateHistoryResultValue,
    AggregateHistoryResultEntry,
    AggregateHistoryDateResult,
    SourceBoardInfo,
    AggregateHistoryResultSet,
)

# *** mappers

# ** mapper: aggregate_result_monday_object
class AggregateResultMondayObject(AggregateResult, MondayObject):
    '''
    MondayObject for aggregate result payloads.
    '''

    pass

# ** mapper: aggregate_result_entry_monday_object
class AggregateResultEntryMondayObject(AggregateResultEntry, MondayObject):
    '''
    MondayObject for aggregate result entry payloads.
    '''

    # * attribute: value
    value: Optional[AggregateResultMondayObject] = Field(
        default=None,
        description='The aggregate result value.'
    )

# ** mapper: aggregate_result_set_monday_object
class AggregateResultSetMondayObject(AggregateResultSet, MondayObject):
    '''
    MondayObject for aggregate result set payloads.
    '''

    # * attribute: entries
    entries: List[AggregateResultEntryMondayObject] = Field(
        default_factory=list,
        description='The aggregate result entries.'
    )

# ** mapper: aggregate_query_result_monday_object
class AggregateQueryResultMondayObject(AggregateQueryResult, MondayObject):
    '''
    MondayObject for aggregate query result payloads.
    '''

    # * attribute: results
    results: List[AggregateResultSetMondayObject] = Field(
        default_factory=list,
        description='The aggregate result sets.'
    )

# ** mapper: items_history_result_value_monday_object
class ItemsHistoryResultValueMondayObject(ItemsHistoryResultValue, MondayObject):
    '''
    MondayObject for items history result value payloads.
    '''

    pass

# ** mapper: items_history_result_entry_monday_object
class ItemsHistoryResultEntryMondayObject(ItemsHistoryResultEntry, MondayObject):
    '''
    MondayObject for items history result entry payloads.
    '''

    # * attribute: value
    value: Optional[ItemsHistoryResultValueMondayObject] = Field(
        default=None,
        description='The value for this field.'
    )

# ** mapper: items_history_item_monday_object
class ItemsHistoryItemMondayObject(ItemsHistoryItem, MondayObject):
    '''
    MondayObject for items history item payloads.
    '''

    # * attribute: entries
    entries: List[ItemsHistoryResultEntryMondayObject] = Field(
        default_factory=list,
        description='The selected field values for this item at the given timestamp.'
    )

# ** mapper: items_history_result_set_monday_object
class ItemsHistoryResultSetMondayObject(ItemsHistoryResultSet, MondayObject):
    '''
    MondayObject for items history result set payloads.
    '''

    # * attribute: results
    results: List[ItemsHistoryItemMondayObject] = Field(
        default_factory=list,
        description='The item snapshots at the requested timestamps.'
    )

# ** mapper: aggregate_history_result_value_monday_object
class AggregateHistoryResultValueMondayObject(AggregateHistoryResultValue, MondayObject):
    '''
    MondayObject for aggregate history result value payloads.
    '''

    pass

# ** mapper: aggregate_history_result_entry_monday_object
class AggregateHistoryResultEntryMondayObject(AggregateHistoryResultEntry, MondayObject):
    '''
    MondayObject for aggregate history result entry payloads.
    '''

    # * attribute: value
    value: Optional[AggregateHistoryResultValueMondayObject] = Field(
        default=None,
        description='The value for this field. Can be an aggregation result or a group-by key.'
    )

# ** mapper: aggregate_history_date_result_monday_object
class AggregateHistoryDateResultMondayObject(AggregateHistoryDateResult, MondayObject):
    '''
    MondayObject for aggregate history date result payloads.
    '''

    # * attribute: entries
    entries: List[AggregateHistoryResultEntryMondayObject] = Field(
        default_factory=list,
        description='The aggregation result entries for this date.'
    )

# ** mapper: source_board_info_monday_object
class SourceBoardInfoMondayObject(SourceBoardInfo, MondayObject):
    '''
    MondayObject for source board info payloads.
    '''

    pass

# ** mapper: aggregate_history_result_set_monday_object
class AggregateHistoryResultSetMondayObject(AggregateHistoryResultSet, MondayObject):
    '''
    MondayObject for aggregate history result set payloads.
    '''

    # * attribute: results
    results: List[AggregateHistoryDateResultMondayObject] = Field(
        default_factory=list,
        description='The results, one for each date specified in at_timestamps.'
    )

    # * attribute: source_boards
    source_boards: List[SourceBoardInfoMondayObject] = Field(
        default_factory=list,
        description='Boards that contributed to the merged results. Empty for single-board TABLE queries.'
    )
