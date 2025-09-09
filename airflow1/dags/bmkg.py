"""
    membuat etl sederhana yang menggunakan data bmkg
"""

from airflow.decorators import dag, task
from airflow.providers.http.hooks.http import HttpHook
from airflow.providers.microsoft.mssql.hooks.mssql import MsSqlHook
from datetime import datetime as dt
import json

# buat identitas dag
@dag(
    dag_id='data_gempa_bmkg',
    start_date=dt(2025,1,1),
    schedule='@hourly',
    catchup=False
)

# mulai membuat task
def data_gempa_bmkg():
    @task
    def extract_data(ti=None):
        # ekstrak data dari api bmkg
        http_hook = HttpHook(method='GET', http_conn_id='bmkg_data')
        response = http_hook.run(endpoint='DataMKG/TEWS/autogempa.json')
        data = response.json()

        # jangan jalankan dag dimana jika datetime json dengan hasil timestamp xcomm ialah sama

        if 'Infogempa' in data:
                return data['Infogempa']
        else:
            raise Exception("Key 'gempaterkini' not found in response")
        
    @task
    def transform_data(extracted):
        # dalam bentuk json, mengambil data tertentu sebagai transformasi terbaru json 
        data = extracted['gempa']

        # pecah koordinat menjadi string
        lat_str, long_str = data['Coordinates'].split(",")
        latitude = float(lat_str)
        longitude = float(long_str)

        kedalaman = float(data['Kedalaman'].replace('km', ''))

        transformed_data = {
            'datetime' : data['DateTime'],
            'tanggal' : data['Tanggal'],
            'jam' : data['Jam'],
            'latitude' : latitude,
            'longitude' : longitude,
            'magnitude' : data['Magnitude'],
            'kedalaman' : kedalaman,
            'wilayah' : data['Wilayah'],
            'potensi' : data['Potensi'],
            'dirasakan' : data['Dirasakan'],
            'shakemap' : data['Shakemap']
        }

        # {"Tanggal":"07 Sep 2025","Jam":"09:24:35 WIB","DateTime":"2025-09-07T02:24:35+00:00",
        # "Coordinates":"-3.94,122.51","Lintang":"3.94 LS","Bujur":"122.51 BT","Magnitude":"2.7",
        # "Kedalaman":"4 km","Wilayah":"Pusat gempa berada di darat 1 km BaratDaya Mandonga, Kota Kendari",
        # "Potensi":"Gempa ini dirasakan untuk diteruskan pada masyarakat","Dirasakan":"II-III Kendari",
        # "Shakemap":"20250907092435.mmi.jpg"}

        

        return transformed_data
    
    @task
    def load_data(transformed):
        mssql_hokk = MsSqlHook(mssql_conn_id = 'mssql_bmkg')
        conn = mssql_hokk.get_conn()
        conn.autocommit(True)
        cursor = conn.cursor()

        cursor.execute(
        """
            use master;
            
            IF OBJECT_ID ('bmkgempa_table') IS NULL
            BEGIN
                CREATE TABLE bmkgempa_table (
                    id INT IDENTITY(1,1) PRIMARY KEY,
                    waktu DATETIME2(0),
                    tanggal NVARCHAR(50),
                    jam NVARCHAR(50),
                    latitude FLOAT,
                    longitude FLOAT,
                    magnitude FLOAT,
                    kedalaman_km FLOAT,
                    wilayah NVARCHAR(255),
                    potensi NVARCHAR(255),
                    dirasakan NVARCHAR(255),
                    shakemap NVARCHAR(255)
                )
            END
        """
        )

        cursor.execute("""
            use master;
            SELECT COUNT(*) 
            FROM bmkgempa_table
            WHERE waktu = %s
        """, (transformed['datetime'],))
        exists = cursor.fetchone()[0]

        if exists == 0:
            cursor.execute("""
            use master;
            INSERT INTO bmkgempa_table 
            (waktu, tanggal, jam, latitude, longitude, magnitude, kedalaman_km, wilayah, potensi, dirasakan, shakemap) 
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
        transformed['datetime'],
        transformed['tanggal'],
        transformed['jam'],
        transformed['latitude'],
        transformed['longitude'],
        transformed['magnitude'],
        transformed['kedalaman'],
        transformed['wilayah'],
        transformed['potensi'],
        transformed['dirasakan'],
        transformed['shakemap']
    ))
        else:
            print("Data gempa sudah ada, tidak disimpan.")

        cursor.close()
        conn.close()

    extract = extract_data()
    transform = transform_data(extract)
    load = load_data(transform)

    extract >> transform >> load

data_gempa_bmkg()
        