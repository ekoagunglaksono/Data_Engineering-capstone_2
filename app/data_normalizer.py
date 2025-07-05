import logging
from sqlalchemy import text, inspect
from app.database_connector import DatabaseConnector

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class DataNormalizer:
    
    def __init__(self, db_connector: DatabaseConnector, schema_raw="raw", schema_normalized="normalized", raw_trip_table_name="all_taxi_trips_raw"):
        self.db_connector = db_connector
        self.schema_raw = schema_raw
        self.schema_normalized = schema_normalized
        self.raw_trip_table_name = raw_trip_table_name
        self.staging_schema = "staging"

    def create_dimension_tables(self, connection):
        logging.info(f"Membuat tabel dimensi di skema {self.schema_normalized}...")

        create_dim_location_sql = f"""
        CREATE TABLE IF NOT EXISTS {self.schema_normalized}.dim_location (
            locationid INTEGER PRIMARY KEY,
            borough TEXT,
            zone TEXT,
            service_zone TEXT
        );
        """
        connection.execute(text(create_dim_location_sql))
        logging.info("Tabel dim_location berhasil dibuat (jika belum ada).")

        create_dim_vendor_sql = f"""
        CREATE TABLE IF NOT EXISTS {self.schema_normalized}.dim_vendor (
            vendorid INTEGER PRIMARY KEY,
            vendor_name TEXT
        );
        """
        connection.execute(text(create_dim_vendor_sql))
        logging.info("Tabel dim_vendor berhasil dibuat (jika belum ada).")
        
        create_dim_payment_type_sql = f"""
        CREATE TABLE IF NOT EXISTS {self.schema_normalized}.dim_payment_type (
            payment_type_id INTEGER PRIMARY KEY,
            payment_type_description TEXT
        );
        """
        connection.execute(text(create_dim_payment_type_sql))
        logging.info("Tabel dim_payment_type berhasil dibuat (jika belum ada).")

        create_dim_rate_code_sql = f"""
        CREATE TABLE IF NOT EXISTS {self.schema_normalized}.dim_rate_code (
            ratecodeid INTEGER PRIMARY KEY,
            rate_code_description TEXT
        );
        """
        connection.execute(text(create_dim_rate_code_sql))
        logging.info("Tabel dim_rate_code berhasil dibuat (jika belum ada).")

        create_dim_date_sql = f"""
        CREATE TABLE IF NOT EXISTS {self.schema_normalized}.dim_date (
            date_key INTEGER PRIMARY KEY,
            full_date DATE,
            day_of_week INTEGER,
            day_of_month INTEGER,
            day_of_year INTEGER,
            week_of_year INTEGER,
            month_number INTEGER,
            month_name TEXT,
            quarter_number INTEGER,
            quarter_name TEXT,
            year INTEGER,
            is_weekend BOOLEAN
        );
        """
        connection.execute(text(create_dim_date_sql))
        logging.info("Tabel dim_date berhasil dibuat (jika belum ada).")

        create_dim_time_sql = f"""
        CREATE TABLE IF NOT EXISTS {self.schema_normalized}.dim_time (
            time_key INTEGER PRIMARY KEY,
            full_time TIME,
            hour INTEGER,
            minute INTEGER,
            second INTEGER,
            am_pm TEXT
        );
        """
        connection.execute(text(create_dim_time_sql))
        logging.info("Tabel dim_time berhasil dibuat (jika belum ada).")

        connection.commit()
        logging.info("Semua tabel dimensi telah dipastikan ada.")


    def create_fact_table(self, connection):
        logging.info(f"Membuat tabel fakta di skema {self.schema_normalized}...")

        create_fact_trips_sql = f"""
        CREATE TABLE IF NOT EXISTS {self.schema_normalized}.fact_trips (
            trip_id SERIAL PRIMARY KEY,
            vendor_id INTEGER,
            pickup_datetime_key INTEGER,
            pickup_time_key INTEGER,
            dropoff_datetime_key INTEGER,
            dropoff_time_key INTEGER,
            pickup_location_id INTEGER,
            dropoff_location_id INTEGER,
            ratecode_id INTEGER,
            payment_type_id INTEGER,
            
            passenger_count INTEGER,
            trip_distance NUMERIC(10,2),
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
            taxi_type TEXT,
            
            load_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                       
            CONSTRAINT unique_fact_trip UNIQUE (
                vendor_id, 
                pickup_datetime_key, pickup_time_key, 
                dropoff_datetime_key, dropoff_time_key, 
                pickup_location_id, dropoff_location_id, 
                taxi_type, passenger_count, trip_distance, total_amount
            )
            
        );
        """
        connection.execute(text(create_fact_trips_sql))
        logging.info("Tabel fact_trips berhasil dibuat (jika belum ada).")
        connection.commit()
        logging.info("Semua tabel fakta telah dipastikan ada.")


    def populate_dim_location(self, connection):
        logging.info("Mengisi dim_location dari staging.current_staging_data (untuk taxi_zone_lookup)...")
        populate_sql = f"""
        INSERT INTO {self.schema_normalized}.dim_location (locationid, borough, zone, service_zone)
        SELECT DISTINCT
            CAST(locationid AS INTEGER),
            borough,
            zone,
            service_zone
        FROM {self.staging_schema}.current_staging_data
        WHERE type_of_data = 'taxi_zone_lookup'
        ON CONFLICT (locationid) DO NOTHING;
        """
        connection.execute(text(populate_sql))
        connection.commit()
        logging.info("dim_location berhasil diisi/diperbarui dari taxi_zone_lookup.")

    def populate_trip_dimensions(self, connection):
        logging.info("Mengisi tabel dimensi terkait perjalanan (vendor, payment_type, rate_code, date, time)...")

        populate_sql = f"""
        INSERT INTO {self.schema_normalized}.dim_vendor (vendorid, vendor_name)
        SELECT DISTINCT
            CAST(vendorid AS INTEGER),
            CAST(CASE
                WHEN vendorid = 1 THEN 'Creative Mobile Technologies, LLC'
                WHEN vendorid = 2 THEN 'VeriFone Inc.'
                ELSE 'Unknown Vendor'
            END AS TEXT)
        FROM {self.schema_raw}.{self.raw_trip_table_name}
        WHERE vendorid IS NOT NULL AND vendorid != 0
        ON CONFLICT (vendorid) DO NOTHING;
        """
        connection.execute(text(populate_sql))
        logging.info("dim_vendor berhasil diisi/diperbarui.")

        populate_sql = f"""
        INSERT INTO {self.schema_normalized}.dim_payment_type (payment_type_id, payment_type_description)
        SELECT DISTINCT
            CAST(payment_type AS INTEGER),
            CAST(CASE
                WHEN payment_type = 1 THEN 'Credit card'
                WHEN payment_type = 2 THEN 'Cash'
                WHEN payment_type = 3 THEN 'No charge'
                WHEN payment_type = 4 THEN 'Dispute'
                WHEN payment_type = 5 THEN 'Unknown'
                WHEN payment_type = 6 THEN 'Voided trip'
                ELSE 'Other'
            END AS TEXT)
        FROM {self.schema_raw}.{self.raw_trip_table_name}
        WHERE payment_type IS NOT NULL
        ON CONFLICT (payment_type_id) DO NOTHING;
        """
        connection.execute(text(populate_sql))
        logging.info("dim_payment_type berhasil diisi/diperbarui.")

        populate_sql = f"""
        INSERT INTO {self.schema_normalized}.dim_rate_code (ratecodeid, rate_code_description)
        SELECT DISTINCT
            CAST(ratecodeid AS INTEGER),
            CAST(CASE
                WHEN ratecodeid = 1 THEN 'Standard rate'
                WHEN ratecodeid = 2 THEN 'JFK'
                WHEN ratecodeid = 3 THEN 'Newark'
                WHEN ratecodeid = 4 THEN 'Nassau or Westchester'
                WHEN ratecodeid = 5 THEN 'Negotiated fare'
                WHEN ratecodeid = 6 THEN 'Group ride'
                ELSE 'Unknown'
            END AS TEXT)
        FROM {self.schema_raw}.{self.raw_trip_table_name}
        WHERE ratecodeid IS NOT NULL
        ON CONFLICT (ratecodeid) DO NOTHING;
        """
        connection.execute(text(populate_sql))
        logging.info("dim_rate_code berhasil diisi/diperbarui.")

        populate_sql = f"""
        INSERT INTO {self.schema_normalized}.dim_date (
            date_key, full_date, day_of_week, day_of_month, day_of_year, week_of_year,
            month_number, month_name, quarter_number, quarter_name, year, is_weekend
        )
        SELECT DISTINCT
            CAST(TO_CHAR(dt, 'YYYYMMDD') AS INTEGER) AS date_key,
            dt::DATE AS full_date,
            EXTRACT(DOW FROM dt) AS day_of_week,
            EXTRACT(DAY FROM dt) AS day_of_month,
            EXTRACT(DOY FROM dt) AS day_of_year,
            EXTRACT(WEEK FROM dt) AS week_of_year,
            EXTRACT(MONTH FROM dt) AS month_number,
            TO_CHAR(dt, 'Month') AS month_name,
            EXTRACT(QUARTER FROM dt) AS quarter_number,
            CAST('Q' || EXTRACT(QUARTER FROM dt) AS TEXT) AS quarter_name,
            EXTRACT(YEAR FROM dt) AS year,
            CASE WHEN EXTRACT(DOW FROM dt) IN (0, 6) THEN TRUE ELSE FALSE END AS is_weekend
        FROM (
            SELECT DISTINCT pickup_datetime::DATE AS dt FROM {self.schema_raw}.{self.raw_trip_table_name} WHERE pickup_datetime IS NOT NULL
            UNION
            SELECT DISTINCT dropoff_datetime::DATE AS dt FROM {self.schema_raw}.{self.raw_trip_table_name} WHERE dropoff_datetime IS NOT NULL
        ) AS unique_dates
        ON CONFLICT (date_key) DO NOTHING;
        """
        connection.execute(text(populate_sql))
        logging.info("dim_date berhasil diisi/diperbarui.")

        populate_sql = f"""
        INSERT INTO {self.schema_normalized}.dim_time (
            time_key, full_time, hour, minute, second, am_pm
        )
        SELECT DISTINCT
            CAST(TO_CHAR(tm, 'HH24MISS') AS INTEGER) AS time_key,
            tm::TIME AS full_time,
            EXTRACT(HOUR FROM tm) AS hour,
            EXTRACT(MINUTE FROM tm) AS minute,
            EXTRACT(SECOND FROM tm) AS second,
            CASE WHEN EXTRACT(HOUR FROM tm) >= 12 THEN 'PM' ELSE 'AM' END AS am_pm
        FROM (
            SELECT DISTINCT pickup_datetime::TIME AS tm FROM {self.schema_raw}.{self.raw_trip_table_name} WHERE pickup_datetime IS NOT NULL
            UNION
            SELECT DISTINCT dropoff_datetime::TIME AS tm FROM {self.schema_raw}.{self.raw_trip_table_name} WHERE dropoff_datetime IS NOT NULL
        ) AS unique_times
        ON CONFLICT (time_key) DO NOTHING;
        """
        connection.execute(text(populate_sql))
        logging.info("dim_time berhasil diisi/diperbarui.")

        connection.commit()


    def populate_fact_table(self, connection, processed_file_taxi_type: str):
        logging.info(f"Mengisi tabel fakta (fact_trips) dari data {processed_file_taxi_type}...")

        populate_sql = f"""
        INSERT INTO {self.schema_normalized}.fact_trips (
            vendor_id, pickup_datetime_key, pickup_time_key, dropoff_datetime_key, dropoff_time_key,
            pickup_location_id, dropoff_location_id, ratecode_id, payment_type_id,
            passenger_count, trip_distance, fare_amount, extra, mta_tax, tip_amount,
            tolls_amount, improvement_surcharge, total_amount, congestion_surcharge,
            airport_fee, ehail_fee, trip_type, taxi_type, load_timestamp
        )
        SELECT
            rt.vendorid,
            CAST(TO_CHAR(rt.pickup_datetime, 'YYYYMMDD') AS INTEGER) AS pickup_date_key,
            CAST(TO_CHAR(rt.pickup_datetime, 'HH24MISS') AS INTEGER) AS pickup_time_key,
            CAST(TO_CHAR(rt.dropoff_datetime, 'YYYYMMDD') AS INTEGER) AS dropoff_date_key,
            CAST(TO_CHAR(rt.dropoff_datetime, 'HH24MISS') AS INTEGER) AS dropoff_time_key,
            rt.pulocationid,
            rt.dolocationid,
            rt.ratecodeid,
            rt.payment_type,
            rt.passenger_count,
            rt.trip_distance,
            rt.fare_amount,
            rt.extra,
            rt.mta_tax,
            rt.tip_amount,
            rt.tolls_amount,
            rt.improvement_surcharge,
            rt.total_amount,
            rt.congestion_surcharge,
            rt.airport_fee,
            rt.ehail_fee,
            rt.trip_type,
            rt.taxi_type,
            rt.load_timestamp
        FROM {self.schema_raw}.{self.raw_trip_table_name} rt
        WHERE rt.taxi_type = '{processed_file_taxi_type.replace('_taxi', '')}'
        ON CONFLICT ON CONSTRAINT unique_fact_trip DO NOTHING;
        """
       
        try:
            connection.execute(text(populate_sql))
            connection.commit()
            logging.info("fact_trips berhasil diisi/diperbarui.")
        except Exception as e:
            logging.error(f"Gagal mengisi tabel fakta: {e}", exc_info=True)
            raise


    def normalize_data(self, processed_file_taxi_type: str = None, is_zone_lookup: bool = False):
        logging.info("Memulai proses normalisasi data...")
        engine = self.db_connector.get_engine()

        try:
            with engine.connect() as connection:
                self.create_dimension_tables(connection)
                self.create_fact_table(connection)

                if is_zone_lookup:
                    logging.info("Mengisi dim_location dari staging.current_staging_data...")
                    self.populate_dim_location(connection)
                elif processed_file_taxi_type in ['yellow_taxi', 'green_taxi']:
                    logging.info(f"Mengisi tabel dimensi dan fakta untuk {processed_file_taxi_type}...")
                    self.populate_trip_dimensions(connection)
                    self.populate_fact_table(connection, processed_file_taxi_type)
                else:
                    logging.warning("Tidak ada jenis data yang dikenali untuk normalisasi di run ini.")

            logging.info("Proses normalisasi data selesai.")
        except Exception as e:
            logging.error(f"Gagal melakukan normalisasi data: {e}", exc_info=True)
            raise