"""Tiferet Monday Domain Event Tests"""

# *** imports

# ** infra
import pytest
from tiferet.assets import TiferetError
from unittest.mock import Mock

# ** app
from tiferet_monday.assets import error
from tiferet_monday.domain.item import Item, ItemPage
from tiferet_monday.events.board import GetBoard, GetBoards, CreateBoard, QueryBoardColumns, QueryBoardGroups, QueryBoardItems, CreateBoardItem
from tiferet_monday.events.item import GetItems, GetItemDetail, QueryColumnValues, ChangeColumnValue, CreateSubitem, ArchiveItem, DeleteItem, MoveItemToGroup, ChangeMultipleColumnValues, CreateItemUpdate
from tiferet_monday.events.user import GetUsers, GetMe, GetTeams, GetAccount
from tiferet_monday.events.update import QueryUpdates, CreateUpdate, CreateNotification, DeleteUpdate
from tiferet_monday.events.workspace import GetWorkspaces, CreateWorkspace, DeleteWorkspace
from tiferet_monday.events.tag import GetTags, CreateOrGetTag
from tiferet_monday.events.webhook import CreateWebhook, DeleteWebhook, QueryWebhooks
from tiferet_monday.domain.board import Board, Column, Group
from tiferet_monday.domain.user import User, Team, Account
from tiferet_monday.domain.workspace import Workspace
from tiferet_monday.domain.tag import Tag
from tiferet_monday.domain.webhook import Webhook
from tiferet_monday.domain.item import Update


# *** tests: board events

# ** test: get_board_found
def test_get_board_found():
    svc = Mock()
    svc.get_boards.return_value = [{'id': '1', 'name': 'Board'}]
    event = GetBoard(board_service=svc)
    result = event.execute(board_id='1')
    assert isinstance(result, Board)
    assert result.id == '1'
    svc.get_boards.assert_called_once_with(ids=['1'], limit=1)


# ** test: get_board_not_found
def test_get_board_not_found():
    svc = Mock()
    svc.get_boards.return_value = []
    event = GetBoard(board_service=svc)
    result = event.execute(board_id='999')
    assert result is None


# ** test: create_board
def test_create_board():
    svc = Mock()
    svc.create_board.return_value = {'id': '2', 'name': 'New', 'board_kind': 'public'}
    event = CreateBoard(board_service=svc)
    result = event.execute(board_name='New', board_kind='public')
    assert isinstance(result, Board)
    assert result.name == 'New'


# ** test: query_board_columns
def test_query_board_columns():
    svc = Mock()
    svc.query_columns.return_value = [{'id': 'c1', 'name': 'Status', 'type': 'status'}]
    event = QueryBoardColumns(board_service=svc)
    result = event.execute(board_id='1')
    assert len(result) == 1
    assert isinstance(result[0], Column)


# ** test: query_board_groups
def test_query_board_groups():
    svc = Mock()
    svc.query_groups.return_value = [{'id': 'g1', 'name': 'Group'}]
    event = QueryBoardGroups(board_service=svc)
    result = event.execute(board_id='1')
    assert isinstance(result[0], Group)


# ** test: query_board_items
def test_query_board_items():
    svc = Mock()
    svc.query_items_page.return_value = ItemPage(items=[Item(id='10', name='Item')], cursor='abc')
    event = QueryBoardItems(board_service=svc)
    result = event.execute(board_id='1')
    assert isinstance(result, ItemPage)
    assert result.items[0].id == '10'
    assert result.cursor == 'abc'
    svc.query_items_page.assert_called_once_with(board_id='1', limit=25, cursor=None)


# ** test: query_board_items_with_cursor
def test_query_board_items_with_cursor():
    svc = Mock()
    svc.query_items_page.return_value = ItemPage(items=[Item(id='11', name='Next')])
    event = QueryBoardItems(board_service=svc)
    result = event.execute(board_id='1', limit=10, cursor='abc')
    assert isinstance(result, ItemPage)
    assert result.has_more is False
    svc.query_items_page.assert_called_once_with(board_id='1', limit=10, cursor='abc')


# ** test: create_board_item
def test_create_board_item():
    svc = Mock()
    svc.create_item.return_value = {'id': '11', 'name': 'New Item'}
    event = CreateBoardItem(board_service=svc)
    result = event.execute(board_id='1', item_name='New Item')
    assert result == {'id': '11', 'name': 'New Item'}


# *** tests: item events

# ** test: get_items
def test_get_items():
    svc = Mock()
    svc.query_items_by_ids.return_value = [{'id': '1', 'name': 'A'}, {'id': '2', 'name': 'B'}]
    event = GetItems(item_service=svc)
    result = event.execute(item_ids=['1', '2'])
    assert len(result) == 2


# ** test: archive_item
def test_archive_item():
    svc = Mock()
    svc.archive_item.return_value = {'id': '1'}
    event = ArchiveItem(item_service=svc)
    result = event.execute(item_id='1')
    assert result == {'id': '1'}


# ** test: create_item_update
def test_create_item_update():
    svc = Mock()
    svc.create_update.return_value = {'id': '500', 'body': 'Hello'}
    event = CreateItemUpdate(item_service=svc)
    result = event.execute(item_id='1', body='Hello')
    assert result == {'id': '500', 'body': 'Hello'}


# *** tests: user events

# ** test: get_users
def test_get_users():
    svc = Mock()
    svc.get_users.return_value = [{'id': '1', 'name': 'Alice'}]
    event = GetUsers(user_service=svc)
    result = event.execute()
    assert result == [{'id': '1', 'name': 'Alice'}]


# ** test: get_me
def test_get_me():
    svc = Mock()
    svc.get_me.return_value = {'id': '1', 'name': 'Me'}
    event = GetMe(user_service=svc)
    result = event.execute()
    assert result == {'id': '1', 'name': 'Me'}


# ** test: get_teams
def test_get_teams():
    svc = Mock()
    svc.get_teams.return_value = [{'id': '1', 'name': 'Eng'}]
    event = GetTeams(user_service=svc)
    result = event.execute()
    assert len(result) == 1
    assert isinstance(result[0], Team)


# ** test: get_account
def test_get_account():
    svc = Mock()
    svc.get_account.return_value = {'id': '1', 'name': 'Acme'}
    event = GetAccount(user_service=svc)
    result = event.execute()
    assert isinstance(result, Account)
    assert result.name == 'Acme'


# ** test: get_account_none
def test_get_account_none():
    svc = Mock()
    svc.get_account.return_value = None
    event = GetAccount(user_service=svc)
    assert event.execute() is None


# *** tests: update events

# ** test: query_updates
def test_query_updates():
    svc = Mock()
    svc.query_updates.return_value = [{'id': '1', 'body': 'Hi', 'replies': []}]
    event = QueryUpdates(update_service=svc)
    result = event.execute(item_id='100')
    assert len(result) == 1
    assert isinstance(result[0], Update)


# ** test: create_update_event
def test_create_update_event():
    svc = Mock()
    svc.create_update.return_value = {'id': '2', 'body': 'Comment', 'replies': []}
    event = CreateUpdate(update_service=svc)
    result = event.execute(item_id='100', body='Comment')
    assert isinstance(result, Update)
    assert result.body == 'Comment'


# ** test: create_notification
def test_create_notification():
    svc = Mock()
    svc.create_notification.return_value = {'text': 'Notified'}
    event = CreateNotification(update_service=svc)
    result = event.execute(user_id='1', target_id='100', text='Notified')
    assert result == {'text': 'Notified'}


# ** test: delete_update
def test_delete_update():
    svc = Mock()
    svc.delete_update.return_value = {'id': '1'}
    event = DeleteUpdate(update_service=svc)
    result = event.execute(update_id='1')
    assert result == {'id': '1'}


# *** tests: workspace events

# ** test: get_workspaces
def test_get_workspaces():
    svc = Mock()
    svc.get_workspaces.return_value = [{'id': '1', 'name': 'WS'}]
    event = GetWorkspaces(workspace_service=svc)
    result = event.execute()
    assert isinstance(result[0], Workspace)


# ** test: create_workspace
def test_create_workspace_event():
    svc = Mock()
    svc.create_workspace.return_value = {'id': '2', 'name': 'New WS'}
    event = CreateWorkspace(workspace_service=svc)
    result = event.execute(name='New WS')
    assert isinstance(result, Workspace)


# ** test: delete_workspace
def test_delete_workspace():
    svc = Mock()
    svc.delete_workspace.return_value = {'id': '1'}
    event = DeleteWorkspace(workspace_service=svc)
    result = event.execute(workspace_id='1')
    assert result == {'id': '1'}


# *** tests: tag events

# ** test: get_tags
def test_get_tags():
    svc = Mock()
    svc.get_tags.return_value = [{'id': '1', 'name': 'urgent'}]
    event = GetTags(tag_service=svc)
    result = event.execute()
    assert isinstance(result[0], Tag)


# ** test: create_or_get_tag
def test_create_or_get_tag():
    svc = Mock()
    svc.create_or_get_tag.return_value = {'id': '2', 'name': 'bug'}
    event = CreateOrGetTag(tag_service=svc)
    result = event.execute(tag_name='bug')
    assert isinstance(result, Tag)


# *** tests: webhook events

# ** test: query_webhooks
def test_query_webhooks():
    svc = Mock()
    svc.get_webhooks.return_value = [{'id': '1', 'board_id': '100', 'event': 'create_item', 'config': '{"x": 1}'}]
    event = QueryWebhooks(webhook_service=svc)
    result = event.execute(board_id='100')
    assert len(result) == 1
    assert isinstance(result[0], Webhook)
    assert result[0].event == 'create_item'
    assert result[0].config == '{"x": 1}'
    svc.get_webhooks.assert_called_once_with(board_id='100', app_webhooks_only=None)


# ** test: query_webhooks_app_webhooks_only
def test_query_webhooks_app_webhooks_only():
    svc = Mock()
    svc.get_webhooks.return_value = []
    event = QueryWebhooks(webhook_service=svc)
    result = event.execute(board_id='100', app_webhooks_only=True)
    assert result == []
    svc.get_webhooks.assert_called_once_with(board_id='100', app_webhooks_only=True)


# ** test: webhook_events_exported
def test_webhook_events_exported():
    from tiferet_monday import events
    assert events.QueryWebhooks is QueryWebhooks
    assert events.CreateWebhook is CreateWebhook
    assert events.DeleteWebhook is DeleteWebhook


# ** test: create_webhook
def test_create_webhook():
    svc = Mock()
    svc.create_webhook.return_value = {'id': '1', 'board_id': '100'}
    event = CreateWebhook(webhook_service=svc)
    result = event.execute(board_id='100', url='https://example.com/hook', event='change_column_value')
    assert isinstance(result, Webhook)


# ** test: create_webhook_dict_config
def test_create_webhook_dict_config():
    svc = Mock()
    svc.create_webhook.return_value = {'id': '1', 'board_id': '100', 'event': 'change_specific_column_value', 'config': '{"columnId": "status"}'}
    event = CreateWebhook(webhook_service=svc)
    result = event.execute(board_id='100', url='https://example.com/hook', event='change_specific_column_value', config={'columnId': 'status'})
    assert isinstance(result, Webhook)
    assert result.config == '{"columnId": "status"}'
    svc.create_webhook.assert_called_once_with(board_id='100', url='https://example.com/hook', event='change_specific_column_value', config={'columnId': 'status'})


# ** test: delete_webhook
def test_delete_webhook():
    svc = Mock()
    svc.delete_webhook.return_value = {'id': '1'}
    event = DeleteWebhook(webhook_service=svc)
    result = event.execute(webhook_id='1')
    assert result == {'id': '1'}


# ** test: query_board_columns_from_api_title
def test_query_board_columns_from_api_title():
    svc = Mock()
    svc.query_columns.return_value = [{'id': 'c1', 'title': 'Status', 'type': 'status'}]
    event = QueryBoardColumns(board_service=svc)
    result = event.execute(board_id='1')
    assert result[0].name == 'Status'


# ** test: query_board_groups_from_api_title
def test_query_board_groups_from_api_title():
    svc = Mock()
    svc.query_groups.return_value = [{'id': 'topics', 'title': 'Active'}]
    event = QueryBoardGroups(board_service=svc)
    result = event.execute(board_id='1')
    assert result[0].name == 'Active'


# ** test: delete_item_event
def test_delete_item_event():
    svc = Mock()
    svc.delete_item.return_value = {'id': '1', 'name': 'Gone'}
    event = DeleteItem(item_service=svc)
    result = event.execute(item_id='1')
    assert result == {'id': '1', 'name': 'Gone'}
    svc.delete_item.assert_called_once_with(item_id='1')


# ** test: move_item_to_group_event
def test_move_item_to_group_event():
    svc = Mock()
    svc.move_item_to_group.return_value = {'id': '1', 'name': 'Moved', 'group': {'id': 'topics'}}
    event = MoveItemToGroup(item_service=svc)
    result = event.execute(item_id='1', group_id='topics')
    assert result['group']['id'] == 'topics'
    svc.move_item_to_group.assert_called_once_with(item_id='1', group_id='topics')


# ** test: change_multiple_column_values_event
def test_change_multiple_column_values_event():
    svc = Mock()
    svc.change_multiple_column_values.return_value = {'id': '1', 'name': 'Updated'}
    event = ChangeMultipleColumnValues(item_service=svc)
    result = event.execute(item_id='1', board_id='9', column_values={'text': 'x'})
    assert result['name'] == 'Updated'
    svc.change_multiple_column_values.assert_called_once_with(
        item_id='1', board_id='9', column_values={'text': 'x'}
    )


# ** test: get_boards
def test_get_boards():
    svc = Mock()
    svc.get_boards.return_value = [{'id': '1', 'name': 'Board 1'}, {'id': '2', 'name': 'Board 2'}]
    event = GetBoards(board_service=svc)
    result = event.execute(limit=10)
    assert len(result) == 2
    assert isinstance(result[0], Board)
    assert result[1].name == 'Board 2'
    svc.get_boards.assert_called_once_with(ids=None, limit=10, page=1)


# *** tests: board lifecycle events

BOARD_PAYLOAD = {
    'id': '1',
    'name': 'Board',
    'description': 'Desc',
    'board_kind': 'public',
    'state': 'active',
}


# ** test: archive_board_event
def test_archive_board_event():
    from tiferet_monday.events.board import ArchiveBoard
    svc = Mock()
    svc.archive_board.return_value = dict(BOARD_PAYLOAD, state='archived')
    result = ArchiveBoard(board_service=svc).execute(board_id='1')
    assert isinstance(result, Board)
    assert result.state == 'archived'
    svc.archive_board.assert_called_once_with(board_id='1')


# ** test: update_board_event_from_json_board
def test_update_board_event_from_json_board():
    from tiferet_monday.events.board import UpdateBoard
    svc = Mock()
    svc.update_board.return_value = dict(BOARD_PAYLOAD, name='Renamed')
    result = UpdateBoard(board_service=svc).execute(board_id='1', board_attribute='name', new_value='Renamed')
    assert isinstance(result, Board)
    assert result.name == 'Renamed'
    svc.get_boards.assert_not_called()
    svc.update_board.assert_called_once_with(board_id='1', board_attribute='name', new_value='Renamed')


# ** test: update_board_event_rereads_when_json_is_confirmation
def test_update_board_event_rereads_when_json_is_confirmation():
    from tiferet_monday.events.board import UpdateBoard
    svc = Mock()
    svc.update_board.return_value = {'success': True}
    svc.get_boards.return_value = [dict(BOARD_PAYLOAD, description='Updated')]
    result = UpdateBoard(board_service=svc).execute(board_id='1', board_attribute='description', new_value='Updated')
    assert isinstance(result, Board)
    assert result.description == 'Updated'
    svc.get_boards.assert_called_once_with(ids=['1'], limit=1)


# ** test: duplicate_board_event
def test_duplicate_board_event():
    from tiferet_monday.events.board import DuplicateBoard
    svc = Mock()
    svc.duplicate_board.return_value = {
        'is_async': False,
        'board': dict(BOARD_PAYLOAD, id='2', name='Board copy'),
    }
    result = DuplicateBoard(board_service=svc).execute(
        board_id='1',
        duplicate_type='duplicate_board_with_structure',
        board_name='Board copy',
    )
    assert isinstance(result, Board)
    assert result.id == '2'
    assert result.name == 'Board copy'
    svc.duplicate_board.assert_called_once_with(
        board_id='1',
        duplicate_type='duplicate_board_with_structure',
        board_name='Board copy',
        workspace_id=None,
        folder_id=None,
        keep_subscribers=None,
    )


# ** test: delete_board_event
def test_delete_board_event():
    from tiferet_monday.events.board import DeleteBoard
    svc = Mock()
    svc.delete_board.return_value = dict(BOARD_PAYLOAD, state='deleted')
    result = DeleteBoard(board_service=svc).execute(board_id='1')
    assert isinstance(result, Board)
    assert result.state == 'deleted'
    svc.delete_board.assert_called_once_with(board_id='1')


# *** tests: board group events

GROUP_PAYLOAD = {'id': 'topics', 'title': 'Active', 'position': '1', 'color': '#579bfc'}


# ** test: create_board_group_event
def test_create_board_group_event():
    from tiferet_monday.events.board import CreateBoardGroup
    svc = Mock()
    svc.create_group.return_value = GROUP_PAYLOAD
    result = CreateBoardGroup(board_service=svc).execute(board_id='1', group_name='Active')
    assert isinstance(result, Group)
    assert result.name == 'Active'
    svc.create_group.assert_called_once_with(
        board_id='1',
        group_name='Active',
        group_color=None,
        position_relative_method=None,
        relative_to=None,
    )


# ** test: update_board_group_event
def test_update_board_group_event():
    from tiferet_monday.events.board import UpdateBoardGroup
    svc = Mock()
    svc.update_group.return_value = dict(GROUP_PAYLOAD, title='Renamed')
    result = UpdateBoardGroup(board_service=svc).execute(
        board_id='1', group_id='topics', group_attribute='title', new_value='Renamed'
    )
    assert isinstance(result, Group)
    assert result.name == 'Renamed'
    svc.update_group.assert_called_once_with(
        board_id='1', group_id='topics', group_attribute='title', new_value='Renamed'
    )


# ** test: duplicate_board_group_event
def test_duplicate_board_group_event():
    from tiferet_monday.events.board import DuplicateBoardGroup
    svc = Mock()
    svc.duplicate_group.return_value = dict(GROUP_PAYLOAD, id='copy', title='Copy')
    result = DuplicateBoardGroup(board_service=svc).execute(
        board_id='1', group_id='topics', group_title='Copy', add_to_top=True
    )
    assert isinstance(result, Group)
    assert result.id == 'copy'
    svc.duplicate_group.assert_called_once_with(
        board_id='1', group_id='topics', group_title='Copy', add_to_top=True
    )


# ** test: archive_board_group_event
def test_archive_board_group_event():
    from tiferet_monday.events.board import ArchiveBoardGroup
    svc = Mock()
    svc.archive_group.return_value = GROUP_PAYLOAD
    result = ArchiveBoardGroup(board_service=svc).execute(board_id='1', group_id='topics')
    assert isinstance(result, Group)
    assert result.id == 'topics'
    svc.archive_group.assert_called_once_with(board_id='1', group_id='topics')


# ** test: delete_board_group_event
def test_delete_board_group_event():
    from tiferet_monday.events.board import DeleteBoardGroup
    svc = Mock()
    svc.delete_group.return_value = GROUP_PAYLOAD
    result = DeleteBoardGroup(board_service=svc).execute(board_id='1', group_id='topics')
    assert isinstance(result, Group)
    svc.delete_group.assert_called_once_with(board_id='1', group_id='topics')


# *** tests: board column events

COLUMN_PAYLOAD = {
    'id': 'status',
    'title': 'Status',
    'type': 'status',
    'description': 'State',
    'settings_str': '{}',
}


# ** test: create_board_column_event
def test_create_board_column_event():
    from tiferet_monday.events.board import CreateBoardColumn
    svc = Mock()
    svc.add_column.return_value = COLUMN_PAYLOAD
    result = CreateBoardColumn(board_service=svc).execute(
        board_id='1',
        title='Status',
        column_type='status',
        description='State',
    )
    assert isinstance(result, Column)
    assert result.name == 'Status'
    assert result.settings_str == '{}'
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


# ** test: change_column_title_event
def test_change_column_title_event():
    from tiferet_monday.events.board import ChangeColumnTitle
    svc = Mock()
    svc.change_column_title.return_value = dict(COLUMN_PAYLOAD, title='State')
    result = ChangeColumnTitle(board_service=svc).execute(board_id='1', column_id='status', title='State')
    assert isinstance(result, Column)
    assert result.name == 'State'
    svc.change_column_title.assert_called_once_with(board_id='1', column_id='status', title='State')


# ** test: change_column_metadata_event
def test_change_column_metadata_event():
    from tiferet_monday.events.board import ChangeColumnMetadata
    svc = Mock()
    svc.change_column_metadata.return_value = dict(COLUMN_PAYLOAD, description='Updated')
    result = ChangeColumnMetadata(board_service=svc).execute(
        board_id='1',
        column_id='status',
        column_property='description',
        value='Updated',
    )
    assert isinstance(result, Column)
    assert result.description == 'Updated'
    svc.change_column_metadata.assert_called_once_with(
        board_id='1',
        column_id='status',
        column_property='description',
        value='Updated',
    )


# ** test: delete_board_column_event
def test_delete_board_column_event():
    from tiferet_monday.events.board import DeleteBoardColumn
    svc = Mock()
    svc.delete_column.return_value = COLUMN_PAYLOAD
    result = DeleteBoardColumn(board_service=svc).execute(board_id='1', column_id='status')
    assert isinstance(result, Column)
    assert result.id == 'status'
    svc.delete_column.assert_called_once_with(board_id='1', column_id='status')


# *** tests: asset upload events

ASSET_EVENT_PAYLOAD = {
    'id': '900',
    'name': 'report.txt',
    'url': 'https://files.example/report.txt',
    'public_url': 'https://files.example/public/report.txt',
    'file_extension': '.txt',
    'file_size': 11,
    'uploaded_by': {'id': '10', 'name': 'Alice'},
}


# ** test: add_file_to_column_event
def test_add_file_to_column_event():
    from tiferet_monday.domain.asset import Asset
    from tiferet_monday.events.asset import AddFileToColumn
    svc = Mock()
    svc.add_file_to_column.return_value = ASSET_EVENT_PAYLOAD
    result = AddFileToColumn(asset_service=svc).execute(
        item_id='10',
        column_id='files',
        file=b'hello world',
        filename='report.txt',
    )
    assert isinstance(result, Asset)
    assert result.id == '900'
    assert result.uploaded_by.name == 'Alice'
    svc.add_file_to_column.assert_called_once_with(
        item_id='10',
        column_id='files',
        file=b'hello world',
        filename='report.txt',
    )


# ** test: add_file_to_update_event
def test_add_file_to_update_event():
    from tiferet_monday.domain.asset import Asset
    from tiferet_monday.events.asset import AddFileToUpdate
    svc = Mock()
    svc.add_file_to_update.return_value = ASSET_EVENT_PAYLOAD
    result = AddFileToUpdate(asset_service=svc).execute(update_id='200', file=b'hello world')
    assert isinstance(result, Asset)
    assert result.name == 'report.txt'
    svc.add_file_to_update.assert_called_once_with(
        update_id='200',
        file=b'hello world',
        filename=None,
    )


# *** tests: asset read events

# ** test: query_assets_event
def test_query_assets_event():
    from tiferet_monday.domain.asset import Asset
    from tiferet_monday.events.asset import QueryAssets
    svc = Mock()
    svc.get_assets.return_value = [ASSET_EVENT_PAYLOAD]
    result = QueryAssets(asset_service=svc).execute(ids=['900'])
    assert len(result) == 1
    assert isinstance(result[0], Asset)
    assert result[0].id == '900'
    svc.get_assets.assert_called_once_with(ids=['900'])


# ** test: query_item_assets_event
def test_query_item_assets_event():
    from tiferet_monday.domain.asset import Asset
    from tiferet_monday.events.asset import QueryItemAssets
    svc = Mock()
    svc.get_item_assets.return_value = [ASSET_EVENT_PAYLOAD]
    result = QueryItemAssets(asset_service=svc).execute(item_id='10', assets_source='gallery', column_ids=['files'])
    assert isinstance(result[0], Asset)
    svc.get_item_assets.assert_called_once_with(
        item_id='10',
        assets_source='gallery',
        column_ids=['files'],
    )


# ** test: query_update_assets_event
def test_query_update_assets_event():
    from tiferet_monday.domain.asset import Asset
    from tiferet_monday.events.asset import QueryUpdateAssets
    svc = Mock()
    svc.get_update_assets.return_value = []
    result = QueryUpdateAssets(asset_service=svc).execute(update_id='200')
    assert result == []
    svc.get_update_assets.assert_called_once_with(update_id='200')


# *** tests: update assets on item event

# ** test: update_assets_on_item_event
def test_update_assets_on_item_event():
    from tiferet_monday.events.asset import UpdateAssetsOnItem
    svc = Mock()
    svc.update_assets_on_item.return_value = {
        'id': '10',
        'name': 'Task',
        'state': 'active',
        'board': {'id': '1'},
        'group': {'id': 'topics'},
    }
    files = [{'name': 'report.txt', 'file_type': 'asset', 'asset_id': '900'}]
    result = UpdateAssetsOnItem(asset_service=svc).execute(
        board_id='1',
        item_id='10',
        column_id='files',
        files=files,
    )
    assert isinstance(result, Item)
    assert result.board_id == '1'
    assert result.group_id == 'topics'
    svc.update_assets_on_item.assert_called_once_with(
        board_id='1',
        item_id='10',
        column_id='files',
        files=files,
    )


# *** tests: filtered item query events

# ** test: query_board_items_with_query_params
def test_query_board_items_with_query_params():
    svc = Mock()
    svc.query_items_page.return_value = ItemPage(items=[Item(id='10', name='tiferet')])
    query_params = {'rules': [{'column_id': 'name', 'compare_value': ['tiferet'], 'operator': 'contains_text'}]}
    result = QueryBoardItems(board_service=svc).execute(board_id='1', limit=5, query_params=query_params)
    assert isinstance(result, ItemPage)
    svc.query_items_page.assert_called_once_with(board_id='1', limit=5, cursor=None, query_params=query_params)


# ** test: query_board_items_by_column_values
def test_query_board_items_by_column_values():
    from tiferet_monday.events.board import QueryBoardItemsByColumnValues
    svc = Mock()
    svc.query_items_page_by_column_values.return_value = ItemPage(items=[Item(id='10', name='tiferet')], cursor='cur1')
    columns = [{'column_id': 'name', 'column_values': ['tiferet']}]
    result = QueryBoardItemsByColumnValues(board_service=svc).execute(board_id='1', columns=columns, limit=5)
    assert isinstance(result, ItemPage)
    assert result.cursor == 'cur1'
    svc.query_items_page_by_column_values.assert_called_once_with(board_id='1', columns=columns, limit=5, cursor=None)


# ** test: query_board_items_by_column_values_with_cursor
def test_query_board_items_by_column_values_with_cursor():
    from tiferet_monday.events.board import QueryBoardItemsByColumnValues
    svc = Mock()
    svc.query_items_page_by_column_values.return_value = ItemPage(items=[Item(id='12', name='tiferet-kb')])
    QueryBoardItemsByColumnValues(board_service=svc).execute(board_id='1', limit=5, cursor='cur1')
    svc.query_items_page_by_column_values.assert_called_once_with(board_id='1', columns=None, limit=5, cursor='cur1')


# *** tests: item lifecycle events

# ** test: duplicate_item_event
def test_duplicate_item_event():
    from tiferet_monday.events import DuplicateItem
    svc = Mock()
    svc.duplicate_item.return_value = {'id': '20', 'name': 'Task'}
    result = DuplicateItem(item_service=svc).execute(board_id='1', item_id='10', with_updates=True)
    assert result == {'id': '20', 'name': 'Task'}
    svc.duplicate_item.assert_called_once_with(board_id='1', item_id='10', with_updates=True)


# ** test: move_item_to_board_event
def test_move_item_to_board_event():
    from tiferet_monday.events import MoveItemToBoard
    svc = Mock()
    svc.move_item_to_board.return_value = {'id': '10', 'name': 'Task'}
    mapping = [{'source': 'status', 'target': 'status_2'}]
    result = MoveItemToBoard(item_service=svc).execute(item_id='10', board_id='2', group_id='done', columns_mapping=mapping)
    assert result['id'] == '10'
    svc.move_item_to_board.assert_called_once_with(
        item_id='10',
        board_id='2',
        group_id='done',
        columns_mapping=mapping,
        subitems_columns_mapping=None,
    )


# ** test: change_item_position_event
def test_change_item_position_event():
    from tiferet_monday.events import ChangeItemPosition
    svc = Mock()
    svc.change_item_position.return_value = {'id': '10', 'name': 'Task'}
    ChangeItemPosition(item_service=svc).execute(item_id='10', position_relative_method='after_at', relative_to='11')
    svc.change_item_position.assert_called_once_with(
        item_id='10',
        group_id=None,
        group_top=None,
        position_relative_method='after_at',
        relative_to='11',
    )


# ** test: clear_item_updates_event
def test_clear_item_updates_event():
    from tiferet_monday.events import ClearItemUpdates
    svc = Mock()
    svc.clear_item_updates.return_value = {'id': '10', 'name': 'Task'}
    result = ClearItemUpdates(item_service=svc).execute(item_id='10')
    assert result['id'] == '10'
    svc.clear_item_updates.assert_called_once_with(item_id='10')


# *** tests: json column value and label option events

# ** test: change_json_column_value_event
def test_change_json_column_value_event():
    from tiferet_monday.events import ChangeJsonColumnValue
    svc = Mock()
    svc.change_column_value.return_value = {'id': '10', 'name': 'Task'}
    result = ChangeJsonColumnValue(item_service=svc).execute(item_id='10', board_id='1', column_id='status', value={'label': 'Done'}, create_labels_if_missing=True)
    assert result['id'] == '10'
    svc.change_column_value.assert_called_once_with(
        item_id='10',
        board_id='1',
        column_id='status',
        value={'label': 'Done'},
        create_labels_if_missing=True,
    )


# ** test: change_column_value_event_still_simple
def test_change_column_value_event_still_simple():
    svc = Mock()
    svc.change_simple_column_value.return_value = {'id': '10'}
    ChangeColumnValue(item_service=svc).execute(item_id='10', board_id='1', column_id='text', value='hello', create_labels_if_missing=True)
    svc.change_simple_column_value.assert_called_once_with(
        item_id='10',
        board_id='1',
        column_id='text',
        value='hello',
        create_labels_if_missing=True,
    )
    svc.change_column_value.assert_not_called()


# ** test: change_multiple_column_values_event_create_labels
def test_change_multiple_column_values_event_create_labels():
    svc = Mock()
    svc.change_multiple_column_values.return_value = {'id': '10'}
    ChangeMultipleColumnValues(item_service=svc).execute(item_id='10', board_id='1', column_values={'status': 'New'}, create_labels_if_missing=True)
    svc.change_multiple_column_values.assert_called_once_with(
        item_id='10',
        board_id='1',
        column_values={'status': 'New'},
        create_labels_if_missing=True,
    )


# ** test: create_subitem_event_create_labels
def test_create_subitem_event_create_labels():
    svc = Mock()
    svc.create_subitem.return_value = {'id': '30'}
    CreateSubitem(item_service=svc).execute(parent_item_id='10', item_name='Sub', create_labels_if_missing=True)
    svc.create_subitem.assert_called_once_with(
        parent_item_id='10',
        item_name='Sub',
        column_values=None,
        create_labels_if_missing=True,
    )


# ** test: create_board_item_event_positioning
def test_create_board_item_event_positioning():
    svc = Mock()
    svc.create_item.return_value = {'id': '11', 'name': 'New Item'}
    CreateBoardItem(board_service=svc).execute(board_id='1', item_name='New Item', position_relative_method='before_at', relative_to='10')
    svc.create_item.assert_called_once_with(
        board_id='1',
        item_name='New Item',
        group_id=None,
        column_values=None,
        create_labels_if_missing=False,
        position_relative_method='before_at',
        relative_to='10',
    )


# *** tests: bulk item lifecycle events

# ** test: bulk_archive_items_event
def test_bulk_archive_items_event():
    from tiferet_monday.events import BulkArchiveItems
    from tiferet_monday.domain.item import BulkItemOperationResult
    svc = Mock()
    svc.bulk_archive_items.return_value = {'job_id': 'job-1'}
    result = BulkArchiveItems(item_service=svc).execute(board_id='1', item_ids=['10', '11'])
    assert isinstance(result, BulkItemOperationResult)
    assert result.job_id == 'job-1'
    svc.bulk_archive_items.assert_called_once_with(board_id='1', item_ids=['10', '11'])


# ** test: bulk_delete_items_event
def test_bulk_delete_items_event():
    from tiferet_monday.events import BulkDeleteItems
    from tiferet_monday.domain.item import BulkItemOperationResult
    svc = Mock()
    svc.bulk_delete_items.return_value = {}
    result = BulkDeleteItems(item_service=svc).execute(board_id='1', item_ids=['10'])
    assert isinstance(result, BulkItemOperationResult)
    assert result.job_id is None
    svc.bulk_delete_items.assert_called_once_with(board_id='1', item_ids=['10'])


# *** tests: doc read events

DOC_EVENT_PAYLOAD = {
    'id': '123',
    'object_id': '456',
    'name': 'Spec',
    'doc_kind': 'public',
    'workspace_id': '7',
}


# ** test: query_docs_event
def test_query_docs_event():
    from tiferet_monday.domain.doc import Document
    from tiferet_monday.events.doc import QueryDocs
    svc = Mock()
    svc.query_docs.return_value = [DOC_EVENT_PAYLOAD]
    result = QueryDocs(doc_service=svc).execute(workspace_ids=['7'], limit=5, order_by='used_at')
    assert len(result) == 1
    assert isinstance(result[0], Document)
    assert result[0].name == 'Spec'
    svc.query_docs.assert_called_once_with(
        ids=None,
        object_ids=None,
        workspace_ids=['7'],
        limit=5,
        page=None,
        order_by='used_at',
    )


# ** test: get_doc_event
def test_get_doc_event():
    from tiferet_monday.domain.doc import Document
    from tiferet_monday.events.doc import GetDoc
    svc = Mock()
    svc.query_docs.return_value = [DOC_EVENT_PAYLOAD]
    result = GetDoc(doc_service=svc).execute(doc_id='123')
    assert isinstance(result, Document)
    assert result.id == '123'
    svc.query_docs.assert_called_once_with(ids=['123'], limit=1)


# ** test: get_doc_event_not_found
def test_get_doc_event_not_found_returns_none():
    from tiferet_monday.events.doc import GetDoc
    svc = Mock()
    svc.query_docs.return_value = []
    assert GetDoc(doc_service=svc).execute(doc_id='999') is None


# ** test: query_doc_blocks_event
def test_query_doc_blocks_event():
    from tiferet_monday.domain.doc import DocumentBlock
    from tiferet_monday.events.doc import QueryDocBlocks
    svc = Mock()
    svc.query_doc_blocks.return_value = [{'id': 'b1', 'type': 'normal text'}]
    result = QueryDocBlocks(doc_service=svc).execute(doc_id='123', limit=5)
    assert isinstance(result[0], DocumentBlock)
    assert result[0].id == 'b1'
    svc.query_doc_blocks.assert_called_once_with(doc_id='123', limit=5, page=None)


# *** tests: doc lifecycle events

# ** test: create_doc_event
def test_create_doc_event():
    from tiferet_monday.domain.doc import Document
    from tiferet_monday.events.doc import CreateDoc
    svc = Mock()
    svc.create_doc.return_value = DOC_EVENT_PAYLOAD
    location = {'workspace': {'workspace_id': '7', 'name': 'Spec'}}
    result = CreateDoc(doc_service=svc).execute(location=location, doc_owner_ids=['10'])
    assert isinstance(result, Document)
    svc.create_doc.assert_called_once_with(location=location, doc_owner_ids=['10'])


# ** test: update_doc_name_event_payload_document
def test_update_doc_name_event_uses_payload_document():
    from tiferet_monday.events.doc import UpdateDocName
    svc = Mock()
    svc.update_doc_name.return_value = {'id': '123', 'name': 'Renamed'}
    result = UpdateDocName(doc_service=svc).execute(doc_id='123', name='Renamed')
    assert result.name == 'Renamed'
    svc.query_docs.assert_not_called()


# ** test: update_doc_name_event_rereads
def test_update_doc_name_event_rereads_on_confirmation():
    from tiferet_monday.events.doc import UpdateDocName
    svc = Mock()
    svc.update_doc_name.return_value = {'success': True}
    svc.query_docs.return_value = [dict(DOC_EVENT_PAYLOAD, name='Renamed')]
    result = UpdateDocName(doc_service=svc).execute(doc_id='123', name='Renamed')
    assert result.name == 'Renamed'
    svc.query_docs.assert_called_once_with(ids=['123'], limit=1)


# ** test: update_doc_name_event_missing_after_update
def test_update_doc_name_event_missing_after_update_raises():
    from tiferet_monday.events.doc import UpdateDocName
    svc = Mock()
    svc.update_doc_name.return_value = True
    svc.query_docs.return_value = []
    with pytest.raises(TiferetError) as exc_info:
        UpdateDocName(doc_service=svc).execute(doc_id='123', name='Renamed')
    assert exc_info.value.error_code == error.DOCUMENT_NOT_FOUND_ID
    assert exc_info.value.kwargs == {'doc_id': '123'}


# ** test: duplicate_doc_event_nested_document
def test_duplicate_doc_event_nested_document():
    from tiferet_monday.events.doc import DuplicateDoc
    svc = Mock()
    svc.duplicate_doc.return_value = {'doc': dict(DOC_EVENT_PAYLOAD, id='124')}
    result = DuplicateDoc(doc_service=svc).execute(doc_id='123', duplicate_type='duplicate_doc_with_content_and_updates')
    assert result.id == '124'
    svc.duplicate_doc.assert_called_once_with(doc_id='123', duplicate_type='duplicate_doc_with_content_and_updates')
    svc.query_docs.assert_not_called()


# ** test: duplicate_doc_event_reads_new_id
def test_duplicate_doc_event_reads_new_id():
    from tiferet_monday.events.doc import DuplicateDoc
    svc = Mock()
    svc.duplicate_doc.return_value = {'doc_id': 124}
    svc.query_docs.return_value = [dict(DOC_EVENT_PAYLOAD, id='124')]
    result = DuplicateDoc(doc_service=svc).execute(doc_id='123')
    assert result.id == '124'
    svc.query_docs.assert_called_once_with(ids=['124'], limit=1)


# ** test: duplicate_doc_event_bare_id
def test_duplicate_doc_event_bare_id():
    from tiferet_monday.events.doc import DuplicateDoc
    svc = Mock()
    svc.duplicate_doc.return_value = '124'
    svc.query_docs.return_value = [dict(DOC_EVENT_PAYLOAD, id='124')]
    assert DuplicateDoc(doc_service=svc).execute(doc_id='123').id == '124'


# ** test: duplicate_doc_event_without_id
def test_duplicate_doc_event_without_id_raises():
    from tiferet_monday.events.doc import DuplicateDoc
    svc = Mock()
    svc.duplicate_doc.return_value = {'success': True}
    with pytest.raises(TiferetError) as exc_info:
        DuplicateDoc(doc_service=svc).execute(doc_id='123')
    assert exc_info.value.error_code == error.DOCUMENT_DUPLICATE_ID_MISSING_ID


# ** test: duplicate_doc_not_found
def test_duplicate_doc_not_found():
    from tiferet_monday.events.doc import DuplicateDoc
    svc = Mock()
    svc.duplicate_doc.return_value = {'doc_id': 124}
    svc.query_docs.return_value = []
    with pytest.raises(TiferetError) as exc_info:
        DuplicateDoc(doc_service=svc).execute(doc_id='123')
    assert exc_info.value.error_code == error.DOCUMENT_NOT_FOUND_ID
    assert exc_info.value.kwargs == {'doc_id': '124'}


# ** test: update_board_not_found
def test_update_board_not_found():
    from tiferet_monday.events.board import UpdateBoard
    svc = Mock()
    svc.update_board.return_value = {'success': True}
    svc.get_boards.return_value = []
    with pytest.raises(TiferetError) as exc_info:
        UpdateBoard(board_service=svc).execute(board_id='1', board_attribute='name', new_value='B')
    assert exc_info.value.error_code == error.BOARD_NOT_FOUND_ID


# ** test: delete_doc_event
def test_delete_doc_event():
    from tiferet_monday.domain.doc import Document
    from tiferet_monday.events.doc import DeleteDoc
    svc = Mock()
    svc.delete_doc.return_value = {'id': '123', 'name': 'Spec'}
    result = DeleteDoc(doc_service=svc).execute(doc_id='123')
    assert isinstance(result, Document)
    svc.delete_doc.assert_called_once_with(doc_id='123')
    svc.delete_doc.return_value = {'success': True}
    assert DeleteDoc(doc_service=svc).execute(doc_id='123') is None


# *** tests: doc block events

# ** test: create_doc_block_event
def test_create_doc_block_event():
    from tiferet_monday.domain.doc import DocumentBlock
    from tiferet_monday.events.doc import CreateDocBlock
    svc = Mock()
    svc.create_doc_block.return_value = {'id': 'b1', 'type': 'normal_text'}
    content = {'deltaFormat': [{'insert': 'Hello'}]}
    result = CreateDocBlock(doc_service=svc).execute(doc_id='123', block_type='normal_text', content=content, after_block_id='b0')
    assert isinstance(result, DocumentBlock)
    assert result.id == 'b1'
    svc.create_doc_block.assert_called_once_with(
        doc_id='123',
        block_type='normal_text',
        content=content,
        after_block_id='b0',
        parent_block_id=None,
    )


# ** test: create_doc_blocks_event
def test_create_doc_blocks_event():
    from tiferet_monday.domain.doc import DocumentBlock
    from tiferet_monday.events.doc import CreateDocBlocks
    svc = Mock()
    svc.create_doc_blocks.return_value = [{'id': 'b1'}, {'id': 'b2'}]
    blocks_input = [{'divider_block': {}}]
    result = CreateDocBlocks(doc_service=svc).execute(doc_id='123', blocks_input=blocks_input)
    assert [b.id for b in result] == ['b1', 'b2']
    assert isinstance(result[0], DocumentBlock)
    svc.create_doc_blocks.assert_called_once_with(doc_id='123', blocks_input=blocks_input, after_block_id=None)


# ** test: update_doc_block_event
def test_update_doc_block_event():
    from tiferet_monday.domain.doc import DocumentBlock
    from tiferet_monday.events.doc import UpdateDocBlock
    svc = Mock()
    svc.update_doc_block.return_value = {'id': 'b1', 'content': {'deltaFormat': []}}
    result = UpdateDocBlock(doc_service=svc).execute(block_id='b1', content={'deltaFormat': []})
    assert isinstance(result, DocumentBlock)
    svc.update_doc_block.assert_called_once_with(block_id='b1', content={'deltaFormat': []})


# ** test: delete_doc_block_event
def test_delete_doc_block_event():
    from tiferet_monday.events.doc import DeleteDocBlock
    svc = Mock()
    svc.delete_doc_block.return_value = {'id': 'b1'}
    assert DeleteDocBlock(doc_service=svc).execute(block_id='b1') == {'id': 'b1'}
    svc.delete_doc_block.assert_called_once_with(block_id='b1')


# ** test: delete_doc_blocks_event
def test_delete_doc_blocks_event():
    from tiferet_monday.events.doc import DeleteDocBlocks
    svc = Mock()
    svc.delete_doc_blocks.return_value = [{'id': 'b1'}, {'id': 'b2'}]
    assert DeleteDocBlocks(doc_service=svc).execute(block_ids=['b1', 'b2']) == [{'id': 'b1'}, {'id': 'b2'}]
    svc.delete_doc_blocks.assert_called_once_with(block_ids=['b1', 'b2'])


# *** tests: doc markdown and html interop events

# ** test: export_markdown_from_doc_event
def test_export_markdown_from_doc_event():
    from tiferet_monday.domain.doc import ExportMarkdownResult
    from tiferet_monday.events.doc import ExportMarkdownFromDoc
    svc = Mock()
    svc.export_markdown_from_doc.return_value = {'success': True, 'markdown': '# Title', 'error': None}
    result = ExportMarkdownFromDoc(doc_service=svc).execute(doc_id='123', block_ids=['b1'])
    assert isinstance(result, ExportMarkdownResult)
    assert result.markdown == '# Title'
    svc.export_markdown_from_doc.assert_called_once_with(doc_id='123', block_ids=['b1'])


# ** test: add_content_to_doc_from_markdown_event
def test_add_content_to_doc_from_markdown_event():
    from tiferet_monday.domain.doc import DocBlocksFromMarkdownResult
    from tiferet_monday.events.doc import AddContentToDocFromMarkdown
    svc = Mock()
    svc.add_content_to_doc_from_markdown.return_value = {'success': True, 'block_ids': ['b1']}
    result = AddContentToDocFromMarkdown(doc_service=svc).execute(doc_id='123', markdown='# Title')
    assert isinstance(result, DocBlocksFromMarkdownResult)
    assert result.block_ids == ['b1']
    svc.add_content_to_doc_from_markdown.assert_called_once_with(doc_id='123', markdown='# Title', after_block_id=None)


# ** test: import_doc_from_html_event
def test_import_doc_from_html_event():
    from tiferet_monday.domain.doc import ImportDocFromHtmlResult
    from tiferet_monday.events.doc import ImportDocFromHtml
    svc = Mock()
    svc.import_doc_from_html.return_value = {'success': True, 'doc_id': '123'}
    result = ImportDocFromHtml(doc_service=svc).execute(workspace_id='7', html='<h1>Title</h1>', kind='public', title='Title')
    assert isinstance(result, ImportDocFromHtmlResult)
    assert result.doc_id == '123'
    svc.import_doc_from_html.assert_called_once_with(
        workspace_id='7',
        html='<h1>Title</h1>',
        kind='public',
        folder_id=None,
        title='Title',
    )


# ** test: query_updates_filters
def test_query_updates_filters():
    svc = Mock()
    svc.query_updates.return_value = [{'id': '1', 'body': 'Hi', 'created_at': '2026-01-02'}]
    result = QueryUpdates(update_service=svc).execute(limit=5, ids=['1'], from_date='2026-01-01', to_date='2026-12-31')
    assert result[0].created_at == '2026-01-02'
    svc.query_updates.assert_called_once_with(
        item_id=None,
        limit=5,
        page=1,
        ids=['1'],
        from_date='2026-01-01',
        to_date='2026-12-31',
    )


# ** test: create_update_event_options
def test_create_update_event_options():
    svc = Mock()
    svc.create_update.return_value = {'id': '2', 'body': 'Comment'}
    mentions = [{'id': '123', 'type': 'User'}]
    result = CreateUpdate(update_service=svc).execute(
        item_id='100',
        body='Comment',
        parent_id='9',
        mentions_list=mentions,
        original_creation_date='2026-01-01',
        use_app_info=True,
    )
    assert isinstance(result, Update)
    svc.create_update.assert_called_once_with(
        item_id='100',
        body='Comment',
        parent_id='9',
        mentions_list=mentions,
        original_creation_date='2026-01-01',
        use_app_info=True,
    )


# ** test: edit_update_event
def test_edit_update_event():
    from tiferet_monday.events import EditUpdate
    svc = Mock()
    svc.edit_update.return_value = {'id': '1', 'body': 'Edited'}
    result = EditUpdate(update_service=svc).execute(update_id='1', body='Edited')
    assert isinstance(result, Update)
    assert result.body == 'Edited'
    svc.edit_update.assert_called_once_with(update_id='1', body='Edited')


# ** test: like_unlike_pin_unpin_events
def test_like_unlike_pin_unpin_events():
    from tiferet_monday.events import LikeUpdate, UnlikeUpdate, PinUpdateToTop, UnpinUpdateFromTop
    svc = Mock()
    svc.like_update.return_value = {'id': '1', 'likes': [{'id': '9', 'reaction_type': 'Like'}]}
    svc.unlike_update.return_value = {'id': '1'}
    svc.pin_to_top.return_value = {'id': '1', 'pinned_to_top': [{'item_id': '10'}]}
    svc.unpin_from_top.return_value = {'id': '1'}
    liked = LikeUpdate(update_service=svc).execute(update_id='1', reaction_type='Like')
    assert isinstance(liked, Update)
    assert liked.likes[0].reaction_type == 'Like'
    assert isinstance(UnlikeUpdate(update_service=svc).execute(update_id='1'), Update)
    pinned = PinUpdateToTop(update_service=svc).execute(update_id='1', item_id='10')
    assert pinned.pinned_to_top[0].item_id == '10'
    assert isinstance(UnpinUpdateFromTop(update_service=svc).execute(update_id='1'), Update)
    svc.like_update.assert_called_once_with(update_id='1', reaction_type='Like')
    svc.unlike_update.assert_called_once_with(update_id='1')
    svc.pin_to_top.assert_called_once_with(update_id='1', item_id='10')
    svc.unpin_from_top.assert_called_once_with(update_id='1', item_id=None)


# *** tests: workspace update and get events

WS_EVENT_PAYLOAD = {
    'id': '10234662',
    'name': 'Projects',
    'kind': 'open',
    'is_default_workspace': False,
}


# ** test: get_workspaces_passes_filters
def test_get_workspaces_passes_filters():
    svc = Mock()
    svc.get_workspaces.return_value = [WS_EVENT_PAYLOAD]
    result = GetWorkspaces(workspace_service=svc).execute(
        limit=10,
        state='all',
        order_by='created_at',
        membership_kind='member',
        query_params={'account_product_kind': 'crm'},
    )
    assert isinstance(result[0], Workspace)
    assert result[0].is_default_workspace is False
    svc.get_workspaces.assert_called_once_with(
        ids=None,
        kind=None,
        limit=10,
        page=1,
        state='all',
        order_by='created_at',
        membership_kind='member',
        query_params={'account_product_kind': 'crm'},
    )


# ** test: get_workspace
def test_get_workspace_event():
    from tiferet_monday.events.workspace import GetWorkspace
    svc = Mock()
    svc.get_workspaces.return_value = [WS_EVENT_PAYLOAD]
    result = GetWorkspace(workspace_service=svc).execute(workspace_id='10234662')
    assert isinstance(result, Workspace)
    assert result.id == '10234662'
    svc.get_workspaces.assert_called_once_with(ids=['10234662'], limit=1, state='all')


# ** test: get_workspace_missing
def test_get_workspace_event_missing():
    from tiferet_monday.events.workspace import GetWorkspace
    svc = Mock()
    svc.get_workspaces.return_value = []
    assert GetWorkspace(workspace_service=svc).execute(workspace_id='999') is None


# ** test: create_workspace_account_product
def test_create_workspace_event_account_product():
    svc = Mock()
    svc.create_workspace.return_value = {'id': '2', 'name': 'New WS'}
    result = CreateWorkspace(workspace_service=svc).execute(name='New WS', account_product_id='55')
    assert isinstance(result, Workspace)
    svc.create_workspace.assert_called_once_with(name='New WS', kind='open', description=None, account_product_id='55')


# ** test: update_workspace
def test_update_workspace_event():
    from tiferet_monday.events.workspace import UpdateWorkspace
    svc = Mock()
    svc.update_workspace.return_value = {'id': '1', 'name': 'Renamed'}
    result = UpdateWorkspace(workspace_service=svc).execute(workspace_id='1', attributes={'name': 'Renamed'})
    assert isinstance(result, Workspace)
    assert result.name == 'Renamed'
    svc.update_workspace.assert_called_once_with(workspace_id='1', attributes={'name': 'Renamed'})


# ** test: workspace_events_exported
def test_workspace_events_exported():
    from tiferet_monday import events
    for name in ('GetWorkspaces', 'GetWorkspace', 'CreateWorkspace', 'UpdateWorkspace', 'DeleteWorkspace'):
        assert hasattr(events, name)


# *** tests: folder events

FOLDER_EVENT_PAYLOAD = {
    'id': '100',
    'name': 'Specs',
    'workspace': {'id': '10234662', 'name': 'Projects'},
}


# ** test: query_folders
def test_query_folders_event():
    from tiferet_monday.events.workspace import QueryFolders
    from tiferet_monday.domain.workspace import Folder
    svc = Mock()
    svc.get_folders.return_value = [FOLDER_EVENT_PAYLOAD]
    result = QueryFolders(workspace_service=svc).execute(workspace_ids=['10234662'], ids=['100'], limit=10, page=2)
    assert isinstance(result[0], Folder)
    assert result[0].workspace.name == 'Projects'
    svc.get_folders.assert_called_once_with(workspace_ids=['10234662'], ids=['100'], limit=10, page=2)


# ** test: create_folder
def test_create_folder_event():
    from tiferet_monday.events.workspace import CreateFolder
    from tiferet_monday.domain.workspace import Folder
    svc = Mock()
    svc.create_folder.return_value = FOLDER_EVENT_PAYLOAD
    result = CreateFolder(workspace_service=svc).execute(name='Specs', workspace_id='10234662', color='BRIGHT_BLUE')
    assert isinstance(result, Folder)
    svc.create_folder.assert_called_once_with(name='Specs', workspace_id='10234662', color='BRIGHT_BLUE', parent_folder_id=None, custom_icon=None, font_weight=None)


# ** test: update_folder
def test_update_folder_event():
    from tiferet_monday.events.workspace import UpdateFolder
    from tiferet_monday.domain.workspace import Folder
    svc = Mock()
    svc.update_folder.return_value = dict(FOLDER_EVENT_PAYLOAD, name='Renamed')
    position = {'object_id': '101', 'object_type': 'Folder', 'is_after': False}
    result = UpdateFolder(workspace_service=svc).execute(folder_id='100', name='Renamed', position=position)
    assert isinstance(result, Folder)
    assert result.name == 'Renamed'
    svc.update_folder.assert_called_once_with(folder_id='100', name='Renamed', color=None, parent_folder_id=None, workspace_id=None, custom_icon=None, font_weight=None, position=position, account_product_id=None)


# ** test: delete_folder
def test_delete_folder_event():
    from tiferet_monday.events.workspace import DeleteFolder
    from tiferet_monday.domain.workspace import Folder
    svc = Mock()
    svc.delete_folder.return_value = FOLDER_EVENT_PAYLOAD
    result = DeleteFolder(workspace_service=svc).execute(folder_id='100')
    assert isinstance(result, Folder)
    svc.delete_folder.assert_called_once_with(folder_id='100')


# ** test: folder_events_exported
def test_folder_events_exported():
    from tiferet_monday import events
    for name in ('QueryFolders', 'CreateFolder', 'UpdateFolder', 'DeleteFolder'):
        assert hasattr(events, name)


# *** tests: meta events

# ** test: get_complexity
def test_get_complexity_event():
    from tiferet_monday.events.meta import GetComplexity
    from tiferet_monday.domain.meta import Complexity
    svc = Mock()
    svc.get_complexity.return_value = {'before': 100, 'after': 90, 'query': 10, 'reset_in_x_seconds': 30}
    result = GetComplexity(meta_service=svc).execute()
    assert isinstance(result, Complexity)
    assert result.query == 10
    svc.get_complexity.assert_called_once_with()


# ** test: get_api_version
def test_get_api_version_event():
    from tiferet_monday.events.meta import GetApiVersion
    from tiferet_monday.domain.meta import ApiVersion
    svc = Mock()
    svc.get_version.return_value = {'value': '2026-10', 'display_name': '2026-10', 'kind': 'current'}
    result = GetApiVersion(meta_service=svc).execute()
    assert isinstance(result, ApiVersion)
    assert result.value == '2026-10'
    svc.get_version.assert_called_once_with()


# ** test: get_api_versions
def test_get_api_versions_event():
    from tiferet_monday.events.meta import GetApiVersions
    from tiferet_monday.domain.meta import ApiVersion
    svc = Mock()
    svc.get_versions.return_value = [
        {'value': '2026-10', 'display_name': '2026-10', 'kind': 'current'},
        {'value': 'dev', 'display_name': 'dev', 'kind': 'dev'},
    ]
    result = GetApiVersions(meta_service=svc).execute()
    assert len(result) == 2
    assert all(isinstance(v, ApiVersion) for v in result)
    assert result[1].kind == 'dev'


# ** test: meta_events_exported
def test_meta_events_exported():
    from tiferet_monday import events, domain, interfaces, repos
    for name in ('GetComplexity', 'GetApiVersion', 'GetApiVersions'):
        assert hasattr(events, name)
    assert hasattr(domain, 'Complexity')
    assert hasattr(domain, 'ApiVersion')
    assert hasattr(interfaces, 'MetaService')
    assert hasattr(repos, 'MetaV2Repository')


# ** test: get_account_enriched
def test_get_account_enriched():
    from tiferet_monday.domain.user import AccountPlan, AccountProduct
    svc = Mock()
    svc.get_account.return_value = {
        'id': '1',
        'name': 'Acme',
        'plan': {'max_users': 5, 'period': 'yearly', 'tier': 'pro', 'version': 1},
        'products': [{'id': '9', 'kind': 'core', 'tier': 'pro', 'default_workspace_id': '7'}],
    }
    result = GetAccount(user_service=svc).execute()
    assert isinstance(result, Account)
    assert isinstance(result.plan, AccountPlan)
    assert result.plan.period == 'yearly'
    assert isinstance(result.products[0], AccountProduct)
    assert result.products[0].kind == 'core'


# *** tests: search events

SEARCH_EVENT_CASES = [
    ('SearchItems', 'search_items', 'SearchItemResults', {'board_ids': ['2'], 'workspace_ids': ['3']}),
    ('SearchBoards', 'search_boards', 'SearchBoardResults', {'board_ids': ['2'], 'workspace_ids': None}),
    ('SearchDocs', 'search_docs', 'SearchDocResults', {'workspace_ids': None, 'ids': ['30']}),
    ('SearchUpdates', 'search_updates', 'SearchUpdateResults', {'board_ids': None, 'workspace_ids': None, 'creator_ids': ['9']}),
    ('SearchUsers', 'search_users', 'SearchUserResults', {}),
    ('SearchWorkspaces', 'search_workspaces', 'SearchWorkspaceResults', {'workspace_ids': None, 'kind': 'open'}),
]


# ** test: search_events
def test_search_events():
    import tiferet_monday.events.search as search_events
    import tiferet_monday.domain.search as search_domain
    for cls_name, meth, model_name, extra in SEARCH_EVENT_CASES:
        svc = Mock()
        getattr(svc, meth).return_value = {'results': []}
        cls = getattr(search_events, cls_name)
        result = cls(search_service=svc).execute(query='q', limit=2, strategy='BALANCED', **extra)
        assert isinstance(result, getattr(search_domain, model_name))
        assert result.results == []
        getattr(svc, meth).assert_called_once_with(query='q', limit=2, strategy='BALANCED', date_range=None, **extra)


# ** test: search_events_null_data
def test_search_events_null_data():
    from tiferet_monday.events.search import SearchItems
    svc = Mock()
    svc.search_items.return_value = None
    assert SearchItems(search_service=svc).execute(query='q').results == []


# ** test: search_events_exported
def test_search_events_exported():
    from tiferet_monday import events, domain, interfaces, repos
    for cls_name, _, model_name, _ in SEARCH_EVENT_CASES:
        assert hasattr(events, cls_name)
        assert hasattr(domain, model_name)
    for name in ('SearchIndexedItem', 'SearchIndexedBoard', 'SearchIndexedDoc', 'SearchDocHighlights', 'SearchIndexedUpdate', 'SearchIndexedUser', 'SearchIndexedWorkspace', 'SearchItemResult', 'SearchBoardResult', 'SearchDocResult', 'SearchUpdateResult', 'SearchUserResult', 'SearchWorkspaceResult'):
        assert hasattr(domain, name)
    assert hasattr(interfaces, 'SearchService')
    assert hasattr(repos, 'SearchV2Repository')


# *** tests: item description and dependency events

# ** test: set_item_description_content
def test_set_item_description_content_event():
    from tiferet_monday.events.item import SetItemDescriptionContent
    from tiferet_monday.domain.doc import DocBlocksFromMarkdownResult
    svc = Mock()
    svc.set_item_description_content.return_value = {'success': True, 'block_ids': ['b1'], 'error': None}
    result = SetItemDescriptionContent(item_service=svc).execute(item_id='10', markdown='# Hi')
    assert isinstance(result, DocBlocksFromMarkdownResult)
    assert result.success is True and result.block_ids == ['b1']
    svc.set_item_description_content.assert_called_once_with(item_id='10', markdown='# Hi')


# ** test: set_item_description_content_null
def test_set_item_description_content_event_null():
    from tiferet_monday.events.item import SetItemDescriptionContent
    svc = Mock()
    svc.set_item_description_content.return_value = {}
    assert SetItemDescriptionContent(item_service=svc).execute(item_id='10', markdown='x').success is False


# ** test: get_item_dependency
def test_get_item_dependency_event():
    from tiferet_monday.events.item import GetItemDependency
    from tiferet_monday.domain.item import ItemDependency, DependencyEdge
    svc = Mock()
    svc.get_item_dependency.return_value = {'item_id': '10', 'predecessors': [{'source_item_id': '9', 'dependency_type': 'SS', 'lag': 3}, None]}
    result = GetItemDependency(item_service=svc).execute(board_id='1', item_id='10')
    assert isinstance(result, ItemDependency)
    assert len(result.predecessors) == 1
    assert isinstance(result.predecessors[0], DependencyEdge)
    assert result.predecessors[0].dependency_type == 'SS'
    svc.get_item_dependency.assert_called_once_with(board_id='1', item_id='10')


# ** test: get_item_dependency_null
def test_get_item_dependency_event_null():
    from tiferet_monday.events.item import GetItemDependency
    svc = Mock()
    svc.get_item_dependency.return_value = None
    assert GetItemDependency(item_service=svc).execute(board_id='1', item_id='10') is None


# ** test: update_dependency_column
def test_update_dependency_column_event():
    from tiferet_monday.events.item import UpdateDependencyColumn
    svc = Mock()
    svc.update_dependency_column.return_value = {'ok': True}
    value = {'added_pulse': [{'linkedPulseId': '9'}]}
    assert UpdateDependencyColumn(item_service=svc).execute(board_id='1', item_id='10', column_id='d', value=value) == {'ok': True}
    svc.update_dependency_column.assert_called_once_with(board_id='1', item_id='10', column_id='d', value=value, successor_new_date=None)


# ** test: batch_update_dependency_column
def test_batch_update_dependency_column_event():
    from tiferet_monday.events.item import BatchUpdateDependencyColumn
    svc = Mock()
    svc.batch_update_dependency_column.return_value = []
    values = [{'pulseId': '10', 'value': {}}]
    assert BatchUpdateDependencyColumn(item_service=svc).execute(board_id='1', column_id='d', values=values) == []
    svc.batch_update_dependency_column.assert_called_once_with(board_id='1', column_id='d', values=values)


# ** test: dependency_events_exported
def test_dependency_events_exported():
    from tiferet_monday import events, domain
    for name in ('SetItemDescriptionContent', 'GetItemDependency', 'UpdateDependencyColumn', 'BatchUpdateDependencyColumn'):
        assert hasattr(events, name)
    assert hasattr(domain, 'DependencyEdge')
    assert hasattr(domain, 'ItemDependency')


# *** tests: board aggregation and history events

# ** test: aggregate_board_items
def test_aggregate_board_items_event():
    from tiferet_monday.events.board import AggregateBoardItems
    from tiferet_monday.domain.analytics import AggregateQueryResult
    svc = Mock()
    svc.aggregate.return_value = {'results': [{'entries': [{'alias': 'count', 'value': {'__typename': 'AggregateBasicAggregationResult', 'result': 3}}, None]}, None]}
    query = {'from': {'type': 'TABLE', 'id': '1'}, 'select': []}
    result = AggregateBoardItems(board_service=svc).execute(query=query)
    assert isinstance(result, AggregateQueryResult)
    assert len(result.results) == 1
    assert len(result.results[0].entries) == 1
    assert result.results[0].entries[0].value.result == 3
    svc.aggregate.assert_called_once_with(query=query)


# ** test: query_items_history
def test_query_items_history_event():
    from tiferet_monday.events.board import QueryItemsHistory
    from tiferet_monday.domain.analytics import ItemsHistoryResultSet
    svc = Mock()
    svc.query_items_history.return_value = {'results': [{'item_id': '10', 'entries': [None, {'alias': 'a', 'value': {'value': 1}}]}], 'after': 'c'}
    result = QueryItemsHistory(board_service=svc).execute(query={'at_timestamps': ['2026-12-01']})
    assert isinstance(result, ItemsHistoryResultSet)
    assert result.after == 'c'
    assert len(result.results[0].entries) == 1
    assert result.results[0].entries[0].value.value == 1


# ** test: aggregate_items_history
def test_aggregate_items_history_event():
    from tiferet_monday.events.board import AggregateItemsHistory
    from tiferet_monday.domain.analytics import AggregateHistoryResultSet
    svc = Mock()
    svc.aggregate_history.return_value = {'results': [{'timestamp': 't', 'entries': None}], 'source_boards': [None, {'board_id': '2'}], 'range_limit_reason': 'DATA_LIMIT'}
    result = AggregateItemsHistory(board_service=svc).execute(query={})
    assert isinstance(result, AggregateHistoryResultSet)
    assert result.results[0].entries == []
    assert [b.board_id for b in result.source_boards] == ['2']
    assert result.range_limit_reason == 'DATA_LIMIT'


# ** test: analytics_events_null
def test_analytics_events_null():
    from tiferet_monday.events.board import AggregateBoardItems, QueryItemsHistory, AggregateItemsHistory
    svc = Mock()
    svc.aggregate.return_value = None
    svc.query_items_history.return_value = None
    svc.aggregate_history.return_value = None
    assert AggregateBoardItems(board_service=svc).execute(query={}).results == []
    assert QueryItemsHistory(board_service=svc).execute(query={}).results == []
    assert AggregateItemsHistory(board_service=svc).execute(query={}).results == []


# ** test: analytics_events_exported
def test_analytics_events_exported():
    from tiferet_monday import events, domain
    for name in ('AggregateBoardItems', 'QueryItemsHistory', 'AggregateItemsHistory'):
        assert hasattr(events, name)
    for name in ('AggregateResult', 'AggregateResultEntry', 'AggregateResultSet', 'AggregateQueryResult', 'ItemsHistoryResultValue', 'ItemsHistoryResultEntry', 'ItemsHistoryItem', 'ItemsHistoryResultSet', 'AggregateHistoryResultValue', 'AggregateHistoryResultEntry', 'AggregateHistoryDateResult', 'SourceBoardInfo', 'AggregateHistoryResultSet'):
        assert hasattr(domain, name)


# *** tests: generic column update and column type schema events

# ** test: update_board_column_event
def test_update_board_column_event():
    from tiferet_monday.events.board import UpdateBoardColumn
    svc = Mock()
    svc.update_column.return_value = {
        'id': 'status',
        'title': 'State',
        'type': 'status',
        'settings': {},
        'revision': 'rev-2',
    }
    result = UpdateBoardColumn(board_service=svc).execute(
        board_id='1',
        column_id='status',
        column_type='status',
        revision='rev-1',
        title='State',
    )
    assert isinstance(result, Column)
    assert result.name == 'State'
    assert result.revision == 'rev-2'
    assert result.settings == {}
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


# ** test: get_column_type_schema_event
def test_get_column_type_schema_event():
    from tiferet_monday.events.board import GetColumnTypeSchema
    svc = Mock()
    svc.get_column_type_schema.return_value = {'schema': {'type': 'object'}}
    result = GetColumnTypeSchema(board_service=svc).execute(column_type='status')
    assert result == {'schema': {'type': 'object'}}
    svc.get_column_type_schema.assert_called_once_with(column_type='status')


# ** test: column update events exported
def test_column_update_events_exported():
    from tiferet_monday import events
    for name in ('UpdateBoardColumn', 'GetColumnTypeSchema'):
        assert hasattr(events, name)


# *** tests: typed status and dropdown column events

# ** test: create_status_column_event
def test_create_status_column_event():
    from tiferet_monday.events.board import CreateStatusColumn
    svc = Mock()
    svc.create_status_column.return_value = {'id': 'status', 'title': 'Status', 'type': 'status', 'revision': 'rev-1'}
    result = CreateStatusColumn(board_service=svc).execute(board_id='1', title='Status')
    assert isinstance(result, Column)
    assert result.revision == 'rev-1'
    svc.create_status_column.assert_called_once_with(
        board_id='1',
        title='Status',
        column_id=None,
        description=None,
        after_column_id=None,
        capabilities=None,
        defaults=None,
    )


# ** test: update_status_column_event
def test_update_status_column_event():
    from tiferet_monday.events.board import UpdateStatusColumn
    svc = Mock()
    svc.update_status_column.return_value = {'id': 'status', 'title': 'State', 'type': 'status'}
    result = UpdateStatusColumn(board_service=svc).execute(board_id='1', column_id='status', revision='rev-1', title='State')
    assert isinstance(result, Column)
    svc.update_status_column.assert_called_once_with(
        board_id='1',
        column_id='status',
        revision='rev-1',
        title='State',
        description=None,
        width=None,
        capabilities=None,
        settings=None,
    )


# ** test: create_dropdown_column_event
def test_create_dropdown_column_event():
    from tiferet_monday.events.board import CreateDropdownColumn
    svc = Mock()
    svc.create_dropdown_column.return_value = {'id': 'dropdown', 'title': 'Dropdown', 'type': 'dropdown'}
    result = CreateDropdownColumn(board_service=svc).execute(board_id='1', title='Dropdown', defaults={'labels': [{'label': 'Python'}]})
    assert isinstance(result, Column)
    svc.create_dropdown_column.assert_called_once_with(
        board_id='1',
        title='Dropdown',
        column_id=None,
        description=None,
        after_column_id=None,
        defaults={'labels': [{'label': 'Python'}]},
    )


# ** test: update_dropdown_column_event
def test_update_dropdown_column_event():
    from tiferet_monday.events.board import UpdateDropdownColumn
    svc = Mock()
    svc.update_dropdown_column.return_value = {'id': 'dropdown', 'title': 'Dropdown', 'type': 'dropdown'}
    result = UpdateDropdownColumn(board_service=svc).execute(board_id='1', column_id='dropdown', revision='rev-1')
    assert isinstance(result, Column)
    svc.update_dropdown_column.assert_called_once_with(
        board_id='1',
        column_id='dropdown',
        revision='rev-1',
        title=None,
        description=None,
        width=None,
        settings=None,
    )


# ** test: typed column events exported
def test_typed_column_events_exported():
    from tiferet_monday import events
    for name in ('CreateStatusColumn', 'UpdateStatusColumn', 'CreateDropdownColumn', 'UpdateDropdownColumn'):
        assert hasattr(events, name)


# *** tests: required column events

# ** test: add_required_column_event
def test_add_required_column_event():
    from tiferet_monday.events.board import AddRequiredColumn
    from tiferet_monday.domain.board import RequiredColumns
    svc = Mock()
    svc.add_required_column.return_value = {'required_column_ids': ['status']}
    result = AddRequiredColumn(board_service=svc).execute(board_id='1', column_id='status')
    assert isinstance(result, RequiredColumns)
    assert result.required_column_ids == ['status']
    svc.add_required_column.assert_called_once_with(board_id='1', column_id='status', entity_type=None)


# ** test: remove_required_column_event
def test_remove_required_column_event():
    from tiferet_monday.events.board import RemoveRequiredColumn
    from tiferet_monday.domain.board import RequiredColumns
    svc = Mock()
    svc.remove_required_column.return_value = {'required_column_ids': []}
    result = RemoveRequiredColumn(board_service=svc).execute(board_id='1', column_id='status', entity_type='board')
    assert isinstance(result, RequiredColumns)
    assert result.required_column_ids == []
    svc.remove_required_column.assert_called_once_with(board_id='1', column_id='status', entity_type='board')


# ** test: required column events exported
def test_required_column_events_exported():
    from tiferet_monday import events, domain
    for name in ('AddRequiredColumn', 'RemoveRequiredColumn'):
        assert hasattr(events, name)
    assert hasattr(domain, 'RequiredColumns')

# *** tests: board dependency events

# ** test: get_board_dependencies_event
def test_get_board_dependencies_event():
    from tiferet_monday.events.board import GetBoardDependencies
    from tiferet_monday.domain.board import BoardDependencies
    svc = Mock()
    svc.get_board_dependencies.return_value = {'items': [{'item_id': '10', 'predecessors': [None, {'source_item_id': '9', 'dependency_type': 'FS', 'lag': 2}]}, None], 'total_count': 1}
    result = GetBoardDependencies(board_service=svc).execute(board_id='1', limit=5)
    assert isinstance(result, BoardDependencies)
    assert result.total_count == 1
    assert len(result.items) == 1
    assert result.items[0].predecessors[0].source_item_id == '9'
    svc.get_board_dependencies.assert_called_once_with(board_id='1', limit=5, page=None, include_items_without_predecessors=None)


# ** test: get_board_dependencies_event null
def test_get_board_dependencies_event_null():
    from tiferet_monday.events.board import GetBoardDependencies
    svc = Mock()
    svc.get_board_dependencies.return_value = None
    result = GetBoardDependencies(board_service=svc).execute(board_id='1')
    assert result.items == []
    assert result.total_count is None


# ** test: get_dependency_column_config_event
def test_get_dependency_column_config_event():
    from tiferet_monday.events.board import GetDependencyColumnConfig
    from tiferet_monday.domain.board import DependencyColumnConfigResult
    svc = Mock()
    svc.get_dependency_column_config.return_value = {'board_id': '1', 'dependency_columns': [None, {'id': '5', 'account_id': '2', 'data': {'mode': 'strict'}, 'config_type': 'dependency'}]}
    result = GetDependencyColumnConfig(board_service=svc).execute(board_id='1', account_id='2', user_id='3')
    assert isinstance(result, DependencyColumnConfigResult)
    assert result.board_id == '1'
    assert len(result.dependency_columns) == 1
    assert result.dependency_columns[0].data == {'mode': 'strict'}
    svc.get_dependency_column_config.assert_called_once_with(board_id='1', account_id='2', user_id='3')


# ** test: board dependency events exported
def test_board_dependency_events_exported():
    from tiferet_monday import events, domain
    for name in ('GetBoardDependencies', 'GetDependencyColumnConfig'):
        assert hasattr(events, name)
    for name in ('BoardDependencies', 'DependencyColumnConfig', 'DependencyColumnConfigResult'):
        assert hasattr(domain, name)

# *** tests: board automation events

# ** test: query_board_automations_event
def test_query_board_automations_event():
    from tiferet_monday.events.board import QueryBoardAutomations
    from tiferet_monday.domain.board import AutomationsPage, BoardAutomation
    svc = Mock()
    svc.get_board_automations.return_value = {'cursor': None, 'items': [None, {'id': '7', 'active': True, 'title': 'Notify', 'workflow_blocks': [{'type': 'trigger'}]}], 'legacy_automations': [{'id': 'legacy'}]}
    result = QueryBoardAutomations(board_service=svc).execute(board_ids=['1'], limit=5)
    assert isinstance(result, AutomationsPage)
    assert len(result.items) == 1
    assert isinstance(result.items[0], BoardAutomation)
    assert result.items[0].workflow_blocks == [{'type': 'trigger'}]
    assert result.legacy_automations == [{'id': 'legacy'}]
    svc.get_board_automations.assert_called_once_with(ids=None, board_ids=['1'], limit=5, cursor=None)


# ** test: delete_board_automation_event
def test_delete_board_automation_event():
    from tiferet_monday.events.board import DeleteBoardAutomation
    from tiferet_monday.domain.board import BoardAutomationDeleteResult
    svc = Mock()
    svc.delete_board_automation.return_value = {'is_success': True}
    result = DeleteBoardAutomation(board_service=svc).execute(automation_id='7', board_id='1')
    assert isinstance(result, BoardAutomationDeleteResult)
    assert result.is_success is True
    svc.delete_board_automation.assert_called_once_with(automation_id='7', board_id='1')


# ** test: board automation events exported
def test_board_automation_events_exported():
    from tiferet_monday import events, domain
    for name in ('QueryBoardAutomations', 'DeleteBoardAutomation'):
        assert hasattr(events, name)
    for name in ('BoardAutomation', 'AutomationsPage', 'BoardAutomationDeleteResult'):
        assert hasattr(domain, name)

# *** tests: board export and job status events

# ** test: create_board_export_event
def test_create_board_export_event():
    from tiferet_monday.events.board import CreateBoardExport
    from tiferet_monday.domain.board import ExportResult
    svc = Mock()
    svc.create_board_export.return_value = {'__typename': 'ExportFile', 'download_url': 'https://example.test/file.csv', 'expires_at': '2026-12-27T00:00:00Z'}
    result = CreateBoardExport(board_service=svc).execute(board_id='1', time_zone='UTC')
    assert isinstance(result, ExportResult)
    assert result.typename == 'ExportFile'
    assert result.download_url == 'https://example.test/file.csv'
    assert result.job_id is None
    svc.create_board_export.assert_called_once_with(board_id='1', export_options=None, time_zone='UTC')
    svc.create_board_export.return_value = None
    assert CreateBoardExport(board_service=svc).execute(board_id='1') is None


# ** test: get_export_job_status_event
def test_get_export_job_status_event():
    from tiferet_monday.events.board import GetExportJobStatus
    from tiferet_monday.domain.board import ExportJobStatusInfo
    svc = Mock()
    svc.get_export_job_status.return_value = {'status': 'FAILED', 'failure_reason': 'ITEM_LIMIT_EXCEEDED', 'failure_message': 'Too many items'}
    result = GetExportJobStatus(board_service=svc).execute(job_id='job-1')
    assert isinstance(result, ExportJobStatusInfo)
    assert result.failure_reason == 'ITEM_LIMIT_EXCEEDED'
    svc.get_export_job_status.assert_called_once_with(job_id='job-1')
    svc.get_export_job_status.return_value = None
    assert GetExportJobStatus(board_service=svc).execute(job_id='job-1') is None


# ** test: get_job_status_event
def test_get_job_status_event():
    from tiferet_monday.events.meta import GetJobStatus
    from tiferet_monday.domain.meta import AsyncJobStatus
    svc = Mock()
    svc.get_job_status.return_value = {'id': 'job-1', 'status': 'COMPLETED', 'result': {'total': 3, 'succeeded': 2, 'failed': 1, 'details': {'failed_ids': ['9']}}}
    result = GetJobStatus(meta_service=svc).execute(job_id='job-1')
    assert isinstance(result, AsyncJobStatus)
    assert result.status == 'COMPLETED'
    assert result.result.failed == 1
    assert result.result.details == {'failed_ids': ['9']}
    svc.get_job_status.assert_called_once_with(job_id='job-1')


# ** test: export and job status events exported
def test_export_and_job_status_events_exported():
    from tiferet_monday import events, domain
    for name in ('CreateBoardExport', 'GetExportJobStatus', 'GetJobStatus'):
        assert hasattr(events, name)
    for name in ('ExportResult', 'ExportJobStatusInfo', 'AsyncJobResult', 'AsyncJobStatus'):
        assert hasattr(domain, name)
