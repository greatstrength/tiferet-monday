"""Tiferet Monday Interfaces Core"""

# *** imports

# ** infra
from tiferet.interfaces import Service

# *** interfaces

# ** interface: monday_service
class MondayService(Service):
    '''
    Base service interface for Monday.com API operations.
    All domain-specific services extend this contract.
    '''

    pass
