# HTTP interface overview

## Interface type

This project primarily exposes server-rendered Django HTML pages and form posts. It does not install Django REST Framework and does not have a resource-oriented REST API. Three application routes accept JSON actions and return JSON: question feedback type, text feedback, and answer explanation generation.

The [endpoint reference](ENDPOINT_REFERENCE.md) inventories all 26 application URL patterns, including HTML pages and JSON actions. Django admin is a separate built-in route family under `/admin/`.

## Authentication and request protection

Browser flows use Django session authentication and CSRF tokens. Private pages require login. Writes require POST where state changes, and JSON actions require both a valid session and CSRF token. See [authentication](AUTHENTICATION.md).

## Machine-readable API specifications

No OpenAPI document or Postman collection is provided: the current app is not a REST API and such files would misrepresent its behavior. If a stable external API is introduced later, add a schema for that interface then.

## Errors and examples

See [error behavior](ERROR_CODES.md) and [cURL examples](EXAMPLE_REQUESTS.md). HTML views usually render forms, redirect after success, or redirect anonymous users to login. JSON actions use `{ "success": ..., ... }` payloads.
