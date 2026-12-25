"""Tiferet Monday Context Tests"""

# *** imports

# ** infra
from unittest.mock import Mock

# ** app
from tiferet_monday.contexts.item import ItemContext
from tiferet_monday.domain.item import Item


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
