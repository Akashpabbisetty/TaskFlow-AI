"""Database connection management: SQLAlchemy async engine + session
factory for PostgreSQL, and the Motor client for MongoDB. Routers and
services never import a driver directly -- they get sessions from here.
"""
