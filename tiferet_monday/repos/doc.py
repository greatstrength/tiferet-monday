"""Tiferet Monday Doc Repos"""

# *** imports

# ** core
import json
from typing import Any, List, Optional

# ** app
from .settings import MondayApiV2Repository
from ..interfaces.doc import DocService


# *** constants

# ** constant: document_fields
DOCUMENT_FIELDS = """
    id
    object_id
    name
    doc_kind
    workspace_id
    doc_folder_id
    url
    relative_url
    settings
    created_at
    updated_at
    created_by {
        id
        name
    }
    workspace {
        id
        name
    }
"""

# ** constant: document_block_fields
DOCUMENT_BLOCK_FIELDS = """
    id
    doc_id
    parent_block_id
    type
    content
    position
    created_at
    updated_at
    created_by {
        id
        name
    }
"""


# *** helpers

# ** helper: parse_json_scalar
def parse_json_scalar(value: Any) -> Any:
    '''
    Parse a Monday JSON scalar.
    Monday may return the scalar as an encoded JSON string or as an already-decoded object.

    :param value: The raw JSON scalar.
    :type value: Any
    :return: The parsed value.
    :rtype: Any
    '''

    # Decode encoded JSON strings.
    if isinstance(value, str):
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            return value

    # Return already-decoded values.
    return value

# ** helper: serialize_json
def serialize_json(value: Any) -> Any:
    '''
    Serialize a JSON argument for a Monday JSON variable.
    Serializes dict or list values with json.dumps; passes strings and None through unchanged.

    :param value: The JSON value, as a dict, list, or pre-serialized JSON string.
    :type value: Any
    :return: The serialized JSON value.
    :rtype: Any
    '''

    # Pass strings and None through unchanged.
    if value is None or isinstance(value, str):
        return value

    # Serialize structured values to a JSON string.
    return json.dumps(value)


# *** repos

# ** repo: doc_v2_repository
class DocV2Repository(DocService, MondayApiV2Repository):
    '''
    Concrete DocService implementation using the Monday.com GraphQL API.
    '''

    # * init
    def __init__(self, monday_api_key: str):
        '''
        Initialize the doc repository.

        :param monday_api_key: The Monday.com API key.
        :type monday_api_key: str
        '''

        # Initialize the parent repository.
        MondayApiV2Repository.__init__(self, monday_api_key)

    # * method: query_docs
    def query_docs(self,
                   ids: List[str] = None,
                   object_ids: List[str] = None,
                   workspace_ids: List[str] = None,
                   limit: int = None,
                   page: int = None,
                   order_by: str = None) -> List[dict]:
        '''
        Query docs, optionally filtered by document IDs, object IDs, or workspace IDs.

        :param ids: Optional document IDs.
        :type ids: List[str]
        :param object_ids: Optional object IDs (the identifiers that appear in doc URLs).
        :type object_ids: List[str]
        :param workspace_ids: Optional workspace IDs.
        :type workspace_ids: List[str]
        :param limit: Optional number of docs to retrieve.
        :type limit: int
        :param page: Optional page number.
        :type page: int
        :param order_by: Optional ordering (created_at / used_at).
        :type order_by: str
        :return: List of document data dicts.
        :rtype: List[dict]
        '''

        # Build variables and dynamic declarations for the provided arguments.
        variables = {}
        decls = []
        args = []
        if ids is not None:
            variables['ids'] = [int(i) for i in ids]
            decls.append('$ids: [ID!]')
            args.append('ids: $ids')
        if object_ids is not None:
            variables['objectIds'] = [int(i) for i in object_ids]
            decls.append('$objectIds: [ID!]')
            args.append('object_ids: $objectIds')
        if workspace_ids is not None:
            variables['workspaceIds'] = [int(i) for i in workspace_ids]
            decls.append('$workspaceIds: [ID]')
            args.append('workspace_ids: $workspaceIds')
        if limit is not None:
            variables['limit'] = limit
            decls.append('$limit: Int')
            args.append('limit: $limit')
        if page is not None:
            variables['page'] = page
            decls.append('$page: Int')
            args.append('page: $page')
        if order_by is not None:
            variables['orderBy'] = order_by
            decls.append('$orderBy: DocsOrderBy')
            args.append('order_by: $orderBy')
        decl = f" ({', '.join(decls)})" if decls else ''
        doc_args = f" ({', '.join(args)})" if args else ''

        # Execute the query.
        return self.execute_query(
            query=f"""
                query{decl} {{
                    docs{doc_args} {{
                        {DOCUMENT_FIELDS}
                    }}
                }}
            """,
            variables=variables,
            start_node=lambda data: [doc for doc in (data.get('docs') or []) if doc],
        )

    # * method: query_doc_blocks
    def query_doc_blocks(self, doc_id: str, limit: int = None, page: int = None) -> List[dict]:
        '''
        Query the content blocks of a doc.

        :param doc_id: The document ID.
        :type doc_id: str
        :param limit: Optional number of blocks to retrieve.
        :type limit: int
        :param page: Optional page number.
        :type page: int
        :return: List of document block data dicts.
        :rtype: List[dict]
        '''

        # Build variables and dynamic declarations for optional pagination.
        variables = {'ids': [int(doc_id)]}
        decls = ['$ids: [ID!]']
        args = []
        if limit is not None:
            variables['limit'] = limit
            decls.append('$limit: Int')
            args.append('limit: $limit')
        if page is not None:
            variables['page'] = page
            decls.append('$page: Int')
            args.append('page: $page')
        block_args = f" ({', '.join(args)})" if args else ''

        # Navigate to the first doc's blocks, tolerating a missing doc.
        def _doc_blocks(data):
            docs = data.get('docs') or []
            if not docs or not docs[0]:
                return []
            return [block for block in (docs[0].get('blocks') or []) if block]

        # Execute the query.
        return self.execute_query(
            query=f"""
                query ({', '.join(decls)}) {{
                    docs (ids: $ids) {{
                        id
                        blocks{block_args} {{
                            {DOCUMENT_BLOCK_FIELDS}
                        }}
                    }}
                }}
            """,
            variables=variables,
            start_node=_doc_blocks,
        )

    # * method: create_doc
    def create_doc(self, location: dict, doc_owner_ids: List[str] = None) -> dict:
        '''
        Create a doc in a workspace or on a board item column.

        :param location: The CreateDocInput location (workspace or board).
        :type location: dict
        :param doc_owner_ids: Optional user IDs to set as doc owners.
        :type doc_owner_ids: List[str]
        :return: The created document data.
        :rtype: dict
        '''

        # Build variables, omitting doc owners when unset.
        variables = {'location': location}
        decl = ''
        arg = ''
        if doc_owner_ids is not None:
            variables['docOwnerIds'] = [int(i) for i in doc_owner_ids]
            decl = ', $docOwnerIds: [ID!]'
            arg = ', doc_owner_ids: $docOwnerIds'

        # Execute the mutation.
        return self.execute_query(
            query=f"""
                mutation ($location: CreateDocInput!{decl}) {{
                    create_doc (location: $location{arg}) {{
                        {DOCUMENT_FIELDS}
                    }}
                }}
            """,
            variables=variables,
            start_node=lambda data: data.get('create_doc') or {},
        )

    # * method: update_doc_name
    def update_doc_name(self, doc_id: str, name: str) -> Any:
        '''
        Update a doc name.
        update_doc_name returns a JSON scalar, so no selection set is requested.

        :param doc_id: The document ID.
        :type doc_id: str
        :param name: The new document name.
        :type name: str
        :return: The parsed update_doc_name JSON payload.
        :rtype: Any
        '''

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($docId: ID!, $name: String!) {
                    update_doc_name (docId: $docId, name: $name)
                }
            """,
            variables={'docId': int(doc_id), 'name': name},
            start_node=lambda data: parse_json_scalar(data.get('update_doc_name')),
        )

    # * method: duplicate_doc
    def duplicate_doc(self, doc_id: str, duplicate_type: str = None) -> Any:
        '''
        Duplicate a doc.
        duplicate_doc returns a JSON scalar, so no selection set is requested.

        :param doc_id: The document ID.
        :type doc_id: str
        :param duplicate_type: Optional duplication type (duplicate_doc_with_content / duplicate_doc_with_content_and_updates).
        :type duplicate_type: str
        :return: The parsed duplicate_doc JSON payload.
        :rtype: Any
        '''

        # Build variables, omitting the duplication type when unset.
        variables = {'docId': int(doc_id)}
        decl = ''
        arg = ''
        if duplicate_type is not None:
            variables['duplicateType'] = duplicate_type
            decl = ', $duplicateType: DuplicateType'
            arg = ', duplicateType: $duplicateType'

        # Execute the mutation.
        return self.execute_query(
            query=f"""
                mutation ($docId: ID!{decl}) {{
                    duplicate_doc (docId: $docId{arg})
                }}
            """,
            variables=variables,
            start_node=lambda data: parse_json_scalar(data.get('duplicate_doc')),
        )

    # * method: delete_doc
    def delete_doc(self, doc_id: str) -> Any:
        '''
        Delete a doc.
        delete_doc returns a JSON scalar, so no selection set is requested.

        :param doc_id: The document ID.
        :type doc_id: str
        :return: The parsed delete_doc JSON payload.
        :rtype: Any
        '''

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($docId: ID!) {
                    delete_doc (docId: $docId)
                }
            """,
            variables={'docId': int(doc_id)},
            start_node=lambda data: parse_json_scalar(data.get('delete_doc')),
        )
