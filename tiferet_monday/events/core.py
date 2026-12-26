"""Tiferet Monday Events Core"""

# *** imports

# ** infra
from tiferet.events import DomainEvent

# *** classes

# ** class: monday_event
class MondayEvent(DomainEvent):
    '''
    Base class for Monday.com domain events.
    Extends the Tiferet DomainEvent, which owns the execute contract and
    the raise_error and verify helpers.
    '''

    pass
