"""PostgreSQL operations for persistent storage."""

class PostgresClient:
    def __init__(self, dsn=None):
        self.dsn = dsn

    def execute_query(self, sql, params=None):
        raise NotImplementedError("PostgresClient.execute_query must be implemented")
