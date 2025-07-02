import logging
from sqlalchemy import create_engine, text, inspect

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class DatabaseConnector:

    def __init__(self, host, port, dbname, user, password, schema_staging="staging"):
        self.host = host
        self.port = port
        self.dbname = dbname
        self.user = user
        self.password = password
        self.schema_staging = schema_staging
        self.database_url = f"postgresql://{self.user}:{self.password}@{self.host}:{self.port}/{self.dbname}"
        self.engine = None

    def get_engine(self):
        if self.engine is None:
            try:
                self.engine = create_engine(self.database_url)
                with self.engine.connect() as connection:
                    connection.execute(text("SELECT 1"))
                logging.info("Koneksi database berhasil dibuat.")
            except Exception as e:
                logging.error(f"Gagal membuat koneksi database: {e}")
                raise
        return self.engine

    def dispose_engine(self):
        if self.engine:
            self.engine.dispose()
            logging.info("Koneksi database ditutup.")
            self.engine = None

    def table_exists(self, table_name: str, schema: str):
        engine = self.get_engine()
        inspector = inspect(engine)
        return inspector.has_table(table_name, schema=schema)