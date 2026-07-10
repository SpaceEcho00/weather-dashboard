# database.py - Complete with save and read functions
import sqlite3
import pandas as pd
from datetime import datetime
import os

def create_database():
    """Create database and tables"""
    conn = sqlite3.connect('weather_data.db')
    cursor = conn.cursor()
    
    # Create tables
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS weather_history (
            id INTEGER PRIMARY KEY,
            city TEXT,
            date TEXT,
            max_temp REAL,
            min_temp REAL,
            avg_temp REAL,
            humidity REAL,
            wind_speed REAL,
            weather_code INTEGER,
            weather_desc TEXT,
            saved_at TEXT
        )
    ''')
    
    # Create daily summaries table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS daily_summary (
            id INTEGER PRIMARY KEY,
            city TEXT,
            date TEXT,
            avg_temp REAL,
            avg_humidity REAL,
            weather_pattern TEXT,
            created_at TEXT
        )
    ''')
    
    conn.commit()
    conn.close()
    print("✅ Database created/connected successfully!")

def save_weather_data(city, lat, lon, df, current_data):
    """Save weather data to database"""
    conn = sqlite3.connect('weather_data.db')
    cursor = conn.cursor()
    
    # Get current weather data
    humidity = current_data.get('relative_humidity_2m', None)
    wind_speed = current_data.get('wind_speed_10m', None)
    
    # Save each day's forecast
    for _, row in df.iterrows():
        cursor.execute('''
            INSERT OR REPLACE INTO weather_history 
            (city, date, max_temp, min_temp, avg_temp, humidity, wind_speed, 
             weather_code, weather_desc, saved_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            city,
            row['date'].strftime('%Y-%m-%d'),
            row['max_temp'],
            row['min_temp'],
            row['avg_temp'],
            humidity,
            wind_speed,
            row['weather_code'],
            row['weather'],
            datetime.now().isoformat()
        ))
    
    conn.commit()
    conn.close()
    print(f"✅ Saved {len(df)} weather records for {city}")

def get_saved_data(city=None):
    """Retrieve saved weather data"""
    conn = sqlite3.connect('weather_data.db')
    
    if city:
        query = '''
            SELECT city, date, max_temp, min_temp, avg_temp, 
                   weather_desc as weather, saved_at
            FROM weather_history
            WHERE city = ?
            ORDER BY date DESC
        '''
        df = pd.read_sql_query(query, conn, params=(city,))
    else:
        query = '''
            SELECT city, date, max_temp, min_temp, avg_temp, 
                   weather_desc as weather, saved_at
            FROM weather_history
            ORDER BY date DESC
        '''
        df = pd.read_sql_query(query, conn)
    
    conn.close()
    return df

def view_all_data():
    """View all saved data"""
    df = get_saved_data()
    if len(df) > 0:
        print(f"📊 Total records: {len(df)}")
        print(df.to_string(index=False))
        print(f"\nCities: {df['city'].unique()}")
    else:
        print("No data in database yet.")

if __name__ == "__main__":
    create_database()