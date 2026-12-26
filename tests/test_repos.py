"""Tiferet Monday Repository Integration Tests (mock API)"""

# *** imports

# ** core
import json

# ** infra
import pytest
import requests
from unittest.mock import patch, Mock
from tiferet.assets import TiferetAPIError
from tiferet.interfaces import ServiceError

# ** app
from tiferet_monday.repos.board import BoardV2Repository
from tiferet_monday.repos.item import ItemV2Repository
from tiferet_monday.repos.user import UserV2Repository
from tiferet_monday.repos.update import UpdateV2Repository
from tiferet_monday.repos.workspace import WorkspaceV2Repository
from tiferet_monday.repos.tag import TagV2Repository
from tiferet_monday.repos.webhook import WebhookV2Repository
from tiferet_monday.repos.core import MondayApiError
from tiferet_monday.assets import const, error
from tiferet_monday.domain.item import ItemPage


# *** helpers

def _mock_response(data: dict):
    '''Create a mock requests.post response with the given data payload.'''
    mock_resp = Mock()
    mock_resp.json.return_value = {'data': data}
    return mock_resp


def _mock_error_response(errors: list):
    '''Create a mock error response.'''
    mock_resp = Mock()
    mock_resp.json.return_value = {'errors': errors}
    return mock_resp


# *** tests: board_v2_repository

# ** test: get_boards
@patch('tiferet_monday.repos.core.requests.post')
def test_board_get_boards(mock_post):
    mock_post.return_value = _mock_response({'boards': [{'id': '1', 'name': 'Board 1'}]})
    repo = BoardV2Repository('test_key')
    result = repo.get_boards(limit=10)
    assert len(result) == 1
    assert result[0]['id'] == '1'
    mock_post.assert_called_once()


# ** test: create_board
@patch('tiferet_monday.repos.core.requests.post')
def test_board_create(mock_post):
    mock_post.return_value = _mock_response({'create_board': {'id': '2', 'name': 'New'}})
    repo = BoardV2Repository('test_key')
    result = repo.create_board(board_name='New', board_kind='public')
    assert result['id'] == '2'


# ** test: query_columns
@patch('tiferet_monday.repos.core.requests.post')
def test_board_query_columns(mock_post):
    mock_post.return_value = _mock_response({'boards': [{'columns': [{'id': 'c1', 'title': 'Status', 'type': 'status'}]}]})
    repo = BoardV2Repository('test_key')
    result = repo.query_columns(board_id='1')
    assert len(result) == 1


# *** tests: item_v2_repository

# ** test: query_items_by_ids
@patch('tiferet_monday.repos.core.requests.post')
def test_item_query_by_ids(mock_post):
    mock_post.return_value = _mock_response({'items': [{'id': '10', 'name': 'Task'}]})
    repo = ItemV2Repository('test_key')
    result = repo.query_items_by_ids(item_ids=['10'])
    assert result[0]['id'] == '10'


# ** test: archive_item
@patch('tiferet_monday.repos.core.requests.post')
def test_item_archive(mock_post):
    mock_post.return_value = _mock_response({'archive_item': {'id': '10'}})
    repo = ItemV2Repository('test_key')
    result = repo.archive_item(item_id='10')
    assert result['id'] == '10'


# *** tests: user_v2_repository

# ** test: get_users
@patch('tiferet_monday.repos.core.requests.post')
def test_user_get_users(mock_post):
    mock_post.return_value = _mock_response({'users': [{'id': '1', 'name': 'Alice'}]})
    repo = UserV2Repository('test_key')
    result = repo.get_users(limit=10)
    assert result[0]['name'] == 'Alice'


# ** test: get_me
@patch('tiferet_monday.repos.core.requests.post')
def test_user_get_me(mock_post):
    mock_post.return_value = _mock_response({'me': {'id': '1', 'name': 'Me'}})
    repo = UserV2Repository('test_key')
    result = repo.get_me()
    assert result['id'] == '1'


# ** test: get_teams
@patch('tiferet_monday.repos.core.requests.post')
def test_user_get_teams(mock_post):
    mock_post.return_value = _mock_response({'teams': [{'id': '1', 'name': 'Eng'}]})
    repo = UserV2Repository('test_key')
    result = repo.get_teams()
    assert result[0]['name'] == 'Eng'


# ** test: get_account
@patch('tiferet_monday.repos.core.requests.post')
def test_user_get_account(mock_post):
    mock_post.return_value = _mock_response({'account': {'id': '1', 'name': 'Acme'}})
    repo = UserV2Repository('test_key')
    result = repo.get_account()
    assert result['name'] == 'Acme'
    query = mock_post.call_args.kwargs['json']['query']
    assert 'account {' in query
    assert 'me {' not in query
    for field in ('id', 'name', 'slug', 'tier', 'show_timeline_weekends', 'country_code', 'logo', 'active_members_count', 'created_at', 'first_day_of_the_week', 'sign_up_product_kind', 'is_during_trial', 'is_trial_expired', 'plan {', 'max_users', 'period', 'version', 'products {', 'kind', 'default_workspace_id'):
        assert field in query


# *** tests: update_v2_repository

# ** test: query_updates_global
@patch('tiferet_monday.repos.core.requests.post')
def test_update_query_global(mock_post):
    mock_post.return_value = _mock_response({'updates': [{'id': '1', 'body': 'Hi'}]})
    repo = UpdateV2Repository('test_key')
    result = repo.query_updates(limit=5)
    assert result[0]['id'] == '1'


# ** test: query_updates_by_item
@patch('tiferet_monday.repos.core.requests.post')
def test_update_query_by_item(mock_post):
    mock_post.return_value = _mock_response({'items': [{'updates': [{'id': '2', 'body': 'Comment'}]}]})
    repo = UpdateV2Repository('test_key')
    result = repo.query_updates(item_id='100', limit=5)
    assert result[0]['id'] == '2'


# ** test: create_notification
@patch('tiferet_monday.repos.core.requests.post')
def test_update_create_notification(mock_post):
    mock_post.return_value = _mock_response({'create_notification': {'text': 'Notified'}})
    repo = UpdateV2Repository('test_key')
    result = repo.create_notification(user_id='1', target_id='100', text='Notified')
    assert result['text'] == 'Notified'


# *** tests: workspace_v2_repository

# ** test: get_workspaces
@patch('tiferet_monday.repos.core.requests.post')
def test_workspace_get(mock_post):
    mock_post.return_value = _mock_response({'workspaces': [{'id': '1', 'name': 'WS'}]})
    repo = WorkspaceV2Repository('test_key')
    result = repo.get_workspaces()
    assert result[0]['name'] == 'WS'


# ** test: create_workspace
@patch('tiferet_monday.repos.core.requests.post')
def test_workspace_create(mock_post):
    mock_post.return_value = _mock_response({'create_workspace': {'id': '2', 'name': 'New'}})
    repo = WorkspaceV2Repository('test_key')
    result = repo.create_workspace(name='New')
    assert result['id'] == '2'


# *** tests: tag_v2_repository

# ** test: get_tags
@patch('tiferet_monday.repos.core.requests.post')
def test_tag_get(mock_post):
    mock_post.return_value = _mock_response({'tags': [{'id': '1', 'name': 'urgent'}]})
    repo = TagV2Repository('test_key')
    result = repo.get_tags()
    assert result[0]['name'] == 'urgent'


# ** test: create_or_get_tag
@patch('tiferet_monday.repos.core.requests.post')
def test_tag_create_or_get(mock_post):
    mock_post.return_value = _mock_response({'create_or_get_tag': {'id': '2', 'name': 'bug'}})
    repo = TagV2Repository('test_key')
    result = repo.create_or_get_tag(tag_name='bug')
    assert result['name'] == 'bug'


# *** tests: webhook_v2_repository

# ** test: create_webhook
@patch('tiferet_monday.repos.core.requests.post')
def test_webhook_create(mock_post):
    mock_post.return_value = _mock_response({'create_webhook': {'id': '1', 'board_id': '100'}})
    repo = WebhookV2Repository('test_key')
    result = repo.create_webhook(board_id='100', url='https://example.com/hook', event='change_column_value')
    assert result['id'] == '1'


# ** test: delete_webhook
@patch('tiferet_monday.repos.core.requests.post')
def test_webhook_delete(mock_post):
    mock_post.return_value = _mock_response({'delete_webhook': {'id': '1'}})
    repo = WebhookV2Repository('test_key')
    result = repo.delete_webhook(webhook_id='1')
    assert result['id'] == '1'


# ** test: get_webhooks
@patch('tiferet_monday.repos.core.requests.post')
def test_webhook_get_webhooks(mock_post):
    mock_post.return_value = _mock_response({'webhooks': [{'id': '1', 'board_id': '100', 'event': 'create_item', 'config': None}]})
    repo = WebhookV2Repository('test_key')
    result = repo.get_webhooks(board_id='100')
    assert result[0]['id'] == '1'
    payload = mock_post.call_args.kwargs['json']
    assert 'webhooks (board_id: $boardId)' in ' '.join(payload['query'].split())
    assert 'app_webhooks_only' not in payload['query']
    assert payload['variables'] == {'boardId': 100}
    for field in ('id', 'board_id', 'event', 'config'):
        assert field in payload['query']


# ** test: get_webhooks_app_webhooks_only
@patch('tiferet_monday.repos.core.requests.post')
def test_webhook_get_webhooks_app_webhooks_only(mock_post):
    mock_post.return_value = _mock_response({'webhooks': []})
    repo = WebhookV2Repository('test_key')
    result = repo.get_webhooks(board_id='100', app_webhooks_only=True)
    assert result == []
    payload = mock_post.call_args.kwargs['json']
    assert 'app_webhooks_only: $appWebhooksOnly' in payload['query']
    assert payload['variables'] == {'boardId': 100, 'appWebhooksOnly': True}


# ** test: get_webhooks_null
@patch('tiferet_monday.repos.core.requests.post')
def test_webhook_get_webhooks_null(mock_post):
    mock_post.return_value = _mock_response({'webhooks': None})
    repo = WebhookV2Repository('test_key')
    assert repo.get_webhooks(board_id='100', app_webhooks_only=False) == []
    assert mock_post.call_args.kwargs['json']['variables']['appWebhooksOnly'] is False


# ** test: create_webhook_string_config
@patch('tiferet_monday.repos.core.requests.post')
def test_webhook_create_string_config(mock_post):
    mock_post.return_value = _mock_response({'create_webhook': {'id': '1', 'board_id': '100', 'event': 'change_specific_column_value', 'config': '{"columnId": "status"}'}})
    repo = WebhookV2Repository('test_key')
    result = repo.create_webhook(board_id='100', url='https://example.com/hook', event='change_specific_column_value', config='{"columnId": "status"}')
    assert result['event'] == 'change_specific_column_value'
    payload = mock_post.call_args.kwargs['json']
    assert payload['variables']['config'] == '{"columnId": "status"}'
    assert 'config: $config' in payload['query']
    for field in ('id', 'board_id', 'event', 'config'):
        assert field in payload['query']


# ** test: create_webhook_dict_config
@patch('tiferet_monday.repos.core.requests.post')
def test_webhook_create_dict_config(mock_post):
    mock_post.return_value = _mock_response({'create_webhook': {'id': '1', 'board_id': '100', 'event': 'change_specific_column_value', 'config': '{"columnId": "status"}'}})
    repo = WebhookV2Repository('test_key')
    result = repo.create_webhook(board_id='100', url='https://example.com/hook', event='change_specific_column_value', config={'columnId': 'status'})
    assert result['config'] == '{"columnId": "status"}'
    payload = mock_post.call_args.kwargs['json']
    assert payload['variables']['config'] == json.dumps({'columnId': 'status'})
    assert isinstance(payload['variables']['config'], str)


# ** test: delete_webhook_full_fields
@patch('tiferet_monday.repos.core.requests.post')
def test_webhook_delete_full_fields(mock_post):
    mock_post.return_value = _mock_response({'delete_webhook': {'id': '1', 'board_id': '100', 'event': 'create_item', 'config': None}})
    repo = WebhookV2Repository('test_key')
    result = repo.delete_webhook(webhook_id='1')
    assert result['board_id'] == '100'
    query = mock_post.call_args.kwargs['json']['query']
    for field in ('id', 'board_id', 'event', 'config'):
        assert field in query


# *** tests: error handling

# ** test: api_error_on_errors
@patch('tiferet_monday.repos.core.requests.post')
def test_api_error_raised(mock_post):
    mock_post.return_value = _mock_error_response([{'message': 'Something went wrong'}])
    repo = BoardV2Repository('test_key')
    with pytest.raises(MondayApiError) as exc_info:
        repo.get_boards()
    assert exc_info.value.error_code == error.MONDAY_API_ERROR_ID


# ** test: complexity_budget_error
@patch('tiferet_monday.repos.core.requests.post')
def test_complexity_budget_error(mock_post):
    mock_post.return_value = _mock_error_response([{
        'message': 'Budget exhausted',
        'extensions': {'code': error.COMPLEXITY_BUDGET_EXHAUSTED_ID, 'retry_in_seconds': 30}
    }])
    repo = BoardV2Repository('test_key')
    with pytest.raises(MondayApiError) as exc_info:
        repo.get_boards()
    assert exc_info.value.error_code == error.COMPLEXITY_BUDGET_EXHAUSTED_ID
    assert exc_info.value.retry_in_seconds == 30


# ** test: api_error_structure
@patch('tiferet_monday.repos.core.requests.post')
def test_api_error_structure(mock_post):
    '''MondayApiError is a TiferetAPIError that keeps the message and the raw errors.'''
    errors = [{'message': 'Something went wrong', 'extensions': None}]
    mock_post.return_value = _mock_error_response(errors)
    with pytest.raises(TiferetAPIError) as exc_info:
        BoardV2Repository('test_key').get_boards()
    assert isinstance(exc_info.value, MondayApiError)
    assert exc_info.value.errors == errors
    assert exc_info.value.retry_in_seconds is None
    assert 'Something went wrong' in exc_info.value.message
    assert 'Something went wrong' in str(exc_info.value)


# ** test: api_error_string_errors
@patch('tiferet_monday.repos.core.requests.post')
def test_api_error_string_errors(mock_post):
    '''Errors that Monday.com returns as plain strings still raise a MondayApiError.'''
    mock_post.return_value = _mock_error_response(['Not Authenticated'])
    with pytest.raises(MondayApiError) as exc_info:
        BoardV2Repository('test_key').get_boards()
    assert exc_info.value.error_code == error.MONDAY_API_ERROR_ID
    assert exc_info.value.errors == ['Not Authenticated']


# ** test: request_failure_raises_service_error
@patch('tiferet_monday.repos.core.requests.post')
def test_request_failure_raises_service_error(mock_post):
    '''Transport failures raise a ServiceError chained to the requests exception.'''
    cause = requests.ConnectionError('no route')
    mock_post.side_effect = cause
    with pytest.raises(ServiceError) as exc_info:
        BoardV2Repository('test_key').get_boards()
    assert exc_info.value.error_code == error.MONDAY_API_REQUEST_FAILED_ID
    assert exc_info.value.class_name == 'BoardV2Repository'
    assert exc_info.value.__cause__ is cause


# ** test: non_json_response_raises_service_error
@patch('tiferet_monday.repos.core.requests.post')
def test_non_json_response_raises_service_error(mock_post):
    '''A response body that is not JSON raises a ServiceError.'''
    response = requests.Response()
    response.status_code = 502
    response._content = b'<html>Bad Gateway</html>'
    mock_post.return_value = response
    with pytest.raises(ServiceError) as exc_info:
        BoardV2Repository('test_key').get_boards()
    assert exc_info.value.error_code == error.MONDAY_API_REQUEST_FAILED_ID


# ** test: default_errors_catalog
def test_default_errors_catalog():
    '''Every domain error ID is catalogued; the transport error is not, by design.'''
    ids = {value for name, value in vars(error).items() if name.endswith('_ID')}
    assert ids - set(error.MONDAY_DEFAULT_ERRORS) == {error.MONDAY_API_REQUEST_FAILED_ID}


# ** test: query_items_page_includes_state
@patch('tiferet_monday.repos.core.requests.post')
def test_query_items_page_includes_state(mock_post):
    mock_post.return_value = _mock_response({'boards': [{'items_page': {'items': [{'id': '10', 'name': 'Task', 'state': 'active'}]}}]})
    repo = BoardV2Repository('test_key')
    result = repo.query_items_page(board_id='1')
    assert isinstance(result, ItemPage)
    assert result.items[0].state == 'active'
    query = mock_post.call_args.kwargs['json']['query']
    assert 'state' in query


# ** test: delete_item_returns_identity_fields
@patch('tiferet_monday.repos.core.requests.post')
def test_delete_item_returns_identity_fields(mock_post):
    mock_post.return_value = _mock_response({'delete_item': {'id': '10', 'name': 'Task', 'state': 'deleted'}})
    repo = ItemV2Repository('test_key')
    result = repo.delete_item(item_id='10')
    assert result['name'] == 'Task'
    query = mock_post.call_args.kwargs['json']['query']
    assert 'name' in query
    assert 'state' in query


# ** test: default_api_version_header
@patch('tiferet_monday.repos.core.requests.post')
def test_default_api_version_header(mock_post):
    mock_post.return_value = _mock_response({'boards': [{'id': '1', 'name': 'Board 1'}]})
    repo = BoardV2Repository('test_key')
    repo.get_boards(limit=1)
    headers = mock_post.call_args.kwargs['headers']
    assert headers[const.MONDAY_API_VERSION_HEADER] == const.DEFAULT_API_VERSION


# ** test: api_version_override
def test_api_version_override():
    with patch('tiferet_monday.repos.core.requests.post') as mock_post:
        mock_post.return_value = _mock_response({'boards': []})
        repo = BoardV2Repository('test_key')
        repo.execute_query(query='query { boards { id } }', api_version='2026-10')
        headers = mock_post.call_args.kwargs['headers']
        assert headers[const.MONDAY_API_VERSION_HEADER] == '2026-10'


# ** test: query_items_page_first_page_returns_cursor
@patch('tiferet_monday.repos.core.requests.post')
def test_query_items_page_first_page_returns_cursor(mock_post):
    mock_post.return_value = _mock_response({'boards': [{'items_page': {'cursor': 'abc', 'items': [{'id': '10', 'name': 'Task', 'state': 'active', 'group': {'id': 'topics'}, 'board': {'id': '1'}}]}}]})
    repo = BoardV2Repository('test_key')
    result = repo.query_items_page(board_id='1', limit=10)
    assert isinstance(result, ItemPage)
    assert len(result.items) == 1
    assert result.items[0].group_id == 'topics'
    assert result.items[0].board_id == '1'
    assert result.cursor == 'abc'
    assert result.has_more is True
    payload = mock_post.call_args.kwargs['json']
    assert 'items_page' in payload['query']
    assert 'next_items_page' not in payload['query']
    assert 'cursor' in payload['query']
    assert payload['variables'] == {'boardId': 1, 'limit': 10}


# ** test: query_items_page_with_cursor_uses_next_items_page
@patch('tiferet_monday.repos.core.requests.post')
def test_query_items_page_with_cursor_uses_next_items_page(mock_post):
    mock_post.return_value = _mock_response({'next_items_page': {'cursor': None, 'items': [{'id': '11', 'name': 'Next', 'state': 'active'}]}})
    repo = BoardV2Repository('test_key')
    result = repo.query_items_page(board_id='1', limit=10, cursor='abc')
    assert isinstance(result, ItemPage)
    assert result.items[0].id == '11'
    assert result.cursor is None
    assert result.has_more is False
    payload = mock_post.call_args.kwargs['json']
    assert 'next_items_page (limit: $limit, cursor: $cursor)' in payload['query']
    assert 'boards' not in payload['query']
    assert payload['variables'] == {'limit': 10, 'cursor': 'abc'}


# ** test: query_items_page_empty_board
@patch('tiferet_monday.repos.core.requests.post')
def test_query_items_page_empty_board(mock_post):
    mock_post.return_value = _mock_response({'boards': []})
    repo = BoardV2Repository('test_key')
    result = repo.query_items_page(board_id='1')
    assert result.items == []
    assert result.has_more is False


# *** tests: board lifecycle mutations

BOARD_FIELDS = {
    'id': '1',
    'name': 'Board',
    'description': 'Desc',
    'board_kind': 'public',
    'state': 'active',
    'workspace_id': '9',
    'permissions': 'everyone',
    'updated_at': '2026-12-25T00:00:00Z',
}


# ** test: archive_board_returns_board_fields
@patch('tiferet_monday.repos.core.requests.post')
def test_board_archive_returns_board_fields(mock_post):
    archived = dict(BOARD_FIELDS, state='archived')
    mock_post.return_value = _mock_response({'archive_board': archived})
    repo = BoardV2Repository('test_key')
    result = repo.archive_board(board_id='1')
    assert result['state'] == 'archived'
    assert result['name'] == 'Board'
    payload = mock_post.call_args.kwargs['json']
    assert 'archive_board (board_id: $boardId)' in payload['query']
    for field in ('id', 'name', 'description', 'board_kind', 'state', 'workspace_id', 'permissions', 'updated_at'):
        assert field in payload['query']
    assert payload['variables'] == {'boardId': 1}


# ** test: update_board_parses_json_string
@patch('tiferet_monday.repos.core.requests.post')
def test_board_update_parses_json_string(mock_post):
    mock_post.return_value = _mock_response({'update_board': '{"success": true}'})
    repo = BoardV2Repository('test_key')
    result = repo.update_board(board_id='1', board_attribute='description', new_value='Updated')
    assert result == {'success': True}
    payload = mock_post.call_args.kwargs['json']
    assert 'update_board (board_id: $boardId, board_attribute: $boardAttribute, new_value: $newValue)' in payload['query']
    assert '$boardAttribute: BoardAttributes!' in payload['query']
    assert '{' not in payload['query'].split('update_board')[1]
    assert payload['variables'] == {'boardId': 1, 'boardAttribute': 'description', 'newValue': 'Updated'}


# ** test: update_board_accepts_decoded_json
@patch('tiferet_monday.repos.core.requests.post')
def test_board_update_accepts_decoded_json(mock_post):
    mock_post.return_value = _mock_response({'update_board': {'success': True, 'name': 'Board'}})
    repo = BoardV2Repository('test_key')
    result = repo.update_board(board_id='1', board_attribute='name', new_value='Board')
    assert result['success'] is True


# ** test: duplicate_board
@patch('tiferet_monday.repos.core.requests.post')
def test_board_duplicate(mock_post):
    mock_post.return_value = _mock_response({
        'duplicate_board': {
            'is_async': False,
            'board': dict(BOARD_FIELDS, id='2', name='Board copy'),
        }
    })
    repo = BoardV2Repository('test_key')
    result = repo.duplicate_board(
        board_id='1',
        duplicate_type='duplicate_board_with_structure',
        board_name='Board copy',
        workspace_id='9',
        folder_id='4',
        keep_subscribers=True,
    )
    assert result['is_async'] is False
    assert result['board']['id'] == '2'
    payload = mock_post.call_args.kwargs['json']
    assert 'duplicate_board (' in payload['query']
    assert 'is_async' in payload['query']
    assert 'board {' in payload['query']
    assert '$duplicateType: DuplicateBoardType!' in payload['query']
    assert payload['variables'] == {
        'boardId': 1,
        'duplicateType': 'duplicate_board_with_structure',
        'boardName': 'Board copy',
        'workspaceId': 9,
        'folderId': 4,
        'keepSubscribers': True,
    }


# ** test: duplicate_board_omits_optional_arguments
@patch('tiferet_monday.repos.core.requests.post')
def test_board_duplicate_omits_optional_arguments(mock_post):
    mock_post.return_value = _mock_response({'duplicate_board': {'is_async': True, 'board': BOARD_FIELDS}})
    repo = BoardV2Repository('test_key')
    result = repo.duplicate_board(board_id='1', duplicate_type='duplicate_board_with_pulses')
    assert result['is_async'] is True
    payload = mock_post.call_args.kwargs['json']
    assert payload['variables'] == {'boardId': 1, 'duplicateType': 'duplicate_board_with_pulses'}


# ** test: delete_board
@patch('tiferet_monday.repos.core.requests.post')
def test_board_delete(mock_post):
    deleted = dict(BOARD_FIELDS, state='deleted')
    mock_post.return_value = _mock_response({'delete_board': deleted})
    repo = BoardV2Repository('test_key')
    result = repo.delete_board(board_id='1')
    assert result['state'] == 'deleted'
    assert result['name'] == 'Board'
    payload = mock_post.call_args.kwargs['json']
    assert 'delete_board (board_id: $boardId)' in payload['query']
    assert 'name' in payload['query']
    assert payload['variables'] == {'boardId': 1}


# *** tests: board group mutations

GROUP_FIELDS = {
    'id': 'topics',
    'title': 'Active',
    'position': '1',
    'color': '#579bfc',
    'archived': False,
    'deleted': False,
}


# ** test: create_group
@patch('tiferet_monday.repos.core.requests.post')
def test_board_create_group(mock_post):
    mock_post.return_value = _mock_response({'create_group': GROUP_FIELDS})
    repo = BoardV2Repository('test_key')
    result = repo.create_group(
        board_id='1',
        group_name='Active',
        group_color='#579bfc',
        position_relative_method='after_at',
        relative_to='topics',
    )
    assert result['title'] == 'Active'
    assert result['color'] == '#579bfc'
    payload = mock_post.call_args.kwargs['json']
    assert 'create_group (' in payload['query']
    assert '$positionRelativeMethod: PositionRelative' in payload['query']
    for field in ('id', 'title', 'position', 'color'):
        assert field in payload['query']
    assert payload['variables'] == {
        'boardId': 1,
        'groupName': 'Active',
        'groupColor': '#579bfc',
        'positionRelativeMethod': 'after_at',
        'relativeTo': 'topics',
    }


# ** test: create_group_defaults
@patch('tiferet_monday.repos.core.requests.post')
def test_board_create_group_defaults(mock_post):
    mock_post.return_value = _mock_response({'create_group': GROUP_FIELDS})
    repo = BoardV2Repository('test_key')
    repo.create_group(board_id='1', group_name='Active')
    payload = mock_post.call_args.kwargs['json']
    assert payload['variables'] == {'boardId': 1, 'groupName': 'Active'}


# ** test: update_group
@patch('tiferet_monday.repos.core.requests.post')
def test_board_update_group(mock_post):
    mock_post.return_value = _mock_response({'update_group': dict(GROUP_FIELDS, title='Renamed')})
    repo = BoardV2Repository('test_key')
    result = repo.update_group(board_id='1', group_id='topics', group_attribute='title', new_value='Renamed')
    assert result['title'] == 'Renamed'
    payload = mock_post.call_args.kwargs['json']
    assert 'update_group (board_id: $boardId, group_id: $groupId, group_attribute: $groupAttribute, new_value: $newValue)' in payload['query']
    assert '$groupAttribute: GroupAttributes!' in payload['query']
    assert '$groupId: String!' in payload['query']
    assert payload['variables'] == {
        'boardId': 1,
        'groupId': 'topics',
        'groupAttribute': 'title',
        'newValue': 'Renamed',
    }


# ** test: duplicate_group
@patch('tiferet_monday.repos.core.requests.post')
def test_board_duplicate_group(mock_post):
    mock_post.return_value = _mock_response({'duplicate_group': dict(GROUP_FIELDS, id='copy', title='Copy')})
    repo = BoardV2Repository('test_key')
    result = repo.duplicate_group(board_id='1', group_id='topics', group_title='Copy', add_to_top=True)
    assert result['id'] == 'copy'
    payload = mock_post.call_args.kwargs['json']
    assert 'duplicate_group (board_id: $boardId, group_id: $groupId, group_title: $groupTitle, add_to_top: $addToTop)' in payload['query']
    assert payload['variables'] == {
        'boardId': 1,
        'groupId': 'topics',
        'groupTitle': 'Copy',
        'addToTop': True,
    }


# ** test: archive_group
@patch('tiferet_monday.repos.core.requests.post')
def test_board_archive_group(mock_post):
    mock_post.return_value = _mock_response({'archive_group': dict(GROUP_FIELDS, archived=True)})
    repo = BoardV2Repository('test_key')
    result = repo.archive_group(board_id='1', group_id='topics')
    assert result['archived'] is True
    payload = mock_post.call_args.kwargs['json']
    assert 'archive_group (board_id: $boardId, group_id: $groupId)' in payload['query']
    assert payload['variables'] == {'boardId': 1, 'groupId': 'topics'}


# ** test: delete_group
@patch('tiferet_monday.repos.core.requests.post')
def test_board_delete_group(mock_post):
    mock_post.return_value = _mock_response({'delete_group': dict(GROUP_FIELDS, deleted=True)})
    repo = BoardV2Repository('test_key')
    result = repo.delete_group(board_id='1', group_id='topics')
    assert result['deleted'] is True
    payload = mock_post.call_args.kwargs['json']
    assert 'delete_group (board_id: $boardId, group_id: $groupId)' in payload['query']
    assert payload['variables'] == {'boardId': 1, 'groupId': 'topics'}


# *** tests: board column mutations

COLUMN_FIELDS = {
    'id': 'status',
    'title': 'Status',
    'type': 'status',
    'description': 'State',
    'settings_str': '{}',
}


# ** test: add_column
@patch('tiferet_monday.repos.core.requests.post')
def test_board_add_column(mock_post):
    mock_post.return_value = _mock_response({'create_column': COLUMN_FIELDS})
    repo = BoardV2Repository('test_key')
    result = repo.add_column(
        board_id='1',
        title='Status',
        column_type='status',
        description='State',
        defaults={'labels': {'0': 'Working'}},
        after_column_id='name',
    )
    assert result['title'] == 'Status'
    assert result['settings_str'] == '{}'
    payload = mock_post.call_args.kwargs['json']
    assert 'create_column (' in payload['query']
    assert '$columnType: ColumnType!' in payload['query']
    assert '$defaults: JSON' in payload['query']
    for field in ('id', 'title', 'type', 'description', 'settings_str'):
        assert field in payload['query']
    assert payload['variables']['boardId'] == 1
    assert payload['variables']['title'] == 'Status'
    assert payload['variables']['columnType'] == 'status'
    assert payload['variables']['description'] == 'State'
    assert payload['variables']['defaults'] == '{"labels": {"0": "Working"}}'
    assert payload['variables']['afterColumnId'] == 'name'


# ** test: add_column_defaults_omitted
@patch('tiferet_monday.repos.core.requests.post')
def test_board_add_column_omits_optional_arguments(mock_post):
    mock_post.return_value = _mock_response({'create_column': COLUMN_FIELDS})
    repo = BoardV2Repository('test_key')
    repo.add_column(board_id='1', title='Status', column_type='status')
    payload = mock_post.call_args.kwargs['json']
    assert payload['variables'] == {'boardId': 1, 'title': 'Status', 'columnType': 'status'}


# ** test: change_column_title
@patch('tiferet_monday.repos.core.requests.post')
def test_board_change_column_title(mock_post):
    mock_post.return_value = _mock_response({'change_column_title': dict(COLUMN_FIELDS, title='State')})
    repo = BoardV2Repository('test_key')
    result = repo.change_column_title(board_id='1', column_id='status', title='State')
    assert result['title'] == 'State'
    payload = mock_post.call_args.kwargs['json']
    assert 'change_column_title (board_id: $boardId, column_id: $columnId, title: $title)' in payload['query']
    assert '$columnId: String!' in payload['query']
    assert payload['variables'] == {'boardId': 1, 'columnId': 'status', 'title': 'State'}


# ** test: change_column_metadata
@patch('tiferet_monday.repos.core.requests.post')
def test_board_change_column_metadata(mock_post):
    mock_post.return_value = _mock_response({'change_column_metadata': dict(COLUMN_FIELDS, description='Updated')})
    repo = BoardV2Repository('test_key')
    result = repo.change_column_metadata(
        board_id='1',
        column_id='status',
        column_property='description',
        value='Updated',
    )
    assert result['description'] == 'Updated'
    payload = mock_post.call_args.kwargs['json']
    assert 'change_column_metadata (board_id: $boardId, column_id: $columnId, column_property: $columnProperty, value: $value)' in payload['query']
    assert '$columnProperty: ColumnProperty' in payload['query']
    assert payload['variables'] == {
        'boardId': 1,
        'columnId': 'status',
        'columnProperty': 'description',
        'value': 'Updated',
    }


# ** test: delete_column
@patch('tiferet_monday.repos.core.requests.post')
def test_board_delete_column(mock_post):
    mock_post.return_value = _mock_response({'delete_column': COLUMN_FIELDS})
    repo = BoardV2Repository('test_key')
    result = repo.delete_column(board_id='1', column_id='status')
    assert result['id'] == 'status'
    payload = mock_post.call_args.kwargs['json']
    assert 'delete_column (board_id: $boardId, column_id: $columnId)' in payload['query']
    assert 'settings_str' in payload['query']
    assert payload['variables'] == {'boardId': 1, 'columnId': 'status'}


# *** tests: multipart file upload transport

UPLOAD_QUERY = 'mutation ($file: File!) { add_file_to_column (item_id: 10, column_id: "files", file: $file) { id } }'


def _assert_upload_request(mock_post, expected_name):
    '''Assert the multipart upload request shape shared by the upload tests.'''
    kwargs = mock_post.call_args.kwargs
    assert kwargs['url'] == const.MONDAY_API_FILE_URL
    assert 'json' not in kwargs
    assert kwargs['headers']['Authorization'] == 'test_key'
    assert kwargs['headers'][const.MONDAY_API_VERSION_HEADER] == const.DEFAULT_API_VERSION
    assert 'Content-Type' not in kwargs['headers']
    assert kwargs['data']['query'] == UPLOAD_QUERY
    assert json.loads(kwargs['data']['map']) == {'image': ['variables.file']}
    assert 'variables' not in kwargs['data']
    name, content = kwargs['files']['image']
    assert name == expected_name
    return content


# ** test: upload_from_path
@patch('tiferet_monday.repos.core.requests.post')
def test_execute_file_upload_from_path(mock_post, tmp_path):
    from tiferet_monday.repos.core import MondayApiV2Repository
    path = tmp_path / 'report.txt'
    path.write_bytes(b'hello path')
    seen = {}

    def capture(**kwargs):
        handle = kwargs['files']['image'][1]
        seen['closed_during'] = handle.closed
        seen['bytes'] = handle.read()
        seen['handle'] = handle
        return _mock_response({'add_file_to_column': {'id': '1'}})

    mock_post.side_effect = lambda *a, **kw: capture(**kw)
    repo = MondayApiV2Repository('test_key')
    result = repo.execute_file_upload(
        query=UPLOAD_QUERY,
        file=str(path),
        start_node=lambda data: data.get('add_file_to_column', {}),
    )
    assert result == {'id': '1'}
    _assert_upload_request(mock_post, 'report.txt')
    assert seen['bytes'] == b'hello path'
    assert seen['closed_during'] is False
    assert seen['handle'].closed is True


# ** test: upload_from_pathlib_path
@patch('tiferet_monday.repos.core.requests.post')
def test_execute_file_upload_from_pathlib_path(mock_post, tmp_path):
    from tiferet_monday.repos.core import MondayApiV2Repository
    path = tmp_path / 'image.png'
    path.write_bytes(b'png')
    mock_post.return_value = _mock_response({'ok': True})
    repo = MondayApiV2Repository('test_key')
    repo.execute_file_upload(query=UPLOAD_QUERY, file=path, filename='renamed.png')
    _assert_upload_request(mock_post, 'renamed.png')


# ** test: upload_from_bytes
@patch('tiferet_monday.repos.core.requests.post')
def test_execute_file_upload_from_bytes(mock_post):
    from tiferet_monday.repos.core import MondayApiV2Repository
    mock_post.return_value = _mock_response({'ok': True})
    repo = MondayApiV2Repository('test_key')
    repo.execute_file_upload(query=UPLOAD_QUERY, file=b'raw bytes', filename='data.bin', variables={'itemId': 10})
    content = _assert_upload_request_with_variables(mock_post)
    assert content == b'raw bytes'


def _assert_upload_request_with_variables(mock_post):
    kwargs = mock_post.call_args.kwargs
    assert kwargs['files']['image'][0] == 'data.bin'
    assert json.loads(kwargs['data']['variables']) == {'itemId': 10}
    return kwargs['files']['image'][1]


# ** test: upload_from_stream
@patch('tiferet_monday.repos.core.requests.post')
def test_execute_file_upload_from_stream_keeps_caller_stream_open(mock_post):
    import io
    from tiferet_monday.repos.core import MondayApiV2Repository
    stream = io.BytesIO(b'stream bytes')
    stream.name = '/tmp/stream.txt'
    mock_post.return_value = _mock_response({'ok': True})
    repo = MondayApiV2Repository('test_key')
    repo.execute_file_upload(query=UPLOAD_QUERY, file=stream, api_version='2026-10')
    content = _assert_upload_request(mock_post, 'stream.txt')
    assert content is stream
    assert stream.closed is False


# ** test: upload_stream_without_name
@patch('tiferet_monday.repos.core.requests.post')
def test_execute_file_upload_stream_without_name_defaults_filename(mock_post):
    import io
    from tiferet_monday.repos.core import MondayApiV2Repository
    stream = io.BytesIO(b'x')
    mock_post.return_value = _mock_response({'ok': True})
    repo = MondayApiV2Repository('test_key')
    repo.execute_file_upload(query=UPLOAD_QUERY, file=stream)
    _assert_upload_request(mock_post, 'upload')


# ** test: upload_api_error
@patch('tiferet_monday.repos.core.requests.post')
def test_execute_file_upload_raises_api_error(mock_post):
    from tiferet_monday.repos.core import MondayApiV2Repository
    mock_post.return_value = _mock_error_response([{'message': 'File is too large'}])
    repo = MondayApiV2Repository('test_key')
    with pytest.raises(MondayApiError) as exc:
        repo.execute_file_upload(query=UPLOAD_QUERY, file=b'x')
    assert exc.value.error_code == error.MONDAY_API_ERROR_ID


# ** test: upload_closes_path_handle_on_error
@patch('tiferet_monday.repos.core.requests.post')
def test_execute_file_upload_closes_opened_handle_when_request_fails(mock_post, tmp_path):
    from tiferet_monday.repos.core import MondayApiV2Repository
    path = tmp_path / 'fail.txt'
    path.write_bytes(b'x')
    seen = {}

    def fail(*args, **kwargs):
        seen['handle'] = kwargs['files']['image'][1]
        raise requests.ConnectionError('boom')

    mock_post.side_effect = fail
    repo = MondayApiV2Repository('test_key')
    with pytest.raises(ServiceError):
        repo.execute_file_upload(query=UPLOAD_QUERY, file=str(path))
    assert seen['handle'].closed is True


# *** tests: asset upload mutations

ASSET_FIELDS_PAYLOAD = {
    'id': '900',
    'name': 'report.txt',
    'url': 'https://files.example/report.txt',
    'public_url': 'https://files.example/public/report.txt',
    'url_thumbnail': None,
    'file_extension': '.txt',
    'file_size': 11,
    'created_at': '2026-10-01T00:00:00Z',
    'original_geometry': None,
    'uploaded_by': {'id': '10', 'name': 'Alice'},
}


# ** test: add_file_to_column
@patch('tiferet_monday.repos.core.requests.post')
def test_asset_add_file_to_column(mock_post):
    from tiferet_monday.repos.asset import AssetV2Repository
    mock_post.return_value = _mock_response({'add_file_to_column': ASSET_FIELDS_PAYLOAD})
    repo = AssetV2Repository('test_key')
    result = repo.add_file_to_column(item_id='10', column_id='files', file=b'hello world', filename='report.txt')
    assert result['id'] == '900'
    kwargs = mock_post.call_args.kwargs
    assert kwargs['url'] == const.MONDAY_API_FILE_URL
    assert 'add_file_to_column (item_id: $itemId, column_id: $columnId, file: $file)' in kwargs['data']['query']
    assert '$file: File!' in kwargs['data']['query']
    for field in ('id', 'name', 'url', 'public_url', 'url_thumbnail', 'file_extension', 'file_size', 'created_at', 'original_geometry', 'uploaded_by'):
        assert field in kwargs['data']['query']
    assert json.loads(kwargs['data']['map']) == {'image': ['variables.file']}
    assert json.loads(kwargs['data']['variables']) == {'itemId': 10, 'columnId': 'files'}
    assert kwargs['files']['image'] == ('report.txt', b'hello world')


# ** test: add_file_to_column_null_payload
@patch('tiferet_monday.repos.core.requests.post')
def test_asset_add_file_to_column_null_payload_returns_empty_dict(mock_post):
    from tiferet_monday.repos.asset import AssetV2Repository
    mock_post.return_value = _mock_response({'add_file_to_column': None})
    repo = AssetV2Repository('test_key')
    assert repo.add_file_to_column(item_id='10', column_id='files', file=b'x') == {}


# ** test: add_file_to_update
@patch('tiferet_monday.repos.core.requests.post')
def test_asset_add_file_to_update(mock_post):
    from tiferet_monday.repos.asset import AssetV2Repository
    mock_post.return_value = _mock_response({'add_file_to_update': ASSET_FIELDS_PAYLOAD})
    repo = AssetV2Repository('test_key')
    result = repo.add_file_to_update(update_id='200', file=b'hello world', filename='report.txt')
    assert result['name'] == 'report.txt'
    kwargs = mock_post.call_args.kwargs
    assert kwargs['url'] == const.MONDAY_API_FILE_URL
    assert 'add_file_to_update (update_id: $updateId, file: $file)' in kwargs['data']['query']
    assert '$file: File!' in kwargs['data']['query']
    assert 'uploaded_by' in kwargs['data']['query']
    assert json.loads(kwargs['data']['variables']) == {'updateId': 200}
    assert kwargs['files']['image'] == ('report.txt', b'hello world')


# *** tests: asset reads

# ** test: get_assets
@patch('tiferet_monday.repos.core.requests.post')
def test_asset_get_assets(mock_post):
    from tiferet_monday.repos.asset import AssetV2Repository
    mock_post.return_value = _mock_response({'assets': [ASSET_FIELDS_PAYLOAD, None]})
    repo = AssetV2Repository('test_key')
    result = repo.get_assets(ids=['900', '901'])
    assert len(result) == 1
    assert result[0]['id'] == '900'
    kwargs = mock_post.call_args.kwargs
    assert kwargs['url'] == const.MONDAY_API_BASE_URL
    assert 'assets (ids: $ids)' in kwargs['json']['query']
    assert '$ids: [ID!]!' in kwargs['json']['query']
    assert 'public_url' in kwargs['json']['query']
    assert kwargs['json']['variables'] == {'ids': [900, 901]}


# ** test: get_item_assets
@patch('tiferet_monday.repos.core.requests.post')
def test_asset_get_item_assets_with_filters(mock_post):
    from tiferet_monday.repos.asset import AssetV2Repository
    mock_post.return_value = _mock_response({'items': [{'assets': [ASSET_FIELDS_PAYLOAD]}]})
    repo = AssetV2Repository('test_key')
    result = repo.get_item_assets(item_id='10', assets_source='columns', column_ids=['files'])
    assert result[0]['name'] == 'report.txt'
    payload = mock_post.call_args.kwargs['json']
    assert 'items (ids: [$itemId])' in payload['query']
    assert 'assets (assets_source: $assetsSource, column_ids: $columnIds)' in payload['query']
    assert '$assetsSource: AssetsSource' in payload['query']
    assert '$columnIds: [String]' in payload['query']
    assert payload['variables'] == {'itemId': 10, 'assetsSource': 'columns', 'columnIds': ['files']}


# ** test: get_item_assets_without_filters
@patch('tiferet_monday.repos.core.requests.post')
def test_asset_get_item_assets_without_filters(mock_post):
    from tiferet_monday.repos.asset import AssetV2Repository
    mock_post.return_value = _mock_response({'items': []})
    repo = AssetV2Repository('test_key')
    assert repo.get_item_assets(item_id='10') == []
    payload = mock_post.call_args.kwargs['json']
    assert 'assets {' in payload['query']
    assert 'assetsSource' not in payload['query']
    assert payload['variables'] == {'itemId': 10}


# ** test: get_update_assets
@patch('tiferet_monday.repos.core.requests.post')
def test_asset_get_update_assets(mock_post):
    from tiferet_monday.repos.asset import AssetV2Repository
    mock_post.return_value = _mock_response({'updates': [{'id': '200', 'assets': [ASSET_FIELDS_PAYLOAD]}]})
    repo = AssetV2Repository('test_key')
    result = repo.get_update_assets(update_id='200')
    assert result[0]['id'] == '900'
    payload = mock_post.call_args.kwargs['json']
    assert 'updates (ids: $ids)' in payload['query']
    assert '$ids: [ID!]' in payload['query']
    assert 'assets {' in payload['query']
    assert payload['variables'] == {'ids': [200]}


# ** test: get_update_assets_missing_update
@patch('tiferet_monday.repos.core.requests.post')
def test_asset_get_update_assets_missing_update_returns_empty(mock_post):
    from tiferet_monday.repos.asset import AssetV2Repository
    mock_post.return_value = _mock_response({'updates': []})
    repo = AssetV2Repository('test_key')
    assert repo.get_update_assets(update_id='999') == []


# *** tests: update assets on item

ITEM_PAYLOAD = {
    'id': '10',
    'name': 'Task',
    'state': 'active',
    'board': {'id': '1'},
    'group': {'id': 'topics'},
}


# ** test: update_assets_on_item
@patch('tiferet_monday.repos.core.requests.post')
def test_asset_update_assets_on_item(mock_post):
    from tiferet_monday.repos.asset import AssetV2Repository
    from tiferet_monday.domain.asset import FileInput
    mock_post.return_value = _mock_response({'update_assets_on_item': ITEM_PAYLOAD})
    repo = AssetV2Repository('test_key')
    result = repo.update_assets_on_item(
        board_id='1',
        item_id='10',
        column_id='files',
        files=[
            FileInput(name='report.txt', file_type='asset', asset_id='900'),
            {'name': 'Spec', 'file_type': 'link', 'link_to_file': 'https://example.com/spec'},
            {'name': 'Doc', 'fileType': 'doc', 'objectId': '555'},
        ],
    )
    assert result['id'] == '10'
    payload = mock_post.call_args.kwargs['json']
    assert 'update_assets_on_item (board_id: $boardId, item_id: $itemId, column_id: $columnId, files: $files)' in payload['query']
    assert '$files: [FileInput!]!' in payload['query']
    assert payload['variables'] == {
        'boardId': 1,
        'itemId': 10,
        'columnId': 'files',
        'files': [
            {'name': 'report.txt', 'fileType': 'asset', 'assetId': '900'},
            {'name': 'Spec', 'fileType': 'link', 'linkToFile': 'https://example.com/spec'},
            {'name': 'Doc', 'fileType': 'doc', 'objectId': '555'},
        ],
    }


# *** tests: filtered item queries

# ** test: query_items_page_with_query_params
@patch('tiferet_monday.repos.core.requests.post')
def test_query_items_page_with_query_params(mock_post):
    mock_post.return_value = _mock_response({'boards': [{'items_page': {'cursor': None, 'items': [{'id': '10', 'name': 'tiferet', 'state': 'active', 'group': {'id': 'topics'}, 'board': {'id': '1'}}]}}]})
    repo = BoardV2Repository('test_key')
    query_params = {'rules': [{'column_id': 'name', 'compare_value': ['tiferet'], 'operator': 'contains_text'}]}
    result = repo.query_items_page(board_id='1', limit=5, query_params=query_params)
    assert isinstance(result, ItemPage)
    assert [i.name for i in result.items] == ['tiferet']
    payload = mock_post.call_args.kwargs['json']
    assert '$queryParams: ItemsQuery' in payload['query']
    assert 'query_params: $queryParams' in payload['query']
    assert payload['variables'] == {'boardId': 1, 'limit': 5, 'queryParams': query_params}


# ** test: query_items_page_with_cursor_ignores_query_params
@patch('tiferet_monday.repos.core.requests.post')
def test_query_items_page_with_cursor_ignores_query_params(mock_post):
    mock_post.return_value = _mock_response({'next_items_page': {'cursor': None, 'items': [{'id': '11', 'name': 'Next', 'state': 'active'}]}})
    repo = BoardV2Repository('test_key')
    repo.query_items_page(board_id='1', limit=5, cursor='abc', query_params={'rules': []})
    payload = mock_post.call_args.kwargs['json']
    assert 'next_items_page (limit: $limit, cursor: $cursor)' in payload['query']
    assert 'query_params' not in payload['query']
    assert payload['variables'] == {'limit': 5, 'cursor': 'abc'}


# ** test: query_items_page_by_column_values_first_page
@patch('tiferet_monday.repos.core.requests.post')
def test_query_items_page_by_column_values_first_page(mock_post):
    mock_post.return_value = _mock_response({'items_page_by_column_values': {'cursor': 'cur1', 'items': [{'id': '10', 'name': 'tiferet', 'state': 'active', 'group': {'id': 'topics'}, 'board': {'id': '1'}}]}})
    repo = BoardV2Repository('test_key')
    columns = [{'column_id': 'name', 'column_values': ['tiferet']}]
    result = repo.query_items_page_by_column_values(board_id='1', columns=columns, limit=5)
    assert isinstance(result, ItemPage)
    assert result.items[0].id == '10'
    assert result.items[0].group_id == 'topics'
    assert result.items[0].board_id == '1'
    assert result.cursor == 'cur1'
    payload = mock_post.call_args.kwargs['json']
    assert 'items_page_by_column_values (board_id: $boardId, columns: $columns, limit: $limit)' in payload['query']
    assert '$columns: [ItemsPageByColumnValuesQuery!]' in payload['query']
    assert payload['variables'] == {'boardId': 1, 'columns': columns, 'limit': 5}


# ** test: query_items_page_by_column_values_with_cursor_omits_columns
@patch('tiferet_monday.repos.core.requests.post')
def test_query_items_page_by_column_values_with_cursor_omits_columns(mock_post):
    mock_post.return_value = _mock_response({'items_page_by_column_values': {'cursor': None, 'items': [{'id': '12', 'name': 'tiferet-kb', 'state': 'active'}]}})
    repo = BoardV2Repository('test_key')
    result = repo.query_items_page_by_column_values(
        board_id='1',
        columns=[{'column_id': 'name', 'column_values': ['tiferet']}],
        limit=5,
        cursor='cur1',
    )
    assert result.items[0].id == '12'
    assert result.has_more is False
    payload = mock_post.call_args.kwargs['json']
    assert 'items_page_by_column_values (board_id: $boardId, limit: $limit, cursor: $cursor)' in payload['query']
    assert 'columns' not in payload['query']
    assert payload['variables'] == {'boardId': 1, 'limit': 5, 'cursor': 'cur1'}


# ** test: query_items_page_by_column_values_empty
@patch('tiferet_monday.repos.core.requests.post')
def test_query_items_page_by_column_values_empty(mock_post):
    mock_post.return_value = _mock_response({'items_page_by_column_values': None})
    repo = BoardV2Repository('test_key')
    result = repo.query_items_page_by_column_values(board_id='1', columns=[])
    assert result.items == []
    assert result.has_more is False


# *** tests: item lifecycle mutations

ITEM_FIELDS = {
    'id': '10',
    'name': 'Task',
    'state': 'active',
    'board': {'id': '1'},
    'group': {'id': 'topics'},
}


# ** test: duplicate_item
@patch('tiferet_monday.repos.core.requests.post')
def test_item_duplicate(mock_post):
    mock_post.return_value = _mock_response({'duplicate_item': dict(ITEM_FIELDS, id='20')})
    repo = ItemV2Repository('test_key')
    result = repo.duplicate_item(board_id='1', item_id='10', with_updates=True)
    assert result['id'] == '20'
    payload = mock_post.call_args.kwargs['json']
    assert 'duplicate_item (board_id: $boardId, item_id: $itemId, with_updates: $withUpdates)' in payload['query']
    assert payload['variables'] == {'boardId': 1, 'itemId': 10, 'withUpdates': True}


# ** test: duplicate_item_defaults
@patch('tiferet_monday.repos.core.requests.post')
def test_item_duplicate_defaults(mock_post):
    mock_post.return_value = _mock_response({'duplicate_item': ITEM_FIELDS})
    repo = ItemV2Repository('test_key')
    repo.duplicate_item(board_id='1', item_id='10')
    payload = mock_post.call_args.kwargs['json']
    assert 'with_updates' not in payload['query']
    assert payload['variables'] == {'boardId': 1, 'itemId': 10}


# ** test: move_item_to_board
@patch('tiferet_monday.repos.core.requests.post')
def test_item_move_to_board(mock_post):
    mock_post.return_value = _mock_response({'move_item_to_board': dict(ITEM_FIELDS, board={'id': '2'}, group={'id': 'done'})})
    repo = ItemV2Repository('test_key')
    mapping = [{'source': 'status', 'target': 'status_2'}]
    sub_mapping = [{'source': 'sub_text'}]
    result = repo.move_item_to_board(item_id='10', board_id='2', group_id='done', columns_mapping=mapping, subitems_columns_mapping=sub_mapping)
    assert result['board']['id'] == '2'
    payload = mock_post.call_args.kwargs['json']
    assert '$columnsMapping: [ColumnMappingInput!]' in payload['query']
    assert '$subitemsColumnsMapping: [ColumnMappingInput!]' in payload['query']
    assert '$groupId: ID!' in payload['query']
    assert payload['variables'] == {
        'itemId': 10,
        'boardId': 2,
        'groupId': 'done',
        'columnsMapping': mapping,
        'subitemsColumnsMapping': sub_mapping,
    }


# ** test: move_item_to_board_defaults
@patch('tiferet_monday.repos.core.requests.post')
def test_item_move_to_board_defaults(mock_post):
    mock_post.return_value = _mock_response({'move_item_to_board': ITEM_FIELDS})
    repo = ItemV2Repository('test_key')
    repo.move_item_to_board(item_id='10', board_id='2', group_id='done')
    payload = mock_post.call_args.kwargs['json']
    assert 'columns_mapping' not in payload['query']
    assert payload['variables'] == {'itemId': 10, 'boardId': 2, 'groupId': 'done'}


# ** test: change_item_position_relative
@patch('tiferet_monday.repos.core.requests.post')
def test_item_change_position_relative(mock_post):
    mock_post.return_value = _mock_response({'change_item_position': ITEM_FIELDS})
    repo = ItemV2Repository('test_key')
    repo.change_item_position(item_id='10', position_relative_method='before_at', relative_to='11')
    payload = mock_post.call_args.kwargs['json']
    assert '$positionRelativeMethod: PositionRelative' in payload['query']
    assert 'group_id' not in payload['query']
    assert payload['variables'] == {'itemId': 10, 'positionRelativeMethod': 'before_at', 'relativeTo': '11'}


# ** test: change_item_position_group
@patch('tiferet_monday.repos.core.requests.post')
def test_item_change_position_group(mock_post):
    mock_post.return_value = _mock_response({'change_item_position': ITEM_FIELDS})
    repo = ItemV2Repository('test_key')
    repo.change_item_position(item_id='10', group_id='done', group_top=True)
    payload = mock_post.call_args.kwargs['json']
    assert 'change_item_position (item_id: $itemId, group_id: $groupId, group_top: $groupTop)' in payload['query']
    assert payload['variables'] == {'itemId': 10, 'groupId': 'done', 'groupTop': True}


# ** test: clear_item_updates
@patch('tiferet_monday.repos.core.requests.post')
def test_item_clear_updates(mock_post):
    mock_post.return_value = _mock_response({'clear_item_updates': ITEM_FIELDS})
    repo = ItemV2Repository('test_key')
    result = repo.clear_item_updates(item_id='10')
    assert result['id'] == '10'
    payload = mock_post.call_args.kwargs['json']
    assert 'clear_item_updates (item_id: $itemId)' in payload['query']
    assert payload['variables'] == {'itemId': 10}


# *** tests: json column value mutation and label options

# ** test: change_column_value_serializes_dict
@patch('tiferet_monday.repos.core.requests.post')
def test_item_change_column_value_serializes_dict(mock_post):
    mock_post.return_value = _mock_response({'change_column_value': ITEM_FIELDS})
    repo = ItemV2Repository('test_key')
    result = repo.change_column_value(item_id='10', board_id='1', column_id='status', value={'label': 'Done'})
    assert result['id'] == '10'
    payload = mock_post.call_args.kwargs['json']
    assert 'change_column_value (item_id: $itemId, board_id: $boardId, column_id: $columnId, value: $value)' in payload['query']
    assert '$value: JSON!' in payload['query']
    assert 'create_labels_if_missing' not in payload['query']
    assert payload['variables'] == {'itemId': 10, 'boardId': 1, 'columnId': 'status', 'value': json.dumps({'label': 'Done'})}


# ** test: change_column_value_passes_string_and_labels
@patch('tiferet_monday.repos.core.requests.post')
def test_item_change_column_value_passes_string_and_labels(mock_post):
    mock_post.return_value = _mock_response({'change_column_value': ITEM_FIELDS})
    repo = ItemV2Repository('test_key')
    repo.change_column_value(item_id='10', board_id='1', column_id='status', value='{"label": "New"}', create_labels_if_missing=True)
    payload = mock_post.call_args.kwargs['json']
    assert 'create_labels_if_missing: $createLabels' in payload['query']
    assert payload['variables']['value'] == '{"label": "New"}'
    assert payload['variables']['createLabels'] is True


# ** test: change_simple_column_value_create_labels
@patch('tiferet_monday.repos.core.requests.post')
def test_item_change_simple_column_value_create_labels(mock_post):
    mock_post.return_value = _mock_response({'change_simple_column_value': ITEM_FIELDS})
    repo = ItemV2Repository('test_key')
    repo.change_simple_column_value(item_id='10', board_id='1', column_id='status', value='New', create_labels_if_missing=True)
    payload = mock_post.call_args.kwargs['json']
    assert 'change_simple_column_value (' in payload['query']
    assert 'create_labels_if_missing: $createLabels' in payload['query']
    assert payload['variables'] == {'itemId': 10, 'boardId': 1, 'columnId': 'status', 'value': 'New', 'createLabels': True}


# ** test: change_simple_column_value_default_unchanged
@patch('tiferet_monday.repos.core.requests.post')
def test_item_change_simple_column_value_default_unchanged(mock_post):
    mock_post.return_value = _mock_response({'change_simple_column_value': ITEM_FIELDS})
    repo = ItemV2Repository('test_key')
    repo.change_simple_column_value(item_id='10', board_id='1', column_id='text', value='hello')
    payload = mock_post.call_args.kwargs['json']
    assert 'create_labels_if_missing' not in payload['query']
    assert payload['variables'] == {'itemId': 10, 'boardId': 1, 'columnId': 'text', 'value': 'hello'}


# ** test: change_multiple_column_values_create_labels
@patch('tiferet_monday.repos.core.requests.post')
def test_item_change_multiple_column_values_create_labels(mock_post):
    mock_post.return_value = _mock_response({'change_multiple_column_values': ITEM_FIELDS})
    repo = ItemV2Repository('test_key')
    repo.change_multiple_column_values(item_id='10', board_id='1', column_values={'status': 'New'}, create_labels_if_missing=True)
    payload = mock_post.call_args.kwargs['json']
    assert 'create_labels_if_missing: $createLabels' in payload['query']
    assert payload['variables']['createLabels'] is True
    assert payload['variables']['columnValues'] == json.dumps({'status': 'New'})


# ** test: create_subitem_create_labels
@patch('tiferet_monday.repos.core.requests.post')
def test_item_create_subitem_create_labels(mock_post):
    mock_post.return_value = _mock_response({'create_subitem': ITEM_FIELDS})
    repo = ItemV2Repository('test_key')
    repo.create_subitem(parent_item_id='10', item_name='Sub', column_values={'status': 'New'}, create_labels_if_missing=True)
    payload = mock_post.call_args.kwargs['json']
    assert 'create_subitem (' in payload['query']
    assert 'create_labels_if_missing: $createLabels' in payload['query']
    assert payload['variables']['createLabels'] is True


# ** test: create_item_positioning
@patch('tiferet_monday.repos.core.requests.post')
def test_board_create_item_positioning(mock_post):
    mock_post.return_value = _mock_response({'create_item': ITEM_FIELDS})
    repo = BoardV2Repository('test_key')
    repo.create_item(board_id='1', item_name='New', position_relative_method='after_at', relative_to='10')
    payload = mock_post.call_args.kwargs['json']
    assert '$positionRelativeMethod: PositionRelative' in payload['query']
    assert 'relative_to: $relativeTo' in payload['query']
    assert payload['variables']['positionRelativeMethod'] == 'after_at'
    assert payload['variables']['relativeTo'] == '10'
    assert payload['variables']['createLabels'] is False


# ** test: create_item_default_unchanged
@patch('tiferet_monday.repos.core.requests.post')
def test_board_create_item_default_unchanged(mock_post):
    mock_post.return_value = _mock_response({'create_item': ITEM_FIELDS})
    repo = BoardV2Repository('test_key')
    repo.create_item(board_id='1', item_name='New')
    payload = mock_post.call_args.kwargs['json']
    assert 'position_relative_method' not in payload['query']
    assert 'relative_to' not in payload['query']
    assert payload['variables'] == {'boardId': 1, 'itemName': 'New', 'groupId': None, 'columnValues': None, 'createLabels': False}


# *** tests: bulk item lifecycle

# ** test: bulk_archive_items
@patch('tiferet_monday.repos.core.requests.post')
def test_item_bulk_archive(mock_post):
    mock_post.return_value = _mock_response({'bulk_archive_items': {'job_id': 'job-1'}})
    repo = ItemV2Repository('test_key')
    result = repo.bulk_archive_items(board_id='1', item_ids=['10', '11'])
    assert result == {'job_id': 'job-1'}
    payload = mock_post.call_args.kwargs['json']
    assert 'bulk_archive_items (board_id: $boardId, item_ids: $itemIds)' in payload['query']
    assert '$itemIds: [ID!]!' in payload['query']
    assert 'job_id' in payload['query']
    assert payload['variables'] == {'boardId': 1, 'itemIds': [10, 11]}


# ** test: bulk_delete_items
@patch('tiferet_monday.repos.core.requests.post')
def test_item_bulk_delete(mock_post):
    mock_post.return_value = _mock_response({'bulk_delete_items': {'job_id': 'job-2'}})
    repo = ItemV2Repository('test_key')
    result = repo.bulk_delete_items(board_id='1', item_ids=['10'])
    assert result == {'job_id': 'job-2'}
    payload = mock_post.call_args.kwargs['json']
    assert 'bulk_delete_items (board_id: $boardId, item_ids: $itemIds)' in payload['query']
    assert payload['variables'] == {'boardId': 1, 'itemIds': [10]}


# ** test: bulk_delete_items_null_payload
@patch('tiferet_monday.repos.core.requests.post')
def test_item_bulk_delete_null_payload_returns_empty_dict(mock_post):
    mock_post.return_value = _mock_response({'bulk_delete_items': None})
    repo = ItemV2Repository('test_key')
    assert repo.bulk_delete_items(board_id='1', item_ids=['10']) == {}


# *** tests: doc reads

DOC_PAYLOAD = {
    'id': '123',
    'object_id': '456',
    'name': 'Spec',
    'doc_kind': 'public',
    'workspace_id': '7',
    'doc_folder_id': None,
    'url': 'https://example.monday.com/docs/456',
    'relative_url': '/docs/456',
    'settings': None,
    'created_at': '2026-10-01T00:00:00Z',
    'updated_at': '2026-10-02T00:00:00Z',
    'created_by': {'id': '10', 'name': 'Alice'},
    'workspace': {'id': '7', 'name': 'Main'},
}

DOC_BLOCK_PAYLOAD = {
    'id': 'b1',
    'doc_id': '123',
    'parent_block_id': None,
    'type': 'normal text',
    'content': {'deltaFormat': [{'insert': 'Hello'}]},
    'position': 1,
    'created_at': '2026-10-01T00:00:00Z',
    'updated_at': '2026-10-01T00:00:00Z',
    'created_by': {'id': '10', 'name': 'Alice'},
}


# ** test: query_docs_without_filters
@patch('tiferet_monday.repos.core.requests.post')
def test_doc_query_docs_without_filters(mock_post):
    from tiferet_monday.repos.doc import DocV2Repository
    mock_post.return_value = _mock_response({'docs': [DOC_PAYLOAD, None]})
    repo = DocV2Repository('test_key')
    result = repo.query_docs()
    assert result == [DOC_PAYLOAD]
    payload = mock_post.call_args.kwargs['json']
    assert 'query {' in payload['query']
    assert 'docs {' in payload['query']
    for field in ('id', 'object_id', 'name', 'doc_kind', 'workspace_id', 'doc_folder_id', 'url', 'relative_url', 'settings', 'created_by', 'workspace'):
        assert field in payload['query']
    assert payload['variables'] == {}


# ** test: query_docs_with_filters
@patch('tiferet_monday.repos.core.requests.post')
def test_doc_query_docs_with_filters(mock_post):
    from tiferet_monday.repos.doc import DocV2Repository
    mock_post.return_value = _mock_response({'docs': [DOC_PAYLOAD]})
    repo = DocV2Repository('test_key')
    result = repo.query_docs(ids=['123'], object_ids=['456'], workspace_ids=['7'], limit=5, page=2, order_by='created_at')
    assert len(result) == 1
    payload = mock_post.call_args.kwargs['json']
    assert 'query ($ids: [ID!], $objectIds: [ID!], $workspaceIds: [ID], $limit: Int, $page: Int, $orderBy: DocsOrderBy)' in payload['query']
    assert 'docs (ids: $ids, object_ids: $objectIds, workspace_ids: $workspaceIds, limit: $limit, page: $page, order_by: $orderBy)' in payload['query']
    assert payload['variables'] == {'ids': [123], 'objectIds': [456], 'workspaceIds': [7], 'limit': 5, 'page': 2, 'orderBy': 'created_at'}


# ** test: query_docs_null_payload
@patch('tiferet_monday.repos.core.requests.post')
def test_doc_query_docs_null_payload_returns_empty(mock_post):
    from tiferet_monday.repos.doc import DocV2Repository
    mock_post.return_value = _mock_response({'docs': None})
    repo = DocV2Repository('test_key')
    assert repo.query_docs(limit=5) == []


# ** test: query_doc_blocks
@patch('tiferet_monday.repos.core.requests.post')
def test_doc_query_doc_blocks(mock_post):
    from tiferet_monday.repos.doc import DocV2Repository
    mock_post.return_value = _mock_response({'docs': [{'id': '123', 'blocks': [DOC_BLOCK_PAYLOAD, None]}]})
    repo = DocV2Repository('test_key')
    result = repo.query_doc_blocks(doc_id='123', limit=5, page=1)
    assert result == [DOC_BLOCK_PAYLOAD]
    payload = mock_post.call_args.kwargs['json']
    assert 'query ($ids: [ID!], $limit: Int, $page: Int)' in payload['query']
    assert 'blocks (limit: $limit, page: $page)' in payload['query']
    assert 'parent_block_id' in payload['query']
    assert payload['variables'] == {'ids': [123], 'limit': 5, 'page': 1}


# ** test: query_doc_blocks_defaults_and_missing_doc
@patch('tiferet_monday.repos.core.requests.post')
def test_doc_query_doc_blocks_defaults_and_missing_doc(mock_post):
    from tiferet_monday.repos.doc import DocV2Repository
    mock_post.return_value = _mock_response({'docs': []})
    repo = DocV2Repository('test_key')
    assert repo.query_doc_blocks(doc_id='999') == []
    payload = mock_post.call_args.kwargs['json']
    assert 'blocks {' in payload['query']
    assert payload['variables'] == {'ids': [999]}


# *** tests: doc lifecycle mutations

# ** test: create_doc
@patch('tiferet_monday.repos.core.requests.post')
def test_doc_create_doc_in_workspace(mock_post):
    from tiferet_monday.repos.doc import DocV2Repository
    mock_post.return_value = _mock_response({'create_doc': DOC_PAYLOAD})
    repo = DocV2Repository('test_key')
    location = {'workspace': {'workspace_id': 7, 'name': 'Spec', 'kind': 'public'}}
    result = repo.create_doc(location=location, doc_owner_ids=['10'])
    assert result['id'] == '123'
    payload = mock_post.call_args.kwargs['json']
    assert 'mutation ($location: CreateDocInput!, $docOwnerIds: [ID!])' in payload['query']
    assert 'create_doc (location: $location, doc_owner_ids: $docOwnerIds)' in payload['query']
    assert 'object_id' in payload['query']
    assert payload['variables'] == {'location': location, 'docOwnerIds': [10]}


# ** test: create_doc_without_owners
@patch('tiferet_monday.repos.core.requests.post')
def test_doc_create_doc_without_owners(mock_post):
    from tiferet_monday.repos.doc import DocV2Repository
    mock_post.return_value = _mock_response({'create_doc': None})
    repo = DocV2Repository('test_key')
    location = {'board': {'item_id': 10, 'column_id': 'doc'}}
    assert repo.create_doc(location=location) == {}
    payload = mock_post.call_args.kwargs['json']
    assert 'doc_owner_ids' not in payload['query']
    assert payload['variables'] == {'location': location}


# ** test: update_doc_name
@patch('tiferet_monday.repos.core.requests.post')
def test_doc_update_doc_name_parses_json_string(mock_post):
    from tiferet_monday.repos.doc import DocV2Repository
    mock_post.return_value = _mock_response({'update_doc_name': '{"success": true}'})
    repo = DocV2Repository('test_key')
    result = repo.update_doc_name(doc_id='123', name='Renamed')
    assert result == {'success': True}
    payload = mock_post.call_args.kwargs['json']
    assert 'update_doc_name (docId: $docId, name: $name)' in payload['query']
    assert '{' not in payload['query'].split('update_doc_name (docId: $docId, name: $name)')[1]
    assert payload['variables'] == {'docId': 123, 'name': 'Renamed'}


# ** test: duplicate_doc
@patch('tiferet_monday.repos.core.requests.post')
def test_doc_duplicate_doc_accepts_decoded_json(mock_post):
    from tiferet_monday.repos.doc import DocV2Repository
    mock_post.return_value = _mock_response({'duplicate_doc': {'id': '124'}})
    repo = DocV2Repository('test_key')
    result = repo.duplicate_doc(doc_id='123', duplicate_type='duplicate_doc_with_content')
    assert result == {'id': '124'}
    payload = mock_post.call_args.kwargs['json']
    assert 'mutation ($docId: ID!, $duplicateType: DuplicateType)' in payload['query']
    assert 'duplicate_doc (docId: $docId, duplicateType: $duplicateType)' in payload['query']
    assert payload['variables'] == {'docId': 123, 'duplicateType': 'duplicate_doc_with_content'}


# ** test: duplicate_doc_without_type
@patch('tiferet_monday.repos.core.requests.post')
def test_doc_duplicate_doc_without_type(mock_post):
    from tiferet_monday.repos.doc import DocV2Repository
    mock_post.return_value = _mock_response({'duplicate_doc': '124'})
    repo = DocV2Repository('test_key')
    assert repo.duplicate_doc(doc_id='123') == 124
    payload = mock_post.call_args.kwargs['json']
    assert 'duplicateType' not in payload['query']
    assert payload['variables'] == {'docId': 123}


# ** test: delete_doc
@patch('tiferet_monday.repos.core.requests.post')
def test_doc_delete_doc(mock_post):
    from tiferet_monday.repos.doc import DocV2Repository
    mock_post.return_value = _mock_response({'delete_doc': '{"id": "123", "name": "Spec"}'})
    repo = DocV2Repository('test_key')
    result = repo.delete_doc(doc_id='123')
    assert result == {'id': '123', 'name': 'Spec'}
    payload = mock_post.call_args.kwargs['json']
    assert 'delete_doc (docId: $docId)' in payload['query']
    assert payload['variables'] == {'docId': 123}


# *** tests: doc block CRUD

# ** test: create_doc_block
@patch('tiferet_monday.repos.core.requests.post')
def test_doc_create_doc_block_serializes_dict_content(mock_post):
    from tiferet_monday.repos.doc import DocV2Repository
    mock_post.return_value = _mock_response({'create_doc_block': DOC_BLOCK_PAYLOAD})
    repo = DocV2Repository('test_key')
    content = {'deltaFormat': [{'insert': 'Hello'}]}
    result = repo.create_doc_block(doc_id='123', block_type='normal_text', content=content, after_block_id='b0', parent_block_id='p1')
    assert result == DOC_BLOCK_PAYLOAD
    payload = mock_post.call_args.kwargs['json']
    assert 'mutation ($docId: ID!, $type: DocBlockContentType!, $content: JSON!, $afterBlockId: String, $parentBlockId: String)' in payload['query']
    assert 'create_doc_block (doc_id: $docId, type: $type, content: $content, after_block_id: $afterBlockId, parent_block_id: $parentBlockId)' in payload['query']
    assert payload['variables'] == {
        'docId': 123,
        'type': 'normal_text',
        'content': json.dumps(content),
        'afterBlockId': 'b0',
        'parentBlockId': 'p1',
    }


# ** test: create_doc_block_string_content
@patch('tiferet_monday.repos.core.requests.post')
def test_doc_create_doc_block_passes_string_content(mock_post):
    from tiferet_monday.repos.doc import DocV2Repository
    mock_post.return_value = _mock_response({'create_doc_block': None})
    repo = DocV2Repository('test_key')
    assert repo.create_doc_block(doc_id='123', block_type='divider', content='{}') == {}
    payload = mock_post.call_args.kwargs['json']
    assert 'after_block_id: $afterBlockId' not in payload['query']
    assert 'parent_block_id: $parentBlockId' not in payload['query']
    assert payload['variables'] == {'docId': 123, 'type': 'divider', 'content': '{}'}


# ** test: create_doc_blocks
@patch('tiferet_monday.repos.core.requests.post')
def test_doc_create_doc_blocks(mock_post):
    from tiferet_monday.repos.doc import DocV2Repository
    mock_post.return_value = _mock_response({'create_doc_blocks': [{'id': 'b1', 'type': 'normal_text'}, None]})
    repo = DocV2Repository('test_key')
    blocks_input = [{'text_block': {'delta_format': [{'insert': 'Hello'}]}}]
    result = repo.create_doc_blocks(doc_id='123', blocks_input=blocks_input, after_block_id='b0')
    assert result == [{'id': 'b1', 'type': 'normal_text'}]
    payload = mock_post.call_args.kwargs['json']
    assert 'mutation ($docId: ID!, $blocksInput: [CreateBlockInput!]!, $afterBlockId: String)' in payload['query']
    assert 'create_doc_blocks (docId: $docId, blocksInput: $blocksInput, afterBlockId: $afterBlockId)' in payload['query']
    assert 'content' not in payload['query']
    assert payload['variables'] == {'docId': 123, 'blocksInput': blocks_input, 'afterBlockId': 'b0'}


# ** test: update_doc_block
@patch('tiferet_monday.repos.core.requests.post')
def test_doc_update_doc_block(mock_post):
    from tiferet_monday.repos.doc import DocV2Repository
    mock_post.return_value = _mock_response({'update_doc_block': DOC_BLOCK_PAYLOAD})
    repo = DocV2Repository('test_key')
    content = {'deltaFormat': [{'insert': 'Updated'}]}
    result = repo.update_doc_block(block_id='b1', content=content)
    assert result == DOC_BLOCK_PAYLOAD
    payload = mock_post.call_args.kwargs['json']
    assert 'mutation ($blockId: String!, $content: JSON!)' in payload['query']
    assert 'update_doc_block (block_id: $blockId, content: $content)' in payload['query']
    assert payload['variables'] == {'blockId': 'b1', 'content': json.dumps(content)}


# ** test: delete_doc_block
@patch('tiferet_monday.repos.core.requests.post')
def test_doc_delete_doc_block(mock_post):
    from tiferet_monday.repos.doc import DocV2Repository
    mock_post.return_value = _mock_response({'delete_doc_block': {'id': 'b1'}})
    repo = DocV2Repository('test_key')
    assert repo.delete_doc_block(block_id='b1') == {'id': 'b1'}
    payload = mock_post.call_args.kwargs['json']
    assert 'delete_doc_block (block_id: $blockId)' in payload['query']
    assert payload['variables'] == {'blockId': 'b1'}


# ** test: delete_doc_blocks
@patch('tiferet_monday.repos.core.requests.post')
def test_doc_delete_doc_blocks(mock_post):
    from tiferet_monday.repos.doc import DocV2Repository
    mock_post.return_value = _mock_response({'delete_doc_blocks': [{'id': 'b1'}, {'id': 'b2'}]})
    repo = DocV2Repository('test_key')
    assert repo.delete_doc_blocks(block_ids=['b1', 'b2']) == [{'id': 'b1'}, {'id': 'b2'}]
    payload = mock_post.call_args.kwargs['json']
    assert 'mutation ($blockIds: [ID!]!)' in payload['query']
    assert 'delete_doc_blocks (block_ids: $blockIds)' in payload['query']
    assert payload['variables'] == {'blockIds': ['b1', 'b2']}


# *** tests: doc markdown and html interop

# ** test: export_markdown_from_doc
@patch('tiferet_monday.repos.core.requests.post')
def test_doc_export_markdown_from_doc(mock_post):
    from tiferet_monday.repos.doc import DocV2Repository
    mock_post.return_value = _mock_response({'export_markdown_from_doc': {'success': True, 'markdown': '# Title', 'error': None}})
    repo = DocV2Repository('test_key')
    result = repo.export_markdown_from_doc(doc_id='123', block_ids=['b1'])
    assert result['markdown'] == '# Title'
    payload = mock_post.call_args.kwargs['json']
    assert 'query ($docId: ID!, $blockIds: [String!])' in payload['query']
    assert 'export_markdown_from_doc (docId: $docId, blockIds: $blockIds)' in payload['query']
    for field in ('success', 'markdown', 'error'):
        assert field in payload['query']
    assert payload['variables'] == {'docId': 123, 'blockIds': ['b1']}


# ** test: export_markdown_from_doc_whole_doc
@patch('tiferet_monday.repos.core.requests.post')
def test_doc_export_markdown_from_doc_whole_doc(mock_post):
    from tiferet_monday.repos.doc import DocV2Repository
    mock_post.return_value = _mock_response({'export_markdown_from_doc': None})
    repo = DocV2Repository('test_key')
    assert repo.export_markdown_from_doc(doc_id='123') == {}
    payload = mock_post.call_args.kwargs['json']
    assert 'blockIds' not in payload['query']
    assert payload['variables'] == {'docId': 123}


# ** test: add_content_to_doc_from_markdown
@patch('tiferet_monday.repos.core.requests.post')
def test_doc_add_content_to_doc_from_markdown(mock_post):
    from tiferet_monday.repos.doc import DocV2Repository
    mock_post.return_value = _mock_response({'add_content_to_doc_from_markdown': {'success': True, 'block_ids': ['b1'], 'error': None}})
    repo = DocV2Repository('test_key')
    result = repo.add_content_to_doc_from_markdown(doc_id='123', markdown='# Title', after_block_id='b0')
    assert result['block_ids'] == ['b1']
    payload = mock_post.call_args.kwargs['json']
    assert 'mutation ($docId: ID!, $markdown: String!, $afterBlockId: String)' in payload['query']
    assert 'add_content_to_doc_from_markdown (docId: $docId, markdown: $markdown, afterBlockId: $afterBlockId)' in payload['query']
    assert 'block_ids' in payload['query']
    assert payload['variables'] == {'docId': 123, 'markdown': '# Title', 'afterBlockId': 'b0'}


# ** test: import_doc_from_html
@patch('tiferet_monday.repos.core.requests.post')
def test_doc_import_doc_from_html(mock_post):
    from tiferet_monday.repos.doc import DocV2Repository
    mock_post.return_value = _mock_response({'import_doc_from_html': {'success': True, 'doc_id': '123', 'error': None}})
    repo = DocV2Repository('test_key')
    result = repo.import_doc_from_html(workspace_id='7', html='<h1>Title</h1>', kind='private', folder_id='3', title='Title')
    assert result['doc_id'] == '123'
    payload = mock_post.call_args.kwargs['json']
    assert 'mutation ($workspaceId: ID!, $html: String!, $kind: DocKind, $folderId: ID, $title: String)' in payload['query']
    assert 'import_doc_from_html (workspaceId: $workspaceId, html: $html, kind: $kind, folderId: $folderId, title: $title)' in payload['query']
    assert payload['variables'] == {'workspaceId': 7, 'html': '<h1>Title</h1>', 'kind': 'private', 'folderId': 3, 'title': 'Title'}


# ** test: import_doc_from_html_required_only
@patch('tiferet_monday.repos.core.requests.post')
def test_doc_import_doc_from_html_required_only(mock_post):
    from tiferet_monday.repos.doc import DocV2Repository
    mock_post.return_value = _mock_response({'import_doc_from_html': {'success': False, 'doc_id': None, 'error': 'Invalid HTML'}})
    repo = DocV2Repository('test_key')
    result = repo.import_doc_from_html(workspace_id='7', html='<p>x</p>')
    assert result['success'] is False
    payload = mock_post.call_args.kwargs['json']
    assert 'mutation ($workspaceId: ID!, $html: String!)' in payload['query']
    assert payload['variables'] == {'workspaceId': 7, 'html': '<p>x</p>'}


# ** test: query_updates_filters
@patch('tiferet_monday.repos.core.requests.post')
def test_update_query_filters(mock_post):
    mock_post.return_value = _mock_response({'updates': [{'id': '1', 'body': 'Hi'}]})
    repo = UpdateV2Repository('test_key')
    result = repo.query_updates(limit=5, ids=['1', '2'], from_date='2026-01-01', to_date='2026-12-31')
    assert result[0]['id'] == '1'
    payload = mock_post.call_args.kwargs['json']
    assert '$ids: [ID!]' in payload['query']
    assert '$fromDate: String' in payload['query']
    assert '$toDate: String' in payload['query']
    assert 'from_date: $fromDate' in payload['query']
    assert 'to_date: $toDate' in payload['query']
    assert 'created_at' in payload['query']
    assert 'pinned_to_top' in payload['query']
    assert 'likes' in payload['query']
    assert payload['variables'] == {'limit': 5, 'page': 1, 'ids': [1, 2], 'fromDate': '2026-01-01', 'toDate': '2026-12-31'}


# ** test: query_updates_global_omits_optional_filters
@patch('tiferet_monday.repos.core.requests.post')
def test_update_query_global_omits_optional_filters(mock_post):
    mock_post.return_value = _mock_response({'updates': []})
    repo = UpdateV2Repository('test_key')
    repo.query_updates(limit=5)
    payload = mock_post.call_args.kwargs['json']
    assert 'from_date' not in payload['query']
    assert 'to_date' not in payload['query']
    assert '$ids' not in payload['query']
    assert payload['variables'] == {'limit': 5, 'page': 1}


# ** test: query_updates_by_item_ids
@patch('tiferet_monday.repos.core.requests.post')
def test_update_query_by_item_ids(mock_post):
    mock_post.return_value = _mock_response({'items': [{'updates': [{'id': '2'}]}]})
    repo = UpdateV2Repository('test_key')
    result = repo.query_updates(item_id='100', limit=5, ids=['2'])
    assert result[0]['id'] == '2'
    payload = mock_post.call_args.kwargs['json']
    assert 'ids: $ids' in payload['query']
    assert 'from_date' not in payload['query']
    assert payload['variables'] == {'itemId': 100, 'limit': 5, 'ids': [2]}


# ** test: create_update_options
@patch('tiferet_monday.repos.core.requests.post')
def test_update_create_options(mock_post):
    mock_post.return_value = _mock_response({'create_update': {'id': '3', 'body': 'Hi'}})
    repo = UpdateV2Repository('test_key')
    mentions = [{'id': '123', 'type': 'User'}]
    result = repo.create_update(
        item_id='100',
        body='Hi',
        parent_id='9',
        mentions_list=mentions,
        original_creation_date='2026-01-01',
        use_app_info=False,
    )
    assert result['id'] == '3'
    payload = mock_post.call_args.kwargs['json']
    assert '$mentionsList: [UpdateMention]' in payload['query']
    assert '$originalCreationDate: String' in payload['query']
    assert '$useAppInfo: Boolean' in payload['query']
    assert 'parent_id: $parentId' in payload['query']
    assert payload['variables']['mentionsList'] == mentions
    assert payload['variables']['originalCreationDate'] == '2026-01-01'
    assert payload['variables']['useAppInfo'] is False
    assert payload['variables']['parentId'] == 9


# ** test: create_update_omits_optional_options
@patch('tiferet_monday.repos.core.requests.post')
def test_update_create_omits_optional_options(mock_post):
    mock_post.return_value = _mock_response({'create_update': {'id': '3', 'body': 'Hi'}})
    repo = UpdateV2Repository('test_key')
    repo.create_update(item_id='100', body='Hi')
    payload = mock_post.call_args.kwargs['json']
    assert 'mentions_list' not in payload['query']
    assert 'original_creation_date' not in payload['query']
    assert 'use_app_info' not in payload['query']
    assert 'parent_id' not in payload['query']
    assert payload['variables'] == {'itemId': 100, 'body': 'Hi'}


# ** test: edit_update
@patch('tiferet_monday.repos.core.requests.post')
def test_update_edit_update(mock_post):
    mock_post.return_value = _mock_response({'edit_update': {'id': '1', 'body': 'Edited'}})
    repo = UpdateV2Repository('test_key')
    result = repo.edit_update(update_id='1', body='Edited')
    assert result['body'] == 'Edited'
    payload = mock_post.call_args.kwargs['json']
    assert 'mutation ($updateId: ID!, $body: String!)' in payload['query']
    assert 'edit_update (id: $updateId, body: $body)' in payload['query']
    assert payload['variables'] == {'updateId': 1, 'body': 'Edited'}


# ** test: like_update
@patch('tiferet_monday.repos.core.requests.post')
def test_update_like_update(mock_post):
    mock_post.return_value = _mock_response({'like_update': {'id': '1', 'likes': [{'id': '9'}]}})
    repo = UpdateV2Repository('test_key')
    result = repo.like_update(update_id='1', reaction_type='Like')
    assert result['id'] == '1'
    payload = mock_post.call_args.kwargs['json']
    assert 'like_update (update_id: $updateId, reaction_type: $reactionType)' in payload['query']
    assert payload['variables'] == {'updateId': 1, 'reactionType': 'Like'}


# ** test: like_update_without_reaction_type
@patch('tiferet_monday.repos.core.requests.post')
def test_update_like_update_without_reaction_type(mock_post):
    mock_post.return_value = _mock_response({'like_update': {'id': '1'}})
    repo = UpdateV2Repository('test_key')
    repo.like_update(update_id='1')
    payload = mock_post.call_args.kwargs['json']
    assert 'reaction_type: $reactionType' not in payload['query']
    assert '$reactionType' not in payload['query']
    assert payload['variables'] == {'updateId': 1}


# ** test: unlike_update
@patch('tiferet_monday.repos.core.requests.post')
def test_update_unlike_update(mock_post):
    mock_post.return_value = _mock_response({'unlike_update': {'id': '1'}})
    repo = UpdateV2Repository('test_key')
    result = repo.unlike_update(update_id='1')
    assert result['id'] == '1'
    payload = mock_post.call_args.kwargs['json']
    assert 'unlike_update (update_id: $updateId)' in payload['query']
    assert payload['variables'] == {'updateId': 1}


# ** test: pin_to_top
@patch('tiferet_monday.repos.core.requests.post')
def test_update_pin_to_top(mock_post):
    mock_post.return_value = _mock_response({'pin_to_top': {'id': '1', 'pinned_to_top': [{'item_id': '10'}]}})
    repo = UpdateV2Repository('test_key')
    result = repo.pin_to_top(update_id='1', item_id='10')
    assert result['pinned_to_top'][0]['item_id'] == '10'
    payload = mock_post.call_args.kwargs['json']
    assert 'pin_to_top (id: $updateId, item_id: $itemId)' in payload['query']
    assert payload['variables'] == {'updateId': 1, 'itemId': 10}


# ** test: unpin_from_top_without_item
@patch('tiferet_monday.repos.core.requests.post')
def test_update_unpin_from_top_without_item(mock_post):
    mock_post.return_value = _mock_response({'unpin_from_top': {'id': '1'}})
    repo = UpdateV2Repository('test_key')
    result = repo.unpin_from_top(update_id='1')
    assert result['id'] == '1'
    payload = mock_post.call_args.kwargs['json']
    assert 'unpin_from_top (id: $updateId)' in payload['query']
    assert 'item_id: $itemId' not in payload['query']
    assert payload['variables'] == {'updateId': 1}


# *** tests: workspace updates and query filters

WS_FIELDS = ('id', 'name', 'kind', 'description', 'state', 'created_at', 'is_default_workspace')


# ** test: get_workspaces_default_query_unchanged
@patch('tiferet_monday.repos.core.requests.post')
def test_workspace_get_default_query_unchanged(mock_post):
    mock_post.return_value = _mock_response({'workspaces': [{'id': '1', 'name': 'WS'}]})
    repo = WorkspaceV2Repository('test_key')
    repo.get_workspaces()
    payload = mock_post.call_args.kwargs['json']
    assert 'query ($limit: Int!, $page: Int!)' in payload['query']
    assert 'workspaces (limit: $limit, page: $page)' in payload['query']
    assert payload['variables'] == {'limit': 25, 'page': 1}
    for field in WS_FIELDS:
        assert field in payload['query']


# ** test: get_workspaces_with_filters
@patch('tiferet_monday.repos.core.requests.post')
def test_workspace_get_with_filters(mock_post):
    mock_post.return_value = _mock_response({'workspaces': [{'id': '1', 'name': 'WS', 'is_default_workspace': True}]})
    repo = WorkspaceV2Repository('test_key')
    result = repo.get_workspaces(
        ids=['1'],
        kind='open',
        limit=10,
        page=2,
        state='all',
        order_by='created_at',
        membership_kind='member',
        query_params={'account_product_kind': 'core'},
    )
    assert result[0]['is_default_workspace'] is True
    payload = mock_post.call_args.kwargs['json']
    assert 'query ($limit: Int!, $page: Int!, $ids: [ID!], $kind: WorkspaceKind, $state: State, $orderBy: WorkspacesOrderBy, $membershipKind: WorkspaceMembershipKind, $queryParams: WorkspacesQueryInput)' in payload['query']
    assert 'workspaces (limit: $limit, page: $page, ids: $ids, kind: $kind, state: $state, order_by: $orderBy, membership_kind: $membershipKind, query_params: $queryParams)' in payload['query']
    assert payload['variables'] == {
        'limit': 10,
        'page': 2,
        'ids': [1],
        'kind': 'open',
        'state': 'all',
        'order_by': 'created_at',
        'membership_kind': 'member',
        'query_params': {'account_product_kind': 'core'},
    }


# ** test: get_workspaces_null_payload
@patch('tiferet_monday.repos.core.requests.post')
def test_workspace_get_null_payload_returns_empty(mock_post):
    mock_post.return_value = _mock_response({'workspaces': None})
    repo = WorkspaceV2Repository('test_key')
    assert repo.get_workspaces(ids=['999']) == []


# ** test: create_workspace_with_account_product
@patch('tiferet_monday.repos.core.requests.post')
def test_workspace_create_with_account_product(mock_post):
    mock_post.return_value = _mock_response({'create_workspace': {'id': '2', 'name': 'New'}})
    repo = WorkspaceV2Repository('test_key')
    repo.create_workspace(name='New', description='Desc', account_product_id='55')
    payload = mock_post.call_args.kwargs['json']
    assert 'mutation ($name: String!, $kind: WorkspaceKind!, $description: String, $accountProductId: ID)' in payload['query']
    assert 'create_workspace (name: $name, kind: $kind, description: $description, account_product_id: $accountProductId)' in payload['query']
    assert payload['variables'] == {'name': 'New', 'kind': 'open', 'description': 'Desc', 'accountProductId': 55}


# ** test: create_workspace_default_omits_account_product
@patch('tiferet_monday.repos.core.requests.post')
def test_workspace_create_default_omits_account_product(mock_post):
    mock_post.return_value = _mock_response({'create_workspace': {'id': '2', 'name': 'New'}})
    repo = WorkspaceV2Repository('test_key')
    repo.create_workspace(name='New')
    payload = mock_post.call_args.kwargs['json']
    assert 'mutation ($name: String!, $kind: WorkspaceKind!)' in payload['query']
    assert 'account_product_id' not in payload['query']
    assert payload['variables'] == {'name': 'New', 'kind': 'open'}


# ** test: update_workspace
@patch('tiferet_monday.repos.core.requests.post')
def test_workspace_update(mock_post):
    mock_post.return_value = _mock_response({'update_workspace': {'id': '1', 'name': 'Renamed'}})
    repo = WorkspaceV2Repository('test_key')
    result = repo.update_workspace(workspace_id='1', attributes={'name': 'Renamed', 'kind': 'closed'})
    assert result['name'] == 'Renamed'
    payload = mock_post.call_args.kwargs['json']
    assert 'mutation ($id: ID, $attributes: UpdateWorkspaceAttributesInput!)' in payload['query']
    assert 'update_workspace (id: $id, attributes: $attributes)' in payload['query']
    assert payload['variables'] == {'id': 1, 'attributes': {'name': 'Renamed', 'kind': 'closed'}}
    for field in WS_FIELDS:
        assert field in payload['query']


# ** test: update_workspace_null_payload
@patch('tiferet_monday.repos.core.requests.post')
def test_workspace_update_null_payload(mock_post):
    mock_post.return_value = _mock_response({'update_workspace': None})
    repo = WorkspaceV2Repository('test_key')
    assert repo.update_workspace(workspace_id='1', attributes={'name': 'X'}) == {}


# ** test: delete_workspace
@patch('tiferet_monday.repos.core.requests.post')
def test_workspace_delete(mock_post):
    mock_post.return_value = _mock_response({'delete_workspace': {'id': '1'}})
    repo = WorkspaceV2Repository('test_key')
    assert repo.delete_workspace(workspace_id='1') == {'id': '1'}
    payload = mock_post.call_args.kwargs['json']
    assert payload['variables'] == {'workspaceId': 1}


# *** tests: folder repository

FOLDER_PAYLOAD = {
    'id': '100',
    'name': 'Specs',
    'color': 'BRIGHT_BLUE',
    'workspace': {'id': '10234662', 'name': 'Projects'},
}


# ** test: get_folders_default
@patch('tiferet_monday.repos.core.requests.post')
def test_folder_get_default(mock_post):
    mock_post.return_value = _mock_response({'folders': [FOLDER_PAYLOAD]})
    repo = WorkspaceV2Repository('test_key')
    result = repo.get_folders()
    assert result == [FOLDER_PAYLOAD]
    payload = mock_post.call_args.kwargs['json']
    assert 'query ($limit: Int!, $page: Int!)' in payload['query']
    assert 'folders (limit: $limit, page: $page)' in payload['query']
    assert payload['variables'] == {'limit': 25, 'page': 1}
    for field in ('id', 'name', 'color', 'custom_icon', 'font_weight', 'created_at', 'owner_id', 'workspace { id name kind }', 'parent { id name }', 'sub_folders { id name }', 'children { id name }'):
        assert field in payload['query']


# ** test: get_folders_with_filters
@patch('tiferet_monday.repos.core.requests.post')
def test_folder_get_with_filters(mock_post):
    mock_post.return_value = _mock_response({'folders': [FOLDER_PAYLOAD, None]})
    repo = WorkspaceV2Repository('test_key')
    result = repo.get_folders(workspace_ids=['10234662'], ids=['100'], limit=10, page=2)
    assert result == [FOLDER_PAYLOAD]
    payload = mock_post.call_args.kwargs['json']
    assert 'query ($limit: Int!, $page: Int!, $ids: [ID!], $workspaceIds: [ID])' in payload['query']
    assert 'folders (limit: $limit, page: $page, ids: $ids, workspace_ids: $workspaceIds)' in payload['query']
    assert payload['variables'] == {'limit': 10, 'page': 2, 'ids': [100], 'workspaceIds': [10234662]}


# ** test: get_folders_null_payload
@patch('tiferet_monday.repos.core.requests.post')
def test_folder_get_null_payload_returns_empty(mock_post):
    mock_post.return_value = _mock_response({'folders': None})
    repo = WorkspaceV2Repository('test_key')
    assert repo.get_folders(workspace_ids=['1']) == []


# ** test: create_folder
@patch('tiferet_monday.repos.core.requests.post')
def test_folder_create(mock_post):
    mock_post.return_value = _mock_response({'create_folder': FOLDER_PAYLOAD})
    repo = WorkspaceV2Repository('test_key')
    result = repo.create_folder(name='Specs', workspace_id='10234662', color='BRIGHT_BLUE', parent_folder_id='99', custom_icon='WORK', font_weight='FONT_WEIGHT_BOLD')
    assert result == FOLDER_PAYLOAD
    payload = mock_post.call_args.kwargs['json']
    assert 'mutation ($name: String!, $workspaceId: ID, $color: FolderColor, $parentFolderId: ID, $customIcon: FolderCustomIcon, $fontWeight: FolderFontWeight)' in payload['query']
    assert 'create_folder (name: $name, workspace_id: $workspaceId, color: $color, parent_folder_id: $parentFolderId, custom_icon: $customIcon, font_weight: $fontWeight)' in payload['query']
    assert payload['variables'] == {'name': 'Specs', 'workspaceId': 10234662, 'color': 'BRIGHT_BLUE', 'parentFolderId': 99, 'customIcon': 'WORK', 'fontWeight': 'FONT_WEIGHT_BOLD'}


# ** test: create_folder_name_only
@patch('tiferet_monday.repos.core.requests.post')
def test_folder_create_name_only(mock_post):
    mock_post.return_value = _mock_response({'create_folder': FOLDER_PAYLOAD})
    repo = WorkspaceV2Repository('test_key')
    repo.create_folder(name='Specs')
    payload = mock_post.call_args.kwargs['json']
    assert 'mutation ($name: String!)' in payload['query']
    assert payload['variables'] == {'name': 'Specs'}


# ** test: update_folder
@patch('tiferet_monday.repos.core.requests.post')
def test_folder_update(mock_post):
    mock_post.return_value = _mock_response({'update_folder': FOLDER_PAYLOAD})
    repo = WorkspaceV2Repository('test_key')
    position = {'object_id': '101', 'object_type': 'Folder', 'is_after': True}
    result = repo.update_folder(folder_id='100', name='Renamed', color='INDIGO', parent_folder_id='99', workspace_id='10234662', custom_icon='FOLDER', font_weight='FONT_WEIGHT_NORMAL', position=position, account_product_id='55')
    assert result == FOLDER_PAYLOAD
    payload = mock_post.call_args.kwargs['json']
    assert 'mutation ($folderId: ID!, $name: String, $color: FolderColor, $parentFolderId: ID, $workspaceId: ID, $customIcon: FolderCustomIcon, $fontWeight: FolderFontWeight, $position: DynamicPosition, $accountProductId: ID)' in payload['query']
    assert 'update_folder (folder_id: $folderId, name: $name, color: $color, parent_folder_id: $parentFolderId, workspace_id: $workspaceId, custom_icon: $customIcon, font_weight: $fontWeight, position: $position, account_product_id: $accountProductId)' in payload['query']
    assert payload['variables'] == {'folderId': 100, 'name': 'Renamed', 'color': 'INDIGO', 'parentFolderId': 99, 'workspaceId': 10234662, 'customIcon': 'FOLDER', 'fontWeight': 'FONT_WEIGHT_NORMAL', 'position': position, 'accountProductId': 55}


# ** test: update_folder_partial
@patch('tiferet_monday.repos.core.requests.post')
def test_folder_update_partial(mock_post):
    mock_post.return_value = _mock_response({'update_folder': FOLDER_PAYLOAD})
    repo = WorkspaceV2Repository('test_key')
    repo.update_folder(folder_id='100', name='Renamed')
    payload = mock_post.call_args.kwargs['json']
    assert 'mutation ($folderId: ID!, $name: String)' in payload['query']
    assert payload['variables'] == {'folderId': 100, 'name': 'Renamed'}


# ** test: delete_folder
@patch('tiferet_monday.repos.core.requests.post')
def test_folder_delete(mock_post):
    mock_post.return_value = _mock_response({'delete_folder': FOLDER_PAYLOAD})
    repo = WorkspaceV2Repository('test_key')
    assert repo.delete_folder(folder_id='100') == FOLDER_PAYLOAD
    payload = mock_post.call_args.kwargs['json']
    assert 'mutation ($folderId: ID!)' in payload['query']
    assert 'delete_folder (folder_id: $folderId)' in payload['query']
    assert payload['variables'] == {'folderId': 100}


# *** tests: meta_v2_repository

# ** test: get_complexity
@patch('tiferet_monday.repos.core.requests.post')
def test_meta_get_complexity(mock_post):
    from tiferet_monday.repos.meta import MetaV2Repository
    payload = {'before': 10000000, 'after': 9999900, 'query': 100, 'reset_in_x_seconds': 60}
    mock_post.return_value = _mock_response({'complexity': payload})
    repo = MetaV2Repository('test_key')
    assert repo.get_complexity() == payload
    query = mock_post.call_args.kwargs['json']['query']
    assert 'complexity {' in query
    for field in ('before', 'after', 'query', 'reset_in_x_seconds'):
        assert field in query


# ** test: get_complexity_null
@patch('tiferet_monday.repos.core.requests.post')
def test_meta_get_complexity_null(mock_post):
    from tiferet_monday.repos.meta import MetaV2Repository
    mock_post.return_value = _mock_response({'complexity': None})
    assert MetaV2Repository('test_key').get_complexity() == {}


# ** test: get_version
@patch('tiferet_monday.repos.core.requests.post')
def test_meta_get_version(mock_post):
    from tiferet_monday.repos.meta import MetaV2Repository
    payload = {'value': '2026-10', 'display_name': '2026-10', 'kind': 'current'}
    mock_post.return_value = _mock_response({'version': payload})
    repo = MetaV2Repository('test_key')
    assert repo.get_version() == payload
    query = mock_post.call_args.kwargs['json']['query']
    assert 'version {' in query
    for field in ('value', 'display_name', 'kind'):
        assert field in query


# ** test: get_versions
@patch('tiferet_monday.repos.core.requests.post')
def test_meta_get_versions(mock_post):
    from tiferet_monday.repos.meta import MetaV2Repository
    payload = [
        {'value': '2026-10', 'display_name': '2026-10', 'kind': 'current'},
        {'value': '2026-07', 'display_name': '2026-07', 'kind': 'maintenance'},
    ]
    mock_post.return_value = _mock_response({'versions': payload + [None]})
    repo = MetaV2Repository('test_key')
    assert repo.get_versions() == payload
    query = mock_post.call_args.kwargs['json']['query']
    assert 'versions {' in query
    for field in ('value', 'display_name', 'kind'):
        assert field in query


# ** test: get_versions_null
@patch('tiferet_monday.repos.core.requests.post')
def test_meta_get_versions_null(mock_post):
    from tiferet_monday.repos.meta import MetaV2Repository
    mock_post.return_value = _mock_response({'versions': None})
    assert MetaV2Repository('test_key').get_versions() == []


# ** test: get_account_null
@patch('tiferet_monday.repos.core.requests.post')
def test_user_get_account_null(mock_post):
    mock_post.return_value = _mock_response({'account': None})
    repo = UserV2Repository('test_key')
    assert repo.get_account() is None


# *** tests: search_v2_repository

SEARCH_ITEM_PAYLOAD = {
    'results': [
        {
            'id': '1',
            'indexed_data': {'id': '1', 'name': 'Task', 'url': 'https://x/1', 'board_id': '2', 'workspace_id': '3'},
            'live_data': {'id': '1', 'name': 'Task', 'board': {'id': '2'}, 'group': {'id': 'topics'}, 'state': 'active'},
        },
        None,
    ],
}


# ** test: search_items
@patch('tiferet_monday.repos.core.requests.post')
def test_search_items(mock_post):
    from tiferet_monday.repos.search import SearchV2Repository
    mock_post.return_value = _mock_response({'search': {'items': SEARCH_ITEM_PAYLOAD}})
    repo = SearchV2Repository('test_key')
    result = repo.search_items('task')
    assert len(result['results']) == 1
    assert result['results'][0]['live_data']['board_id'] == '2'
    assert result['results'][0]['live_data']['group_id'] == 'topics'
    assert 'board' not in result['results'][0]['live_data']
    payload = mock_post.call_args.kwargs['json']
    assert 'query ($query: String!) {' in payload['query']
    assert 'search {' in payload['query']
    assert 'items (query: $query) {' in payload['query']
    for field in ('indexed_data', 'live_data', 'board_id', 'workspace_id', 'url'):
        assert field in payload['query']
    assert payload['variables'] == {'query': 'task'}


# ** test: search_items_all_filters
@patch('tiferet_monday.repos.core.requests.post')
def test_search_items_all_filters(mock_post):
    from tiferet_monday.repos.search import SearchV2Repository
    mock_post.return_value = _mock_response({'search': {'items': {'results': []}}})
    repo = SearchV2Repository('test_key')
    date_range = {'created_after': '2026-01-01T00:00:00Z', 'updated_before': '2026-12-01T00:00:00Z'}
    assert repo.search_items('task', limit=5, strategy='QUALITY', date_range=date_range, board_ids=[2], workspace_ids=['3']) == {'results': []}
    payload = mock_post.call_args.kwargs['json']
    assert 'query ($query: String!, $limit: Int, $strategy: SearchStrategy, $dateRange: CrossEntityDateRangeInput, $boardIds: [ID!], $workspaceIds: [ID!]) {' in payload['query']
    assert 'items (query: $query, limit: $limit, strategy: $strategy, date_range: $dateRange, board_ids: $boardIds, workspace_ids: $workspaceIds) {' in payload['query']
    assert payload['variables'] == {'query': 'task', 'limit': 5, 'strategy': 'QUALITY', 'dateRange': date_range, 'boardIds': ['2'], 'workspaceIds': ['3']}


# ** test: search_boards
@patch('tiferet_monday.repos.core.requests.post')
def test_search_boards(mock_post):
    from tiferet_monday.repos.search import SearchV2Repository
    payload = {'results': [{'id': '2', 'indexed_data': {'id': '2', 'name': 'Board', 'url': 'u'}, 'live_data': None}]}
    mock_post.return_value = _mock_response({'search': {'boards': payload}})
    repo = SearchV2Repository('test_key')
    assert repo.search_boards('board', board_ids=['2']) == payload
    sent = mock_post.call_args.kwargs['json']
    assert 'boards (query: $query, board_ids: $boardIds) {' in sent['query']
    assert 'creator_id' in sent['query']
    assert sent['variables'] == {'query': 'board', 'boardIds': ['2']}


# ** test: search_docs
@patch('tiferet_monday.repos.core.requests.post')
def test_search_docs(mock_post):
    from tiferet_monday.repos.search import SearchV2Repository
    payload = {'results': [{'id': '3', 'indexed_data': {'id': '3', 'name': 'Doc', 'highlights': {'name': ['<em>Doc</em>']}}, 'live_data': None}]}
    mock_post.return_value = _mock_response({'search': {'docs': payload}})
    repo = SearchV2Repository('test_key')
    assert repo.search_docs('doc', workspace_ids=['3'], ids=['30']) == payload
    sent = mock_post.call_args.kwargs['json']
    assert 'docs (query: $query, workspace_ids: $workspaceIds, ids: $ids) {' in sent['query']
    assert '$ids: [ID!]' in sent['query']
    assert 'highlights {' in sent['query']
    assert sent['variables'] == {'query': 'doc', 'workspaceIds': ['3'], 'ids': ['30']}


# ** test: search_updates
@patch('tiferet_monday.repos.core.requests.post')
def test_search_updates(mock_post):
    from tiferet_monday.repos.search import SearchV2Repository
    payload = {'results': [{'id': '4', 'indexed_data': {'id': '4', 'body': 'b'}, 'live_data': None}]}
    mock_post.return_value = _mock_response({'search': {'updates': payload}})
    repo = SearchV2Repository('test_key')
    assert repo.search_updates('hello', creator_ids=['9'], limit=3) == payload
    sent = mock_post.call_args.kwargs['json']
    assert 'updates (query: $query, limit: $limit, creator_ids: $creatorIds) {' in sent['query']
    assert sent['variables'] == {'query': 'hello', 'limit': 3, 'creatorIds': ['9']}


# ** test: search_users
@patch('tiferet_monday.repos.core.requests.post')
def test_search_users(mock_post):
    from tiferet_monday.repos.search import SearchV2Repository
    payload = {'results': [{'id': '9', 'indexed_data': {'id': '9', 'name': 'Ann', 'email': 'a@b.c'}, 'live_data': {'id': '9', 'name': 'Ann'}}]}
    mock_post.return_value = _mock_response({'search': {'users': payload}})
    repo = SearchV2Repository('test_key')
    assert repo.search_users('ann', strategy='SPEED') == payload
    sent = mock_post.call_args.kwargs['json']
    assert 'users (query: $query, strategy: $strategy) {' in sent['query']
    assert 'email' in sent['query']
    assert sent['variables'] == {'query': 'ann', 'strategy': 'SPEED'}


# ** test: search_workspaces
@patch('tiferet_monday.repos.core.requests.post')
def test_search_workspaces(mock_post):
    from tiferet_monday.repos.search import SearchV2Repository
    payload = {'results': [{'id': '3', 'indexed_data': {'id': '3', 'name': 'Main', 'kind': 'open', 'state': 'active'}, 'live_data': None}]}
    mock_post.return_value = _mock_response({'search': {'workspaces': payload}})
    repo = SearchV2Repository('test_key')
    assert repo.search_workspaces('main', kind='open', workspace_ids=['3']) == payload
    sent = mock_post.call_args.kwargs['json']
    assert 'workspaces (query: $query, workspace_ids: $workspaceIds, kind: $kind) {' in sent['query']
    assert '$kind: String' in sent['query']
    assert sent['variables'] == {'query': 'main', 'workspaceIds': ['3'], 'kind': 'open'}


# ** test: search_null_wrapper
@patch('tiferet_monday.repos.core.requests.post')
def test_search_null_wrapper(mock_post):
    from tiferet_monday.repos.search import SearchV2Repository
    mock_post.return_value = _mock_response({'search': None})
    repo = SearchV2Repository('test_key')
    assert repo.search_users('ann') == {'results': []}
    mock_post.return_value = _mock_response({'search': {'items': {'results': None}}})
    assert repo.search_items('task') == {'results': []}


# *** tests: item description and dependencies

# ** test: set_item_description_content
@patch('tiferet_monday.repos.core.requests.post')
def test_item_set_description_content(mock_post):
    payload = {'success': True, 'block_ids': ['b1', 'b2'], 'error': None}
    mock_post.return_value = _mock_response({'set_item_description_content': payload})
    repo = ItemV2Repository('test_key')
    assert repo.set_item_description_content(item_id='10', markdown='# Hi') == payload
    sent = mock_post.call_args.kwargs['json']
    assert 'mutation ($itemId: ID!, $markdown: String!) {' in sent['query']
    assert 'set_item_description_content (item_id: $itemId, markdown: $markdown) {' in sent['query']
    for field in ('success', 'block_ids', 'error'):
        assert field in sent['query']
    assert sent['variables'] == {'itemId': '10', 'markdown': '# Hi'}


# ** test: set_item_description_content_null
@patch('tiferet_monday.repos.core.requests.post')
def test_item_set_description_content_null(mock_post):
    mock_post.return_value = _mock_response({'set_item_description_content': None})
    assert ItemV2Repository('test_key').set_item_description_content(item_id='10', markdown='x') == {}


# ** test: get_item_dependency
@patch('tiferet_monday.repos.core.requests.post')
def test_item_get_dependency(mock_post):
    payload = {'item_id': '10', 'predecessors': [{'source_item_id': '9', 'dependency_type': 'FS', 'lag': 0}]}
    mock_post.return_value = _mock_response({'item_dependency': payload})
    repo = ItemV2Repository('test_key')
    assert repo.get_item_dependency(board_id='18443820909', item_id='10') == payload
    sent = mock_post.call_args.kwargs['json']
    assert 'query ($boardId: ID!, $itemId: ID!) {' in sent['query']
    assert 'item_dependency (board_id: $boardId, item_id: $itemId) {' in sent['query']
    for field in ('item_id', 'predecessors', 'source_item_id', 'dependency_type', 'lag'):
        assert field in sent['query']
    assert sent['variables'] == {'boardId': '18443820909', 'itemId': '10'}


# ** test: get_item_dependency_null
@patch('tiferet_monday.repos.core.requests.post')
def test_item_get_dependency_null(mock_post):
    mock_post.return_value = _mock_response({'item_dependency': None})
    assert ItemV2Repository('test_key').get_item_dependency(board_id='1', item_id='10') is None


# ** test: update_dependency_column
@patch('tiferet_monday.repos.core.requests.post')
def test_item_update_dependency_column(mock_post):
    mock_post.return_value = _mock_response({'update_dependency_column': '{"changed": true}'})
    repo = ItemV2Repository('test_key')
    value = {'added_pulse': [{'linkedPulseId': '9', 'metadata': {'payload': {'dependency_type': 'FS', 'lag': 1}}}]}
    assert repo.update_dependency_column(board_id='1', item_id='10', column_id='dependency', value=value) == {'changed': True}
    sent = mock_post.call_args.kwargs['json']
    assert 'mutation ($boardId: String!, $pulseId: String!, $columnId: String!, $value: DependencyValueInput!) {' in sent['query']
    assert 'update_dependency_column (boardId: $boardId, pulseId: $pulseId, columnId: $columnId, value: $value)' in sent['query']
    assert 'successor_new_date' not in sent['query']
    assert sent['variables'] == {'boardId': '1', 'pulseId': '10', 'columnId': 'dependency', 'value': value}


# ** test: update_dependency_column_with_successor_date
@patch('tiferet_monday.repos.core.requests.post')
def test_item_update_dependency_column_with_successor_date(mock_post):
    decoded = {'changed': True}
    mock_post.return_value = _mock_response({'update_dependency_column': decoded})
    repo = ItemV2Repository('test_key')
    value = {'removed_pulse': [{'linkedPulseId': '9'}]}
    date = {'id': '10', 'from': '2026-01-01', 'to': '2026-01-05'}
    assert repo.update_dependency_column(board_id='1', item_id='10', column_id='dependency', value=value, successor_new_date=date) == decoded
    sent = mock_post.call_args.kwargs['json']
    assert '$successorNewDate: TimelineDateInput' in sent['query']
    assert 'successor_new_date: $successorNewDate)' in sent['query']
    assert sent['variables']['successorNewDate'] == date


# ** test: update_dependency_column_plain_string
@patch('tiferet_monday.repos.core.requests.post')
def test_item_update_dependency_column_plain_string(mock_post):
    mock_post.return_value = _mock_response({'update_dependency_column': 'ok'})
    assert ItemV2Repository('test_key').update_dependency_column(board_id='1', item_id='10', column_id='d', value={}) == 'ok'


# ** test: batch_update_dependency_column
@patch('tiferet_monday.repos.core.requests.post')
def test_item_batch_update_dependency_column(mock_post):
    mock_post.return_value = _mock_response({'batch_update_dependency_column': '[{"pulseId": "10"}]'})
    repo = ItemV2Repository('test_key')
    values = [{'pulseId': '10', 'value': {'added_pulse': [{'linkedPulseId': '9'}]}}]
    assert repo.batch_update_dependency_column(board_id='1', column_id='dependency', values=values) == [{'pulseId': '10'}]
    sent = mock_post.call_args.kwargs['json']
    assert 'mutation ($boardId: String!, $columnId: String!, $values: [DependencyPulseValueInput!]!) {' in sent['query']
    assert 'batch_update_dependency_column (boardId: $boardId, columnId: $columnId, values: $values)' in sent['query']
    assert sent['variables'] == {'boardId': '1', 'columnId': 'dependency', 'values': values}


# *** tests: board aggregation and history

AGG_QUERY = {'from': {'type': 'TABLE', 'id': '18443820909'}, 'select': [{'type': 'FUNCTION', 'function': {'function': 'COUNT_ITEMS'}, 'as': 'count'}]}


# ** test: aggregate
@patch('tiferet_monday.repos.core.requests.post')
def test_board_aggregate(mock_post):
    payload = {'results': [{'entries': [{'alias': 'count', 'value': {'__typename': 'AggregateBasicAggregationResult', 'result': 3}}]}]}
    mock_post.return_value = _mock_response({'aggregate': payload})
    repo = BoardV2Repository('test_key')
    assert repo.aggregate(AGG_QUERY) == payload
    sent = mock_post.call_args.kwargs['json']
    assert 'query ($query: AggregateQueryInput!) {' in sent['query']
    assert 'aggregate (query: $query) {' in sent['query']
    assert '... on AggregateBasicAggregationResult {' in sent['query']
    assert '... on AggregateGroupByResult {' in sent['query']
    assert '__typename' in sent['query']
    assert sent['variables'] == {'query': AGG_QUERY}


# ** test: query_items_history
@patch('tiferet_monday.repos.core.requests.post')
def test_board_query_items_history(mock_post):
    query = {'from': {'type': 'TABLE', 'id': '1'}, 'at_timestamps': ['2026-12-01']}
    payload = {'results': [], 'after': None, 'earliest_available': None, 'range_limit_reason': None}
    mock_post.return_value = _mock_response({'items_history': payload})
    repo = BoardV2Repository('test_key')
    assert repo.query_items_history(query) == payload
    sent = mock_post.call_args.kwargs['json']
    assert 'query ($query: ItemsHistoryQueryInput!) {' in sent['query']
    assert 'items_history (query: $query) {' in sent['query']
    assert '... on ItemsHistoryFunctionResult {' in sent['query']
    assert '... on ItemsHistoryColumnResult {' in sent['query']
    for field in ('item_id', 'timestamp', 'after', 'earliest_available', 'range_limit_reason'):
        assert field in sent['query']
    assert sent['variables'] == {'query': query}


# ** test: aggregate_history
@patch('tiferet_monday.repos.core.requests.post')
def test_board_aggregate_history(mock_post):
    query = {'from': {'type': 'TABLE', 'id': '1'}, 'at_timestamps': ['2026-12-01'], 'select': [{'type': 'FUNCTION', 'function': {'function': 'COUNT_ITEMS'}, 'as': 'count'}]}
    payload = {'results': [], 'source_boards': [], 'earliest_available': None, 'range_limit_reason': None}
    mock_post.return_value = _mock_response({'aggregate_history': payload})
    repo = BoardV2Repository('test_key')
    assert repo.aggregate_history(query) == payload
    sent = mock_post.call_args.kwargs['json']
    assert 'query ($query: AggregateHistoryQueryInput!) {' in sent['query']
    assert 'aggregate_history (query: $query) {' in sent['query']
    assert '... on AggregateHistoryBasicAggregationResult {' in sent['query']
    assert '... on AggregateHistoryGroupByResult {' in sent['query']
    for field in ('value_string', 'value_int', 'value_float', 'value_boolean', 'source_boards', 'board_id', 'earliest_available', 'range_limit_reason'):
        assert field in sent['query']
    assert sent['variables'] == {'query': query}


# ** test: analytics_null
@patch('tiferet_monday.repos.core.requests.post')
def test_board_analytics_null(mock_post):
    repo = BoardV2Repository('test_key')
    mock_post.return_value = _mock_response({'aggregate': None})
    assert repo.aggregate(AGG_QUERY) is None
    mock_post.return_value = _mock_response({'items_history': None})
    assert repo.query_items_history({}) is None
    mock_post.return_value = _mock_response({'aggregate_history': None})
    assert repo.aggregate_history({}) is None


# ** test: user queries select 2026-10 photo_url, kind, and status
@patch('tiferet_monday.repos.core.requests.post')
def test_user_queries_select_2026_10_fields(mock_post):
    mock_post.return_value = _mock_response({'users': [{'id': '1', 'name': 'Alice'}]})
    repo = UserV2Repository('test_key')
    repo.get_users(limit=10)
    users_query = mock_post.call_args.kwargs['json']['query']
    mock_post.return_value = _mock_response({'me': {'id': '1', 'name': 'Me'}})
    repo.get_me()
    me_query = mock_post.call_args.kwargs['json']['query']
    for query in (users_query, me_query):
        assert 'photo_url {' in query
        for field in ('original', 'small', 'thumb', 'thumb_small', 'tiny', 'kind', 'status'):
            assert field in query
        for removed in ('photo_original', 'photo_thumb', 'is_guest', 'is_admin', 'is_view_only', 'is_pending', 'enabled'):
            assert removed not in query


# *** tests: generic column update and column type schema

UPDATED_COLUMN_FIELDS = {
    'id': 'status',
    'title': 'State',
    'type': 'status',
    'description': 'State',
    'settings_str': '{}',
    'settings': {},
    'revision': 'rev-2',
}


# ** test: query_columns selects revision and settings
@patch('tiferet_monday.repos.core.requests.post')
def test_board_query_columns_selects_revision_and_settings(mock_post):
    mock_post.return_value = _mock_response({'boards': [{'columns': [UPDATED_COLUMN_FIELDS]}]})
    repo = BoardV2Repository('test_key')
    result = repo.query_columns(board_id='1')
    assert result[0]['revision'] == 'rev-2'
    query = mock_post.call_args.kwargs['json']['query']
    assert 'revision' in query
    assert 'settings' in query
    assert 'settings_str' in query


# ** test: add_column capabilities and column id
@patch('tiferet_monday.repos.core.requests.post')
def test_board_add_column_capabilities_and_column_id(mock_post):
    mock_post.return_value = _mock_response({'create_column': UPDATED_COLUMN_FIELDS})
    repo = BoardV2Repository('test_key')
    repo.add_column(
        board_id='1',
        title='Status',
        column_type='status',
        capabilities={'calculated': {'function': 'count'}},
        column_id='custom_status',
    )
    payload = mock_post.call_args.kwargs['json']
    assert '$capabilities: ColumnCapabilitiesInput' in payload['query']
    assert 'capabilities: $capabilities' in payload['query']
    assert 'id: $id' in payload['query']
    assert payload['variables']['capabilities'] == {'calculated': {'function': 'count'}}
    assert payload['variables']['id'] == 'custom_status'


# ** test: update_column
@patch('tiferet_monday.repos.core.requests.post')
def test_board_update_column(mock_post):
    mock_post.return_value = _mock_response({'update_column': UPDATED_COLUMN_FIELDS})
    repo = BoardV2Repository('test_key')
    result = repo.update_column(
        board_id='1',
        column_id='status',
        column_type='status',
        revision='rev-1',
        title='State',
        description='Updated',
        width=140,
        capabilities={'calculated': {'function': 'count'}},
        settings={'labels': []},
    )
    assert result['revision'] == 'rev-2'
    payload = mock_post.call_args.kwargs['json']
    assert 'update_column (' in payload['query']
    assert '$revision: String!' in payload['query']
    assert '$columnType: ColumnType!' in payload['query']
    assert '$settings: JSON' in payload['query']
    assert payload['variables'] == {
        'boardId': 1,
        'id': 'status',
        'columnType': 'status',
        'revision': 'rev-1',
        'title': 'State',
        'description': 'Updated',
        'width': 140,
        'capabilities': {'calculated': {'function': 'count'}},
        'settings': '{"labels": []}',
    }


# ** test: update_column omits optional arguments
@patch('tiferet_monday.repos.core.requests.post')
def test_board_update_column_omits_optional_arguments(mock_post):
    mock_post.return_value = _mock_response({'update_column': UPDATED_COLUMN_FIELDS})
    repo = BoardV2Repository('test_key')
    repo.update_column(board_id='1', column_id='status', column_type='status', revision='rev-1')
    payload = mock_post.call_args.kwargs['json']
    assert payload['variables'] == {
        'boardId': 1,
        'id': 'status',
        'columnType': 'status',
        'revision': 'rev-1',
    }


# ** test: get_column_type_schema
@patch('tiferet_monday.repos.core.requests.post')
def test_board_get_column_type_schema(mock_post):
    mock_post.return_value = _mock_response({'get_column_type_schema': {'schema': {'type': 'object'}}})
    repo = BoardV2Repository('test_key')
    result = repo.get_column_type_schema('status')
    assert result == {'schema': {'type': 'object'}}
    payload = mock_post.call_args.kwargs['json']
    assert 'get_column_type_schema (type: $type)' in payload['query']
    assert '$type: ColumnType!' in payload['query']
    assert payload['variables'] == {'type': 'status'}


# ** test: get_column_type_schema parses encoded JSON
@patch('tiferet_monday.repos.core.requests.post')
def test_board_get_column_type_schema_parses_encoded_json(mock_post):
    mock_post.return_value = _mock_response({'get_column_type_schema': '{"schema": {"type": "object"}}'})
    repo = BoardV2Repository('test_key')
    assert repo.get_column_type_schema('dropdown') == {'schema': {'type': 'object'}}


# *** tests: typed status and dropdown column mutations

STATUS_COLUMN_FIELDS = {
    'id': 'status',
    'title': 'Status',
    'type': 'status',
    'description': None,
    'settings_str': '{}',
    'settings': {},
    'revision': 'rev-1',
}

DROPDOWN_COLUMN_FIELDS = {
    'id': 'dropdown',
    'title': 'Dropdown',
    'type': 'dropdown',
    'description': None,
    'settings_str': '{}',
    'settings': {},
    'revision': 'rev-1',
}


# ** test: create_status_column
@patch('tiferet_monday.repos.core.requests.post')
def test_board_create_status_column(mock_post):
    mock_post.return_value = _mock_response({'create_status_column': STATUS_COLUMN_FIELDS})
    repo = BoardV2Repository('test_key')
    defaults = {'labels': [{'label': 'Done', 'color': 'done_green', 'index': 0}]}
    result = repo.create_status_column(
        board_id='1',
        title='Status',
        column_id='status',
        description='State',
        after_column_id='name',
        capabilities={'calculated': {'function': 'count'}},
        defaults=defaults,
    )
    assert result['id'] == 'status'
    payload = mock_post.call_args.kwargs['json']
    assert 'create_status_column (' in payload['query']
    assert '$capabilities: StatusColumnCapabilitiesInput' in payload['query']
    assert '$defaults: CreateStatusColumnSettingsInput' in payload['query']
    assert 'revision' in payload['query']
    assert payload['variables'] == {
        'boardId': 1,
        'title': 'Status',
        'id': 'status',
        'description': 'State',
        'afterColumnId': 'name',
        'capabilities': {'calculated': {'function': 'count'}},
        'defaults': defaults,
    }


# ** test: create_status_column omits optional arguments
@patch('tiferet_monday.repos.core.requests.post')
def test_board_create_status_column_omits_optional_arguments(mock_post):
    mock_post.return_value = _mock_response({'create_status_column': STATUS_COLUMN_FIELDS})
    repo = BoardV2Repository('test_key')
    repo.create_status_column(board_id='1', title='Status')
    assert mock_post.call_args.kwargs['json']['variables'] == {'boardId': 1, 'title': 'Status'}


# ** test: update_status_column
@patch('tiferet_monday.repos.core.requests.post')
def test_board_update_status_column(mock_post):
    mock_post.return_value = _mock_response({'update_status_column': STATUS_COLUMN_FIELDS})
    repo = BoardV2Repository('test_key')
    settings = {'labels': [{'id': 1, 'label': 'Done', 'color': 'done_green', 'index': 1}]}
    repo.update_status_column(
        board_id='1',
        column_id='status',
        revision='rev-1',
        title='State',
        width=120,
        settings=settings,
    )
    payload = mock_post.call_args.kwargs['json']
    assert 'update_status_column (' in payload['query']
    assert '$settings: UpdateStatusColumnSettingsInput' in payload['query']
    assert '$revision: String!' in payload['query']
    assert payload['variables'] == {
        'boardId': 1,
        'id': 'status',
        'revision': 'rev-1',
        'title': 'State',
        'width': 120,
        'settings': settings,
    }


# ** test: create_dropdown_column
@patch('tiferet_monday.repos.core.requests.post')
def test_board_create_dropdown_column(mock_post):
    mock_post.return_value = _mock_response({'create_dropdown_column': DROPDOWN_COLUMN_FIELDS})
    repo = BoardV2Repository('test_key')
    defaults = {'labels': [{'label': 'Python'}], 'limit_select': True, 'label_limit_count': 1}
    result = repo.create_dropdown_column(
        board_id='1',
        title='Dropdown',
        column_id='dropdown',
        defaults=defaults,
    )
    assert result['type'] == 'dropdown'
    payload = mock_post.call_args.kwargs['json']
    assert 'create_dropdown_column (' in payload['query']
    assert '$defaults: CreateDropdownColumnSettingsInput' in payload['query']
    assert payload['variables'] == {
        'boardId': 1,
        'title': 'Dropdown',
        'id': 'dropdown',
        'defaults': defaults,
    }


# ** test: update_dropdown_column
@patch('tiferet_monday.repos.core.requests.post')
def test_board_update_dropdown_column(mock_post):
    mock_post.return_value = _mock_response({'update_dropdown_column': DROPDOWN_COLUMN_FIELDS})
    repo = BoardV2Repository('test_key')
    settings = {'labels': [{'id': 1, 'label': 'Python'}]}
    repo.update_dropdown_column(
        board_id='1',
        column_id='dropdown',
        revision='rev-1',
        description='Languages',
        settings=settings,
    )
    payload = mock_post.call_args.kwargs['json']
    assert 'update_dropdown_column (' in payload['query']
    assert '$settings: UpdateDropdownColumnSettingsInput' in payload['query']
    assert payload['variables'] == {
        'boardId': 1,
        'id': 'dropdown',
        'revision': 'rev-1',
        'description': 'Languages',
        'settings': settings,
    }


# *** tests: required column mutations

# ** test: add_required_column
@patch('tiferet_monday.repos.core.requests.post')
def test_board_add_required_column(mock_post):
    mock_post.return_value = _mock_response({'add_required_column': {'required_column_ids': ['status']}})
    repo = BoardV2Repository('test_key')
    result = repo.add_required_column(board_id='1', column_id='status', entity_type='board')
    assert result['required_column_ids'] == ['status']
    payload = mock_post.call_args.kwargs['json']
    assert 'add_required_column (id: $id, column_id: $columnId, type: $type)' in payload['query']
    assert '$type: ValidationsEntityType' in payload['query']
    assert 'required_column_ids' in payload['query']
    assert payload['variables'] == {'id': 1, 'columnId': 'status', 'type': 'board'}


# ** test: remove_required_column omits entity type
@patch('tiferet_monday.repos.core.requests.post')
def test_board_remove_required_column_omits_entity_type(mock_post):
    mock_post.return_value = _mock_response({'remove_required_column': {'required_column_ids': []}})
    repo = BoardV2Repository('test_key')
    result = repo.remove_required_column(board_id='1', column_id='status')
    assert result['required_column_ids'] == []
    payload = mock_post.call_args.kwargs['json']
    assert 'remove_required_column (id: $id, column_id: $columnId, type: $type)' in payload['query']
    assert payload['variables'] == {'id': 1, 'columnId': 'status'}

# *** tests: board dependency queries

# ** test: board_dependencies repo
@patch('tiferet_monday.repos.core.requests.post')
def test_board_get_board_dependencies(mock_post):
    mock_post.return_value = _mock_response({'board_dependencies': {'items': [{'item_id': '10', 'predecessors': [{'source_item_id': '9', 'dependency_type': 'FS', 'lag': 0}]}], 'total_count': 1}})
    repo = BoardV2Repository('test_key')
    result = repo.get_board_dependencies(board_id='1', limit=10, page=1, include_items_without_predecessors=True)
    assert result['total_count'] == 1
    payload = mock_post.call_args.kwargs['json']
    assert 'board_dependencies (board_id: $boardId, limit: $limit, page: $page, include_items_without_predecessors: $includeItemsWithoutPredecessors)' in payload['query']
    assert 'predecessors {' in payload['query']
    assert payload['variables'] == {'boardId': '1', 'limit': 10, 'page': 1, 'includeItemsWithoutPredecessors': True}


# ** test: board_dependencies repo omits optional args
@patch('tiferet_monday.repos.core.requests.post')
def test_board_get_board_dependencies_omits_optional(mock_post):
    mock_post.return_value = _mock_response({'board_dependencies': None})
    repo = BoardV2Repository('test_key')
    assert repo.get_board_dependencies(board_id='1') is None
    payload = mock_post.call_args.kwargs['json']
    assert payload['variables'] == {'boardId': '1'}


# ** test: dependency_column_config repo
@patch('tiferet_monday.repos.core.requests.post')
def test_board_get_dependency_column_config(mock_post):
    mock_post.return_value = _mock_response({'dependency_column_config': {'board_id': '1', 'dependency_columns': [{'id': '5', 'config_type': 'dependency'}]}})
    repo = BoardV2Repository('test_key')
    result = repo.get_dependency_column_config(board_id='1', account_id='2', user_id='3')
    assert result['dependency_columns'][0]['id'] == '5'
    payload = mock_post.call_args.kwargs['json']
    assert 'dependency_column_config (board_id: $boardId, account_id: $accountId, user_id: $userId)' in payload['query']
    assert 'config_type' in payload['query']
    assert payload['variables'] == {'boardId': '1', 'accountId': '2', 'userId': '3'}

# *** tests: board automation queries and delete mutation

# ** test: board_automations repo
@patch('tiferet_monday.repos.core.requests.post')
def test_board_get_board_automations(mock_post):
    mock_post.return_value = _mock_response({'board_automations': {'cursor': 'next', 'items': [{'id': '7', 'title': 'Notify'}], 'legacy_automations': []}})
    repo = BoardV2Repository('test_key')
    result = repo.get_board_automations(ids=['7'], board_ids=['1'], limit=10, cursor='abc')
    assert result['cursor'] == 'next'
    payload = mock_post.call_args.kwargs['json']
    assert 'board_automations (ids: $ids, board_ids: $boardIds, limit: $limit, cursor: $cursor)' in payload['query']
    assert 'legacy_automations' in payload['query']
    assert 'workflow_blocks' in payload['query']
    assert payload['variables'] == {'ids': ['7'], 'boardIds': ['1'], 'limit': 10, 'cursor': 'abc'}


# ** test: board_automations repo omits optional args
@patch('tiferet_monday.repos.core.requests.post')
def test_board_get_board_automations_omits_optional(mock_post):
    mock_post.return_value = _mock_response({'board_automations': None})
    repo = BoardV2Repository('test_key')
    assert repo.get_board_automations() == {}
    payload = mock_post.call_args.kwargs['json']
    assert payload['variables'] == {}


# ** test: delete_board_automation repo
@patch('tiferet_monday.repos.core.requests.post')
def test_board_delete_board_automation(mock_post):
    mock_post.return_value = _mock_response({'delete_board_automation': {'is_success': True}})
    repo = BoardV2Repository('test_key')
    result = repo.delete_board_automation(automation_id='7', board_id='1')
    assert result['is_success'] is True
    payload = mock_post.call_args.kwargs['json']
    assert 'delete_board_automation (id: $id, board_id: $boardId)' in payload['query']
    assert payload['variables'] == {'id': '7', 'boardId': '1'}

# *** tests: board export and async job status

# ** test: create_board_export repo
@patch('tiferet_monday.repos.core.requests.post')
def test_board_create_board_export(mock_post):
    mock_post.return_value = _mock_response({'create_board_export': {'__typename': 'ExportAsyncJob', 'job_id': 'job-1'}})
    repo = BoardV2Repository('test_key')
    options = {'include_subitems': True, 'header_row': 'TITLE'}
    result = repo.create_board_export(board_id='1', export_options=options, time_zone='America/Phoenix')
    assert result['job_id'] == 'job-1'
    payload = mock_post.call_args.kwargs['json']
    assert 'create_board_export (board_id: $boardId, export_options: $exportOptions, time_zone: $timeZone)' in payload['query']
    assert '$exportOptions: CreateBoardExportOptionsInput' in payload['query']
    assert '... on ExportFile {' in payload['query']
    assert '... on ExportAsyncJob {' in payload['query']
    assert payload['variables'] == {'boardId': '1', 'exportOptions': options, 'timeZone': 'America/Phoenix'}


# ** test: create_board_export repo omits optional args
@patch('tiferet_monday.repos.core.requests.post')
def test_board_create_board_export_omits_optional(mock_post):
    mock_post.return_value = _mock_response({'create_board_export': None})
    repo = BoardV2Repository('test_key')
    assert repo.create_board_export(board_id='1') is None
    payload = mock_post.call_args.kwargs['json']
    assert payload['variables'] == {'boardId': '1'}


# ** test: export_job_status repo
@patch('tiferet_monday.repos.core.requests.post')
def test_board_get_export_job_status(mock_post):
    mock_post.return_value = _mock_response({'export_job_status': {'status': 'COMPLETED', 'download_url': 'https://example.test/file.csv'}})
    repo = BoardV2Repository('test_key')
    result = repo.get_export_job_status(job_id='job-1')
    assert result['status'] == 'COMPLETED'
    payload = mock_post.call_args.kwargs['json']
    assert 'export_job_status (job_id: $jobId)' in payload['query']
    assert 'failure_reason' in payload['query']
    assert payload['variables'] == {'jobId': 'job-1'}


# ** test: job_status repo
@patch('tiferet_monday.repos.core.requests.post')
def test_meta_get_job_status(mock_post):
    from tiferet_monday.repos.meta import MetaV2Repository
    mock_post.return_value = _mock_response({'job_status': {'id': 'job-1', 'status': 'RUNNING'}})
    repo = MetaV2Repository('test_key')
    result = repo.get_job_status(job_id='job-1')
    assert result['status'] == 'RUNNING'
    payload = mock_post.call_args.kwargs['json']
    assert 'job_status (job_id: $jobId)' in payload['query']
    assert 'succeeded' in payload['query']
    assert payload['variables'] == {'jobId': 'job-1'}
