"""Tiferet Monday Domain Core"""

# *** imports

# ** infra
from pydantic import ConfigDict
from tiferet.domain import DomainObject

# *** classes

# ** class: monday_domain_object
class MondayDomainObject(DomainObject):
    '''
    Base domain object for Monday.com entities.
    Extends the Tiferet DomainObject, which owns the shared model configuration.
    '''

    # * attribute: model_config
    model_config = ConfigDict(extra='ignore')
