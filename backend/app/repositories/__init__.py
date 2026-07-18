"""Data access layer -- the only place allowed to write SQLAlchemy
queries or Motor calls. Each entity gets a repository with a consistent
method interface, which is what makes services/ unit-testable without
a real database.
"""
