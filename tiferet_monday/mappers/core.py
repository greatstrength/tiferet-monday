"""Tiferet Monday Mappers Core"""

# *** imports

# ** infra
from tiferet.mappers import TransferObject

# *** classes

# ** class: monday_object
class MondayObject(TransferObject):
    '''
    Base transfer object for Monday.com API JSON responses.
    Extends the Tiferet TransferObject, whose lenient configuration drops
    response fields that the domain does not declare.

    The MondayObject suffix communicates that the data source is the
    Monday.com GraphQL API (JSON responses), not YAML configuration files.
    '''

    pass
