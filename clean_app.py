# CELL 1: Import all required libraries
import streamlit as st
import requests
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
import numpy as np
from database import save_weather_data

print(" All libraries imported successfully!")

# CELL 2: Configure the Streamlit page (only needed when running as app)
# In Jupyter, this doesn't do anything visible, but in Streamlit it sets the page

st.set_page_config(
    page_title="Weather Dashboard",
    page_icon="🌤️",
    layout="wide"
)

print(" Page configuration set")

# CELL 3: Define cities and their coordinates
# This is like a simple database - mapping city names to their latitude/longitude

cities = {
    "London": {"lat": 51.5074, "lon": -0.1278},
    "New York": {"lat": 40.7128, "lon": -74.0060},
    "Tokyo": {"lat": 35.6762, "lon": 139.6503},
    "Paris": {"lat": 48.8566, "lon": 2.3522},
    "Sydney": {"lat": -33.8688, "lon": 151.2093},
    "Nairobi": {"lat": -1.286389, "lon": 36.817223}
}

print(f" {len(cities)} cities loaded")
print("Cities:", list(cities.keys()))

# CELL 4: Function to fetch weather data from Open-Meteo API
# This is your existing code wrapped in a function

def fetch_weather_data(lat, lon, days):
    """
    Fetch weather data from Open-Meteo API
    
    Parameters:
    - lat: latitude
    - lon: longitude
    - days: number of forecast days (7-14)
    
    Returns:
    - JSON data from the API
    """
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": ["temperature_2m", "relative_humidity_2m", "wind_speed_10m"],
        "daily": ["temperature_2m_max", "temperature_2m_min", "weather_code"],
        "timezone": "auto",
        "forecast_days": days
    }
    
    response = requests.get(url, params=params)
    
    if response.status_code == 200:
        return response.json()
    else:
        print(f"Error: {response.status_code}")
        return None

# Test the function with London
test_data = fetch_weather_data(51.5074, -0.1278, 7)
print(" Fetch function works!" if test_data else " Fetch function failed")

# CELL 5: Process raw API data into a clean DataFrame
# This converts your raw API data into a pandas DataFrame with calculated columns

def process_weather_data(data):
    """
    Process raw API data into a pandas DataFrame with calculated fields
    
    Parameters:
    - data: Raw JSON data from Open-Meteo
    
    Returns:
    - Pandas DataFrame with processed weather data
    """
    # Create base DataFrame
    df = pd.DataFrame({
        'date': pd.to_datetime(data['daily']['time']),
        'max_temp': data['daily']['temperature_2m_max'],
        'min_temp': data['daily']['temperature_2m_min'],
        'weather_code': data['daily']['weather_code']
    })
    
    # Calculate additional columns
    df['avg_temp'] = (df['max_temp'] + df['min_temp']) / 2
    df['temp_range'] = df['max_temp'] - df['min_temp']
    
    # Weather descriptions
    weather_codes = {
        0: "Clear", 1: "Mainly Clear", 2: "Partly Cloudy", 3: "Overcast",
        45: "Fog", 48: "Fog", 51: "Light Drizzle", 53: "Moderate Drizzle",
        55: "Dense Drizzle", 61: "Slight Rain", 63: "Moderate Rain",
        65: "Heavy Rain", 80: "Rain Showers", 81: "Moderate Showers",
        82: "Heavy Showers", 95: "Thunderstorm"
    }
    df['weather'] = df['weather_code'].map(weather_codes).fillna("Unknown")
    
    # Add day of week
    df['day_of_week'] = df['date'].dt.day_name()
    
    return df

# Test processing
if test_data:
    df = process_weather_data(test_data)
    print(" Data processed successfully!")
    print(df[['date', 'max_temp', 'min_temp', 'avg_temp', 'weather']].head())


# CELL 6: Weather Analytics Function
# This is YOUR analytics.ipynb code, just wrapped in a function

def calculate_analytics(df):
    """
    Calculate weather analytics - YOUR EXISTING CODE from analytics.ipynb
    """
    
    # ===== YOUR ANALYTICS CODE STARTS HERE =====
    # This is exactly what you wrote in analytics.ipynb
    
    # 1. Average temperature calculations
    avg_max_temp = df['max_temp'].mean()
    avg_min_temp = df['min_temp'].mean()
    avg_temp = df['avg_temp'].mean()
    
    # 2. Extremes
    max_temp = df['max_temp'].max()
    min_temp = df['min_temp'].min()
    max_temp_date = df.loc[df['max_temp'].idxmax(), 'date']
    min_temp_date = df.loc[df['min_temp'].idxmin(), 'date']
    
    # 3. Temperature range
    temp_range_avg = df['temp_range'].mean()
    temp_range_max = df['temp_range'].max()
    temp_range_min = df['temp_range'].min()
    
    # 4. Weather distribution
    weather_counts = df['weather'].value_counts()
    most_common_weather = df['weather'].mode()[0]
    
    # 5. Trend analysis (from your analytics.ipynb)
    df_sorted = df.sort_values('date')
    df_sorted['temp_change'] = df_sorted['avg_temp'].diff()
    avg_change = df_sorted['temp_change'].mean()
    
    if avg_change > 0.1:
        trend = "WARMING"
    elif avg_change < -0.1:
        trend = "COOLING"
    else:
        trend = "STABLE"
    
    # ===== YOUR CODE ENDS HERE =====
    
    # Return all results as a dictionary
    # This makes it easy for Streamlit to display
    return {
        'avg_max': avg_max_temp,
        'avg_min': avg_min_temp,
        'avg_temp': avg_temp,
        'max_temp': max_temp,
        'min_temp': min_temp,
        'max_temp_date': max_temp_date,
        'min_temp_date': min_temp_date,
        'avg_range': temp_range_avg,
        'max_range': temp_range_max,
        'min_range': temp_range_min,
        'most_common_weather': most_common_weather,
        'weather_counts': weather_counts,
        'trend': trend,
        'total_days': len(df)
    }

print(" Analytics function created using your existing code!")

# CELL 7: Cached fetch helper (must be top-level for Streamlit)
@st.cache_data(ttl=3600)
def get_cached_data(lat, lon, days):
    data = fetch_weather_data(lat, lon, days)
    if data:
        df = process_weather_data(data)
        return df, data
    return None, None

# CELL 8: Visualization Functions (COMPLETE)
# YOUR existing Charts.ipynb code, wrapped in functions

import matplotlib.pyplot as plt


def create_temperature_trend_plot(df):
    """
    Create temperature trend plot
    Uses YOUR Charts.ipynb line graph code
    """
    fig, ax = plt.subplots(figsize=(10, 5))
    
    # ===== YOUR CHARTS CODE =====
    ax.plot(df['date'], df['max_temp'], 'r-o', label='Max Temperature', linewidth=2)
    ax.plot(df['date'], df['min_temp'], 'b-o', label='Min Temperature', linewidth=2)
    ax.plot(df['date'], df['avg_temp'], 'g--s', label='Average Temperature', linewidth=2)
    
    ax.fill_between(df['date'], df['min_temp'], df['max_temp'], 
                     alpha=0.2, color='gray', label='Temperature Range')
    # ===== END OF YOUR CHARTS CODE =====
    
    ax.set_xlabel('Date')
    ax.set_ylabel('Temperature (°C)')
    ax.set_title(f'Temperature Trend ({len(df)} Days)')
    ax.legend()
    ax.grid(True, alpha=0.3)
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    return fig

def create_temperature_range_plot(df):
    """
    Create temperature range bar chart
    Uses YOUR Charts.ipynb bar chart code
    """
    fig, ax = plt.subplots(figsize=(10, 5))
    
    # ===== YOUR CHARTS CODE =====
    bars = ax.bar(df['date'].dt.strftime('%a'), df['temp_range'], 
                  color='orange', alpha=0.7, edgecolor='darkorange')
    avg_range = df['temp_range'].mean()
    ax.axhline(y=avg_range, color='red', linestyle='--', 
               label=f'Average Range: {avg_range:.1f}°C')
    # ===== END OF YOUR CHARTS CODE =====
    
    ax.set_xlabel('Day')
    ax.set_ylabel('Temperature Range (°C)')
    ax.set_title('Daily Temperature Range')
    ax.legend()
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    
    return fig

# ===== ADDED THIS FUNCTION (was missing) =====
def create_weather_distribution_plot(df):
    """
    Create weather distribution pie chart
    Uses YOUR Charts.ipynb pie chart code
    """
    weather_counts = df['weather'].value_counts()
    fig, ax = plt.subplots(figsize=(8, 6))
    
    if len(weather_counts) >= 2:
        # ===== YOUR CHARTS CODE =====
        wedges, texts, autotexts = ax.pie(
            weather_counts.values,
            labels=weather_counts.index,
            autopct='%1.1f%%',
            startangle=90
        )
        # ===== END OF YOUR CHARTS CODE =====
        ax.set_title('Weather Distribution')
    else:
        ax.text(0.5, 0.5, 'Not enough weather types for pie chart', 
                ha='center', va='center')
        ax.set_title('Weather Distribution')
    
    plt.tight_layout()
    return fig

print(" All visualization functions ready!")
print("   - create_temperature_trend_plot()")
print("   - create_temperature_range_plot()")
print("   - create_weather_distribution_plot()")

# CELL 8: Main Dashboard Function
# This uses the functions from Cells 6 and 7

def create_dashboard():
    """
    Main Streamlit dashboard function
    Uses calculate_analytics() from Cell 6
    Uses visualization functions from Cell 7
    """
    
    # Title
    st.title("🌤️ Weather Dashboard")
    st.markdown("---")
    
    # Sidebar
    with st.sidebar:
        st.header("Settings")
        city = st.selectbox("Select City", list(cities.keys()))
        forecast_days = st.slider("Forecast Days", 7, 14, 7)
        
        if st.button("Refresh Data"):
            st.rerun()
    
    # Get coordinates
    lat = cities[city]["lat"]
    lon = cities[city]["lon"]
    
    # Fetch data (with caching)
    with st.spinner(f"Fetching weather data for {city}..."):
        df, data = get_cached_data(lat, lon, forecast_days)
    
    if df is not None:

        
        try:
            save_weather_data(
                city,
                lat,
                lon,
                df,
                data['current']
    )
        except Exception as e:
            st.warning(f"Could not save to database: {e}")
        analytics = calculate_analytics(df)
        
        # Current weather metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("🌡️ Temperature", f"{df['max_temp'].iloc[0]:.1f}°C")
        
        with col2:
            st.metric("📊 Avg Temp", f"{analytics['avg_temp']:.1f}°C")
        
        with col3:
            st.metric("📈 Max Temp", f"{analytics['max_temp']:.1f}°C")
        
        with col4:
            st.metric("📉 Min Temp", f"{analytics['min_temp']:.1f}°C")
        
        # ===== USING CELL 7: Visualizations =====
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📈 Temperature Trend")
            fig = create_temperature_trend_plot(df)
            st.pyplot(fig)
            plt.close()
        
        with col2:
            st.subheader("📊 Temperature Range")
            fig = create_temperature_range_plot(df)
            st.pyplot(fig)
            plt.close()
        
        # Weather distribution
        st.subheader("☁️ Weather Distribution")
        fig = create_weather_distribution_plot(df)
        st.pyplot(fig)
        plt.close()
        
        # Data table
        st.subheader("📋 Daily Forecast")
        display_df = df[['date', 'max_temp', 'min_temp', 'avg_temp', 'weather']].copy()
        display_df['date'] = display_df['date'].dt.strftime('%Y-%m-%d')
        st.dataframe(
            display_df.style.format({
                'max_temp': '{:.1f}°C',
                'min_temp': '{:.1f}°C',
                'avg_temp': '{:.1f}°C'
            }),
            use_container_width=True
        )
        
        # ===== ANALYTICS SUMMARY USING CELL 6 =====
        st.subheader("📊 Weather Summary")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Average Temperature", f"{analytics['avg_temp']:.1f}°C")
            st.metric("Average Range", f"{analytics['avg_range']:.1f}°C")
        
        with col2:
            st.metric("Hottest Day", f"{analytics['max_temp']:.1f}°C",
                     analytics['max_temp_date'].strftime('%a, %b %d'))
            st.metric("Trend", analytics['trend'])
        
        with col3:
            st.metric("Coldest Day", f"{analytics['min_temp']:.1f}°C",
                     analytics['min_temp_date'].strftime('%a, %b %d'))
            st.metric("Days Analyzed", analytics['total_days'])
        
    else:
        st.error("Failed to load weather data. Please try again.")

print(" Dashboard function ready!")
print("Note: This function is designed for Streamlit, not Jupyter.")

# CELL 9: Test Dashboard Flow (FIXED)
# Now handles the matplotlib display properly

def test_dashboard_flow():
    """Test the entire dashboard flow in Jupyter"""
    
    print("=" * 60)
    print("🌤️ TESTING WEATHER DASHBOARD")
    print("=" * 60)
    
    # Test with London
    city_name = "London"
    lat = cities[city_name]["lat"]
    lon = cities[city_name]["lon"]
    days = 7
    
    print(f"\n📍 Testing: {city_name}")
    print(f"📅 Forecast Days: {days}")
    print("-" * 40)
    
    # Fetch data
    print("🔄 Fetching data...")
    data = fetch_weather_data(lat, lon, days)
    
    if data:
        # Process data
        print("🔄 Processing data...")
        df = process_weather_data(data)
        
        # Calculate analytics using Cell 6
        print("🔄 Calculating analytics using Cell 6...")
        analytics = calculate_analytics(df)
        
        # Display results
        print("\n📊 WEATHER SUMMARY (from Cell 6):")
        print(f"  Average Temperature: {analytics['avg_temp']:.1f}°C")
        print(f"  Average Max: {analytics['avg_max']:.1f}°C")
        print(f"  Average Min: {analytics['avg_min']:.1f}°C")
        print(f"  Hottest Day: {analytics['max_temp']:.1f}°C ({analytics['max_temp_date'].strftime('%a, %b %d')})")
        print(f"  Coldest Day: {analytics['min_temp']:.1f}°C ({analytics['min_temp_date'].strftime('%a, %b %d')})")
        print(f"  Most Common Weather: {analytics['most_common_weather']}")
        print(f"  Trend: {analytics['trend']}")
        
        print("\n📋 DAILY FORECAST:")
        print(df[['date', 'max_temp', 'min_temp', 'weather']].head().to_string(index=False))
        
        # Generate visualizations using Cell 7
        print("\n📈 Generating visualizations using Cell 7...")
        

        try:
            get_ipython().run_line_magic('matplotlib', 'inline')
        except:
            pass  # Not in IPython, ignore
        
        # Plot 1: Temperature Trend
        fig1 = create_temperature_trend_plot(df)
        plt.show()
        plt.close()
        
        # Plot 2: Temperature Range
        fig2 = create_temperature_range_plot(df)
        plt.show()
        plt.close()
        
        # Plot 3: Weather Distribution
        fig3 = create_weather_distribution_plot(df)
        plt.show()
        plt.close()
        
        print("\n All tests passed! Cells 6, 7, 8, and 9 work together!")
    else:
        print(" Test failed: No data returned")

# Run the test
test_dashboard_flow()
if __name__ == "__main__":
    create_dashboard()

