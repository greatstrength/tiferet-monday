"""Tiferet Monday Framework Base Tests"""

# *** imports

# ** core
from importlib import import_module
from pkgutil import iter_modules

# ** infra
import pytest
from tiferet.domain import DomainObject
from tiferet.events import DomainEvent
from tiferet.interfaces import Service
from tiferet.mappers import TransferObject

# ** app
import tiferet_monday
from tiferet_monday.domain.core import MondayDomainObject
from tiferet_monday.events.core import MondayEvent
from tiferet_monday.interfaces.core import MondayService
from tiferet_monday.mappers.core import MondayObject

# *** functions

# ** function: declared_classes
def declared_classes(package: str) -> list:
    '''Collect every class declared in the modules of a tiferet_monday package.'''

    # Import each module and keep only the classes that it declares.
    root = import_module(f'{tiferet_monday.__name__}.{package}')
    modules = [import_module(f'{root.__name__}.{info.name}') for info in iter_modules(root.__path__)]
    return [
        value for module in modules for value in vars(module).values()
        if isinstance(value, type) and value.__module__ == module.__name__
    ]

# *** tests

# ** test: package_classes_extend_tiferet_bases
@pytest.mark.parametrize('package, monday_base, tiferet_base', [
    ('domain', MondayDomainObject, DomainObject),
    ('events', MondayEvent, DomainEvent),
    ('interfaces', MondayService, Service),
    ('mappers', MondayObject, TransferObject),
])
def test_package_classes_extend_tiferet_bases(package, monday_base, tiferet_base):
    '''Every class in a layer extends its Monday base, which extends the Tiferet base.'''
    assert tiferet_base in monday_base.__bases__
    classes = declared_classes(package)
    assert classes
    assert [cls for cls in classes if not issubclass(cls, monday_base)] == []

# ** test: every_event_implements_execute
def test_every_event_implements_execute():
    '''Every concrete event overrides the DomainEvent execute contract.'''
    events = [cls for cls in declared_classes('events') if cls is not MondayEvent]
    assert [cls for cls in events if cls.execute is DomainEvent.execute] == []
