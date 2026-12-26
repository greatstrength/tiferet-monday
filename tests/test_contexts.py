"""Tiferet Monday Context Tests"""

# *** imports

# ** core
from unittest.mock import Mock

# ** infra
import pytest
from tiferet.assets import TiferetError
from tiferet.assets.error import APP_ERROR_ID
from tiferet.blueprints.core import compose_session_context, create_request_context, response_handler
from tiferet.contexts import BaseContext
from tiferet.contexts.app import AppSessionContext
from tiferet.contexts.cache import CacheContext
from tiferet.domain import AppSession

# ** app
from tiferet_monday import MondayApiContext, MondayApiError
from tiferet_monday.assets import error
from tiferet_monday.contexts.board import BoardContext
from tiferet_monday.contexts.doc import DocContext
from tiferet_monday.contexts.item import ItemContext
from tiferet_monday.contexts.user import UserContext
from tiferet_monday.contexts.workspace import WorkspaceContext
from tiferet_monday.domain.board import Board
from tiferet_monday.domain.doc import Document
from tiferet_monday.domain.item import Item
from tiferet_monday.domain.user import User
from tiferet_monday.domain.workspace import Workspace


# *** helpers

def _item_context(item_service):
    '''Build an ItemContext with a mocked item service.'''
    item = Item.model_validate({
        'id': '10',
        'name': 'Task',
        'board_id': '1',
        'group_id': 'topics',
        'state': 'active',
    })
    return ItemContext(
        item=item,
        api_key='test_key',
        board_service=Mock(),
        item_service=item_service,
    )


# *** tests: item context writes

# ** test: delete
def test_item_context_delete():
    svc = Mock()
    svc.delete_item.return_value = {
        'id': '10',
        'name': 'Task',
        'state': 'deleted',
        'board': {'id': '1'},
        'group': {'id': 'topics'},
    }
    ctx = _item_context(svc)
    result = ctx.delete()
    assert isinstance(result, ItemContext)
    assert result.id == '10'
    assert result.name == 'Task'
    svc.delete_item.assert_called_once_with(item_id='10')


# ** test: move_to_group
def test_item_context_move_to_group():
    svc = Mock()
    svc.move_item_to_group.return_value = {
        'id': '10',
        'name': 'Task',
        'group': {'id': 'group_new'},
        'board': {'id': '1'},
    }
    ctx = _item_context(svc)
    result = ctx.move_to_group('group_new')
    assert result.group_id == 'group_new'
    svc.move_item_to_group.assert_called_once_with(item_id='10', group_id='group_new')


# ** test: change_multiple_column_values
def test_item_context_change_multiple_column_values():
    svc = Mock()
    svc.change_multiple_column_values.return_value = {
        'id': '10',
        'name': 'Task',
        'board': {'id': '1'},
    }
    ctx = _item_context(svc)
    values = {'text_a': 'one', 'text_b': 'two'}
    result = ctx.change_multiple_column_values(values)
    assert result.id == '10'
    svc.change_multiple_column_values.assert_called_once_with(
        item_id='10',
        board_id='1',
        column_values=values,
    )


# *** tests: monday api context board listing

# ** test: get_boards
def test_monday_api_context_get_boards():
    from tiferet_monday.contexts.app import MondayApiContext
    from tiferet_monday.contexts.board import BoardContext

    app = MondayApiContext(api_key='test_key')
    app._board_service = Mock()
    app._board_service.get_boards.return_value = [
        {'id': '1', 'name': 'Board 1', 'state': 'active'},
        {'id': '2', 'name': 'Board 2', 'state': 'active'},
    ]
    result = app.get_boards(limit=2)
    assert len(result) == 2
    assert all(isinstance(b, BoardContext) for b in result)
    assert result[0].name == 'Board 1'
    app._board_service.get_boards.assert_called_once_with(ids=None, limit=2, page=1)


# *** tests: board context item pages

def _board_context(board_service):
    '''Build a BoardContext with a mocked board service.'''
    from tiferet_monday.contexts.board import BoardContext
    from tiferet_monday.domain.board import Board
    return BoardContext(
        board=Board.model_validate({'id': '1', 'name': 'Board'}),
        api_key='test_key',
        board_service=board_service,
        item_service=Mock(),
    )


def _raw_page(ids, cursor=None):
    '''Build an ItemPage of items with the given ids.'''
    from tiferet_monday.domain.item import Item, ItemPage
    return ItemPage(
        items=[Item(id=i, name=f'Item {i}', board_id='1', group_id='topics', state='active') for i in ids],
        cursor=cursor,
    )


# ** test: get_items_page
def test_board_context_get_items_page():
    from tiferet_monday.contexts.board import BoardItemPage
    svc = Mock()
    svc.query_items_page.return_value = _raw_page(['10', '11'], cursor='abc')
    ctx = _board_context(svc)
    page = ctx.get_items_page(limit=2)
    assert isinstance(page, BoardItemPage)
    assert all(isinstance(i, ItemContext) for i in page.items)
    assert [i.id for i in page.items] == ['10', '11']
    assert page.items[0].group_id == 'topics'
    assert page.items[0].board_id == '1'
    assert page.cursor == 'abc'
    assert page.has_more is True
    svc.query_items_page.assert_called_once_with(board_id='1', limit=2, cursor=None)


# ** test: get_items_page_with_cursor
def test_board_context_get_items_page_with_cursor():
    svc = Mock()
    svc.query_items_page.return_value = _raw_page(['12'])
    ctx = _board_context(svc)
    page = ctx.get_items_page(limit=2, cursor='abc')
    assert [i.id for i in page.items] == ['12']
    assert page.has_more is False
    svc.query_items_page.assert_called_once_with(board_id='1', limit=2, cursor='abc')


# ** test: get_items_backward_compatible
def test_board_context_get_items_returns_list():
    svc = Mock()
    svc.query_items_page.return_value = _raw_page(['10', '11'], cursor='abc')
    ctx = _board_context(svc)
    result = ctx.get_items()
    assert isinstance(result, list)
    assert [i.id for i in result] == ['10', '11']
    svc.query_items_page.assert_called_once_with(board_id='1', limit=25, cursor=None)


# ** test: get_items_with_cursor
def test_board_context_get_items_with_cursor():
    svc = Mock()
    svc.query_items_page.return_value = _raw_page(['12'])
    ctx = _board_context(svc)
    result = ctx.get_items(limit=5, cursor='abc')
    assert [i.id for i in result] == ['12']
    svc.query_items_page.assert_called_once_with(board_id='1', limit=5, cursor='abc')


# *** tests: board context iter_items

# ** test: iter_items_multi_page
def test_board_context_iter_items_multi_page():
    svc = Mock()
    svc.query_items_page.side_effect = [
        _raw_page(['1', '2'], cursor='c1'),
        _raw_page(['3', '4'], cursor='c2'),
        _raw_page(['5']),
    ]
    ctx = _board_context(svc)
    result = list(ctx.iter_items(page_size=2))
    assert [i.id for i in result] == ['1', '2', '3', '4', '5']
    assert all(isinstance(i, ItemContext) for i in result)
    assert svc.query_items_page.call_count == 3
    calls = [c.kwargs for c in svc.query_items_page.call_args_list]
    assert [c['cursor'] for c in calls] == [None, 'c1', 'c2']
    assert all(c['limit'] == 2 for c in calls)


# ** test: iter_items_single_page
def test_board_context_iter_items_single_page():
    svc = Mock()
    svc.query_items_page.return_value = _raw_page(['1', '2'])
    ctx = _board_context(svc)
    result = list(ctx.iter_items())
    assert [i.id for i in result] == ['1', '2']
    svc.query_items_page.assert_called_once_with(board_id='1', limit=25, cursor=None)


# ** test: iter_items_empty_board
def test_board_context_iter_items_empty_board():
    svc = Mock()
    svc.query_items_page.return_value = _raw_page([])
    ctx = _board_context(svc)
    assert list(ctx.iter_items()) == []
    assert svc.query_items_page.call_count == 1


# ** test: iter_items_max_items_early_stop
def test_board_context_iter_items_max_items_early_stop():
    svc = Mock()
    svc.query_items_page.side_effect = [
        _raw_page(['1', '2'], cursor='c1'),
        _raw_page(['3', '4'], cursor='c2'),
        _raw_page(['5', '6']),
    ]
    ctx = _board_context(svc)
    result = list(ctx.iter_items(page_size=2, max_items=3))
    assert [i.id for i in result] == ['1', '2', '3']
    assert svc.query_items_page.call_count == 2


# ** test: iter_items_max_items_exact_page_boundary
def test_board_context_iter_items_max_items_on_page_boundary():
    svc = Mock()
    svc.query_items_page.side_effect = [
        _raw_page(['1', '2'], cursor='c1'),
        _raw_page(['3', '4'], cursor='c2'),
    ]
    ctx = _board_context(svc)
    result = list(ctx.iter_items(page_size=2, max_items=2))
    assert [i.id for i in result] == ['1', '2']
    assert svc.query_items_page.call_count == 1


# ** test: iter_items_max_items_zero
def test_board_context_iter_items_max_items_zero():
    svc = Mock()
    ctx = _board_context(svc)
    assert list(ctx.iter_items(max_items=0)) == []
    assert list(ctx.iter_items(max_items=-1)) == []
    svc.query_items_page.assert_not_called()


# ** test: iter_items_empty_page_with_cursor_stops
def test_board_context_iter_items_empty_page_with_cursor_stops():
    svc = Mock()
    svc.query_items_page.side_effect = [
        _raw_page(['1'], cursor='c1'),
        _raw_page([], cursor='c2'),
        _raw_page(['9']),
    ]
    ctx = _board_context(svc)
    result = list(ctx.iter_items(page_size=1))
    assert [i.id for i in result] == ['1']
    assert svc.query_items_page.call_count == 2


# ** test: iter_items_repeated_cursor_stops
def test_board_context_iter_items_repeated_cursor_stops():
    svc = Mock()
    svc.query_items_page.side_effect = [
        _raw_page(['1'], cursor='c1'),
        _raw_page(['2'], cursor='c1'),
        _raw_page(['3']),
    ]
    ctx = _board_context(svc)
    result = list(ctx.iter_items(page_size=1))
    assert [i.id for i in result] == ['1', '2']
    assert svc.query_items_page.call_count == 2


# ** test: iter_items_is_lazy
def test_board_context_iter_items_is_lazy():
    svc = Mock()
    svc.query_items_page.side_effect = [_raw_page(['1', '2'], cursor='c1'), _raw_page(['3'])]
    ctx = _board_context(svc)
    it = ctx.iter_items(page_size=2)
    svc.query_items_page.assert_not_called()
    assert next(it).id == '1'
    assert svc.query_items_page.call_count == 1


# *** tests: board context lifecycle

# ** test: archive
def test_board_context_archive():
    from tiferet_monday.contexts.board import BoardContext
    svc = Mock()
    svc.archive_board.return_value = {'id': '1', 'name': 'Board', 'state': 'archived'}
    ctx = _board_context(svc)
    result = ctx.archive()
    assert isinstance(result, BoardContext)
    assert result.id == '1'
    assert result.state == 'archived'
    svc.archive_board.assert_called_once_with(board_id='1')


# ** test: update
def test_board_context_update():
    from tiferet_monday.contexts.board import BoardContext
    svc = Mock()
    svc.update_board.return_value = {'id': '1', 'name': 'Renamed', 'state': 'active'}
    ctx = _board_context(svc)
    result = ctx.update('name', 'Renamed')
    assert isinstance(result, BoardContext)
    assert result.name == 'Renamed'
    svc.update_board.assert_called_once_with(board_id='1', board_attribute='name', new_value='Renamed')


# ** test: duplicate
def test_board_context_duplicate():
    from tiferet_monday.contexts.board import BoardContext
    svc = Mock()
    svc.duplicate_board.return_value = {
        'is_async': False,
        'board': {'id': '2', 'name': 'Board copy', 'state': 'active'},
    }
    ctx = _board_context(svc)
    result = ctx.duplicate(
        'duplicate_board_with_pulses',
        board_name='Board copy',
        workspace_id='9',
        folder_id='4',
        keep_subscribers=False,
    )
    assert isinstance(result, BoardContext)
    assert result.id == '2'
    assert result.name == 'Board copy'
    svc.duplicate_board.assert_called_once_with(
        board_id='1',
        duplicate_type='duplicate_board_with_pulses',
        board_name='Board copy',
        workspace_id='9',
        folder_id='4',
        keep_subscribers=False,
    )


# ** test: delete
def test_board_context_delete():
    from tiferet_monday.contexts.board import BoardContext
    svc = Mock()
    svc.delete_board.return_value = {'id': '1', 'name': 'Board', 'state': 'deleted'}
    ctx = _board_context(svc)
    result = ctx.delete()
    assert isinstance(result, BoardContext)
    assert result.state == 'deleted'
    svc.delete_board.assert_called_once_with(board_id='1')


# *** tests: board context groups

# ** test: create_group
def test_board_context_create_group():
    from tiferet_monday.domain.board import Group
    svc = Mock()
    svc.create_group.return_value = {'id': 'topics', 'title': 'Active', 'color': '#579bfc'}
    ctx = _board_context(svc)
    result = ctx.create_group('Active', group_color='#579bfc')
    assert isinstance(result, Group)
    assert result.name == 'Active'
    svc.create_group.assert_called_once_with(
        board_id='1',
        group_name='Active',
        group_color='#579bfc',
        position_relative_method=None,
        relative_to=None,
    )


# ** test: update_group
def test_board_context_update_group():
    from tiferet_monday.domain.board import Group
    svc = Mock()
    svc.update_group.return_value = {'id': 'topics', 'title': 'Renamed'}
    ctx = _board_context(svc)
    result = ctx.update_group('topics', 'title', 'Renamed')
    assert isinstance(result, Group)
    assert result.name == 'Renamed'
    svc.update_group.assert_called_once_with(
        board_id='1', group_id='topics', group_attribute='title', new_value='Renamed'
    )


# ** test: duplicate_group
def test_board_context_duplicate_group():
    from tiferet_monday.domain.board import Group
    svc = Mock()
    svc.duplicate_group.return_value = {'id': 'copy', 'title': 'Copy'}
    ctx = _board_context(svc)
    result = ctx.duplicate_group('topics', group_title='Copy', add_to_top=False)
    assert isinstance(result, Group)
    assert result.id == 'copy'
    svc.duplicate_group.assert_called_once_with(
        board_id='1', group_id='topics', group_title='Copy', add_to_top=False
    )


# ** test: archive_group
def test_board_context_archive_group():
    from tiferet_monday.domain.board import Group
    svc = Mock()
    svc.archive_group.return_value = {'id': 'topics', 'title': 'Active'}
    ctx = _board_context(svc)
    result = ctx.archive_group('topics')
    assert isinstance(result, Group)
    svc.archive_group.assert_called_once_with(board_id='1', group_id='topics')


# ** test: delete_group
def test_board_context_delete_group():
    from tiferet_monday.domain.board import Group
    svc = Mock()
    svc.delete_group.return_value = {'id': 'topics', 'title': 'Active'}
    ctx = _board_context(svc)
    result = ctx.delete_group('topics')
    assert isinstance(result, Group)
    svc.delete_group.assert_called_once_with(board_id='1', group_id='topics')


# *** tests: board context columns

# ** test: create_column
def test_board_context_create_column():
    from tiferet_monday.domain.board import Column
    svc = Mock()
    svc.add_column.return_value = {'id': 'status', 'title': 'Status', 'type': 'status'}
    ctx = _board_context(svc)
    result = ctx.create_column('Status', 'status', description='State')
    assert isinstance(result, Column)
    assert result.name == 'Status'
    svc.add_column.assert_called_once_with(
        board_id='1',
        title='Status',
        column_type='status',
        description='State',
        defaults=None,
        after_column_id=None,
        capabilities=None,
        column_id=None,
    )


# ** test: change_column_title
def test_board_context_change_column_title():
    from tiferet_monday.domain.board import Column
    svc = Mock()
    svc.change_column_title.return_value = {'id': 'status', 'title': 'State', 'type': 'status'}
    ctx = _board_context(svc)
    result = ctx.change_column_title('status', 'State')
    assert isinstance(result, Column)
    assert result.name == 'State'
    svc.change_column_title.assert_called_once_with(board_id='1', column_id='status', title='State')


# ** test: change_column_metadata
def test_board_context_change_column_metadata():
    from tiferet_monday.domain.board import Column
    svc = Mock()
    svc.change_column_metadata.return_value = {
        'id': 'status',
        'title': 'Status',
        'type': 'status',
        'description': 'Updated',
    }
    ctx = _board_context(svc)
    result = ctx.change_column_metadata('status', 'description', 'Updated')
    assert isinstance(result, Column)
    assert result.description == 'Updated'
    svc.change_column_metadata.assert_called_once_with(
        board_id='1',
        column_id='status',
        column_property='description',
        value='Updated',
    )


# ** test: delete_column
def test_board_context_delete_column():
    from tiferet_monday.domain.board import Column
    svc = Mock()
    svc.delete_column.return_value = {'id': 'status', 'title': 'Status', 'type': 'status'}
    ctx = _board_context(svc)
    result = ctx.delete_column('status')
    assert isinstance(result, Column)
    assert result.id == 'status'
    svc.delete_column.assert_called_once_with(board_id='1', column_id='status')


# *** tests: asset upload contexts

ASSET_CONTEXT_PAYLOAD = {
    'id': '900',
    'name': 'report.txt',
    'file_extension': '.txt',
    'file_size': 11,
}


def _item_context_with_assets(asset_service):
    '''Build an ItemContext with a mocked asset service.'''
    item = Item.model_validate({'id': '10', 'name': 'Task', 'board_id': '1'})
    return ItemContext(
        item=item,
        api_key='test_key',
        board_service=Mock(),
        item_service=Mock(),
        asset_service=asset_service,
    )


# ** test: item_context_add_file_to_column
def test_item_context_add_file_to_column():
    from tiferet_monday.domain.asset import Asset
    svc = Mock()
    svc.add_file_to_column.return_value = ASSET_CONTEXT_PAYLOAD
    ctx = _item_context_with_assets(svc)
    result = ctx.add_file_to_column('files', b'hello world', filename='report.txt')
    assert isinstance(result, Asset)
    assert result.id == '900'
    svc.add_file_to_column.assert_called_once_with(
        item_id='10',
        column_id='files',
        file=b'hello world',
        filename='report.txt',
    )


# ** test: monday_api_context_add_file_to_column
def test_monday_api_context_add_file_to_column():
    from tiferet_monday import MondayApiContext
    from tiferet_monday.domain.asset import Asset
    svc = Mock()
    svc.add_file_to_column.return_value = ASSET_CONTEXT_PAYLOAD
    app = MondayApiContext(api_key='test_key')
    app._asset_service = svc
    result = app.add_file_to_column('10', 'files', 'report.txt')
    assert isinstance(result, Asset)
    svc.add_file_to_column.assert_called_once_with(
        item_id='10',
        column_id='files',
        file='report.txt',
        filename=None,
    )


# ** test: monday_api_context_add_file_to_update
def test_monday_api_context_add_file_to_update():
    from tiferet_monday import MondayApiContext
    from tiferet_monday.domain.asset import Asset
    svc = Mock()
    svc.add_file_to_update.return_value = ASSET_CONTEXT_PAYLOAD
    app = MondayApiContext(api_key='test_key')
    app._asset_service = svc
    result = app.add_file_to_update('200', b'hello world', filename='report.txt')
    assert isinstance(result, Asset)
    assert result.name == 'report.txt'
    svc.add_file_to_update.assert_called_once_with(
        update_id='200',
        file=b'hello world',
        filename='report.txt',
    )


# ** test: monday_context_wires_asset_service
def test_monday_context_wires_asset_service():
    from tiferet_monday import MondayApiContext
    from tiferet_monday.repos.asset import AssetV2Repository
    app = MondayApiContext(api_key='test_key')
    assert isinstance(app._asset_service, AssetV2Repository)


# *** tests: asset read contexts

# ** test: item_context_get_assets
def test_item_context_get_assets():
    from tiferet_monday.domain.asset import Asset
    svc = Mock()
    svc.get_item_assets.return_value = [ASSET_CONTEXT_PAYLOAD]
    ctx = _item_context_with_assets(svc)
    result = ctx.get_assets(assets_source='all', column_ids=['files'])
    assert len(result) == 1
    assert isinstance(result[0], Asset)
    svc.get_item_assets.assert_called_once_with(
        item_id='10',
        assets_source='all',
        column_ids=['files'],
    )


# ** test: item_context_get_assets_defaults
def test_item_context_get_assets_defaults():
    svc = Mock()
    svc.get_item_assets.return_value = []
    ctx = _item_context_with_assets(svc)
    assert ctx.get_assets() == []
    svc.get_item_assets.assert_called_once_with(
        item_id='10',
        assets_source=None,
        column_ids=None,
    )


# ** test: monday_api_context_get_assets
def test_monday_api_context_get_assets():
    from tiferet_monday import MondayApiContext
    from tiferet_monday.domain.asset import Asset
    svc = Mock()
    svc.get_assets.return_value = [ASSET_CONTEXT_PAYLOAD]
    app = MondayApiContext(api_key='test_key')
    app._asset_service = svc
    result = app.get_assets(['900'])
    assert isinstance(result[0], Asset)
    svc.get_assets.assert_called_once_with(ids=['900'])


# ** test: monday_api_context_get_update_assets
def test_monday_api_context_get_update_assets():
    from tiferet_monday import MondayApiContext
    from tiferet_monday.domain.asset import Asset
    svc = Mock()
    svc.get_update_assets.return_value = [ASSET_CONTEXT_PAYLOAD]
    app = MondayApiContext(api_key='test_key')
    app._asset_service = svc
    result = app.get_update_assets('200')
    assert isinstance(result[0], Asset)
    svc.get_update_assets.assert_called_once_with(update_id='200')


# *** tests: update assets contexts

# ** test: item_context_update_assets
def test_item_context_update_assets():
    svc = Mock()
    svc.update_assets_on_item.return_value = {
        'id': '10',
        'name': 'Task',
        'state': 'active',
        'board': {'id': '1'},
        'group': {'id': 'topics'},
    }
    ctx = _item_context_with_assets(svc)
    files = [{'name': 'report.txt', 'file_type': 'asset', 'asset_id': '900'}]
    result = ctx.update_assets('files', files)
    assert isinstance(result, ItemContext)
    assert result.id == '10'
    assert result.board_id == '1'
    assert result.group_id == 'topics'
    svc.update_assets_on_item.assert_called_once_with(
        board_id='1',
        item_id='10',
        column_id='files',
        files=files,
    )


# ** test: monday_api_context_update_assets_on_item
def test_monday_api_context_update_assets_on_item():
    from tiferet_monday import MondayApiContext
    svc = Mock()
    svc.update_assets_on_item.return_value = {
        'id': '10',
        'name': 'Task',
        'board': {'id': '1'},
    }
    app = MondayApiContext(api_key='test_key')
    app._asset_service = svc
    files = [{'name': 'Doc', 'fileType': 'doc', 'objectId': '555'}]
    result = app.update_assets_on_item('1', '10', 'files', files)
    assert isinstance(result, Item)
    assert result.board_id == '1'
    svc.update_assets_on_item.assert_called_once_with(
        board_id='1',
        item_id='10',
        column_id='files',
        files=files,
    )


# *** tests: filtered item queries on board context and app

# ** test: get_items_page_with_query_params
def test_board_context_get_items_page_with_query_params():
    svc = Mock()
    svc.query_items_page.return_value = _raw_page(['10'])
    ctx = _board_context(svc)
    query_params = {'rules': [{'column_id': 'name', 'compare_value': ['tiferet'], 'operator': 'contains_text'}]}
    page = ctx.get_items_page(limit=5, query_params=query_params)
    assert [i.id for i in page.items] == ['10']
    assert isinstance(page.items[0], ItemContext)
    svc.query_items_page.assert_called_once_with(board_id='1', limit=5, cursor=None, query_params=query_params)


# ** test: iter_items_with_query_params_first_page_only
def test_board_context_iter_items_with_query_params_first_page_only():
    svc = Mock()
    svc.query_items_page.side_effect = [_raw_page(['10', '11'], cursor='abc'), _raw_page(['12'])]
    ctx = _board_context(svc)
    query_params = {'operator': 'or', 'rules': [{'column_id': 'name', 'compare_value': ['tiferet'], 'operator': 'contains_text'}]}
    items = list(ctx.iter_items(page_size=2, query_params=query_params))
    assert [i.id for i in items] == ['10', '11', '12']
    calls = svc.query_items_page.call_args_list
    assert calls[0].kwargs == {'board_id': '1', 'limit': 2, 'cursor': None, 'query_params': query_params}
    assert calls[1].kwargs == {'board_id': '1', 'limit': 2, 'cursor': 'abc'}


# ** test: get_items_page_by_column_values
def test_board_context_get_items_page_by_column_values():
    from tiferet_monday.contexts.board import BoardItemPage
    svc = Mock()
    svc.query_items_page_by_column_values.return_value = _raw_page(['10'], cursor='cur1')
    ctx = _board_context(svc)
    columns = [{'column_id': 'name', 'column_values': ['tiferet']}]
    page = ctx.get_items_page_by_column_values(columns=columns, limit=5)
    assert isinstance(page, BoardItemPage)
    assert isinstance(page.items[0], ItemContext)
    assert page.cursor == 'cur1'
    assert page.has_more is True
    svc.query_items_page_by_column_values.assert_called_once_with(board_id='1', columns=columns, limit=5, cursor=None)


# ** test: iter_items_by_column_values_multi_page
def test_board_context_iter_items_by_column_values_multi_page():
    svc = Mock()
    svc.query_items_page_by_column_values.side_effect = [_raw_page(['10', '11'], cursor='cur1'), _raw_page(['12'])]
    ctx = _board_context(svc)
    columns = [{'column_id': 'dropdown', 'column_values': ['Python']}]
    items = list(ctx.iter_items_by_column_values(columns=columns, page_size=2))
    assert [i.id for i in items] == ['10', '11', '12']
    calls = svc.query_items_page_by_column_values.call_args_list
    assert calls[0].kwargs == {'board_id': '1', 'columns': columns, 'limit': 2, 'cursor': None}
    assert calls[1].kwargs == {'board_id': '1', 'columns': None, 'limit': 2, 'cursor': 'cur1'}


# ** test: iter_items_by_column_values_max_items_zero
def test_board_context_iter_items_by_column_values_max_items_zero():
    svc = Mock()
    ctx = _board_context(svc)
    assert list(ctx.iter_items_by_column_values(columns=[], max_items=0)) == []
    svc.query_items_page_by_column_values.assert_not_called()


# ** test: monday_api_context_filtered_item_queries
def test_monday_api_context_filtered_item_queries():
    from tiferet_monday.contexts.app import MondayApiContext
    from tiferet_monday.contexts.board import BoardItemPage
    board_svc = Mock()
    board_svc.query_items_page.return_value = _raw_page(['10'])
    board_svc.query_items_page_by_column_values.return_value = _raw_page(['11'], cursor='cur1')
    app = MondayApiContext.__new__(MondayApiContext)
    app._api_key = 'test_key'
    app._board_service = board_svc
    app._item_service = Mock()
    query_params = {'rules': [{'column_id': 'name', 'compare_value': ['tiferet'], 'operator': 'contains_text'}]}
    page = app.get_items_page(board_id='1', limit=5, query_params=query_params)
    assert isinstance(page, BoardItemPage)
    assert [i.id for i in page.items] == ['10']
    board_svc.query_items_page.assert_called_once_with(board_id='1', limit=5, cursor=None, query_params=query_params)
    columns = [{'column_id': 'name', 'column_values': ['tiferet']}]
    page = app.get_items_page_by_column_values(board_id='1', columns=columns, limit=5)
    assert [i.id for i in page.items] == ['11']
    assert isinstance(page.items[0], ItemContext)
    board_svc.query_items_page_by_column_values.assert_called_once_with(board_id='1', columns=columns, limit=5, cursor=None)


# *** tests: item context lifecycle

ITEM_PAYLOAD = {
    'id': '10',
    'name': 'Task',
    'state': 'active',
    'board': {'id': '1'},
    'group': {'id': 'topics'},
}


# ** test: duplicate
def test_item_context_duplicate():
    svc = Mock()
    svc.duplicate_item.return_value = dict(ITEM_PAYLOAD, id='20')
    ctx = _item_context(svc)
    result = ctx.duplicate(with_updates=True)
    assert isinstance(result, ItemContext)
    assert result.id == '20'
    assert result.board_id == '1'
    svc.duplicate_item.assert_called_once_with(board_id='1', item_id='10', with_updates=True)


# ** test: move_to_board
def test_item_context_move_to_board():
    svc = Mock()
    svc.move_item_to_board.return_value = dict(ITEM_PAYLOAD, board={'id': '2'}, group={'id': 'done'})
    ctx = _item_context(svc)
    mapping = [{'source': 'status', 'target': 'status_2'}]
    result = ctx.move_to_board(board_id='2', group_id='done', columns_mapping=mapping)
    assert result.board_id == '2'
    assert result.group_id == 'done'
    svc.move_item_to_board.assert_called_once_with(
        item_id='10',
        board_id='2',
        group_id='done',
        columns_mapping=mapping,
        subitems_columns_mapping=None,
    )


# ** test: change_position
def test_item_context_change_position():
    svc = Mock()
    svc.change_item_position.return_value = dict(ITEM_PAYLOAD, group={'id': 'done'})
    ctx = _item_context(svc)
    result = ctx.change_position(group_id='done', group_top=True)
    assert result.group_id == 'done'
    svc.change_item_position.assert_called_once_with(
        item_id='10',
        group_id='done',
        group_top=True,
        position_relative_method=None,
        relative_to=None,
    )


# ** test: clear_updates
def test_item_context_clear_updates():
    svc = Mock()
    svc.clear_item_updates.return_value = ITEM_PAYLOAD
    ctx = _item_context(svc)
    result = ctx.clear_updates()
    assert isinstance(result, ItemContext)
    assert result.id == '10'
    svc.clear_item_updates.assert_called_once_with(item_id='10')


# *** tests: json column value and label options on contexts

# ** test: change_json_column_value
def test_item_context_change_json_column_value():
    svc = Mock()
    svc.change_column_value.return_value = ITEM_PAYLOAD
    ctx = _item_context(svc)
    result = ctx.change_json_column_value('status', {'label': 'Done'}, create_labels_if_missing=True)
    assert isinstance(result, ItemContext)
    assert result.id == '10'
    svc.change_column_value.assert_called_once_with(
        item_id='10',
        board_id='1',
        column_id='status',
        value={'label': 'Done'},
        create_labels_if_missing=True,
    )


# ** test: change_column_value_remains_simple
def test_item_context_change_column_value_remains_simple():
    svc = Mock()
    svc.change_simple_column_value.return_value = ITEM_PAYLOAD
    ctx = _item_context(svc)
    result = ctx.change_column_value('text', 'hello')
    assert result.id == '10'
    svc.change_simple_column_value.assert_called_once_with(item_id='10', board_id='1', column_id='text', value='hello')
    svc.change_column_value.assert_not_called()


# ** test: change_column_value_create_labels
def test_item_context_change_column_value_create_labels():
    svc = Mock()
    svc.change_simple_column_value.return_value = ITEM_PAYLOAD
    ctx = _item_context(svc)
    ctx.change_column_value('status', 'New', create_labels_if_missing=True)
    svc.change_simple_column_value.assert_called_once_with(
        item_id='10', board_id='1', column_id='status', value='New', create_labels_if_missing=True,
    )


# ** test: change_multiple_column_values_create_labels
def test_item_context_change_multiple_column_values_create_labels():
    svc = Mock()
    svc.change_multiple_column_values.return_value = ITEM_PAYLOAD
    ctx = _item_context(svc)
    ctx.change_multiple_column_values({'status': 'New'}, create_labels_if_missing=True)
    svc.change_multiple_column_values.assert_called_once_with(
        item_id='10', board_id='1', column_values={'status': 'New'}, create_labels_if_missing=True,
    )


# ** test: create_subitem_create_labels
def test_item_context_create_subitem_create_labels():
    svc = Mock()
    svc.create_subitem.return_value = dict(ITEM_PAYLOAD, id='30')
    ctx = _item_context(svc)
    result = ctx.create_subitem('Sub', create_labels_if_missing=True)
    assert result.id == '30'
    svc.create_subitem.assert_called_once_with(
        parent_item_id='10', item_name='Sub', column_values=None, create_labels_if_missing=True,
    )


# ** test: board_context_create_item_positioning
def test_board_context_create_item_positioning():
    svc = Mock()
    svc.create_item.return_value = {'id': '11', 'name': 'New', 'board': {'id': '1'}, 'group': {'id': 'topics'}}
    ctx = _board_context(svc)
    result = ctx.create_item('New', position_relative_method='after_at', relative_to='10', create_labels_if_missing=True)
    assert isinstance(result, ItemContext)
    assert result.id == '11'
    svc.create_item.assert_called_once_with(
        board_id='1',
        item_name='New',
        group_id=None,
        column_values=None,
        create_labels_if_missing=True,
        position_relative_method='after_at',
        relative_to='10',
    )


# *** tests: bulk item lifecycle on board context and app

# ** test: board_context_bulk_archive_items
def test_board_context_bulk_archive_items():
    from tiferet_monday.domain.item import BulkItemOperationResult
    item_svc = Mock()
    item_svc.bulk_archive_items.return_value = {'job_id': 'job-1'}
    ctx = _board_context(Mock())
    ctx._item_service = item_svc
    result = ctx.bulk_archive_items(['10', '11'])
    assert isinstance(result, BulkItemOperationResult)
    assert result.job_id == 'job-1'
    item_svc.bulk_archive_items.assert_called_once_with(board_id='1', item_ids=['10', '11'])


# ** test: board_context_bulk_delete_items
def test_board_context_bulk_delete_items():
    from tiferet_monday.domain.item import BulkItemOperationResult
    item_svc = Mock()
    item_svc.bulk_delete_items.return_value = {'job_id': 'job-2'}
    ctx = _board_context(Mock())
    ctx._item_service = item_svc
    result = ctx.bulk_delete_items(['10'])
    assert isinstance(result, BulkItemOperationResult)
    assert result.job_id == 'job-2'
    item_svc.bulk_delete_items.assert_called_once_with(board_id='1', item_ids=['10'])


# ** test: monday_api_context_bulk_items
def test_monday_api_context_bulk_items():
    from tiferet_monday.contexts.app import MondayApiContext
    from tiferet_monday.domain.item import BulkItemOperationResult
    item_svc = Mock()
    item_svc.bulk_archive_items.return_value = {'job_id': 'job-1'}
    item_svc.bulk_delete_items.return_value = {'job_id': 'job-2'}
    app = MondayApiContext.__new__(MondayApiContext)
    app._api_key = 'test_key'
    app._item_service = item_svc
    archived = app.bulk_archive_items(board_id='1', item_ids=['10'])
    deleted = app.bulk_delete_items(board_id='1', item_ids=['11'])
    assert isinstance(archived, BulkItemOperationResult) and archived.job_id == 'job-1'
    assert isinstance(deleted, BulkItemOperationResult) and deleted.job_id == 'job-2'
    item_svc.bulk_archive_items.assert_called_once_with(board_id='1', item_ids=['10'])
    item_svc.bulk_delete_items.assert_called_once_with(board_id='1', item_ids=['11'])


# *** tests: doc read contexts

DOC_CONTEXT_PAYLOAD = {
    'id': '123',
    'object_id': '456',
    'name': 'Spec',
    'doc_kind': 'public',
    'workspace_id': '7',
    'doc_folder_id': '3',
    'url': 'https://example.monday.com/docs/456',
    'relative_url': '/docs/456',
}


def _doc_context(doc_service):
    '''Build a DocContext with a mocked doc service.'''
    from tiferet_monday.contexts.doc import DocContext
    from tiferet_monday.domain.doc import Document
    return DocContext(
        document=Document.model_validate(DOC_CONTEXT_PAYLOAD),
        api_key='test_key',
        doc_service=doc_service,
    )


# ** test: doc_context_properties
def test_doc_context_properties():
    ctx = _doc_context(Mock())
    assert ctx.id == '123'
    assert ctx.object_id == '456'
    assert ctx.name == 'Spec'
    assert ctx.doc_kind == 'public'
    assert ctx.workspace_id == '7'
    assert ctx.doc_folder_id == '3'
    assert ctx.url == 'https://example.monday.com/docs/456'
    assert ctx.relative_url == '/docs/456'
    assert ctx.document.name == 'Spec'


# ** test: doc_context_get_blocks
def test_doc_context_get_blocks():
    from tiferet_monday.domain.doc import DocumentBlock
    svc = Mock()
    svc.query_doc_blocks.return_value = [{'id': 'b1', 'type': 'normal text'}]
    ctx = _doc_context(svc)
    result = ctx.get_blocks(limit=5, page=1)
    assert isinstance(result[0], DocumentBlock)
    svc.query_doc_blocks.assert_called_once_with(doc_id='123', limit=5, page=1)


# ** test: monday_api_context_get_docs
def test_monday_api_context_get_docs():
    from tiferet_monday import MondayApiContext, DocContext
    svc = Mock()
    svc.query_docs.return_value = [DOC_CONTEXT_PAYLOAD]
    app = MondayApiContext(api_key='test_key')
    app._doc_service = svc
    result = app.get_docs(limit=5)
    assert isinstance(result[0], DocContext)
    assert result[0].id == '123'
    assert result[0]._doc_service is svc
    svc.query_docs.assert_called_once_with(
        ids=None,
        object_ids=None,
        workspace_ids=None,
        limit=5,
        page=None,
        order_by=None,
    )


# ** test: monday_api_context_get_docs_empty
def test_monday_api_context_get_docs_empty():
    from tiferet_monday import MondayApiContext
    svc = Mock()
    svc.query_docs.return_value = []
    app = MondayApiContext(api_key='test_key')
    app._doc_service = svc
    assert app.get_docs(limit=5) == []


# ** test: monday_api_context_get_doc
def test_monday_api_context_get_doc():
    from tiferet_monday import MondayApiContext, DocContext
    svc = Mock()
    svc.query_docs.return_value = [DOC_CONTEXT_PAYLOAD]
    app = MondayApiContext(api_key='test_key')
    app._doc_service = svc
    result = app.get_doc('123')
    assert isinstance(result, DocContext)
    assert result.object_id == '456'
    svc.query_docs.return_value = []
    assert app.get_doc('999') is None


# ** test: monday_context_wires_doc_service
def test_monday_context_wires_doc_service():
    from tiferet_monday import MondayApiContext
    from tiferet_monday.repos.doc import DocV2Repository
    app = MondayApiContext(api_key='test_key')
    assert isinstance(app._doc_service, DocV2Repository)


# *** tests: doc lifecycle contexts

# ** test: monday_api_context_create_doc
def test_monday_api_context_create_doc():
    from tiferet_monday import MondayApiContext, DocContext
    svc = Mock()
    svc.create_doc.return_value = DOC_CONTEXT_PAYLOAD
    app = MondayApiContext(api_key='test_key')
    app._doc_service = svc
    location = {'workspace': {'workspace_id': '7', 'name': 'Spec'}}
    result = app.create_doc(location)
    assert isinstance(result, DocContext)
    assert result.id == '123'
    svc.create_doc.assert_called_once_with(location=location, doc_owner_ids=None)


# ** test: doc_context_update_name
def test_doc_context_update_name():
    from tiferet_monday.contexts.doc import DocContext
    svc = Mock()
    svc.update_doc_name.return_value = dict(DOC_CONTEXT_PAYLOAD, name='Renamed')
    ctx = _doc_context(svc)
    result = ctx.update_name('Renamed')
    assert isinstance(result, DocContext)
    assert result.name == 'Renamed'
    assert result._doc_service is svc
    svc.update_doc_name.assert_called_once_with(doc_id='123', name='Renamed')


# ** test: doc_context_duplicate
def test_doc_context_duplicate():
    from tiferet_monday.contexts.doc import DocContext
    svc = Mock()
    svc.duplicate_doc.return_value = dict(DOC_CONTEXT_PAYLOAD, id='124')
    ctx = _doc_context(svc)
    result = ctx.duplicate('duplicate_doc_with_content')
    assert isinstance(result, DocContext)
    assert result.id == '124'
    svc.duplicate_doc.assert_called_once_with(doc_id='123', duplicate_type='duplicate_doc_with_content')


# ** test: doc_context_delete
def test_doc_context_delete():
    svc = Mock()
    svc.delete_doc.return_value = {'success': True}
    ctx = _doc_context(svc)
    assert ctx.delete() is ctx
    svc.delete_doc.assert_called_once_with(doc_id='123')
    svc.delete_doc.return_value = dict(DOC_CONTEXT_PAYLOAD, name='Deleted Spec')
    assert ctx.delete().name == 'Deleted Spec'


# *** tests: doc block contexts

# ** test: doc_context_create_block
def test_doc_context_create_block():
    from tiferet_monday.domain.doc import DocumentBlock
    svc = Mock()
    svc.create_doc_block.return_value = {'id': 'b1', 'type': 'normal_text'}
    ctx = _doc_context(svc)
    content = {'deltaFormat': [{'insert': 'Hello'}]}
    result = ctx.create_block('normal_text', content, after_block_id='b0', parent_block_id='p1')
    assert isinstance(result, DocumentBlock)
    svc.create_doc_block.assert_called_once_with(
        doc_id='123',
        block_type='normal_text',
        content=content,
        after_block_id='b0',
        parent_block_id='p1',
    )


# ** test: doc_context_create_blocks
def test_doc_context_create_blocks():
    svc = Mock()
    svc.create_doc_blocks.return_value = [{'id': 'b1'}]
    ctx = _doc_context(svc)
    blocks_input = [{'divider_block': {}}]
    result = ctx.create_blocks(blocks_input, after_block_id='b0')
    assert result[0].id == 'b1'
    svc.create_doc_blocks.assert_called_once_with(doc_id='123', blocks_input=blocks_input, after_block_id='b0')


# ** test: doc_context_update_block
def test_doc_context_update_block():
    svc = Mock()
    svc.update_doc_block.return_value = {'id': 'b1'}
    ctx = _doc_context(svc)
    assert ctx.update_block('b1', '{}').id == 'b1'
    svc.update_doc_block.assert_called_once_with(block_id='b1', content='{}')


# ** test: doc_context_delete_block
def test_doc_context_delete_block():
    svc = Mock()
    svc.delete_doc_block.return_value = {'id': 'b1'}
    ctx = _doc_context(svc)
    assert ctx.delete_block('b1') == {'id': 'b1'}
    svc.delete_doc_block.assert_called_once_with(block_id='b1')


# ** test: doc_context_delete_blocks
def test_doc_context_delete_blocks():
    svc = Mock()
    svc.delete_doc_blocks.return_value = [{'id': 'b1'}]
    ctx = _doc_context(svc)
    assert ctx.delete_blocks(['b1']) == [{'id': 'b1'}]
    svc.delete_doc_blocks.assert_called_once_with(block_ids=['b1'])


# *** tests: doc markdown and html interop contexts

# ** test: doc_context_export_markdown
def test_doc_context_export_markdown():
    from tiferet_monday.domain.doc import ExportMarkdownResult
    svc = Mock()
    svc.export_markdown_from_doc.return_value = {'success': True, 'markdown': '# Title'}
    ctx = _doc_context(svc)
    result = ctx.export_markdown()
    assert isinstance(result, ExportMarkdownResult)
    assert result.markdown == '# Title'
    svc.export_markdown_from_doc.assert_called_once_with(doc_id='123', block_ids=None)


# ** test: doc_context_add_markdown
def test_doc_context_add_markdown():
    from tiferet_monday.domain.doc import DocBlocksFromMarkdownResult
    svc = Mock()
    svc.add_content_to_doc_from_markdown.return_value = {'success': True, 'block_ids': ['b1']}
    ctx = _doc_context(svc)
    result = ctx.add_markdown('# Title', after_block_id='b0')
    assert isinstance(result, DocBlocksFromMarkdownResult)
    assert result.block_ids == ['b1']
    svc.add_content_to_doc_from_markdown.assert_called_once_with(doc_id='123', markdown='# Title', after_block_id='b0')


# ** test: monday_api_context_import_doc_from_html
def test_monday_api_context_import_doc_from_html():
    from tiferet_monday import MondayApiContext
    from tiferet_monday.domain.doc import ImportDocFromHtmlResult
    svc = Mock()
    svc.import_doc_from_html.return_value = {'success': True, 'doc_id': '123'}
    app = MondayApiContext(api_key='test_key')
    app._doc_service = svc
    result = app.import_doc_from_html('7', '<h1>Title</h1>', kind='share', folder_id='3', title='Title')
    assert isinstance(result, ImportDocFromHtmlResult)
    assert result.doc_id == '123'
    svc.import_doc_from_html.assert_called_once_with(
        workspace_id='7',
        html='<h1>Title</h1>',
        kind='share',
        folder_id='3',
        title='Title',
    )


# ** test: item_context_create_update
def test_item_context_create_update():
    from tiferet_monday.domain.item import Update
    update_svc = Mock()
    update_svc.create_update.return_value = {'id': '2', 'body': 'Reply'}
    ctx = _item_context(Mock())
    ctx._update_service = update_svc
    mentions = [{'id': '123', 'type': 'User'}]
    result = ctx.create_update('Reply', parent_id='9', mentions_list=mentions, original_creation_date='2026-01-01', use_app_info=False)
    assert isinstance(result, Update)
    assert result.body == 'Reply'
    update_svc.create_update.assert_called_once_with(
        item_id='10',
        body='Reply',
        parent_id='9',
        mentions_list=mentions,
        original_creation_date='2026-01-01',
        use_app_info=False,
    )


# ** test: monday_api_context_get_updates
def test_monday_api_context_get_updates():
    from tiferet_monday import MondayApiContext
    from tiferet_monday.domain.item import Update
    svc = Mock()
    svc.query_updates.return_value = [{'id': '1', 'body': 'Hi'}]
    app = MondayApiContext(api_key='test_key')
    app._update_service = svc
    result = app.get_updates(limit=5, ids=['1'], from_date='2026-01-01', to_date='2026-12-31')
    assert isinstance(result[0], Update)
    svc.query_updates.assert_called_once_with(
        item_id=None,
        limit=5,
        page=1,
        ids=['1'],
        from_date='2026-01-01',
        to_date='2026-12-31',
    )


# ** test: monday_api_context_create_update
def test_monday_api_context_create_update():
    from tiferet_monday import MondayApiContext
    from tiferet_monday.domain.item import Update
    svc = Mock()
    svc.create_update.return_value = {'id': '2', 'body': 'Comment'}
    app = MondayApiContext(api_key='test_key')
    app._update_service = svc
    result = app.create_update('100', 'Comment', parent_id='9')
    assert isinstance(result, Update)
    svc.create_update.assert_called_once_with(
        item_id='100',
        body='Comment',
        parent_id='9',
        mentions_list=None,
        original_creation_date=None,
        use_app_info=None,
    )


# ** test: item_context_edit_and_delete_update
def test_item_context_edit_and_delete_update():
    from tiferet_monday.domain.item import Update
    update_svc = Mock()
    update_svc.edit_update.return_value = {'id': '1', 'body': 'Edited'}
    update_svc.delete_update.return_value = {'id': '1'}
    ctx = _item_context(Mock())
    ctx._update_service = update_svc
    edited = ctx.edit_update('1', 'Edited')
    assert isinstance(edited, Update)
    assert edited.body == 'Edited'
    deleted = ctx.delete_update('1')
    assert deleted == {'id': '1'}
    update_svc.edit_update.assert_called_once_with(update_id='1', body='Edited')
    update_svc.delete_update.assert_called_once_with(update_id='1')


# ** test: monday_api_context_edit_and_delete_update
def test_monday_api_context_edit_and_delete_update():
    from tiferet_monday import MondayApiContext
    from tiferet_monday.domain.item import Update
    svc = Mock()
    svc.edit_update.return_value = {'id': '1', 'body': 'Edited'}
    svc.delete_update.return_value = {'id': '1'}
    app = MondayApiContext(api_key='test_key')
    app._update_service = svc
    edited = app.edit_update('1', 'Edited')
    assert isinstance(edited, Update)
    assert app.delete_update('1') == {'id': '1'}
    svc.edit_update.assert_called_once_with(update_id='1', body='Edited')
    svc.delete_update.assert_called_once_with(update_id='1')


# ** test: item_context_reactions_and_pins
def test_item_context_reactions_and_pins():
    from tiferet_monday.domain.item import Update
    update_svc = Mock()
    update_svc.like_update.return_value = {'id': '1'}
    update_svc.unlike_update.return_value = {'id': '1'}
    update_svc.pin_to_top.return_value = {'id': '1'}
    update_svc.unpin_from_top.return_value = {'id': '1'}
    ctx = _item_context(Mock())
    ctx._update_service = update_svc
    assert isinstance(ctx.like_update('1', reaction_type='Like'), Update)
    assert isinstance(ctx.unlike_update('1'), Update)
    assert isinstance(ctx.pin_update('1'), Update)
    assert isinstance(ctx.unpin_update('1'), Update)
    update_svc.like_update.assert_called_once_with(update_id='1', reaction_type='Like')
    update_svc.unlike_update.assert_called_once_with(update_id='1')
    update_svc.pin_to_top.assert_called_once_with(update_id='1', item_id='10')
    update_svc.unpin_from_top.assert_called_once_with(update_id='1', item_id='10')


# ** test: monday_api_context_reactions_and_pins
def test_monday_api_context_reactions_and_pins():
    from tiferet_monday import MondayApiContext
    from tiferet_monday.domain.item import Update
    svc = Mock()
    svc.like_update.return_value = {'id': '1'}
    svc.unlike_update.return_value = {'id': '1'}
    svc.pin_to_top.return_value = {'id': '1'}
    svc.unpin_from_top.return_value = {'id': '1'}
    app = MondayApiContext(api_key='test_key')
    app._update_service = svc
    assert isinstance(app.like_update('1'), Update)
    assert isinstance(app.unlike_update('1'), Update)
    assert isinstance(app.pin_update('1', item_id='10'), Update)
    assert isinstance(app.unpin_update('1'), Update)
    svc.like_update.assert_called_once_with(update_id='1', reaction_type=None)
    svc.unlike_update.assert_called_once_with(update_id='1')
    svc.pin_to_top.assert_called_once_with(update_id='1', item_id='10')
    svc.unpin_from_top.assert_called_once_with(update_id='1', item_id=None)


# *** tests: workspace contexts

WS_CONTEXT_PAYLOAD = {
    'id': '10234662',
    'name': 'Projects',
    'kind': 'open',
    'description': 'Project workspace',
    'state': 'active',
    'created_at': '2026-01-01',
    'is_default_workspace': True,
}


def _workspace_context(workspace_service):
    '''Build a WorkspaceContext with a mocked workspace service.'''
    from tiferet_monday.contexts.workspace import WorkspaceContext
    from tiferet_monday.domain.workspace import Workspace
    return WorkspaceContext(
        workspace=Workspace.model_validate(WS_CONTEXT_PAYLOAD),
        api_key='test_key',
        workspace_service=workspace_service,
    )


# ** test: workspace_context_properties
def test_workspace_context_properties():
    ctx = _workspace_context(Mock())
    assert ctx.id == '10234662'
    assert ctx.name == 'Projects'
    assert ctx.kind == 'open'
    assert ctx.description == 'Project workspace'
    assert ctx.state == 'active'
    assert ctx.created_at == '2026-01-01'
    assert ctx.is_default_workspace is True
    assert ctx.workspace.name == 'Projects'


# ** test: workspace_context_update
def test_workspace_context_update():
    from tiferet_monday import WorkspaceContext
    svc = Mock()
    svc.update_workspace.return_value = dict(WS_CONTEXT_PAYLOAD, name='Renamed')
    ctx = _workspace_context(svc)
    result = ctx.update({'name': 'Renamed'})
    assert isinstance(result, WorkspaceContext)
    assert result.name == 'Renamed'
    assert result._workspace_service is svc
    svc.update_workspace.assert_called_once_with(workspace_id='10234662', attributes={'name': 'Renamed'})


# ** test: workspace_context_delete
def test_workspace_context_delete():
    svc = Mock()
    svc.delete_workspace.return_value = {'id': '10234662'}
    ctx = _workspace_context(svc)
    result = ctx.delete()
    assert result is ctx
    svc.delete_workspace.assert_called_once_with(workspace_id='10234662')


# ** test: monday_api_context_get_workspaces
def test_monday_api_context_get_workspaces():
    from tiferet_monday import MondayApiContext, WorkspaceContext
    svc = Mock()
    svc.get_workspaces.return_value = [WS_CONTEXT_PAYLOAD]
    app = MondayApiContext(api_key='test_key')
    app._workspace_service = svc
    result = app.get_workspaces(limit=10)
    assert isinstance(result[0], WorkspaceContext)
    assert result[0].id == '10234662'
    assert result[0]._workspace_service is svc
    svc.get_workspaces.assert_called_once_with(
        ids=None,
        kind=None,
        limit=10,
        page=1,
        state=None,
        order_by=None,
        membership_kind=None,
        query_params=None,
    )


# ** test: monday_api_context_get_workspaces_filters
def test_monday_api_context_get_workspaces_filters():
    from tiferet_monday import MondayApiContext
    svc = Mock()
    svc.get_workspaces.return_value = []
    app = MondayApiContext(api_key='test_key')
    app._workspace_service = svc
    assert app.get_workspaces(kind='open', state='all', order_by='created_at', membership_kind='all', query_params={'account_product_kind': 'core'}, page=2) == []
    svc.get_workspaces.assert_called_once_with(
        ids=None,
        kind='open',
        limit=25,
        page=2,
        state='all',
        order_by='created_at',
        membership_kind='all',
        query_params={'account_product_kind': 'core'},
    )


# ** test: monday_api_context_get_workspace
def test_monday_api_context_get_workspace():
    from tiferet_monday import MondayApiContext, WorkspaceContext
    svc = Mock()
    svc.get_workspaces.return_value = [WS_CONTEXT_PAYLOAD]
    app = MondayApiContext(api_key='test_key')
    app._workspace_service = svc
    result = app.get_workspace('10234662')
    assert isinstance(result, WorkspaceContext)
    assert result.name == 'Projects'
    svc.get_workspaces.return_value = []
    assert app.get_workspace('999') is None


# ** test: monday_api_context_create_workspace
def test_monday_api_context_create_workspace():
    from tiferet_monday import MondayApiContext, WorkspaceContext
    svc = Mock()
    svc.create_workspace.return_value = WS_CONTEXT_PAYLOAD
    app = MondayApiContext(api_key='test_key')
    app._workspace_service = svc
    result = app.create_workspace(name='Projects', account_product_id='55')
    assert isinstance(result, WorkspaceContext)
    assert result.id == '10234662'
    svc.create_workspace.assert_called_once_with(name='Projects', kind='open', description=None, account_product_id='55')


# ** test: monday_api_context_update_workspace
def test_monday_api_context_update_workspace():
    from tiferet_monday import MondayApiContext, WorkspaceContext
    svc = Mock()
    svc.update_workspace.return_value = dict(WS_CONTEXT_PAYLOAD, description='Updated')
    app = MondayApiContext(api_key='test_key')
    app._workspace_service = svc
    result = app.update_workspace('10234662', {'description': 'Updated'})
    assert isinstance(result, WorkspaceContext)
    assert result.description == 'Updated'
    svc.update_workspace.assert_called_once_with(workspace_id='10234662', attributes={'description': 'Updated'})


# ** test: monday_api_context_delete_workspace
def test_monday_api_context_delete_workspace():
    from tiferet_monday import MondayApiContext
    svc = Mock()
    svc.delete_workspace.return_value = {'id': '10234662'}
    app = MondayApiContext(api_key='test_key')
    app._workspace_service = svc
    assert app.delete_workspace('10234662') == {'id': '10234662'}
    svc.delete_workspace.assert_called_once_with(workspace_id='10234662')


# ** test: monday_context_wires_workspace_service
def test_monday_context_wires_workspace_service():
    from tiferet_monday import MondayApiContext
    from tiferet_monday.repos.workspace import WorkspaceV2Repository
    app = MondayApiContext(api_key='test_key')
    assert isinstance(app._workspace_service, WorkspaceV2Repository)


# *** tests: folder contexts

FOLDER_CONTEXT_PAYLOAD = {
    'id': '100',
    'name': 'Specs',
    'workspace': {'id': '10234662', 'name': 'Projects'},
}


# ** test: workspace_context_get_folders
def test_workspace_context_get_folders():
    from tiferet_monday.domain.workspace import Folder
    svc = Mock()
    svc.get_folders.return_value = [FOLDER_CONTEXT_PAYLOAD]
    ctx = _workspace_context(svc)
    result = ctx.get_folders(limit=10)
    assert isinstance(result[0], Folder)
    svc.get_folders.assert_called_once_with(workspace_ids=['10234662'], ids=None, limit=10, page=1)


# ** test: workspace_context_create_folder
def test_workspace_context_create_folder():
    from tiferet_monday.domain.workspace import Folder
    svc = Mock()
    svc.create_folder.return_value = FOLDER_CONTEXT_PAYLOAD
    ctx = _workspace_context(svc)
    result = ctx.create_folder('Specs', color='BRIGHT_BLUE')
    assert isinstance(result, Folder)
    svc.create_folder.assert_called_once_with(name='Specs', workspace_id='10234662', color='BRIGHT_BLUE', parent_folder_id=None, custom_icon=None, font_weight=None)


# ** test: workspace_context_update_folder
def test_workspace_context_update_folder():
    from tiferet_monday.domain.workspace import Folder
    svc = Mock()
    svc.update_folder.return_value = dict(FOLDER_CONTEXT_PAYLOAD, name='Renamed')
    ctx = _workspace_context(svc)
    result = ctx.update_folder('100', name='Renamed')
    assert isinstance(result, Folder)
    assert result.name == 'Renamed'
    svc.update_folder.assert_called_once_with(folder_id='100', name='Renamed', color=None, parent_folder_id=None, workspace_id=None, custom_icon=None, font_weight=None, position=None, account_product_id=None)


# ** test: workspace_context_delete_folder
def test_workspace_context_delete_folder():
    from tiferet_monday.domain.workspace import Folder
    svc = Mock()
    svc.delete_folder.return_value = FOLDER_CONTEXT_PAYLOAD
    ctx = _workspace_context(svc)
    result = ctx.delete_folder('100')
    assert isinstance(result, Folder)
    svc.delete_folder.assert_called_once_with(folder_id='100')


# ** test: monday_api_context_get_folders
def test_monday_api_context_get_folders():
    from tiferet_monday import MondayApiContext
    from tiferet_monday.domain.workspace import Folder
    svc = Mock()
    svc.get_folders.return_value = [FOLDER_CONTEXT_PAYLOAD]
    app = MondayApiContext(api_key='test_key')
    app._workspace_service = svc
    result = app.get_folders(limit=10)
    assert isinstance(result[0], Folder)
    svc.get_folders.assert_called_once_with(workspace_ids=None, ids=None, limit=10, page=1)


# ** test: monday_api_context_create_folder
def test_monday_api_context_create_folder():
    from tiferet_monday import MondayApiContext
    from tiferet_monday.domain.workspace import Folder
    svc = Mock()
    svc.create_folder.return_value = FOLDER_CONTEXT_PAYLOAD
    app = MondayApiContext(api_key='test_key')
    app._workspace_service = svc
    result = app.create_folder(name='Specs', workspace_id='10234662')
    assert isinstance(result, Folder)
    svc.create_folder.assert_called_once_with(name='Specs', workspace_id='10234662', color=None, parent_folder_id=None, custom_icon=None, font_weight=None)


# ** test: monday_api_context_update_folder
def test_monday_api_context_update_folder():
    from tiferet_monday import MondayApiContext
    from tiferet_monday.domain.workspace import Folder
    svc = Mock()
    svc.update_folder.return_value = FOLDER_CONTEXT_PAYLOAD
    app = MondayApiContext(api_key='test_key')
    app._workspace_service = svc
    result = app.update_folder('100', parent_folder_id='99')
    assert isinstance(result, Folder)
    svc.update_folder.assert_called_once_with(folder_id='100', name=None, color=None, parent_folder_id='99', workspace_id=None, custom_icon=None, font_weight=None, position=None, account_product_id=None)


# ** test: monday_api_context_delete_folder
def test_monday_api_context_delete_folder():
    from tiferet_monday import MondayApiContext
    from tiferet_monday.domain.workspace import Folder
    svc = Mock()
    svc.delete_folder.return_value = FOLDER_CONTEXT_PAYLOAD
    app = MondayApiContext(api_key='test_key')
    app._workspace_service = svc
    result = app.delete_folder('100')
    assert isinstance(result, Folder)
    svc.delete_folder.assert_called_once_with(folder_id='100')

# *** tests: webhook contexts

WEBHOOK_PAYLOAD = {'id': '60', 'board_id': '18443820909', 'event': 'create_item', 'config': None}


def _board_context_with_webhooks(webhook_service):
    '''Build a BoardContext with a mocked webhook service.'''
    from tiferet_monday.contexts.board import BoardContext
    from tiferet_monday.domain.board import Board
    board = Board.model_validate({'id': '18443820909', 'name': 'Project Board'})
    return BoardContext(board=board, api_key='test_key', board_service=Mock(), item_service=Mock(), webhook_service=webhook_service)


# ** test: board_context_get_webhooks
def test_board_context_get_webhooks():
    from tiferet_monday.domain.webhook import Webhook
    svc = Mock()
    svc.get_webhooks.return_value = [WEBHOOK_PAYLOAD]
    ctx = _board_context_with_webhooks(svc)
    result = ctx.get_webhooks()
    assert isinstance(result[0], Webhook)
    assert result[0].id == '60'
    svc.get_webhooks.assert_called_once_with(board_id='18443820909', app_webhooks_only=None)


# ** test: board_context_get_webhooks_app_only
def test_board_context_get_webhooks_app_only():
    svc = Mock()
    svc.get_webhooks.return_value = []
    ctx = _board_context_with_webhooks(svc)
    assert ctx.get_webhooks(app_webhooks_only=True) == []
    svc.get_webhooks.assert_called_once_with(board_id='18443820909', app_webhooks_only=True)


# ** test: board_context_create_webhook
def test_board_context_create_webhook():
    from tiferet_monday.domain.webhook import Webhook
    svc = Mock()
    svc.create_webhook.return_value = WEBHOOK_PAYLOAD
    ctx = _board_context_with_webhooks(svc)
    result = ctx.create_webhook(url='https://example.com/hook', event='create_item', config={'columnId': 'status'})
    assert isinstance(result, Webhook)
    svc.create_webhook.assert_called_once_with(board_id='18443820909', url='https://example.com/hook', event='create_item', config={'columnId': 'status'})


# ** test: board_context_delete_webhook
def test_board_context_delete_webhook():
    svc = Mock()
    svc.delete_webhook.return_value = WEBHOOK_PAYLOAD
    ctx = _board_context_with_webhooks(svc)
    result = ctx.delete_webhook('60')
    assert result == WEBHOOK_PAYLOAD
    svc.delete_webhook.assert_called_once_with(webhook_id='60')


# ** test: board_context_refresh_keeps_webhook_service
def test_board_context_refresh_keeps_webhook_service():
    from tiferet_monday.domain.board import Board
    svc = Mock()
    ctx = _board_context_with_webhooks(svc)
    refreshed = ctx._wrap_board(Board.model_validate({'id': '18443820909', 'name': 'Project Board'}))
    assert refreshed._webhook_service is svc


# ** test: monday_api_context_get_board_passes_webhook_service
def test_monday_api_context_get_board_passes_webhook_service():
    from tiferet_monday import MondayApiContext
    app = MondayApiContext(api_key='test_key')
    board_svc = Mock()
    board_svc.get_boards.return_value = [{'id': '18443820909', 'name': 'Project Board'}]
    app._board_service = board_svc
    webhook_svc = Mock()
    app._webhook_service = webhook_svc
    board = app.get_board('18443820909')
    assert board._webhook_service is webhook_svc


# ** test: monday_api_context_get_webhooks
def test_monday_api_context_get_webhooks():
    from tiferet_monday import MondayApiContext
    from tiferet_monday.domain.webhook import Webhook
    svc = Mock()
    svc.get_webhooks.return_value = [WEBHOOK_PAYLOAD]
    app = MondayApiContext(api_key='test_key')
    app._webhook_service = svc
    result = app.get_webhooks('18443820909', app_webhooks_only=True)
    assert isinstance(result[0], Webhook)
    svc.get_webhooks.assert_called_once_with(board_id='18443820909', app_webhooks_only=True)


# ** test: monday_api_context_create_webhook_dict_config
def test_monday_api_context_create_webhook_dict_config():
    from tiferet_monday import MondayApiContext
    from tiferet_monday.domain.webhook import Webhook
    svc = Mock()
    svc.create_webhook.return_value = WEBHOOK_PAYLOAD
    app = MondayApiContext(api_key='test_key')
    app._webhook_service = svc
    result = app.create_webhook(board_id='18443820909', url='https://example.com/hook', event_type='create_item', config={'a': 1})
    assert isinstance(result, Webhook)
    svc.create_webhook.assert_called_once_with(board_id='18443820909', url='https://example.com/hook', event='create_item', config={'a': 1})


# ** test: monday_api_context_delete_webhook
def test_monday_api_context_delete_webhook():
    from tiferet_monday import MondayApiContext
    svc = Mock()
    svc.delete_webhook.return_value = WEBHOOK_PAYLOAD
    app = MondayApiContext(api_key='test_key')
    app._webhook_service = svc
    result = app.delete_webhook('60')
    assert result == WEBHOOK_PAYLOAD
    svc.delete_webhook.assert_called_once_with(webhook_id='60')


# *** tests: meta context

# ** test: monday_context_wires_meta_service
def test_monday_context_wires_meta_service():
    from tiferet_monday import MondayApiContext
    from tiferet_monday.repos.meta import MetaV2Repository
    app = MondayApiContext(api_key='test_key')
    assert isinstance(app._meta_service, MetaV2Repository)


# ** test: monday_context_accepts_meta_service
def test_monday_context_accepts_meta_service():
    from tiferet_monday.contexts.core import MondayContext
    svc = Mock()
    ctx = MondayContext(api_key='test_key', meta_service=svc)
    assert ctx._meta_service is svc


# ** test: monday_api_context_get_complexity
def test_monday_api_context_get_complexity():
    from tiferet_monday import MondayApiContext
    from tiferet_monday.domain.meta import Complexity
    svc = Mock()
    svc.get_complexity.return_value = {'before': 100, 'after': 90, 'query': 10, 'reset_in_x_seconds': 30}
    app = MondayApiContext(api_key='test_key')
    app._meta_service = svc
    result = app.get_complexity()
    assert isinstance(result, Complexity)
    assert result.before == 100
    assert result.after == 90


# ** test: monday_api_context_get_api_version
def test_monday_api_context_get_api_version():
    from tiferet_monday import MondayApiContext
    from tiferet_monday.domain.meta import ApiVersion
    svc = Mock()
    svc.get_version.return_value = {'value': '2026-10', 'display_name': '2026-10', 'kind': 'current'}
    app = MondayApiContext(api_key='test_key')
    app._meta_service = svc
    result = app.get_api_version()
    assert isinstance(result, ApiVersion)
    assert result.kind == 'current'


# ** test: monday_api_context_get_api_versions
def test_monday_api_context_get_api_versions():
    from tiferet_monday import MondayApiContext
    from tiferet_monday.domain.meta import ApiVersion
    svc = Mock()
    svc.get_versions.return_value = [{'value': '2026-10', 'display_name': '2026-10', 'kind': 'current'}]
    app = MondayApiContext(api_key='test_key')
    app._meta_service = svc
    result = app.get_api_versions()
    assert len(result) == 1
    assert isinstance(result[0], ApiVersion)


# *** tests: search context

# ** test: monday_context_wires_search_service
def test_monday_context_wires_search_service():
    from tiferet_monday import MondayApiContext
    from tiferet_monday.repos.search import SearchV2Repository
    app = MondayApiContext(api_key='test_key')
    assert isinstance(app._search_service, SearchV2Repository)


# ** test: monday_context_accepts_search_service
def test_monday_context_accepts_search_service():
    from tiferet_monday.contexts.core import MondayContext
    svc = Mock()
    ctx = MondayContext(api_key='test_key', search_service=svc)
    assert ctx._search_service is svc


# ** test: monday_api_context_search_methods
def test_monday_api_context_search_methods():
    from tiferet_monday import MondayApiContext
    from tiferet_monday.domain import search as search_domain
    cases = [
        ('search_items', 'SearchItemResults', {'board_ids': ['2'], 'workspace_ids': None}),
        ('search_boards', 'SearchBoardResults', {'board_ids': None, 'workspace_ids': ['3']}),
        ('search_docs', 'SearchDocResults', {'workspace_ids': None, 'ids': ['30']}),
        ('search_updates', 'SearchUpdateResults', {'board_ids': None, 'workspace_ids': None, 'creator_ids': ['9']}),
        ('search_users', 'SearchUserResults', {}),
        ('search_workspaces', 'SearchWorkspaceResults', {'workspace_ids': None, 'kind': 'closed'}),
    ]
    for meth, model_name, extra in cases:
        svc = Mock()
        getattr(svc, meth).return_value = {'results': []}
        app = MondayApiContext(api_key='test_key')
        app._search_service = svc
        result = getattr(app, meth)('q', limit=4, **extra)
        assert isinstance(result, getattr(search_domain, model_name))
        getattr(svc, meth).assert_called_once_with(query='q', limit=4, strategy=None, date_range=None, **extra)


# *** tests: item description and dependency contexts

def _dep_item_context(svc):
    from tiferet_monday.contexts.item import ItemContext
    from tiferet_monday.domain.item import Item
    return ItemContext(item=Item(id='10', name='Task', board_id='1'), api_key='test_key', item_service=svc)


def _dep_board_context(svc):
    from tiferet_monday.contexts.board import BoardContext
    from tiferet_monday.domain.board import Board
    return BoardContext(board=Board(id='1', name='Board'), api_key='test_key', item_service=svc)


# ** test: item_context_set_description_content
def test_item_context_set_description_content():
    from tiferet_monday.domain.doc import DocBlocksFromMarkdownResult
    svc = Mock()
    svc.set_item_description_content.return_value = {'success': True, 'block_ids': ['b1']}
    result = _dep_item_context(svc).set_description_content('# Hi')
    assert isinstance(result, DocBlocksFromMarkdownResult)
    svc.set_item_description_content.assert_called_once_with(item_id='10', markdown='# Hi')


# ** test: item_context_get_dependency
def test_item_context_get_dependency():
    from tiferet_monday.domain.item import ItemDependency
    svc = Mock()
    svc.get_item_dependency.return_value = {'item_id': '10', 'predecessors': []}
    result = _dep_item_context(svc).get_dependency()
    assert isinstance(result, ItemDependency)
    svc.get_item_dependency.assert_called_once_with(board_id='1', item_id='10')
    _dep_item_context(svc).get_dependency(board_id='2')
    svc.get_item_dependency.assert_called_with(board_id='2', item_id='10')


# ** test: item_context_update_dependency_column
def test_item_context_update_dependency_column():
    svc = Mock()
    svc.update_dependency_column.return_value = {'ok': True}
    value = {'added_pulse': [{'linkedPulseId': '9'}]}
    date = {'id': '10', 'from': '2026-01-01', 'to': '2026-01-02'}
    assert _dep_item_context(svc).update_dependency_column('d', value, successor_new_date=date) == {'ok': True}
    svc.update_dependency_column.assert_called_once_with(board_id='1', item_id='10', column_id='d', value=value, successor_new_date=date)


# ** test: board_context_dependency_methods
def test_board_context_dependency_methods():
    from tiferet_monday.domain.item import ItemDependency
    svc = Mock()
    svc.get_item_dependency.return_value = {'item_id': '10', 'predecessors': [{'source_item_id': '9'}]}
    svc.batch_update_dependency_column.return_value = {'ok': True}
    ctx = _dep_board_context(svc)
    result = ctx.get_item_dependency('10')
    assert isinstance(result, ItemDependency)
    assert result.predecessors[0].source_item_id == '9'
    svc.get_item_dependency.assert_called_once_with(board_id='1', item_id='10')
    values = [{'pulseId': '10', 'value': {}}]
    assert ctx.batch_update_dependency_column('d', values) == {'ok': True}
    svc.batch_update_dependency_column.assert_called_once_with(board_id='1', column_id='d', values=values)


# ** test: monday_api_context_dependency_methods
def test_monday_api_context_dependency_methods():
    from tiferet_monday import MondayApiContext
    from tiferet_monday.domain.doc import DocBlocksFromMarkdownResult
    from tiferet_monday.domain.item import ItemDependency
    svc = Mock()
    svc.set_item_description_content.return_value = {'success': True}
    svc.get_item_dependency.return_value = {'item_id': '10', 'predecessors': []}
    svc.update_dependency_column.return_value = 'u'
    svc.batch_update_dependency_column.return_value = 'b'
    app = MondayApiContext(api_key='test_key')
    app._item_service = svc
    assert isinstance(app.set_item_description_content('10', 'md'), DocBlocksFromMarkdownResult)
    svc.set_item_description_content.assert_called_once_with(item_id='10', markdown='md')
    assert isinstance(app.get_item_dependency('1', '10'), ItemDependency)
    svc.get_item_dependency.assert_called_once_with(board_id='1', item_id='10')
    assert app.update_dependency_column('1', '10', 'd', {}) == 'u'
    svc.update_dependency_column.assert_called_once_with(board_id='1', item_id='10', column_id='d', value={}, successor_new_date=None)
    assert app.batch_update_dependency_column('1', 'd', []) == 'b'
    svc.batch_update_dependency_column.assert_called_once_with(board_id='1', column_id='d', values=[])


# *** tests: board aggregation and history contexts

def _analytics_board_context(svc):
    from tiferet_monday.contexts.board import BoardContext
    from tiferet_monday.domain.board import Board
    return BoardContext(board=Board(id='1', name='Board'), api_key='test_key', board_service=svc)


# ** test: board_context_aggregate_defaults_from
def test_board_context_aggregate_defaults_from():
    from tiferet_monday.domain.analytics import AggregateQueryResult
    svc = Mock()
    svc.aggregate.return_value = {'results': []}
    ctx = _analytics_board_context(svc)
    query = {'select': [{'type': 'FUNCTION', 'function': {'function': 'COUNT_ITEMS'}, 'as': 'count'}]}
    result = ctx.aggregate(query)
    assert isinstance(result, AggregateQueryResult)
    svc.aggregate.assert_called_once_with(query={'select': query['select'], 'from': {'type': 'TABLE', 'id': '1'}})
    assert 'from' not in query


# ** test: board_context_history_passes_from_through
def test_board_context_history_passes_from_through():
    from tiferet_monday.domain.analytics import ItemsHistoryResultSet, AggregateHistoryResultSet
    svc = Mock()
    svc.query_items_history.return_value = {'results': []}
    svc.aggregate_history.return_value = {'results': []}
    ctx = _analytics_board_context(svc)
    q1 = {'from': {'type': 'TABLE', 'id': '99'}, 'at_timestamps': ['2026-12-01']}
    assert isinstance(ctx.get_items_history(q1), ItemsHistoryResultSet)
    svc.query_items_history.assert_called_once_with(query=q1)
    assert isinstance(ctx.aggregate_history({'at_timestamps': ['2026-12-01']}), AggregateHistoryResultSet)
    svc.aggregate_history.assert_called_once_with(query={'at_timestamps': ['2026-12-01'], 'from': {'type': 'TABLE', 'id': '1'}})
    ctx.aggregate()
    svc.aggregate.assert_called_once_with(query={'from': {'type': 'TABLE', 'id': '1'}})


# ** test: monday_api_context_analytics_methods
def test_monday_api_context_analytics_methods():
    from tiferet_monday import MondayApiContext
    from tiferet_monday.domain.analytics import AggregateQueryResult, ItemsHistoryResultSet, AggregateHistoryResultSet
    svc = Mock()
    svc.aggregate.return_value = {'results': []}
    svc.query_items_history.return_value = {'results': []}
    svc.aggregate_history.return_value = {'results': []}
    app = MondayApiContext(api_key='test_key')
    app._board_service = svc
    q = {'from': {'type': 'TABLE', 'id': '1'}}
    assert isinstance(app.aggregate(q), AggregateQueryResult)
    svc.aggregate.assert_called_once_with(query=q)
    assert isinstance(app.get_items_history(q), ItemsHistoryResultSet)
    svc.query_items_history.assert_called_once_with(query=q)
    assert isinstance(app.aggregate_history(q), AggregateHistoryResultSet)
    svc.aggregate_history.assert_called_once_with(query=q)


# ** test: user context exposes 2026-10 fields and legacy photo_original
def test_user_context_exposes_2026_10_fields():
    from tiferet_monday.contexts.user import UserContext
    from tiferet_monday.domain.user import PhotoUrl
    ctx = UserContext.from_api_data({
        'id': '10',
        'name': 'Alice',
        'email': 'alice@example.com',
        'kind': 'admin',
        'status': 'ACTIVE',
        'photo_url': {
            'original': 'https://example.com/original.png',
            'thumb': 'https://example.com/thumb.png',
        },
    }, api_key='test_key')
    assert ctx.kind == 'admin'
    assert ctx.status == 'ACTIVE'
    assert isinstance(ctx.photo_url, PhotoUrl)
    assert ctx.photo_url.original == 'https://example.com/original.png'
    assert ctx.photo_original == 'https://example.com/original.png'


# *** tests: generic column update and column type schema contexts

# ** test: board context update_column
def test_board_context_update_column():
    from tiferet_monday.domain.board import Column
    svc = Mock()
    svc.update_column.return_value = {'id': 'status', 'title': 'State', 'type': 'status', 'revision': 'rev-2'}
    ctx = _board_context(svc)
    result = ctx.update_column('status', 'status', 'rev-1', title='State')
    assert isinstance(result, Column)
    assert result.revision == 'rev-2'
    svc.update_column.assert_called_once_with(
        board_id='1',
        column_id='status',
        column_type='status',
        revision='rev-1',
        title='State',
        description=None,
        width=None,
        capabilities=None,
        settings=None,
    )


# ** test: board context get_column_type_schema
def test_board_context_get_column_type_schema():
    svc = Mock()
    svc.get_column_type_schema.return_value = {'schema': {'type': 'object'}}
    ctx = _board_context(svc)
    assert ctx.get_column_type_schema('status') == {'schema': {'type': 'object'}}
    svc.get_column_type_schema.assert_called_once_with(column_type='status')


# ** test: monday api context update_column and get_column_type_schema
def test_monday_api_context_update_column_and_schema():
    from tiferet_monday.contexts.app import MondayApiContext
    from tiferet_monday.domain.board import Column
    app = MondayApiContext(api_key='test_key')
    app._board_service = Mock()
    app._board_service.update_column.return_value = {'id': 'status', 'title': 'State', 'type': 'status', 'revision': 'rev-2'}
    app._board_service.get_column_type_schema.return_value = {'schema': {'type': 'object'}}
    result = app.update_column('1', 'status', 'status', 'rev-1', title='State')
    assert isinstance(result, Column)
    app._board_service.update_column.assert_called_once_with(
        board_id='1',
        column_id='status',
        column_type='status',
        revision='rev-1',
        title='State',
        description=None,
        width=None,
        capabilities=None,
        settings=None,
    )
    assert app.get_column_type_schema('dropdown') == {'schema': {'type': 'object'}}
    app._board_service.get_column_type_schema.assert_called_once_with(column_type='dropdown')


# *** tests: typed status and dropdown column contexts

# ** test: board context typed columns
def test_board_context_typed_columns():
    from tiferet_monday.domain.board import Column
    svc = Mock()
    payload = {'id': 'status', 'title': 'Status', 'type': 'status'}
    svc.create_status_column.return_value = payload
    svc.update_status_column.return_value = payload
    svc.create_dropdown_column.return_value = {'id': 'dropdown', 'title': 'Dropdown', 'type': 'dropdown'}
    svc.update_dropdown_column.return_value = {'id': 'dropdown', 'title': 'Dropdown', 'type': 'dropdown'}
    ctx = _board_context(svc)
    assert isinstance(ctx.create_status_column('Status'), Column)
    svc.create_status_column.assert_called_once_with(
        board_id='1', title='Status', column_id=None, description=None, after_column_id=None, capabilities=None, defaults=None,
    )
    assert isinstance(ctx.update_status_column('status', 'rev-1', title='State'), Column)
    svc.update_status_column.assert_called_once_with(
        board_id='1', column_id='status', revision='rev-1', title='State', description=None, width=None, capabilities=None, settings=None,
    )
    assert isinstance(ctx.create_dropdown_column('Dropdown'), Column)
    svc.create_dropdown_column.assert_called_once_with(
        board_id='1', title='Dropdown', column_id=None, description=None, after_column_id=None, defaults=None,
    )
    assert isinstance(ctx.update_dropdown_column('dropdown', 'rev-1'), Column)
    svc.update_dropdown_column.assert_called_once_with(
        board_id='1', column_id='dropdown', revision='rev-1', title=None, description=None, width=None, settings=None,
    )


# ** test: monday api context typed columns
def test_monday_api_context_typed_columns():
    from tiferet_monday.contexts.app import MondayApiContext
    from tiferet_monday.domain.board import Column
    app = MondayApiContext(api_key='test_key')
    app._board_service = Mock()
    app._board_service.create_status_column.return_value = {'id': 'status', 'title': 'Status', 'type': 'status'}
    app._board_service.update_status_column.return_value = {'id': 'status', 'title': 'Status', 'type': 'status'}
    app._board_service.create_dropdown_column.return_value = {'id': 'dropdown', 'title': 'Dropdown', 'type': 'dropdown'}
    app._board_service.update_dropdown_column.return_value = {'id': 'dropdown', 'title': 'Dropdown', 'type': 'dropdown'}
    assert isinstance(app.create_status_column('1', 'Status'), Column)
    app._board_service.create_status_column.assert_called_once_with(
        board_id='1', title='Status', column_id=None, description=None, after_column_id=None, capabilities=None, defaults=None,
    )
    assert isinstance(app.update_status_column('1', 'status', 'rev-1'), Column)
    app._board_service.update_status_column.assert_called_once_with(
        board_id='1', column_id='status', revision='rev-1', title=None, description=None, width=None, capabilities=None, settings=None,
    )
    assert isinstance(app.create_dropdown_column('1', 'Dropdown'), Column)
    app._board_service.create_dropdown_column.assert_called_once_with(
        board_id='1', title='Dropdown', column_id=None, description=None, after_column_id=None, defaults=None,
    )
    assert isinstance(app.update_dropdown_column('1', 'dropdown', 'rev-1'), Column)
    app._board_service.update_dropdown_column.assert_called_once_with(
        board_id='1', column_id='dropdown', revision='rev-1', title=None, description=None, width=None, settings=None,
    )


# *** tests: required column contexts

# ** test: board context required columns
def test_board_context_required_columns():
    from tiferet_monday.domain.board import RequiredColumns
    svc = Mock()
    svc.add_required_column.return_value = {'required_column_ids': ['status']}
    svc.remove_required_column.return_value = {'required_column_ids': []}
    ctx = _board_context(svc)
    added = ctx.add_required_column('status')
    assert isinstance(added, RequiredColumns)
    assert added.required_column_ids == ['status']
    svc.add_required_column.assert_called_once_with(board_id='1', column_id='status', entity_type=None)
    removed = ctx.remove_required_column('status', entity_type='board')
    assert removed.required_column_ids == []
    svc.remove_required_column.assert_called_once_with(board_id='1', column_id='status', entity_type='board')


# ** test: monday api context required columns
def test_monday_api_context_required_columns():
    from tiferet_monday.contexts.app import MondayApiContext
    from tiferet_monday.domain.board import RequiredColumns
    app = MondayApiContext(api_key='test_key')
    app._board_service = Mock()
    app._board_service.add_required_column.return_value = {'required_column_ids': ['status']}
    app._board_service.remove_required_column.return_value = {'required_column_ids': []}
    added = app.add_required_column('1', 'status', entity_type='board')
    assert isinstance(added, RequiredColumns)
    app._board_service.add_required_column.assert_called_once_with(board_id='1', column_id='status', entity_type='board')
    removed = app.remove_required_column('1', 'status')
    assert removed.required_column_ids == []
    app._board_service.remove_required_column.assert_called_once_with(board_id='1', column_id='status', entity_type=None)

# *** tests: board dependency contexts

# ** test: board context dependencies
def test_board_context_dependencies():
    from tiferet_monday.domain.board import BoardDependencies, DependencyColumnConfigResult
    svc = Mock()
    svc.get_board_dependencies.return_value = {'items': [], 'total_count': 0}
    svc.get_dependency_column_config.return_value = {'board_id': '1', 'dependency_columns': []}
    ctx = _board_context(svc)
    deps = ctx.get_dependencies(limit=3, page=2, include_items_without_predecessors=False)
    assert isinstance(deps, BoardDependencies)
    svc.get_board_dependencies.assert_called_once_with(board_id='1', limit=3, page=2, include_items_without_predecessors=False)
    config = ctx.get_dependency_column_config('2', '3')
    assert isinstance(config, DependencyColumnConfigResult)
    svc.get_dependency_column_config.assert_called_once_with(board_id='1', account_id='2', user_id='3')


# ** test: monday api context board dependencies
def test_monday_api_context_board_dependencies():
    from tiferet_monday.contexts.app import MondayApiContext
    from tiferet_monday.domain.board import BoardDependencies, DependencyColumnConfigResult
    app = MondayApiContext(api_key='test_key')
    app._board_service = Mock()
    app._board_service.get_board_dependencies.return_value = {'items': [{'item_id': '10', 'predecessors': []}], 'total_count': 1}
    app._board_service.get_dependency_column_config.return_value = None
    deps = app.get_board_dependencies('1')
    assert isinstance(deps, BoardDependencies)
    assert deps.items[0].item_id == '10'
    app._board_service.get_board_dependencies.assert_called_once_with(board_id='1', limit=None, page=None, include_items_without_predecessors=None)
    config = app.get_dependency_column_config('1', '2', '3')
    assert isinstance(config, DependencyColumnConfigResult)
    assert config.dependency_columns == []
    app._board_service.get_dependency_column_config.assert_called_once_with(board_id='1', account_id='2', user_id='3')

# *** tests: board automation contexts

# ** test: board context automations
def test_board_context_automations():
    from tiferet_monday.domain.board import AutomationsPage, BoardAutomationDeleteResult
    svc = Mock()
    svc.get_board_automations.return_value = {'cursor': 'next', 'items': [{'id': '7'}]}
    svc.delete_board_automation.return_value = {'is_success': True}
    ctx = _board_context(svc)
    page = ctx.get_automations(ids=['7'], limit=2, cursor='abc')
    assert isinstance(page, AutomationsPage)
    assert page.cursor == 'next'
    svc.get_board_automations.assert_called_once_with(ids=['7'], board_ids=['1'], limit=2, cursor='abc')
    deleted = ctx.delete_automation('7')
    assert isinstance(deleted, BoardAutomationDeleteResult)
    assert deleted.is_success is True
    svc.delete_board_automation.assert_called_once_with(automation_id='7', board_id='1')


# ** test: monday api context board automations
def test_monday_api_context_board_automations():
    from tiferet_monday.contexts.app import MondayApiContext
    from tiferet_monday.domain.board import AutomationsPage, BoardAutomationDeleteResult
    app = MondayApiContext(api_key='test_key')
    app._board_service = Mock()
    app._board_service.get_board_automations.return_value = {'items': []}
    app._board_service.delete_board_automation.return_value = {'is_success': False}
    page = app.get_board_automations(board_ids=['1'])
    assert isinstance(page, AutomationsPage)
    app._board_service.get_board_automations.assert_called_once_with(ids=None, board_ids=['1'], limit=None, cursor=None)
    deleted = app.delete_board_automation('7', '1')
    assert isinstance(deleted, BoardAutomationDeleteResult)
    assert deleted.is_success is False
    app._board_service.delete_board_automation.assert_called_once_with(automation_id='7', board_id='1')

# *** tests: board export and job status contexts

# ** test: board context create export
def test_board_context_create_export():
    from tiferet_monday.domain.board import ExportResult
    svc = Mock()
    svc.create_board_export.return_value = {'__typename': 'ExportAsyncJob', 'job_id': 'job-1'}
    ctx = _board_context(svc)
    result = ctx.create_export(export_options={'include_subitems': False})
    assert isinstance(result, ExportResult)
    assert result.typename == 'ExportAsyncJob'
    assert result.job_id == 'job-1'
    svc.create_board_export.assert_called_once_with(board_id='1', export_options={'include_subitems': False}, time_zone=None)


# ** test: monday api context board export and job status
def test_monday_api_context_board_export_and_job_status():
    from tiferet_monday.contexts.app import MondayApiContext
    from tiferet_monday.domain.board import ExportResult, ExportJobStatusInfo
    from tiferet_monday.domain.meta import AsyncJobStatus
    app = MondayApiContext(api_key='test_key')
    app._board_service = Mock()
    app._meta_service = Mock()
    app._board_service.create_board_export.return_value = {'__typename': 'ExportFile', 'download_url': 'https://example.test/file.csv'}
    app._board_service.get_export_job_status.return_value = {'status': 'RUNNING'}
    app._meta_service.get_job_status.return_value = {'id': 'job-2', 'status': 'PENDING'}
    created = app.create_board_export('1', time_zone='UTC')
    assert isinstance(created, ExportResult)
    app._board_service.create_board_export.assert_called_once_with(board_id='1', export_options=None, time_zone='UTC')
    export_status = app.get_export_job_status('job-1')
    assert isinstance(export_status, ExportJobStatusInfo)
    assert export_status.status == 'RUNNING'
    app._board_service.get_export_job_status.assert_called_once_with(job_id='job-1')
    job = app.get_job_status('job-2')
    assert isinstance(job, AsyncJobStatus)
    assert job.status == 'PENDING'
    app._meta_service.get_job_status.assert_called_once_with(job_id='job-2')


# *** tests: tiferet context integration

# ** fixture: app_session
@pytest.fixture
def app_session():
    return AppSession(id='custom', name='Custom Session')


# ** test: monday_api_context_extends_app_session_context
def test_monday_api_context_extends_app_session_context():
    app = MondayApiContext(api_key='test_key')
    assert MondayApiContext.__bases__ == (AppSessionContext,)
    assert isinstance(app.domain, AppSession)
    assert app.domain.id == 'monday_api'
    assert BaseContext.for_domain(AppSession) is AppSessionContext
    assert app.get_dependency('board_service') is app._board_service


# ** test: monday_api_context_does_not_shadow_app_session_context
def test_monday_api_context_does_not_shadow_app_session_context():
    session_members = {name for name in vars(AppSessionContext) if not name.startswith('__')}
    assert session_members & set(vars(MondayApiContext)) == set()


# ** test: monday_api_context_unknown_service
def test_monday_api_context_unknown_service():
    with pytest.raises(TiferetError) as exc_info:
        MondayApiContext(api_key='test_key').get_dependency('missing_service')
    assert exc_info.value.error_code == error.MONDAY_SERVICE_NOT_FOUND_ID


# ** test: monday_api_context_injected_service
def test_monday_api_context_injected_service():
    svc = Mock()
    assert MondayApiContext(api_key='test_key', board_service=svc)._board_service is svc
    with pytest.raises(TypeError):
        MondayApiContext(api_key='test_key', bord_service=svc)


# ** test: monday_api_context_requires_api_key
def test_monday_api_context_requires_api_key():
    with pytest.raises(TypeError):
        MondayApiContext()
    with pytest.raises(TypeError):
        MondayApiContext(api_key=None)


# ** test: monday_api_context_unwired_run_fails
def test_monday_api_context_unwired_run_fails():
    with pytest.raises(TiferetError) as exc_info:
        MondayApiContext(api_key='test_key').run('board.get')
    assert exc_info.value.error_code == APP_ERROR_ID


# ** test: monday_api_context_composed_session_runs_feature
def test_monday_api_context_composed_session_runs_feature(app_session):
    resolver, cache = Mock(), CacheContext()
    app = compose_session_context(
        MondayApiContext,
        app_session,
        cache,
        resolver,
        create_request_handler=create_request_context,
        response_handler=response_handler,
        api_key='test_key',
    )
    assert app.domain is app_session
    assert app.cache is cache
    assert app.get_dependency is resolver.get_dependency

    # Replace the logger and feature handlers, which need a configured container.
    app._build_logger = lambda logger_id: Mock()
    app._execute_feature = lambda feature_id, request, **kwargs: request.set_result(feature_id)
    assert app.run('board.get') == 'board.get'


# ** test: monday_api_context_run_passes_through_api_error
def test_monday_api_context_run_passes_through_api_error(app_session):
    failure = MondayApiError(error.MONDAY_API_ERROR_ID, 'rejected')
    app = MondayApiContext.from_domain(
        app_session,
        api_key='test_key',
        build_logger_handler=lambda logger_id: Mock(),
        create_request_handler=create_request_context,
        execute_feature_handler=Mock(side_effect=failure),
    )
    with pytest.raises(MondayApiError) as exc_info:
        app.run('board.get')
    assert exc_info.value is failure


# ** test: entity_contexts_register_domain_types
@pytest.mark.parametrize('context_type, domain_obj', [
    (BoardContext, Board(id='1', name='B')),
    (ItemContext, Item(id='1', name='I')),
    (UserContext, User(id='1', name='U')),
    (WorkspaceContext, Workspace(id='1', name='W')),
    (DocContext, Document(id='1', name='D')),
])
def test_entity_contexts_register_domain_types(context_type, domain_obj):
    svc = Mock()
    ctx = BaseContext.from_domain(domain_obj, api_key='test_key', board_service=svc)
    assert type(ctx) is context_type
    assert ctx.domain is domain_obj
    assert (ctx.id, ctx.name) == ('1', domain_obj.name)
    assert ctx._board_service is svc
    assert context_type(domain_obj, 'test_key').domain is domain_obj
    with pytest.raises(TypeError):
        context_type(domain_obj)
