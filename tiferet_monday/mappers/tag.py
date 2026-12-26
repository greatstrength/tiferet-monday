"""Tiferet Monday Tag Mappers"""

# *** imports

# ** app
from .core import MondayObject
from ..domain.tag import Tag

# *** mappers

# ** mapper: tag_monday_object
class TagMondayObject(Tag, MondayObject):
    '''
    MondayObject for tag payloads.
    '''

    pass
