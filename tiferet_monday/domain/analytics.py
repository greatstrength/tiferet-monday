"""Tiferet Monday Analytics Domain Objects"""

# *** imports

# ** core
from typing import Any, List, Optional

# ** infra
from pydantic import Field

# ** app
from .settings import MondayDomainObject


# *** models

# ** model: aggregate_result
class AggregateResult(MondayDomainObject):
    '''
    Represents an aggregate result value (AggregateResult union).
    AggregateBasicAggregationResult carries result; AggregateGroupByResult carries value.
    '''

    # * attribute: typename
    typename: Optional[str] = Field(
        default=None,
        alias='__typename',
        description='The concrete union member type name.'
    )

    # * attribute: result
    result: Optional[float] = Field(
        default=None,
        description='The numeric result from an aggregation function (AggregateBasicAggregationResult).'
    )

    # * attribute: value
    value: Optional[Any] = Field(
        default=None,
        description='The group by value, which can be an integer, float, string, or boolean (AggregateGroupByResult).'
    )


# ** model: aggregate_result_entry
class AggregateResultEntry(MondayDomainObject):
    '''
    Represents a single aggregate result entry identified by its alias.
    '''

    # * attribute: alias
    alias: Optional[str] = Field(
        default=None,
        description='The alias of the selected element.'
    )

    # * attribute: value
    value: Optional[AggregateResult] = Field(
        default=None,
        description='The aggregate result value.'
    )


# ** model: aggregate_result_set
class AggregateResultSet(MondayDomainObject):
    '''
    Represents a set of aggregate result entries.
    '''

    # * attribute: entries
    entries: List[AggregateResultEntry] = Field(
        default_factory=list,
        description='The aggregate result entries.'
    )


# ** model: aggregate_query_result
class AggregateQueryResult(MondayDomainObject):
    '''
    Represents the result of an aggregate query.
    '''

    # * attribute: results
    results: List[AggregateResultSet] = Field(
        default_factory=list,
        description='The aggregate result sets.'
    )


# ** model: items_history_result_value
class ItemsHistoryResultValue(MondayDomainObject):
    '''
    Represents a historical item field value (ItemsHistoryResultValue union).
    Both ItemsHistoryFunctionResult and ItemsHistoryColumnResult carry a JSON value.
    '''

    # * attribute: typename
    typename: Optional[str] = Field(
        default=None,
        alias='__typename',
        description='The concrete union member type name.'
    )

    # * attribute: value
    value: Optional[Any] = Field(
        default=None,
        description='The raw column value or computed function result.'
    )


# ** model: items_history_result_entry
class ItemsHistoryResultEntry(MondayDomainObject):
    '''
    Represents a single selected field for a historical item, identified by its alias.
    '''

    # * attribute: alias
    alias: Optional[str] = Field(
        default=None,
        description='The alias for this field, as defined by the as field in the select input.'
    )

    # * attribute: value
    value: Optional[ItemsHistoryResultValue] = Field(
        default=None,
        description='The value for this field.'
    )


# ** model: items_history_item
class ItemsHistoryItem(MondayDomainObject):
    '''
    Represents a historical snapshot of an item at a specific timestamp.
    '''

    # * attribute: item_id
    item_id: Optional[str] = Field(
        default=None,
        description='The unique identifier of the item.'
    )

    # * attribute: name
    name: Optional[str] = Field(
        default=None,
        description="The item's name at the given timestamp."
    )

    # * attribute: timestamp
    timestamp: Optional[str] = Field(
        default=None,
        description='The timestamp this snapshot corresponds to (from the provided at_timestamps).'
    )

    # * attribute: entries
    entries: List[ItemsHistoryResultEntry] = Field(
        default_factory=list,
        description='The selected field values for this item at the given timestamp.'
    )


# ** model: items_history_result_set
class ItemsHistoryResultSet(MondayDomainObject):
    '''
    Represents the complete result set from an items_history query.
    '''

    # * attribute: results
    results: List[ItemsHistoryItem] = Field(
        default_factory=list,
        description='The item snapshots at the requested timestamps.'
    )

    # * attribute: after
    after: Optional[str] = Field(
        default=None,
        description='The cursor for the next page. Null if there are no more results.'
    )

    # * attribute: earliest_available
    earliest_available: Optional[str] = Field(
        default=None,
        description='The ISO 8601 date of the earliest available data when partial results are returned.'
    )

    # * attribute: range_limit_reason
    range_limit_reason: Optional[str] = Field(
        default=None,
        description='Why the range was limited (DATA_LIMIT / PLAN_LIMIT).'
    )


# ** model: aggregate_history_result_value
class AggregateHistoryResultValue(MondayDomainObject):
    '''
    Represents an aggregate history result value (AggregateHistoryResultValue union).
    AggregateHistoryBasicAggregationResult carries result; AggregateHistoryGroupByResult
    carries value_string, value_int, value_float, and value_boolean.
    '''

    # * attribute: typename
    typename: Optional[str] = Field(
        default=None,
        alias='__typename',
        description='The concrete union member type name.'
    )

    # * attribute: result
    result: Optional[float] = Field(
        default=None,
        description='The numeric result from an aggregation function.'
    )

    # * attribute: value_string
    value_string: Optional[str] = Field(
        default=None,
        description='The string representation of the group-by value.'
    )

    # * attribute: value_int
    value_int: Optional[int] = Field(
        default=None,
        description='The group-by value for whole numbers.'
    )

    # * attribute: value_float
    value_float: Optional[float] = Field(
        default=None,
        description='The group-by value for decimal numbers.'
    )

    # * attribute: value_boolean
    value_boolean: Optional[bool] = Field(
        default=None,
        description='The group-by value for booleans.'
    )


# ** model: aggregate_history_result_entry
class AggregateHistoryResultEntry(MondayDomainObject):
    '''
    Represents a single field result from a historical aggregation, containing the alias and value.
    '''

    # * attribute: alias
    alias: Optional[str] = Field(
        default=None,
        description='The name of the field, as defined using the as field in the select input.'
    )

    # * attribute: value
    value: Optional[AggregateHistoryResultValue] = Field(
        default=None,
        description='The value for this field. Can be an aggregation result or a group-by key.'
    )


# ** model: aggregate_history_date_result
class AggregateHistoryDateResult(MondayDomainObject):
    '''
    Represents aggregation results for a specific historical date.
    '''

    # * attribute: timestamp
    timestamp: Optional[str] = Field(
        default=None,
        description='The historical snapshot timestamp, echoing the value supplied in at_timestamps.'
    )

    # * attribute: entries
    entries: List[AggregateHistoryResultEntry] = Field(
        default_factory=list,
        description='The aggregation result entries for this date.'
    )


# ** model: source_board_info
class SourceBoardInfo(MondayDomainObject):
    '''
    Represents metadata for a board that contributed results to a union aggregate query.
    '''

    # * attribute: board_id
    board_id: Optional[str] = Field(
        default=None,
        description='The board ID that contributed to the merged result.'
    )


# ** model: aggregate_history_result_set
class AggregateHistoryResultSet(MondayDomainObject):
    '''
    Represents the complete result set from an aggregate_history query.
    '''

    # * attribute: results
    results: List[AggregateHistoryDateResult] = Field(
        default_factory=list,
        description='The results, one for each date specified in at_timestamps.'
    )

    # * attribute: source_boards
    source_boards: List[SourceBoardInfo] = Field(
        default_factory=list,
        description='Boards that contributed to the merged results. Empty for single-board TABLE queries.'
    )

    # * attribute: earliest_available
    earliest_available: Optional[str] = Field(
        default=None,
        description='The ISO 8601 date of the earliest available data when partial results are returned.'
    )

    # * attribute: range_limit_reason
    range_limit_reason: Optional[str] = Field(
        default=None,
        description='Why the range was limited (DATA_LIMIT / PLAN_LIMIT).'
    )
