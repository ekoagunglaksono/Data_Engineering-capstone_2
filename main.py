import os
import logging
from dotenv import load_dotenv
import argparse
from app.database_connector import DatabaseConnector
from app.data_loader import DataLoader
from app.data_transformer import DataTransformer
from app.data_normalizer import DataNormalizer

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

load_dotenv()

class DataPipeline:

    def __init__(self, db_host, db_port, db_name, db_user, db_password):
        self.db_connector = DatabaseConnector(db_host, db_port, db_name, db_user, db_password)
        self.data_loader = DataLoader(self.db_connector)
        self.data_transformer = DataTransformer(self.db_connector)
        self.data_normalizer = DataNormalizer(self.db_connector)

    def run_extraction_and_loading_single_file(self, file_type: str, taxi_color: str = None, year: int = None, month: int = None):
        logging.info(f"Memulai Ekstraksi & Pemuatan untuk file tunggal: {taxi_color or 'Zone'} {year}-{month} ({file_type})")
        if file_type == 'taxi_zone_lookup':
            try:
                self.data_loader.process_zone_lookup_table()
            except Exception as e:
                logging.critical(f"Proses Taxi Zone Lookup Table gagal: {e}")
        elif file_type in ['yellow_taxi', 'green_taxi'] and year and month:
            try:
                self.data_loader.process_taxi_data_file(year=year, month=month, taxi_color=taxi_color.replace('_taxi', ''))
            except Exception as e:
                logging.error(f"Gagal memproses {taxi_color} {year}-{month:02d}: {e}")
        else:
            logging.error(f"Tipe file atau parameter tidak valid untuk pemrosesan file tunggal: {file_type}")
            raise ValueError("Parameter input tidak lengkap atau tidak valid untuk pemrosesan file tunggal.")
        logging.info("Tahap Ekstraksi & Pemuatan file tunggal selesai.")

    def run_transformation_single_file(self, file_type: str):
        logging.info(f"Memulai tahap Transformasi Data untuk {file_type}...")
        try:
            if file_type != 'taxi_zone_lookup':
                 self.data_transformer.transform_staging_to_raw(file_type)
            else:
                 logging.info("Melewatkan transformasi data perjalanan karena ini adalah taxi_zone_lookup.")
        except Exception as e:
            logging.error(f"Gagal melakukan transformasi data: {e}")
            raise
        logging.info(f"Tahap Transformasi Data untuk {file_type} selesai.") 

    def run_normalization_single_file(self, file_type: str, taxi_color: str = None):
        logging.info(f"Memulai tahap Normalisasi Data untuk {file_type}...")
        try:
            if file_type == 'taxi_zone_lookup':
                self.data_normalizer.normalize_data(is_zone_lookup=True)
            elif taxi_color in ['yellow_taxi', 'green_taxi']:
                self.data_normalizer.normalize_data(processed_file_taxi_type=taxi_color)
            else:
                logging.warning(f"Jenis data '{file_type}' tidak dikenal untuk normalisasi.")
        except Exception as e:
            logging.error(f"Gagal melakukan normalisasi data: {e}")
            raise
        logging.info(f"Tahap Normalisasi Data untuk {file_type} selesai.")

    def run_pipeline_end_to_end(self, file_type: str, taxi_color: str = None, year: int = None, month: int = None):
        logging.info(f"Memulai pipeline END-TO-END untuk file: {taxi_color or 'Zone'} {year}-{month} ({file_type})")

        self.run_extraction_and_loading_single_file(file_type, taxi_color, year, month)

        self.run_transformation_single_file(file_type) 

        self.run_normalization_single_file(file_type, taxi_color)

        logging.info(f"Pipeline END-TO-END untuk file {taxi_color or 'Zone'} {year}-{month} ({file_type}) selesai.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run NY Taxi Data Pipeline for a single file.")
    parser.add_argument("--type", required=True, choices=['taxi_zone_lookup', 'yellow_taxi', 'green_taxi'],
                        help="Type of data to process (e.g., 'yellow_taxi', 'taxi_zone_lookup').")
    parser.add_argument("--year", type=int, help="Year of the data (required for taxi trip data).")
    parser.add_argument("--month", type=int, help="Month of the data (1-12) (required for taxi trip data).")

    args = parser.parse_args()

    if args.type in ['yellow_taxi', 'green_taxi']:
        if not args.year or not args.month:
            parser.error("--year and --month are required for taxi trip data.")
    elif args.type == 'taxi_zone_lookup':
        if args.year or args.month:
            logging.warning("Year and month are not applicable for taxi_zone_lookup and will be ignored.")

    pipeline = DataPipeline(
        db_host=os.getenv("DB_HOST"),
        db_port=os.getenv("DB_PORT"),
        db_name=os.getenv("DB_NAME"),
        db_user=os.getenv("DB_USER"),
        db_password=os.getenv("DB_PASSWORD")
    )
    
    pipeline.run_pipeline_end_to_end(
        file_type=args.type,
        taxi_color=args.type, 
        year=args.year,
        month=args.month
    )

    pipeline.db_connector.dispose_engine()