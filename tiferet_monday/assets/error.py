"""Tiferet Monday Error Catalog"""

# *** imports

# ** infra
from tiferet.assets.core import EN_US, create_default_error_data

# *** constants (ids)

# ** constant: monday_api_error_id
MONDAY_API_ERROR_ID = 'MONDAY_API_ERROR'

# ** constant: monday_api_request_failed_id
MONDAY_API_REQUEST_FAILED_ID = 'MONDAY_API_REQUEST_FAILED'

# ** constant: complexity_budget_exhausted_id
COMPLEXITY_BUDGET_EXHAUSTED_ID = 'COMPLEXITY_BUDGET_EXHAUSTED'

# ** constant: board_not_found_id
BOARD_NOT_FOUND_ID = 'BOARD_NOT_FOUND'

# ** constant: document_not_found_id
DOCUMENT_NOT_FOUND_ID = 'DOCUMENT_NOT_FOUND'

# ** constant: document_duplicate_id_missing_id
DOCUMENT_DUPLICATE_ID_MISSING_ID = 'DOCUMENT_DUPLICATE_ID_MISSING'

# ** constant: monday_service_not_found_id
MONDAY_SERVICE_NOT_FOUND_ID = 'MONDAY_SERVICE_NOT_FOUND'

# *** constants (data)

# ** constant: monday_api_error_data
MONDAY_API_ERROR_DATA = create_default_error_data(
    'Monday API Error',
    [(EN_US, 'Monday.com rejected the request: {errors}.')],
)

# ** constant: complexity_budget_exhausted_data
COMPLEXITY_BUDGET_EXHAUSTED_DATA = create_default_error_data(
    'Complexity Budget Exhausted',
    [(EN_US, 'The Monday.com complexity budget is exhausted. Retry in {retry_in_seconds} seconds.')],
)

# ** constant: board_not_found_data
BOARD_NOT_FOUND_DATA = create_default_error_data(
    'Board Not Found',
    [(EN_US, 'Board {board_id} was not found.')],
)

# ** constant: document_not_found_data
DOCUMENT_NOT_FOUND_DATA = create_default_error_data(
    'Document Not Found',
    [(EN_US, 'Doc {doc_id} was not found.')],
)

# ** constant: document_duplicate_id_missing_data
DOCUMENT_DUPLICATE_ID_MISSING_DATA = create_default_error_data(
    'Document Duplicate ID Missing',
    [(EN_US, 'Duplicated doc ID was not returned for doc {doc_id}.')],
)

# ** constant: monday_service_not_found_data
MONDAY_SERVICE_NOT_FOUND_DATA = create_default_error_data(
    'Monday Service Not Found',
    [(EN_US, 'Monday.com service {service_id} was not found.')],
)

# *** constants (groups)

# ** constant: monday_default_errors
# MONDAY_API_REQUEST_FAILED_ID is absent by design: ServiceError is never catalogued.
MONDAY_DEFAULT_ERRORS = {
    MONDAY_API_ERROR_ID: MONDAY_API_ERROR_DATA,
    COMPLEXITY_BUDGET_EXHAUSTED_ID: COMPLEXITY_BUDGET_EXHAUSTED_DATA,
    BOARD_NOT_FOUND_ID: BOARD_NOT_FOUND_DATA,
    DOCUMENT_NOT_FOUND_ID: DOCUMENT_NOT_FOUND_DATA,
    DOCUMENT_DUPLICATE_ID_MISSING_ID: DOCUMENT_DUPLICATE_ID_MISSING_DATA,
    MONDAY_SERVICE_NOT_FOUND_ID: MONDAY_SERVICE_NOT_FOUND_DATA,
}
