"""Tiferet Monday Mappers Core"""

# *** imports

# ** infra
from tiferet.mappers import TransferObject

# ** app
from ..domain.core import MondayDomainObject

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

    # * method: get_domain_type
    @classmethod
    def get_domain_type(cls) -> type:
        '''
        Get the domain object type that this transfer object represents.

        :return: The nearest domain object type in the class hierarchy.
        :rtype: type
        '''

        # Return the first strict domain type in the method resolution order.
        return next(
            base for base in cls.__mro__
            if issubclass(base, MondayDomainObject) and not issubclass(base, TransferObject)
        )

    # * method: map
    def map(self, target: type = None, **overrides) -> MondayDomainObject:
        '''
        Map the API payload to a strict domain object.

        :param target: The type to construct. Defaults to the represented domain type.
        :type target: type
        :param overrides: Additional keyword arguments merged into the data.
        :type overrides: dict
        :return: The mapped domain object.
        :rtype: MondayDomainObject
        '''

        # Delegate to the base map with the resolved target.
        return super().map(target or self.get_domain_type(), **overrides)
