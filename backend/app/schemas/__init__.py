"""Pydantic schemas -- the API's public request/response contracts.
Deliberately separate from the ORM models in models/ so the database
shape can evolve without breaking the API, and so sensitive fields
(password hashes) never accidentally serialize into a response.
"""
