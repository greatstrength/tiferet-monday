"""Tiferet Monday Item Mappers"""

# *** imports

# ** core
from typing import Any, List

# ** infra
from pydantic import Field, model_validator

# ** app
from .core import MondayObject
from ..domain.item import (
    Reply,
    Like,
    UpdatePin,
    Update,
    Item,
    ItemPage,
    BulkItemOperationResult,
    DependencyEdge,
    ItemDependency,
)

# *** mappers

# ** mapper: reply_monday_object
class ReplyMondayObject(Reply, MondayObject):
    '''
    MondayObject for reply payloads.
    '''

    pass

# ** mapper: like_monday_object
class LikeMondayObject(Like, MondayObject):
    '''
    MondayObject for like payloads.
    '''

    pass

# ** mapper: update_pin_monday_object
class UpdatePinMondayObject(UpdatePin, MondayObject):
    '''
    MondayObject for update pin payloads.
    '''

    pass

# ** mapper: update_monday_object
class UpdateMondayObject(Update, MondayObject):
    '''
    MondayObject for update payloads.
    '''

    # * attribute: replies
    replies: List[ReplyMondayObject] = Field(
        default_factory=list,
        description='A list of replies to this update.'
    )

    # * attribute: pinned_to_top
    pinned_to_top: List[UpdatePinMondayObject] = Field(
        default_factory=list,
        description='The pin-to-top entries for this update.'
    )

    # * attribute: likes
    likes: List[LikeMondayObject] = Field(
        default_factory=list,
        description='The reactions on this update.'
    )

# ** mapper: item_monday_object
class ItemMondayObject(Item, MondayObject):
    '''
    MondayObject for item payloads.
    '''

    # * method: flatten_references (validator)
    @model_validator(mode='before')
    @classmethod
    def flatten_references(cls, data: Any) -> Any:
        '''
        Flatten the nested board, group, and parent item references into their ID fields.

        :param data: The raw item payload.
        :type data: Any
        :return: The payload with flat reference IDs.
        :rtype: Any
        '''

        # Only flatten mapping inputs.
        if not isinstance(data, dict):
            return data

        # Copy the payload so caller input is not mutated.
        flattened = dict(data)

        # Replace each nested reference with its ID.
        for reference in ('board', 'group', 'parent_item'):
            if isinstance(flattened.get(reference), dict):
                flattened[f'{reference}_id'] = str(flattened.pop(reference).get('id', ''))

        # Return the flattened payload.
        return flattened

# ** mapper: item_page_monday_object
class ItemPageMondayObject(ItemPage, MondayObject):
    '''
    MondayObject for item page payloads.
    '''

    # * attribute: items
    items: List[ItemMondayObject] = Field(
        default_factory=list,
        description='The items on this page.'
    )

# ** mapper: bulk_item_operation_result_monday_object
class BulkItemOperationResultMondayObject(BulkItemOperationResult, MondayObject):
    '''
    MondayObject for bulk item operation result payloads.
    '''

    pass

# ** mapper: dependency_edge_monday_object
class DependencyEdgeMondayObject(DependencyEdge, MondayObject):
    '''
    MondayObject for dependency edge payloads.
    '''

    pass

# ** mapper: item_dependency_monday_object
class ItemDependencyMondayObject(ItemDependency, MondayObject):
    '''
    MondayObject for item dependency payloads.
    '''

    # * attribute: predecessors
    predecessors: List[DependencyEdgeMondayObject] = Field(
        default_factory=list,
        description='The predecessor dependency edges for this item.'
    )
