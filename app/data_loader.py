import logging
import requests
import pandas as pd
from io import BytesIO
from app.database_connector import DatabaseConnector 

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

GENERIC_STAGING_TABLE_NAME = "current_staging_data"

class DataLoader:
    
    def __init__(self, db_connector: DatabaseConnector):
        self.db_connector = db_connector
        self.schema_staging = db_connector.schema_staging 

    def download_file(self, url: str, file_type: str = 'parquet'):
        logging.info(f"Mengunduh data dari: {url}")
        try:
            response = requests.get(url, stream=True)
            response.raise_for_status() 

            data_buffer = BytesIO()
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    data_buffer.write(chunk)
            data_buffer.seek(0) 

            logging.info("Data berhasil diunduh. Memulai pembacaan data...")

            if file_type == 'parquet':
                df = pd.read_parquet(data_buffer)
            elif file_type == 'csv':
                df = pd.read_csv(data_buffer)
            else:
                raise ValueError("Tipe file tidak didukung. Hanya 'parquet' atau 'csv'.")

            logging.info(f"Data berhasil dibaca. Jumlah baris: {len(df)}")
            return df

        except requests.exceptions.RequestException as e:
            logging.error(f"Error saat mengunduh data dari {url}: {e}")
            raise
        except pd.errors.EmptyDataError:
            logging.warning(f"File dari {url} kosong atau tidak ada data.")
            raise
        except Exception as e:
            logging.error(f"Terjadi kesalahan dalam proses unduh/baca: {e}", exc_info=True)
            raise

    def load_data_to_db(self, df: pd.DataFrame, table_name: str, schema: str, if_exists_strategy: str = 'replace'):
        engine = self.db_connector.get_engine()
        logging.info(f"Memuat data ke tabel {schema}.{table_name} menggunakan strategi '{if_exists_strategy}'...")
        try:
            df.to_sql(table_name, engine, schema=schema, if_exists=if_exists_strategy, index=False, chunksize=10000)
            logging.info(f"Data berhasil dimuat ke {schema}.{table_name}.")
        except Exception as e:
            logging.error(f"Gagal memuat data ke {schema}.{table_name}: {e}", exc_info=True)
            raise

    def process_taxi_data_file(self, year: int, month: int, taxi_color: str):
        if taxi_color not in ['yellow', 'green']:
            logging.error("Warna taksi tidak valid. Gunakan 'yellow' atau 'green'.")
            return

        base_data_url = "https://d37ci6vzurychx.cloudfront.net/trip-data/"
        file_name = f"{taxi_color}_tripdata_{year:04d}-{month:02d}.parquet"
        full_url = f"{base_data_url}{file_name}"
        
        logging.info(f"Memulai memproses {file_name} dan memuat ke {self.schema_staging}.{GENERIC_STAGING_TABLE_NAME}...")
        try:
            df = self.download_file(full_url, file_type='parquet')
            df.columns = [col.lower() for col in df.columns] 
            df['taxi_type'] = taxi_color 
            df['type_of_data'] = 'taxi_trip'
            self.load_data_to_db(df, GENERIC_STAGING_TABLE_NAME, self.schema_staging, if_exists_strategy='replace')
            logging.info(f"Selesai memproses {file_name}. Data dimuat ke {GENERIC_STAGING_TABLE_NAME}.")
        except Exception as e:
            logging.error(f"Gagal memproses file {file_name}: {e}")

    def process_zone_lookup_table(self):
        zone_lookup_url = "https://d37ci6vzurychx.cloudfront.net/misc/taxi+_zone_lookup.csv"
        
        logging.info(f"Memulai memproses Taxi Zone Lookup Table dan memuat ke {self.schema_staging}.{GENERIC_STAGING_TABLE_NAME}...")
        try:
            df = self.download_file(zone_lookup_url, file_type='csv')
            df.columns = [col.lower().replace(' ', '_') for col in df.columns]
            df['type_of_data'] = 'taxi_zone_lookup'    
            self.load_data_to_db(df, GENERIC_STAGING_TABLE_NAME, self.schema_staging, if_exists_strategy='replace')
            logging.info(f"Selesai memproses Taxi Zone Lookup Table. Data dimuat ke {GENERIC_STAGING_TABLE_NAME}.")
        except Exception as e:
            logging.error(f"Gagal memproses Taxi Zone Lookup Table: {e}")