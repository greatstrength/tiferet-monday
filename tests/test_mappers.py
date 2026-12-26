"""Tiferet Monday Mapper Tests"""

# *** imports

# ** core
from importlib import import_module
from pkgutil import iter_modules

# ** infra
import pytest
from pydantic import ValidationError
from tiferet.domain import DomainObject

# ** app
from tiferet_monday import domain, mappers
from tiferet_monday.domain.board import Board, Column
from tiferet_monday.domain.column_value import ColumnValue, CountryValue, PeopleValue, StatusValue
from tiferet_monday.domain.core import MondayDomainObject
from tiferet_monday.domain.item import Item, ItemPage, Reply, Update
from tiferet_monday.domain.search import SearchItemResults
from tiferet_monday.domain.user import PhotoUrl
from tiferet_monday.domain.workspace import Folder
from tiferet_monday.mappers.analytics import AggregateQueryResultMondayObject
from tiferet_monday.mappers.board import BoardMondayObject, ColumnMondayObject
from tiferet_monday.mappers.column_value import map_column_values
from tiferet_monday.mappers.core import MondayObject
from tiferet_monday.mappers.item import ItemMondayObject, ItemPageMondayObject, UpdateMondayObject
from tiferet_monday.mappers.search import SearchItemResultsMondayObject
from tiferet_monday.mappers.user import UserMondayObject
from tiferet_monday.mappers.workspace import FolderMondayObject

# *** functions

# ** function: declared_classes
def declared_classes(package, base: type) -> list:
    '''Collect every class that a package declares on top of a base class.'''

    # Import each module and keep only the subclasses that it declares.
    modules = [import_module(f'{package.__name__}.{info.name}') for info in iter_modules(package.__path__)]
    return [
        value for module in modules for value in vars(module).values()
        if isinstance(value, type) and value.__module__ == module.__name__
        and issubclass(value, base) and value is not base
    ]

# *** constants

# ** constant: domain_types
DOMAIN_TYPES = declared_classes(domain, MondayDomainObject)

# ** constant: mapper_types
MAPPER_TYPES = declared_classes(mappers, MondayObject)

# *** tests

# ** test: every_response_domain_type_has_a_mapper
def test_every_response_domain_type_has_a_mapper():
    '''Every domain object has a mapper, except the FileInput request object.'''
    mapped = {mapper.get_domain_type().__name__ for mapper in MAPPER_TYPES}
    assert {cls.__name__ for cls in DOMAIN_TYPES} - mapped == {'FileInput'}

# ** test: domain_types_forbid_extra_fields
@pytest.mark.parametrize('domain_type', DOMAIN_TYPES, ids=lambda cls: cls.__name__)
def test_domain_types_forbid_extra_fields(domain_type):
    '''Every domain object inherits the strict DomainObject configuration.'''
    assert domain_type.model_config == DomainObject.model_config
    with pytest.raises(ValidationError) as exc_info:
        domain_type.model_validate({'undeclared_field': 1})
    assert 'extra_forbidden' in {error['type'] for error in exc_info.value.errors()}

# ** test: mapper_types_ignore_extra_fields
@pytest.mark.parametrize('mapper_type', MAPPER_TYPES, ids=lambda cls: cls.__name__)
def test_mapper_types_ignore_extra_fields(mapper_type):
    '''Every mapper is lenient and declares the same fields as its domain object.'''
    assert mapper_type.model_config['extra'] == 'ignore'
    assert set(mapper_type.model_fields) == set(mapper_type.get_domain_type().model_fields)

# ** test: nested_mapper_fields_use_mappers
@pytest.mark.parametrize('mapper_type', MAPPER_TYPES, ids=lambda cls: cls.__name__)
def test_nested_mapper_fields_use_mappers(mapper_type):
    '''No mapper field refers to a strict domain type, which would reject extra nested fields.'''
    domain_names = {cls.__name__ for cls in DOMAIN_TYPES}
    for field in mapper_type.model_fields.values():
        names = {name.split('.')[-1] for name in str(field.annotation).replace(']', '[').replace("'", '[').split('[')}
        assert names & domain_names == set()

# ** test: map_drops_extra_fields
def test_map_drops_extra_fields():
    '''Undeclared response fields are dropped and the result is the strict domain type.'''
    board = BoardMondayObject.model_validate({'id': 1, 'name': 'B', 'unknown_field': 'xyz'}).map()
    assert type(board) is Board
    assert board == Board(id='1', name='B')

# ** test: map_accepts_api_title
def test_map_accepts_api_title():
    '''The API title alias resolves to the domain name.'''
    column = ColumnMondayObject.model_validate({'id': 'status', 'title': 'Status', 'type': 'status'}).map()
    assert type(column) is Column
    assert column.name == 'Status'

# ** test: map_accepts_typename_alias
def test_map_accepts_typename_alias():
    '''The __typename alias survives the mapping of nested results.'''
    result = AggregateQueryResultMondayObject.model_validate({
        'results': [{'entries': [{'alias': 'n', 'value': {'__typename': 'AggregateBasicAggregationResult', 'result': 2, 'extra': 1}}]}],
    }).map()
    assert result.results[0].entries[0].value.typename == 'AggregateBasicAggregationResult'
    assert result.results[0].entries[0].value.result == 2

# ** test: map_nested_objects
def test_map_nested_objects():
    '''Extra fields on nested objects are dropped and nested results are strict domain types.'''
    update = UpdateMondayObject.model_validate({
        'id': '1', 'extra': True, 'replies': [{'id': '2', 'body': 'Hi', 'extra': {'a': 1}}],
    }).map()
    assert type(update) is Update
    assert type(update.replies[0]) is Reply
    assert update.replies[0].body == 'Hi'

# ** test: map_self_referencing_folder
def test_map_self_referencing_folder():
    '''Nested folders and boards map recursively.'''
    folder = FolderMondayObject.model_validate({
        'id': '1', 'name': 'F', 'extra': 1,
        'sub_folders': [{'id': '2', 'name': 'S', 'extra': 1, 'children': [{'id': '3', 'name': 'B', 'extra': 1}]}],
    }).map()
    assert type(folder.sub_folders[0]) is Folder
    assert type(folder.sub_folders[0].children[0]) is Board

# ** test: map_search_live_data
def test_map_search_live_data():
    '''Search results map both the indexed payload and the nested live entity.'''
    results = SearchItemResultsMondayObject.model_validate({'results': [{
        'id': '1',
        'indexed_data': {'id': '1', 'name': 'I', 'url': 'https://example.com', 'extra': 1},
        'live_data': {'id': '1', 'name': 'I', 'board': {'id': '9'}, 'extra': 1},
    }]}).map()
    assert type(results) is SearchItemResults
    assert type(results.results[0].live_data) is Item
    assert results.results[0].live_data.board_id == '9'

# ** test: map_user_photo_url
def test_map_user_photo_url():
    '''The legacy photo fields are populated from the nested photo URLs.'''
    user = UserMondayObject.model_validate({
        'id': '1', 'name': 'U', 'photo_url': {'original': 'o', 'thumb': 't', 'extra': 1}, 'extra': 1,
    }).map()
    assert type(user.photo_url) is PhotoUrl
    assert (user.photo_original, user.photo_thumb) == ('o', 't')

# ** test: item_flattens_references
def test_item_flattens_references():
    '''Nested references become flat IDs and the source payload is not mutated.'''
    payload = {'id': '1', 'name': 'I', 'board': {'id': 2}, 'group': {'id': 'topics'}, 'parent_item': {'id': 3}}
    item = ItemMondayObject.model_validate(payload).map()
    assert (item.board_id, item.group_id, item.parent_item_id) == ('2', 'topics', '3')
    assert payload['board'] == {'id': 2}

# ** test: item_page
def test_item_page():
    '''A page maps to strict items.'''
    page = ItemPageMondayObject.model_validate({'items': [{'id': '1', 'name': 'I', 'extra': 1}], 'cursor': 'c'}).map()
    assert type(page) is ItemPage
    assert type(page.items[0]) is Item
    assert page.has_more

# ** test: map_column_values
def test_map_column_values():
    '''Column values dispatch by type and return strict domain types.'''
    values = map_column_values([
        {'id': 's', 'type': 'status', 'column': {'title': 'Status'}, 'index': 0, 'extra': 1},
        {'id': 'p', 'type': 'people', 'persons_and_teams': [{'id': '7', 'kind': 'person'}]},
        {'id': 'c', 'type': 'country', 'country': {'code': 'US', 'name': 'United States'}},
        {'id': 'x', 'type': 'some_future_type', 'column': {'title': 'New'}},
    ])
    assert [type(value) for value in values] == [StatusValue, PeopleValue, CountryValue, ColumnValue]
    assert (values[0].name, values[0].index) == ('Status', 0)
    assert values[1].get_person_ids() == ['7']
    assert values[2].country_code == 'US'
    assert values[3].type == 'some_future_type'
