"""Tiferet Monday Domain Core"""

# *** imports

# ** infra
from tiferet.domain import DomainObject

# *** classes

# ** class: monday_domain_object
class MondayDomainObject(DomainObject):
    '''
    Base domain object for Monday.com entities.
    Extends the Tiferet DomainObject, whose strict configuration rejects
    undeclared fields. Raw API payloads go through the MondayObject mappers.
    '''

    pass
