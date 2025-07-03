import logging
from sqlalchemy import text, inspect

from app.database_connector import DatabaseConnector

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

RAW_TRIP_DATA_TABLE_NAME = "all_taxi_trips_raw"

class DataTransformer:
    
    def __init__(self, db_connector: DatabaseConnector, schema_staging="staging", schema_raw="raw"):
        self.db_connector = db_connector
        self.schema_staging = schema_staging
        self.schema_raw = schema_raw
        self.raw_trip_table_name = RAW_TRIP_DATA_TABLE_NAME

    def transform_staging_to_raw(self, taxi_color_type: str):
        logging.info(f"Memulai transformasi data {taxi_color_type} dari {self.schema_staging}.current_staging_data ke {self.schema_raw}.{self.raw_trip_table_name}...")
        
        engine = self.db_connector.get_engine()

        create_raw_table_sql = f"""
        CREATE TABLE IF NOT EXISTS {self.schema_raw}.{self.raw_trip_table_name} (
            vendorid INTEGER,
            pickup_datetime TIMESTAMP,
            dropoff_datetime TIMESTAMP,
            passenger_count INTEGER,
            trip_distance NUMERIC(10,2),
            ratecodeid INTEGER,
            store_and_fwd_flag TEXT,
            pulocationid INTEGER,
            dolocationid INTEGER,
            payment_type INTEGER,
            fare_amount NUMERIC(10,2),
            extra NUMERIC(10,2),
            mta_tax NUMERIC(10,2),
            tip_amount NUMERIC(10,2),
            tolls_amount NUMERIC(10,2),
            improvement_surcharge NUMERIC(10,2),
            total_amount NUMERIC(10,2),
            congestion_surcharge NUMERIC(10,2),
            airport_fee NUMERIC(10,2),
            ehail_fee NUMERIC(10,2),
            trip_type INTEGER,
            taxi_type TEXT NOT NULL,
            load_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            
            CONSTRAINT unique_raw_trip UNIQUE (
                pickup_datetime, dropoff_datetime, vendorid, 
                pulocationid, dolocationid, trip_distance, total_amount, taxi_type
            )
        );
        """

        if taxi_color_type == 'yellow_taxi':
            transform_sql = f"""
            INSERT INTO {self.schema_raw}.{self.raw_trip_table_name} (
                vendorid, pickup_datetime, dropoff_datetime, passenger_count, trip_distance,
                ratecodeid, store_and_fwd_flag, pulocationid, dolocationid, payment_type,
                fare_amount, extra, mta_tax, tip_amount, tolls_amount, improvement_surcharge,
                total_amount, congestion_surcharge, airport_fee, ehail_fee, trip_type, taxi_type, load_timestamp
            )
            SELECT
                CAST(CASE WHEN t.vendorid = 0 THEN NULL ELSE t.vendorid END AS INTEGER),
                t.tpep_pickup_datetime AS pickup_datetime,
                t.tpep_dropoff_datetime AS dropoff_datetime,
                CAST(GREATEST(0, COALESCE(t.passenger_count, 0)) AS INTEGER),
                CAST(GREATEST(0, COALESCE(t.trip_distance, 0.0)) AS NUMERIC(10,2)),
                CAST(COALESCE(t.ratecodeid, 0) AS INTEGER),
                t.store_and_fwd_flag,
                CAST(t.pulocationid AS INTEGER),
                CAST(t.dolocationid AS INTEGER),
                -- PERBAIKAN: payment_type sekarang diasumsikan numerik di staging, langsung COALESCE dan CAST
                CAST(COALESCE(t.payment_type, 0) AS INTEGER) AS payment_type, 
                CAST(t.fare_amount AS NUMERIC(10,2)),
                CAST(t.extra AS NUMERIC(10,2)),
                CAST(t.mta_tax AS NUMERIC(10,2)),
                CAST(t.tip_amount AS NUMERIC(10,2)),
                CAST(t.tolls_amount AS NUMERIC(10,2)),
                CAST(t.improvement_surcharge AS NUMERIC(10,2)),
                CAST(t.total_amount AS NUMERIC(10,2)),
                CAST(COALESCE(t.congestion_surcharge, 0.0) AS NUMERIC(10,2)),
                CAST(COALESCE(t.airport_fee, 0.0) AS NUMERIC(10,2)),
                NULL AS ehail_fee, -- Kolom ini tidak ada di yellow, set NULL
                NULL AS trip_type, -- Kolom ini tidak ada di yellow, set NULL
                t.taxi_type,
                CURRENT_TIMESTAMP
            FROM {self.schema_staging}.current_staging_data t
            WHERE t.type_of_data = 'taxi_trip' -- Filter hanya data perjalanan taksi
            ON CONFLICT ON CONSTRAINT unique_raw_trip DO NOTHING;
            """
        elif taxi_color_type == 'green_taxi':
            transform_sql = f"""
            INSERT INTO {self.schema_raw}.{self.raw_trip_table_name} (
                vendorid, pickup_datetime, dropoff_datetime, passenger_count, trip_distance,
                ratecodeid, store_and_fwd_flag, pulocationid, dolocationid, payment_type,
                fare_amount, extra, mta_tax, tip_amount, tolls_amount, improvement_surcharge,
                total_amount, congestion_surcharge, airport_fee, ehail_fee, trip_type, taxi_type, load_timestamp
            )
            SELECT
                CAST(CASE WHEN t.vendorid = 0 THEN NULL ELSE t.vendorid END AS INTEGER),
                t.lpep_pickup_datetime AS pickup_datetime,
                t.lpep_dropoff_datetime AS dropoff_datetime,
                CAST(GREATEST(0, COALESCE(t.passenger_count, 0)) AS INTEGER),
                CAST(GREATEST(0, COALESCE(t.trip_distance, 0.0)) AS NUMERIC(10,2)),
                CAST(COALESCE(t.ratecodeid, 0) AS INTEGER),
                t.store_and_fwd_flag,
                CAST(t.pulocationid AS INTEGER),
                CAST(t.dolocationid AS INTEGER),
                -- PERBAIKAN: payment_type sekarang diasumsikan numerik di staging, langsung COALESCE dan CAST
                CAST(COALESCE(t.payment_type, 0) AS INTEGER) AS payment_type,
                CAST(t.fare_amount AS NUMERIC(10,2)),
                CAST(t.extra AS NUMERIC(10,2)),
                CAST(t.mta_tax AS NUMERIC(10,2)),
                CAST(t.tip_amount AS NUMERIC(10,2)),
                CAST(t.tolls_amount AS NUMERIC(10,2)),
                CAST(t.improvement_surcharge AS NUMERIC(10,2)),
                CAST(t.total_amount AS NUMERIC(10,2)),
                CAST(COALESCE(t.congestion_surcharge, 0.0) AS NUMERIC(10,2)),
                NULL AS airport_fee, -- Kolom ini tidak ada di green, set NULL
                CAST(COALESCE(t.ehail_fee, 0.0) AS NUMERIC(10,2)),
                CAST(COALESCE(t.trip_type, 0) AS INTEGER),
                t.taxi_type,
                CURRENT_TIMESTAMP
            FROM {self.schema_staging}.current_staging_data t
            WHERE t.type_of_data = 'taxi_trip'
            ON CONFLICT ON CONSTRAINT unique_raw_trip DO NOTHING;
            """
        else:
            logging.error(f"Jenis taksi '{taxi_color_type}' tidak dikenal untuk transformasi SQL.")
            raise ValueError("Jenis taksi tidak valid untuk membangun query transformasi.")
        
        try:
            with engine.connect() as connection:
                if not self.db_connector.table_exists(self.raw_trip_table_name, self.schema_raw):
                    logging.info(f"Tabel {self.schema_raw}.{self.raw_trip_table_name} belum ada. Membuat tabel...")
                    connection.execute(text(create_raw_table_sql))
                    connection.commit()
                    logging.info(f"Tabel {self.schema_raw}.{self.raw_trip_table_name} berhasil dibuat.")
                
                logging.info(f"Menambahkan data dari staging ke {self.schema_raw}.{self.raw_trip_table_name}...")
                connection.execute(text(transform_sql))
                connection.commit()
                logging.info(f"Transformasi dan pemuatan ke {self.schema_raw}.{self.raw_trip_table_name} selesai.")

        except Exception as e:
            logging.error(f"Gagal melakukan transformasi dari staging ke raw: {e}", exc_info=True)
            raise