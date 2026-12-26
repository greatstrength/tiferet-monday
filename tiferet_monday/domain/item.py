"""Tiferet Monday Item Domain Objects"""

# *** imports

# ** core
from typing import Optional, List

# ** infra
from pydantic import Field

# ** app
from .settings import MondayDomainObject


# *** models

# ** model: reply
class Reply(MondayDomainObject):
    '''
    Represents a reply to an update on a Monday.com item.
    '''

    # * attribute: id
    id: str = Field(
        ...,
        description='The unique identifier of the reply.'
    )

    # * attribute: creator_id
    creator_id: Optional[str] = Field(
        default=None,
        description='The unique identifier of the reply creator.'
    )

    # * attribute: body
    body: Optional[str] = Field(
        default=None,
        description='The content of the reply.'
    )



# ** model: like
class Like(MondayDomainObject):
    '''
    Represents a reaction (like) on a Monday.com update or reply.
    '''

    # * attribute: id
    id: str = Field(
        ...,
        description='The unique identifier of the reaction.'
    )

    # * attribute: creator_id
    creator_id: Optional[str] = Field(
        default=None,
        description='The unique identifier of the user who reacted.'
    )

    # * attribute: reaction_type
    reaction_type: Optional[str] = Field(
        default=None,
        description='The reaction type.'
    )

    # * attribute: created_at
    created_at: Optional[str] = Field(
        default=None,
        description='The creation date of the reaction.'
    )

    # * attribute: updated_at
    updated_at: Optional[str] = Field(
        default=None,
        description='The last update date of the reaction.'
    )


# ** model: update_pin
class UpdatePin(MondayDomainObject):
    '''
    Represents pin-to-top data for a Monday.com update.
    '''

    # * attribute: item_id
    item_id: str = Field(
        ...,
        description='The item ID on which the update is pinned to the top.'
    )


# ** model: update
class Update(MondayDomainObject):
    '''
    Represents an update (comment) on a Monday.com item.
    '''

    # * attribute: id
    id: str = Field(
        ...,
        description='The unique identifier of the update.'
    )

    # * attribute: creator_id
    creator_id: Optional[str] = Field(
        default=None,
        description='The unique identifier of the update creator.'
    )

    # * attribute: item_id
    item_id: Optional[str] = Field(
        default=None,
        description='The item ID this update belongs to.'
    )

    # * attribute: body
    body: Optional[str] = Field(
        default=None,
        description='The HTML content of the update.'
    )

    # * attribute: text_body
    text_body: Optional[str] = Field(
        default=None,
        description='The plain text content of the update.'
    )

    # * attribute: replies
    replies: List[Reply] = Field(
        default_factory=list,
        description='A list of replies to this update.'
    )

    # * attribute: created_at
    created_at: Optional[str] = Field(
        default=None,
        description='The creation date of the update.'
    )

    # * attribute: updated_at
    updated_at: Optional[str] = Field(
        default=None,
        description='The last edit date of the update.'
    )

    # * attribute: edited_at
    edited_at: Optional[str] = Field(
        default=None,
        description='The date the update was edited.'
    )

    # * attribute: pinned_to_top
    pinned_to_top: List[UpdatePin] = Field(
        default_factory=list,
        description='The pin-to-top entries for this update.'
    )

    # * attribute: likes
    likes: List[Like] = Field(
        default_factory=list,
        description='The reactions on this update.'
    )


# ** model: item
class Item(MondayDomainObject):
    '''
    Represents an item (row) in a Monday.com board.
    '''

    # * attribute: id
    id: str = Field(
        ...,
        description='The unique identifier of the item.'
    )

    # * attribute: name
    name: str = Field(
        ...,
        description='The name of the item.'
    )

    # * attribute: board_id
    board_id: Optional[str] = Field(
        default=None,
        description='The board ID this item belongs to.'
    )

    # * attribute: group_id
    group_id: Optional[str] = Field(
        default=None,
        description='The group ID this item belongs to.'
    )

    # * attribute: state
    state: Optional[str] = Field(
        default=None,
        description='The state of the item (active / archived / deleted).'
    )

    # * attribute: created_at
    created_at: Optional[str] = Field(
        default=None,
        description='The creation date of the item (ISO8601).'
    )

    # * attribute: updated_at
    updated_at: Optional[str] = Field(
        default=None,
        description='The last update date of the item (ISO8601).'
    )

    # * attribute: parent_item_id
    parent_item_id: Optional[str] = Field(
        default=None,
        description='The parent item ID (for subitems).'
    )

    # * attribute: creator_id
    creator_id: Optional[str] = Field(
        default=None,
        description='The creator user ID.'
    )


# ** model: item_page
class ItemPage(MondayDomainObject):
    '''
    Represents a single page of items returned by a cursor-paginated board item query.
    '''

    # * attribute: items
    items: List[Item] = Field(
        default_factory=list,
        description='The items on this page.'
    )

    # * attribute: cursor
    cursor: Optional[str] = Field(
        default=None,
        description='The cursor for the next page, or None when there are no more pages.'
    )

    # * property: has_more
    @property
    def has_more(self) -> bool:
        '''Whether another page of items is available.'''
        return bool(self.cursor)


# ** model: bulk_item_operation_result
class BulkItemOperationResult(MondayDomainObject):
    '''
    Represents the initialization result of an asynchronous bulk item operation
    (bulk_archive_items / bulk_delete_items), which return BulkDeleteInit.
    '''

    # * attribute: job_id
    job_id: Optional[str] = Field(
        default=None,
        description='The job ID for polling progress via the job_status query.'
    )


# ** model: dependency_edge
class DependencyEdge(MondayDomainObject):
    '''
    Represents a dependency edge for a predecessor relationship between two items.
    '''

    # * attribute: source_item_id
    source_item_id: Optional[str] = Field(
        default=None,
        description='The ID of the predecessor item.'
    )

    # * attribute: dependency_type
    dependency_type: Optional[str] = Field(
        default=None,
        description='The type of dependency relationship (FS / SS / FF / SF).'
    )

    # * attribute: lag
    lag: Optional[int] = Field(
        default=None,
        description='The lag in days between the predecessor and dependent item (can be negative).'
    )


# ** model: item_dependency
class ItemDependency(MondayDomainObject):
    '''
    Represents an item and all its dependency predecessor edges.
    '''

    # * attribute: item_id
    item_id: Optional[str] = Field(
        default=None,
        description='The ID of the item.'
    )

    # * attribute: predecessors
    predecessors: List[DependencyEdge] = Field(
        default_factory=list,
        description='The predecessor dependency edges for this item.'
    )
