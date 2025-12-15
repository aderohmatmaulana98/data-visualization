
import pandas as pd
import os
import folium
import numpy
from folium.plugins import MarkerCluster

def clean_and_load_data():
    """
    Memuat dataset dan melakukan pembersihan yang tangguh.
    """
    try:
        df = pd.read_csv('dataset/Synthetic_Transportation_Dataset_Expanded_v2.csv')
    except FileNotFoundError:
        print("FATAL: dataset/Synthetic_Transportation_Dataset_Expanded_v2.csv tidak ditemukan.")
        return pd.DataFrame()

    df.columns = df.columns.str.strip()
    numeric_cols = ['Latitude', 'Longitude', 'Avg_Speed(km/h)', 'Vehicle_Count', 'Temperature(C)']
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')

    if 'Accident_Occurred' in df.columns:
        df['Accident_Occurred'] = df['Accident_Occurred'].str.lower().str.strip().map({'yes': 1.0, 'no': 0.0})

    if 'Timestamp' in df.columns:
        df['datetime'] = pd.to_datetime(df['Timestamp'], format='%d-%m-%Y %H:%M', errors='coerce')

    df.dropna(subset=['datetime', 'Latitude', 'Longitude'], inplace=True)
    return df

def get_filter_options():
    """Memindai dataset untuk menemukan tahun unik untuk dropdown filter."""
    df = clean_and_load_data()
    if df.empty: return {'years': []}
    years = sorted(df['datetime'].dt.year.unique().tolist())
    return {'years': years}

def get_vehicle_distribution_data():
    """Menyiapkan data distribusi kendaraan untuk Chart.js."""
    df = clean_and_load_data()
    if df.empty: return {}
    vehicle_counts = df['Vehicle_Type'].value_counts()
    return {'labels': vehicle_counts.index.tolist(), 'data': vehicle_counts.values.tolist()}

def get_avg_speed_distribution_data():
    """Menyiapkan data distribusi kecepatan rata-rata untuk Chart.js."""
    df = clean_and_load_data()['Avg_Speed(km/h)'].dropna()
    if df.empty: return {}
    counts, bin_edges = numpy.histogram(df, bins=10, range=(df.min(), df.max()))
    labels = [f'{int(bin_edges[i])}-{int(bin_edges[i+1])}' for i in range(len(bin_edges)-1)]
    return {'labels': labels, 'data': counts.tolist()}

def get_monthly_accident_trend_data(selected_year=None, selected_month=None):
    """
    Menyiapkan data untuk grafik garis yang menunjukkan total kecelakaan.
    """
    df = clean_and_load_data()
    accidents_df = df[df['Accident_Occurred'] == 1.0].copy()
    if accidents_df.empty: return {'labels': [], 'data': []}
    
    if selected_year and selected_year != 'All':
        accidents_df = accidents_df[accidents_df['datetime'].dt.year == int(selected_year)]
    if selected_month and selected_month != 'All':
        accidents_df = accidents_df[accidents_df['datetime'].dt.month == int(selected_month)]
    if accidents_df.empty: return {'labels': [], 'data': []}

    if selected_year and selected_year != 'All' and selected_month and selected_month != 'All':
        group_key, strftime_format = 'D', '%d %b'
    elif selected_year and selected_year != 'All':
        group_key, strftime_format = 'M', '%B'
    else:
        group_key, strftime_format = 'M', '%b %Y'

    accidents_df['group'] = accidents_df['datetime'].dt.to_period(group_key)
    trend_counts = accidents_df.groupby('group').size().sort_index()
    if trend_counts.empty: return {'labels': [], 'data': []}

    return {'labels': trend_counts.index.strftime(strftime_format).tolist(), 'data': trend_counts.values.tolist()}

def get_accidents_by_road_condition_data():
    """Menghitung jumlah kecelakaan untuk setiap kondisi jalan."""
    df = clean_and_load_data()
    if df.empty: return {}
    accidents_df = df[df['Accident_Occurred'] == 1.0]
    road_condition_counts = accidents_df['Road_Condition'].value_counts().sort_values(ascending=False)
    return {'labels': road_condition_counts.index.tolist(), 'data': road_condition_counts.values.tolist()}

def get_accidents_by_time_of_day_data():
    """Menghitung jumlah kecelakaan berdasarkan waktu (Pagi, Siang, Sore, Malam)."""
    df = clean_and_load_data()
    if df.empty: return {}
    accidents_df = df[df['Accident_Occurred'] == 1.0].copy()
    
    bins = [0, 6, 12, 18, 24]
    labels = ['Dini Hari', 'Pagi', 'Siang/Sore', 'Malam']
    accidents_df['Time_of_Day'] = pd.cut(accidents_df['datetime'].dt.hour, bins=bins, labels=labels, right=False)
    
    time_of_day_counts = accidents_df['Time_of_Day'].value_counts()
    return {'labels': time_of_day_counts.index.tolist(), 'data': time_of_day_counts.values.tolist()}

def get_accidents_by_vehicle_type_data():
    """Menghitung jumlah kecelakaan untuk setiap tipe kendaraan."""
    df = clean_and_load_data()
    if df.empty: return {}
    accidents_df = df[df['Accident_Occurred'] == 1.0]
    if accidents_df.empty: return {'labels': [], 'data': []}
    
    vehicle_type_counts = accidents_df['Vehicle_Type'].value_counts().sort_values(ascending=False)
    
    return {'labels': vehicle_type_counts.index.tolist(), 'data': vehicle_type_counts.values.tolist()}

def get_speed_vs_vehicle_count_data():
    """Menyiapkan data untuk scatter plot yang menunjukkan korelasi antara jumlah kendaraan dan kecepatan."""
    df = clean_and_load_data()
    if df.empty:
        return {'data': []}
    df.dropna(subset=['Vehicle_Count', 'Avg_Speed(km/h)'], inplace=True)
    if len(df) > 1000:
        df_sampled = df.sample(n=1000, random_state=42)
    else:
        df_sampled = df
    scatter_data = [{'x': row['Vehicle_Count'], 'y': row['Avg_Speed(km/h)']} for index, row in df_sampled.iterrows()]
    return {'data': scatter_data}

def get_accidents_by_day_of_week_data():
    """Menganalisis jumlah kecelakaan berdasarkan hari dalam seminggu."""
    df = clean_and_load_data()
    if df.empty or 'datetime' not in df.columns:
        return {'labels': [], 'data': []}

    accidents_df = df[df['Accident_Occurred'] == 1.0].copy()
    if accidents_df.empty:
        return {'labels': [], 'data': []}
    
    # Mendapatkan nama hari dalam bahasa Indonesia
    days_in_indonesian = ['Senin', 'Selasa', 'Rabu', 'Kamis', 'Jumat', 'Sabtu', 'Minggu']
    accidents_df['day_of_week'] = pd.Categorical(accidents_df['datetime'].dt.day_name(), categories=['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'], ordered=True)
    
    day_counts = accidents_df['day_of_week'].value_counts().sort_index()
    
    return {'labels': days_in_indonesian, 'data': day_counts.values.tolist()}

def generate_geo_visualization(road_condition=None, accident_occurred=None):
    """
    Menghasilkan peta Folium dengan clustering dan validasi data.
    """
    df = clean_and_load_data()
    if df.empty:
        return {"map_url": None, "stats": {"total_records": 0, "accident_count": 0, "avg_speed": 0, "most_common_vehicle": "N/A"}}

    if road_condition and road_condition != 'All':
        df = df[df['Road_Condition'] == road_condition]
    if accident_occurred and accident_occurred != 'All':
        accident_filter = 1.0 if accident_occurred == 'Yes' else 0.0
        df = df[df['Accident_Occurred'] == accident_filter]

    df = df[(df['Latitude'] >= 8) & (df['Latitude'] <= 37)]
    df = df[(df['Longitude'] >= 68) & (df['Longitude'] <= 98)]

    if not df.empty:
        avg_speed_val = df['Avg_Speed(km/h)'].mean()
        stats = {
            "total_records": len(df),
            "accident_count": int(df['Accident_Occurred'].sum()),
            "avg_speed": round(avg_speed_val, 2) if pd.notna(avg_speed_val) else 0,
            "most_common_vehicle": df['Vehicle_Type'].mode()[0] if not df['Vehicle_Type'].mode().empty else "N/A"
        }
    else:
        stats = {"total_records": 0, "accident_count": 0, "avg_speed": 0, "most_common_vehicle": "N/A"}

    map_dir, map_path, map_url = 'static/maps', 'static/maps/geo_map.html', '/static/maps/geo_map.html'
    if not os.path.exists(map_dir): os.makedirs(map_dir)

    df_to_plot = df.dropna(subset=['Latitude', 'Longitude'])

    MAX_POINTS_ON_MAP = 5000
    if len(df_to_plot) > MAX_POINTS_ON_MAP:
        df_to_plot = df_to_plot.sample(n=MAX_POINTS_ON_MAP, random_state=42)

    if df_to_plot.empty:
        return {"map_url": None, "stats": stats}
    
    map_center = [df_to_plot['Latitude'].mean(), df_to_plot['Longitude'].mean()]

    tile_layer = 'CartoDB positron'
    m = folium.Map(location=map_center, zoom_start=5, tiles=tile_layer, attr="&copy; <a href='https://www.openstreetmap.org/copyright'>OpenStreetMap</a> contributors &copy; <a href='https://carto.com/attributions'>CARTO</a>")

    marker_cluster = MarkerCluster().add_to(m)

    for _, row in df_to_plot.iterrows():
        color = '#E34234' if row['Accident_Occurred'] == 1.0 else '#007BFF'
        popup_html = f"""<b>Kendaraan:</b> {row['Vehicle_Type']}<br>
                       <b>Kecepatan Rata-rata:</b> {row['Avg_Speed(km/h)']:.1f} km/j<br>
                       <b>Jalan:</b> {row['Road_Condition']}<br>
                       <b>Kecelakaan:</b> {'Ya' if row['Accident_Occurred'] == 1.0 else 'Tidak'}"""
        folium.CircleMarker(
            location=[row['Latitude'], row['Longitude']],
            radius=5, color=color, fill=True, fill_color=color, fill_opacity=0.7,
            popup=folium.Popup(popup_html, max_width=300)
        ).add_to(marker_cluster)
    
    m.save(map_path)
    return {"map_url": map_url, "stats": stats}
