"""Tiferet Monday Domain Object Tests"""

# *** imports

# ** infra
import pytest
from pydantic import ValidationError

# ** app
from tiferet_monday.domain.board import Board, Column, Group
from tiferet_monday.domain.item import Item, ItemPage, Update, Reply
from tiferet_monday.domain.user import User, Team, Account
from tiferet_monday.domain.workspace import Workspace
from tiferet_monday.domain.tag import Tag
from tiferet_monday.domain.webhook import Webhook


# *** tests

# ** test: board
def test_board():
    board = Board.model_validate({'id': '1', 'name': 'My Board', 'board_kind': 'public', 'state': 'active'})
    assert board.id == '1'
    assert board.name == 'My Board'
    assert board.board_kind == 'public'


# ** test: column
def test_column():
    col = Column.model_validate({'id': 'status', 'name': 'Status', 'type': 'status'})
    assert col.id == 'status'
    assert col.type == 'status'


# ** test: group
def test_group():
    grp = Group.model_validate({'id': 'new_group', 'name': 'New Group', 'color': '#FF0000'})
    assert grp.id == 'new_group'
    assert grp.color == '#FF0000'


# ** test: item
def test_item():
    item = Item.model_validate({'id': '100', 'name': 'Task 1', 'board_id': '1', 'state': 'active'})
    assert item.id == '100'
    assert item.board_id == '1'


# ** test: update
def test_update():
    update = Update.model_validate({'id': '200', 'body': '<p>Hello</p>', 'text_body': 'Hello', 'replies': []})
    assert update.id == '200'
    assert update.text_body == 'Hello'


# ** test: reply
def test_reply():
    reply = Reply.model_validate({'id': '300', 'body': 'Thanks!'})
    assert reply.id == '300'


# ** test: update_with_replies
def test_update_with_replies():
    update = Update.model_validate({
        'id': '200', 'body': 'Comment',
        'replies': [{'id': '301', 'body': 'Reply 1'}, {'id': '302', 'body': 'Reply 2'}]
    })
    assert len(update.replies) == 2
    assert update.replies[0].id == '301'


# ** test: user
def test_user():
    user = User.model_validate({'id': '10', 'name': 'Alice', 'email': 'alice@example.com', 'is_admin': True})
    assert user.name == 'Alice'
    assert user.is_admin is True


# ** test: team
def test_team():
    team = Team.model_validate({'id': '20', 'name': 'Engineering'})
    assert team.name == 'Engineering'


# ** test: account
def test_account():
    acct = Account.model_validate({'id': '30', 'name': 'Acme Corp', 'slug': 'acme', 'tier': 'enterprise'})
    assert acct.slug == 'acme'
    assert acct.tier == 'enterprise'


# ** test: workspace
def test_workspace():
    ws = Workspace.model_validate({'id': '40', 'name': 'Marketing', 'kind': 'open'})
    assert ws.kind == 'open'


# ** test: tag
def test_tag():
    tag = Tag.model_validate({'id': '50', 'name': 'urgent', 'color': '#FF0000'})
    assert tag.name == 'urgent'


# ** test: webhook
def test_webhook():
    wh = Webhook.model_validate({'id': '60', 'board_id': '1', 'event': 'change_column_value'})
    assert wh.event == 'change_column_value'


# ** test: domain_objects_forbid_extra_fields
def test_domain_objects_forbid_extra_fields():
    '''Domain objects reject undeclared fields; raw API payloads go through the mappers.'''
    with pytest.raises(ValidationError) as exc_info:
        Board.model_validate({'id': '1', 'name': 'B', 'unknown_field': 'xyz'})
    assert exc_info.value.errors()[0]['type'] == 'extra_forbidden'


# ** test: column_accepts_api_title
def test_column_accepts_api_title():
    '''Monday returns column titles as `title`; the domain maps that to `name`.'''
    col = Column.model_validate({'id': 'status', 'title': 'Status', 'type': 'status'})
    assert col.name == 'Status'


# ** test: group_accepts_api_title
def test_group_accepts_api_title():
    '''Monday returns group titles as `title`; the domain maps that to `name`.'''
    grp = Group.model_validate({'id': 'topics', 'title': 'Active'})
    assert grp.name == 'Active'


# ** test: item_page
def test_item_page():
    page = ItemPage(items=[Item(id='100', name='Task 1')], cursor='abc')
    assert page.items[0].id == '100'
    assert page.cursor == 'abc'
    assert page.has_more is True


# ** test: item_page_defaults
def test_item_page_defaults():
    page = ItemPage()
    assert page.items == []
    assert page.cursor is None
    assert page.has_more is False


# ** test: asset
def test_asset():
    from tiferet_monday.domain import Asset
    asset = Asset.model_validate({
        'id': '900',
        'name': 'report.txt',
        'url': 'https://files.example/report.txt',
        'public_url': 'https://files.example/public/report.txt',
        'url_thumbnail': 'https://files.example/thumb/report.txt',
        'file_extension': '.txt',
        'file_size': 128,
        'created_at': '2026-10-01T00:00:00Z',
        'original_geometry': '100x100',
        'uploaded_by': {'id': '10', 'name': 'Alice'},
    })
    assert asset.id == '900'
    assert asset.name == 'report.txt'
    assert asset.file_size == 128
    assert asset.file_extension == '.txt'
    assert isinstance(asset.uploaded_by, User)
    assert asset.uploaded_by.name == 'Alice'


# ** test: asset_optional_fields
def test_asset_optional_fields_default_to_none():
    from tiferet_monday.domain import Asset
    asset = Asset.model_validate({'id': 901, 'name': 'notes.md'})
    assert asset.id == '901'
    assert asset.url is None
    assert asset.public_url is None
    assert asset.url_thumbnail is None
    assert asset.uploaded_by is None


# ** test: file_input
def test_file_input_serializes_monday_field_names():
    from tiferet_monday.domain import FileInput
    entry = FileInput.model_validate({'name': 'Doc', 'fileType': 'doc', 'objectId': 555})
    assert entry.file_type == 'doc'
    assert entry.object_id == '555'
    assert entry.to_api() == {'name': 'Doc', 'fileType': 'doc', 'objectId': '555'}


# ** test: bulk_item_operation_result
def test_bulk_item_operation_result():
    from tiferet_monday.domain import BulkItemOperationResult
    result = BulkItemOperationResult.model_validate({'job_id': 12345})
    assert result.job_id == '12345'
    assert BulkItemOperationResult().job_id is None


# *** tests: doc domain

# ** test: document
def test_document():
    from tiferet_monday.domain import Document, DocumentBlock
    from tiferet_monday.domain.workspace import Workspace
    doc = Document.model_validate({
        'id': 123,
        'object_id': 456,
        'name': 'Spec',
        'doc_kind': 'public',
        'workspace_id': 7,
        'doc_folder_id': None,
        'url': 'https://example.monday.com/docs/456',
        'relative_url': '/docs/456',
        'settings': {'key': 'value'},
        'created_at': '2026-10-01T00:00:00Z',
        'updated_at': '2026-10-02T00:00:00Z',
        'created_by': {'id': '10', 'name': 'Alice'},
        'workspace': {'id': '7', 'name': 'Main'},
        'blocks': [{'id': 'b1', 'type': 'normal text', 'content': {'deltaFormat': []}, 'position': 1.5}],
    })
    assert doc.id == '123'
    assert doc.object_id == '456'
    assert doc.workspace_id == '7'
    assert isinstance(doc.created_by, User)
    assert isinstance(doc.workspace, Workspace)
    assert isinstance(doc.blocks[0], DocumentBlock)
    assert doc.blocks[0].position == 1.5


# ** test: document_optional_fields
def test_document_optional_fields_default_to_none():
    from tiferet_monday.domain import Document
    doc = Document.model_validate({'id': '1', 'name': 'Untitled'})
    assert doc.object_id is None
    assert doc.doc_kind is None
    assert doc.workspace is None
    assert doc.blocks is None
    assert doc.settings is None


# ** test: document_block
def test_document_block():
    from tiferet_monday.domain import DocumentBlock
    block = DocumentBlock.model_validate({
        'id': 'b1',
        'doc_id': 123,
        'parent_block_id': 'p1',
        'type': 'normal text',
        'content': '{"deltaFormat": []}',
        'position': 2,
        'created_by': {'id': '10', 'name': 'Alice'},
    })
    assert block.doc_id == '123'
    assert block.parent_block_id == 'p1'
    assert block.created_by.name == 'Alice'
    minimal = DocumentBlock.model_validate({'id': 'b2'})
    assert minimal.content is None
    assert minimal.created_by is None


# *** tests: doc markdown and html result domain

# ** test: export_markdown_result
def test_export_markdown_result():
    from tiferet_monday.domain import ExportMarkdownResult
    result = ExportMarkdownResult.model_validate({'success': True, 'markdown': '# Title', 'error': None})
    assert result.success is True
    assert result.markdown == '# Title'
    failed = ExportMarkdownResult.model_validate({'success': False, 'error': 'Doc not found'})
    assert failed.markdown is None
    assert failed.error == 'Doc not found'


# ** test: doc_blocks_from_markdown_result
def test_doc_blocks_from_markdown_result():
    from tiferet_monday.domain import DocBlocksFromMarkdownResult
    result = DocBlocksFromMarkdownResult.model_validate({'success': True, 'block_ids': ['b1', 'b2']})
    assert result.block_ids == ['b1', 'b2']
    assert result.error is None


# ** test: import_doc_from_html_result
def test_import_doc_from_html_result():
    from tiferet_monday.domain import ImportDocFromHtmlResult
    result = ImportDocFromHtmlResult.model_validate({'success': True, 'doc_id': 123})
    assert result.doc_id == '123'
    assert result.error is None


# ** test: update_metadata_defaults
def test_update_metadata_defaults():
    update = Update.model_validate({'id': '200', 'body': 'Hello'})
    assert update.created_at is None
    assert update.updated_at is None
    assert update.edited_at is None
    assert update.pinned_to_top == []
    assert update.likes == []


# ** test: update_metadata_fields
def test_update_metadata_fields():
    from tiferet_monday.domain.item import Like, UpdatePin
    update = Update.model_validate({
        'id': 200,
        'body': 'Hello',
        'created_at': '2026-01-02T03:04:05Z',
        'updated_at': '2026-01-03T03:04:05Z',
        'edited_at': '2026-01-03T03:04:05Z',
        'pinned_to_top': [{'item_id': 100}],
        'likes': [{'id': 9, 'creator_id': 10, 'reaction_type': 'Like', 'created_at': '2026-01-02T03:04:05Z'}],
    })
    assert update.id == '200'
    assert update.created_at == '2026-01-02T03:04:05Z'
    assert update.updated_at == '2026-01-03T03:04:05Z'
    assert update.edited_at == '2026-01-03T03:04:05Z'
    assert isinstance(update.pinned_to_top[0], UpdatePin)
    assert update.pinned_to_top[0].item_id == '100'
    assert isinstance(update.likes[0], Like)
    assert update.likes[0].id == '9'
    assert update.likes[0].reaction_type == 'Like'


# *** tests: workspace default flag

# ** test: workspace_is_default_workspace
def test_workspace_is_default_workspace():
    ws = Workspace.model_validate({'id': 40, 'name': 'Marketing', 'is_default_workspace': True})
    assert ws.id == '40'
    assert ws.is_default_workspace is True
    assert Workspace.model_validate({'id': '40', 'name': 'Marketing'}).is_default_workspace is None


# *** tests: folder domain

# ** test: folder
def test_folder():
    from tiferet_monday.domain import Folder
    from tiferet_monday.domain.board import Board
    folder = Folder.model_validate({
        'id': 100,
        'name': 'Specs',
        'color': 'BRIGHT_BLUE',
        'custom_icon': 'WORK',
        'font_weight': 'FONT_WEIGHT_BOLD',
        'created_at': '2026-01-01',
        'owner_id': 5,
        'workspace': {'id': 10234662, 'name': 'Projects'},
        'parent': {'id': 99, 'name': 'Parent'},
        'sub_folders': [{'id': 101, 'name': 'Child'}],
        'children': [{'id': 18443820909, 'name': 'Project Board'}],
    })
    assert folder.id == '100'
    assert folder.owner_id == '5'
    assert folder.color == 'BRIGHT_BLUE'
    assert isinstance(folder.workspace, Workspace)
    assert folder.workspace.id == '10234662'
    assert isinstance(folder.parent, Folder)
    assert folder.parent.name == 'Parent'
    assert isinstance(folder.sub_folders[0], Folder)
    assert isinstance(folder.children[0], Board)
    assert folder.workspace_id is None
    assert folder.parent_folder_id is None


# ** test: folder_defaults
def test_folder_defaults():
    from tiferet_monday.domain import Folder
    folder = Folder.model_validate({'id': '1', 'name': 'Empty', 'workspace_id': '7', 'parent_folder_id': '2'})
    assert folder.sub_folders == []
    assert folder.children == []
    assert folder.parent is None
    assert folder.workspace is None
    assert folder.workspace_id == '7'
    assert folder.parent_folder_id == '2'


# ** test: complexity
def test_complexity():
    from tiferet_monday.domain import Complexity
    complexity = Complexity.model_validate({'before': 10000000, 'after': 9999900, 'query': 100, 'reset_in_x_seconds': 60})
    assert complexity.before == 10000000
    assert complexity.after == 9999900
    assert complexity.query == 100
    assert complexity.reset_in_x_seconds == 60


# ** test: complexity_defaults
def test_complexity_defaults():
    from tiferet_monday.domain import Complexity
    complexity = Complexity.model_validate({})
    assert complexity.before is None
    assert complexity.after is None
    assert complexity.query is None
    assert complexity.reset_in_x_seconds is None


# ** test: api_version
def test_api_version():
    from tiferet_monday.domain import ApiVersion
    version = ApiVersion.model_validate({'value': '2026-10', 'display_name': '2026-10', 'kind': 'current'})
    assert version.value == '2026-10'
    assert version.display_name == '2026-10'
    assert version.kind == 'current'


# ** test: api_version_defaults
def test_api_version_defaults():
    from tiferet_monday.domain import ApiVersion
    version = ApiVersion.model_validate({})
    assert version.value is None
    assert version.display_name is None
    assert version.kind is None


# ** test: account_enriched
def test_account_enriched():
    from tiferet_monday.domain import AccountPlan, AccountProduct
    acct = Account.model_validate({
        'id': '30',
        'name': 'Acme Corp',
        'slug': 'acme',
        'active_members_count': 3,
        'created_at': '2024-01-02',
        'first_day_of_the_week': 'sunday',
        'sign_up_product_kind': 'core',
        'is_during_trial': False,
        'is_trial_expired': True,
        'plan': {'max_users': 5, 'period': 'monthly', 'tier': 'pro', 'version': 2},
        'products': [{'id': 9, 'kind': 'core', 'tier': 'pro', 'default_workspace_id': 10234662}],
    })
    assert acct.active_members_count == 3
    assert acct.created_at == '2024-01-02'
    assert acct.first_day_of_the_week == 'sunday'
    assert acct.sign_up_product_kind == 'core'
    assert acct.is_during_trial is False
    assert acct.is_trial_expired is True
    assert isinstance(acct.plan, AccountPlan)
    assert acct.plan.max_users == 5
    assert acct.plan.version == 2
    assert isinstance(acct.products[0], AccountProduct)
    assert acct.products[0].id == '9'
    assert acct.products[0].default_workspace_id == '10234662'


# ** test: account_enriched_defaults
def test_account_enriched_defaults():
    acct = Account.model_validate({'id': '30', 'name': 'Acme Corp', 'slug': 'acme', 'tier': 'enterprise'})
    assert acct.slug == 'acme'
    assert acct.active_members_count is None
    assert acct.created_at is None
    assert acct.first_day_of_the_week is None
    assert acct.sign_up_product_kind is None
    assert acct.is_during_trial is None
    assert acct.is_trial_expired is None
    assert acct.plan is None
    assert acct.products is None


# *** tests: search domain

# ** test: search_indexed_models
def test_search_indexed_models():
    from tiferet_monday.domain import (
        SearchIndexedItem, SearchIndexedBoard, SearchIndexedDoc, SearchDocHighlights,
        SearchIndexedUpdate, SearchIndexedUser, SearchIndexedWorkspace,
    )
    item = SearchIndexedItem.model_validate({'id': 1, 'name': 'Task', 'url': 'https://x/1', 'board_id': 2, 'workspace_id': 3})
    assert item.id == '1' and item.board_id == '2' and item.workspace_id == '3'
    board = SearchIndexedBoard.model_validate({'id': 2, 'name': 'Board', 'url': 'https://x/b', 'creator_id': 9})
    assert board.creator_id == '9' and board.description is None
    doc = SearchIndexedDoc.model_validate({'id': 3, 'name': 'Doc', 'highlights': {'name': ['<em>Doc</em>'], 'content': None}})
    assert isinstance(doc.highlights, SearchDocHighlights)
    assert doc.highlights.name == ['<em>Doc</em>']
    upd = SearchIndexedUpdate.model_validate({'id': 4, 'body': '<p>hi</p>', 'creator_id': 9, 'item_id': 1, 'board_id': 2, 'created_at': 'a', 'updated_at': 'b'})
    assert upd.item_id == '1' and upd.creator_id == '9'
    user = SearchIndexedUser.model_validate({'id': 9, 'name': 'Ann', 'email': 'ann@example.com'})
    assert user.email == 'ann@example.com'
    ws = SearchIndexedWorkspace.model_validate({'id': 3, 'name': 'Main', 'kind': 'open', 'state': 'active'})
    assert ws.kind == 'open' and ws.description is None


# ** test: search_results_models
def test_search_results_models():
    from tiferet_monday.domain import (
        SearchItemResults, SearchBoardResults, SearchDocResults,
        SearchUpdateResults, SearchUserResults, SearchWorkspaceResults,
    )
    from tiferet_monday.domain.item import Item, Update
    from tiferet_monday.domain.board import Board
    from tiferet_monday.domain.doc import Document
    from tiferet_monday.domain.user import User
    from tiferet_monday.domain.workspace import Workspace
    items = SearchItemResults.model_validate({'results': [{'id': '1', 'indexed_data': {'id': '1', 'name': 'Task', 'url': 'u'}, 'live_data': {'id': '1', 'name': 'Task', 'board_id': '2'}}]})
    assert isinstance(items.results[0].live_data, Item)
    assert items.results[0].live_data.board_id == '2'
    boards = SearchBoardResults.model_validate({'results': [{'id': '2', 'indexed_data': {'id': '2', 'name': 'Board', 'url': 'u'}, 'live_data': {'id': '2', 'name': 'Board'}}]})
    assert isinstance(boards.results[0].live_data, Board)
    docs = SearchDocResults.model_validate({'results': [{'id': '3', 'indexed_data': {'id': '3', 'name': 'Doc'}, 'live_data': {'id': '3', 'name': 'Doc'}}]})
    assert isinstance(docs.results[0].live_data, Document)
    updates = SearchUpdateResults.model_validate({'results': [{'id': '4', 'indexed_data': {'id': '4', 'body': 'b', 'creator_id': '9', 'item_id': '1', 'board_id': '2', 'created_at': 'a', 'updated_at': 'b'}, 'live_data': {'id': '4', 'body': 'b'}}]})
    assert isinstance(updates.results[0].live_data, Update)
    users = SearchUserResults.model_validate({'results': [{'id': '9', 'indexed_data': {'id': '9', 'name': 'Ann', 'email': 'a@b.c'}, 'live_data': {'id': '9', 'name': 'Ann'}}]})
    assert isinstance(users.results[0].live_data, User)
    wss = SearchWorkspaceResults.model_validate({'results': [{'id': '3', 'indexed_data': {'id': '3', 'name': 'Main', 'kind': 'open', 'state': 'active'}, 'live_data': {'id': '3', 'name': 'Main'}}]})
    assert isinstance(wss.results[0].live_data, Workspace)


# ** test: search_results_defaults
def test_search_results_defaults():
    from tiferet_monday.domain import SearchItemResults, SearchBoardResults, SearchDocResults, SearchUpdateResults, SearchUserResults, SearchWorkspaceResults
    for cls in (SearchItemResults, SearchBoardResults, SearchDocResults, SearchUpdateResults, SearchUserResults, SearchWorkspaceResults):
        assert cls.model_validate({}).results == []
    unresolved = SearchItemResults.model_validate({'results': [{'id': '1', 'indexed_data': {'id': '1', 'name': 'Task', 'url': 'u'}, 'live_data': None}]})
    assert unresolved.results[0].live_data is None


# *** tests: item dependency domain

# ** test: dependency_edge_and_item_dependency
def test_dependency_edge_and_item_dependency():
    from tiferet_monday.domain import DependencyEdge, ItemDependency
    dep = ItemDependency.model_validate({'item_id': 10, 'predecessors': [{'source_item_id': 9, 'dependency_type': 'FS', 'lag': -2}]})
    assert dep.item_id == '10'
    assert isinstance(dep.predecessors[0], DependencyEdge)
    assert dep.predecessors[0].source_item_id == '9'
    assert dep.predecessors[0].dependency_type == 'FS'
    assert dep.predecessors[0].lag == -2


# ** test: item_dependency_defaults
def test_item_dependency_defaults():
    from tiferet_monday.domain import DependencyEdge, ItemDependency
    dep = ItemDependency.model_validate({})
    assert dep.item_id is None
    assert dep.predecessors == []
    edge = DependencyEdge.model_validate({})
    assert edge.source_item_id is None and edge.dependency_type is None and edge.lag is None


# *** tests: analytics domain

# ** test: aggregate_query_result
def test_aggregate_query_result():
    from tiferet_monday.domain import AggregateQueryResult, AggregateResultSet, AggregateResultEntry, AggregateResult
    result = AggregateQueryResult.model_validate({'results': [{'entries': [
        {'alias': 'count', 'value': {'__typename': 'AggregateBasicAggregationResult', 'result': 12}},
        {'alias': 'status', 'value': {'__typename': 'AggregateGroupByResult', 'value': 'Done'}},
    ]}]})
    assert isinstance(result.results[0], AggregateResultSet)
    entry = result.results[0].entries[0]
    assert isinstance(entry, AggregateResultEntry)
    assert isinstance(entry.value, AggregateResult)
    assert entry.alias == 'count' and entry.value.result == 12
    assert entry.value.typename == 'AggregateBasicAggregationResult'
    assert result.results[0].entries[1].value.value == 'Done'


# ** test: items_history_result_set
def test_items_history_result_set():
    from tiferet_monday.domain import ItemsHistoryResultSet, ItemsHistoryItem, ItemsHistoryResultEntry, ItemsHistoryResultValue
    result = ItemsHistoryResultSet.model_validate({
        'results': [{'item_id': 10, 'name': 'Task', 'timestamp': '2026-12-01', 'entries': [{'alias': 'status', 'value': {'__typename': 'ItemsHistoryColumnResult', 'value': {'label': 'Done'}}}]}],
        'after': 'cursor1',
        'earliest_available': '2026-11-01',
        'range_limit_reason': 'PLAN_LIMIT',
    })
    assert isinstance(result.results[0], ItemsHistoryItem)
    assert result.results[0].item_id == '10'
    entry = result.results[0].entries[0]
    assert isinstance(entry, ItemsHistoryResultEntry)
    assert isinstance(entry.value, ItemsHistoryResultValue)
    assert entry.value.value == {'label': 'Done'}
    assert result.after == 'cursor1'
    assert result.earliest_available == '2026-11-01'
    assert result.range_limit_reason == 'PLAN_LIMIT'


# ** test: aggregate_history_result_set
def test_aggregate_history_result_set():
    from tiferet_monday.domain import AggregateHistoryResultSet, AggregateHistoryDateResult, AggregateHistoryResultEntry, AggregateHistoryResultValue, SourceBoardInfo
    result = AggregateHistoryResultSet.model_validate({
        'results': [{'timestamp': '2026-12-01', 'entries': [
            {'alias': 'count', 'value': {'__typename': 'AggregateHistoryBasicAggregationResult', 'result': 4.0}},
            {'alias': 'group', 'value': {'__typename': 'AggregateHistoryGroupByResult', 'value_string': 'A', 'value_int': 2, 'value_float': 2.5, 'value_boolean': True}},
        ]}],
        'source_boards': [{'board_id': 1}],
        'earliest_available': None,
        'range_limit_reason': None,
    })
    assert isinstance(result.results[0], AggregateHistoryDateResult)
    entries = result.results[0].entries
    assert isinstance(entries[0], AggregateHistoryResultEntry)
    assert isinstance(entries[0].value, AggregateHistoryResultValue)
    assert entries[0].value.result == 4.0
    assert entries[1].value.value_string == 'A'
    assert entries[1].value.value_int == 2
    assert entries[1].value.value_float == 2.5
    assert entries[1].value.value_boolean is True
    assert isinstance(result.source_boards[0], SourceBoardInfo)
    assert result.source_boards[0].board_id == '1'


# ** test: analytics_defaults
def test_analytics_defaults():
    from tiferet_monday.domain import AggregateQueryResult, ItemsHistoryResultSet, AggregateHistoryResultSet
    assert AggregateQueryResult.model_validate({}).results == []
    hist = ItemsHistoryResultSet.model_validate({})
    assert hist.results == [] and hist.after is None and hist.range_limit_reason is None
    agg = AggregateHistoryResultSet.model_validate({})
    assert agg.results == [] and agg.source_boards == [] and agg.earliest_available is None


# ** test: user_photo_url_populates_legacy_photo_fields
def test_user_photo_url_populates_legacy_photo_fields():
    from tiferet_monday.domain.user import PhotoUrl
    user = User.model_validate({
        'id': '10',
        'name': 'Alice',
        'email': 'alice@example.com',
        'kind': 'admin',
        'status': 'ACTIVE',
        'photo_url': {
            'original': 'https://example.com/original.png',
            'small': 'https://example.com/small.png',
            'thumb': 'https://example.com/thumb.png',
            'thumb_small': 'https://example.com/thumb_small.png',
            'tiny': 'https://example.com/tiny.png',
        },
    })
    assert isinstance(user.photo_url, PhotoUrl)
    assert user.photo_url.original == 'https://example.com/original.png'
    assert user.photo_url.small == 'https://example.com/small.png'
    assert user.photo_url.thumb == 'https://example.com/thumb.png'
    assert user.photo_url.thumb_small == 'https://example.com/thumb_small.png'
    assert user.photo_url.tiny == 'https://example.com/tiny.png'
    assert user.photo_original == 'https://example.com/original.png'
    assert user.photo_thumb == 'https://example.com/thumb.png'
    assert user.kind == 'admin'
    assert user.status == 'ACTIVE'
    assert user.is_admin is None


# ** test: user_legacy_photo_fields_are_preserved
def test_user_legacy_photo_fields_are_preserved():
    user = User.model_validate({
        'id': '10',
        'name': 'Alice',
        'photo_original': 'https://example.com/legacy-original.png',
        'photo_thumb': 'https://example.com/legacy-thumb.png',
        'is_admin': True,
        'photo_url': {
            'original': 'https://example.com/original.png',
            'thumb': 'https://example.com/thumb.png',
        },
    })
    assert user.photo_original == 'https://example.com/legacy-original.png'
    assert user.photo_thumb == 'https://example.com/legacy-thumb.png'
    assert user.is_admin is True


# ** test: photo_url_exported
def test_photo_url_exported():
    from tiferet_monday.domain import PhotoUrl
    photo = PhotoUrl.model_validate({'original': 'https://example.com/original.png'})
    assert photo.original == 'https://example.com/original.png'
    assert photo.thumb is None


# ** test: column revision and settings
def test_column_revision_and_settings():
    col = Column.model_validate({
        'id': 'status',
        'title': 'Status',
        'type': 'status',
        'settings_str': '{}',
        'settings': {'labels': []},
        'revision': 'rev-1',
    })
    assert col.settings_str == '{}'
    assert col.settings == {'labels': []}
    assert col.revision == 'rev-1'
    bare = Column.model_validate({'id': 'status', 'title': 'Status', 'type': 'status'})
    assert bare.settings is None
    assert bare.revision is None


# ** test: required columns
def test_required_columns():
    from tiferet_monday.domain.board import RequiredColumns
    required = RequiredColumns.model_validate({'required_column_ids': ['status', 'text']})
    assert required.required_column_ids == ['status', 'text']
    assert RequiredColumns.model_validate({}).required_column_ids == []

# ** test: board dependencies and dependency column config
def test_board_dependencies_and_dependency_column_config():
    from tiferet_monday.domain.board import BoardDependencies, DependencyColumnConfigResult
    from tiferet_monday.domain.item import ItemDependency
    deps = BoardDependencies.model_validate({'items': [{'item_id': 10, 'predecessors': [{'source_item_id': 9, 'dependency_type': 'SS', 'lag': -1}]}], 'total_count': 1})
    assert isinstance(deps.items[0], ItemDependency)
    assert deps.items[0].item_id == '10'
    assert deps.items[0].predecessors[0].lag == -1
    assert BoardDependencies.model_validate({}).items == []
    config = DependencyColumnConfigResult.model_validate({'board_id': 1, 'dependency_columns': [{'id': 5, 'data': {'mode': 'flexible'}, 'config_type': 'dependency'}]})
    assert config.board_id == '1'
    assert config.dependency_columns[0].id == '5'
    assert DependencyColumnConfigResult.model_validate({}).dependency_columns == []

# ** test: board automations page
def test_board_automations_page():
    from tiferet_monday.domain.board import AutomationsPage, BoardAutomationDeleteResult
    page = AutomationsPage.model_validate({'cursor': 'next', 'items': [{'id': 7, 'user_id': 3, 'active': False, 'importance': 1, 'template_reference_id': 9}], 'legacy_automations': None})
    assert page.cursor == 'next'
    assert page.items[0].id == '7'
    assert page.items[0].user_id == '3'
    assert page.items[0].template_reference_id == '9'
    assert page.items[0].active is False
    empty = AutomationsPage.model_validate({})
    assert empty.items == []
    assert empty.cursor is None
    assert BoardAutomationDeleteResult.model_validate({'is_success': True}).is_success is True
    assert BoardAutomationDeleteResult.model_validate({}).is_success is None

# ** test: export result and job status models
def test_export_result_and_job_status_models():
    from tiferet_monday.domain.board import ExportResult, ExportJobStatusInfo
    from tiferet_monday.domain.meta import AsyncJobStatus
    export = ExportResult.model_validate({'__typename': 'ExportAsyncJob', 'job_id': 42})
    assert export.typename == 'ExportAsyncJob'
    assert export.job_id == '42'
    assert ExportResult.model_validate({}).typename is None
    info = ExportJobStatusInfo.model_validate({'status': 'CANCELLED'})
    assert info.status == 'CANCELLED'
    assert info.download_url is None
    job = AsyncJobStatus.model_validate({'id': 7, 'status': 'FAILED', 'error': 'boom', 'result': None})
    assert job.id == '7'
    assert job.error == 'boom'
    assert job.result is None
