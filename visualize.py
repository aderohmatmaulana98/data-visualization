'''
This script generates visualizations from the transportation dataset.
'''
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
import folium

def generate_visualizations():
    '''Loads the dataset and creates and saves visualizations.'''
    if not os.path.exists('static/plots'):
        os.makedirs('static/plots')

    df = pd.read_csv('dataset/Synthetic_Transportation_Dataset_Expanded_v2.csv')
    df.columns = df.columns.str.strip()

    plt.style.use('seaborn-v0_8-darkgrid')

    # Visualizations 1-6 (No changes here)
    plt.figure(figsize=(10, 7))
    sns.countplot(y='Vehicle_Type', data=df, order=df['Vehicle_Type'].value_counts().index, palette='viridis')
    plt.title('Distribution of Vehicle Type', fontsize=16, fontweight='bold')
    plt.xlabel('Count', fontsize=12)
    plt.ylabel('Vehicle Type', fontsize=12)
    plt.tight_layout()
    plt.savefig('static/plots/vehicle_type_distribution.png')
    plt.close()

    plt.figure(figsize=(10, 6))
    sns.histplot(df['Avg_Speed(km/h)'], bins=30, kde=True, color='skyblue')
    plt.title('Distribution of Average Speed (km/h)', fontsize=16, fontweight='bold')
    plt.xlabel('Average Speed (km/h)', fontsize=12)
    plt.ylabel('Frequency', fontsize=12)
    plt.tight_layout()
    plt.savefig('static/plots/avg_speed_distribution.png')
    plt.close()

    plt.figure(figsize=(10, 6))
    sns.scatterplot(x='Vehicle_Count', y='Avg_Speed(km/h)', data=df, alpha=0.6, color='coral')
    plt.title('Vehicle Count vs. Average Speed', fontsize=16, fontweight='bold')
    plt.xlabel('Vehicle Count', fontsize=12)
    plt.ylabel('Average Speed (km/h)', fontsize=12)
    plt.tight_layout()
    plt.savefig('static/plots/vehicle_count_vs_avg_speed.png')
    plt.close()

    plt.figure(figsize=(10, 6))
    sns.countplot(x='Traffic_Density', data=df, order=df['Traffic_Density'].value_counts().index, palette='plasma')
    plt.title('Distribution of Traffic Density', fontsize=16, fontweight='bold')
    plt.xlabel('Traffic Density', fontsize=12)
    plt.ylabel('Count', fontsize=12)
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig('static/plots/traffic_density_distribution.png')
    plt.close()

    plt.figure(figsize=(10, 7))
    sns.countplot(x='Road_Condition', hue='Accident_Occurred', data=df, palette='magma')
    plt.title('Accident Occurrence by Road Condition', fontsize=16, fontweight='bold')
    plt.xlabel('Road Condition', fontsize=12)
    plt.ylabel('Count', fontsize=12)
    plt.legend(title='Accident Occurred')
    plt.tight_layout()
    plt.savefig('static/plots/accident_by_road_condition.png')
    plt.close()

    numerical_cols = df.select_dtypes(include=['float64', 'int64']).columns
    corr_matrix = df[numerical_cols].corr()
    plt.figure(figsize=(12, 10))
    sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', fmt='.2f', linewidths=.5)
    plt.title('Correlation Heatmap of Numerical Features', fontsize=16, fontweight='bold')
    plt.tight_layout()
    plt.savefig('static/plots/correlation_heatmap.png')
    plt.close()

def generate_geo_visualization(road_condition=None, accident_occurred=None):
    df = pd.read_csv('dataset/Synthetic_Transportation_Dataset_Expanded_v2.csv')
    df.columns = df.columns.str.strip()
    
    # Define a safe, global default center before any filtering
    default_center = [df['Latitude'].mean(), df['Longitude'].mean()]

    # Apply filters
    if road_condition and road_condition != 'All':
        df = df[df['Road_Condition'] == road_condition]
    if accident_occurred and accident_occurred != 'All':
        accident_filter = 1 if accident_occurred == 'Yes' else 0
        df = df[df['Accident_Occurred'] == accident_filter]

    # Calculate statistics robustly
    if not df.empty:
        avg_speed_val = df['Avg_Speed(km/h)'].mean()
        stats = {
            "total_records": len(df),
            "accident_count": int(df['Accident_Occurred'].sum()),
            "avg_speed": round(avg_speed_val, 2) if pd.notna(avg_speed_val) else 0,
            "most_common_vehicle": df['Vehicle_Type'].mode()[0] if not df['Vehicle_Type'].mode().empty else "N/A"
        }
    else:
        stats = {
            "total_records": 0, "accident_count": 0, "avg_speed": 0, "most_common_vehicle": "N/A"
        }

    map_dir = 'static/maps'
    if not os.path.exists(map_dir):
        os.makedirs(map_dir)
    
    map_path = f'{map_dir}/geo_map.html'
    map_url = f'/{map_path}'

    # Check if there's anything to plot
    if df.empty or df[['Latitude', 'Longitude']].isnull().all().all():
        return {"map_url": None, "stats": stats}
    else:
        # CRITICAL FIX: Calculate map center from filtered data, but fall back to the global default
        lat_mean = df['Latitude'].mean()
        lon_mean = df['Longitude'].mean()
        
        if pd.isna(lat_mean) or pd.isna(lon_mean):
            map_center = default_center
        else:
            map_center = [lat_mean, lon_mean]

        m = folium.Map(location=map_center, zoom_start=11, tiles="CartoDB Positron")

        # Limit points to prevent browser freeze
        for idx, row in df.head(1500).iterrows():
            # Skip rows with invalid coordinates
            if pd.isna(row['Latitude']) or pd.isna(row['Longitude']):
                continue

            color = '#E34234' if row['Accident_Occurred'] == 1 else '#007BFF'
            popup_html = f"""<div style='font-family: sans-serif; font-size: 13px;'>
            <h4 style='margin:0 0 5px 0; font-weight:bold; border-bottom:1px solid #eee; padding-bottom:5px;'>Detail Titik Data</h4>
            <p style='margin:5px 0;'><b>Kendaraan:</b> {row['Vehicle_Type']}</p>
            <p style='margin:5px 0;'><b>Kecepatan Rata-rata:</b> {row['Avg_Speed(km/h)']} km/j</p>
            <p style='margin:5px 0;'><b>Kondisi Jalan:</b> {row['Road_Condition']}</p>
            <p style='margin:5px 0;'><b>Kecelakaan:</b> {'Ya' if row['Accident_Occurred'] == 1 else 'Tidak'}</p>
            </div>"""
            folium.CircleMarker(
                location=[row['Latitude'], row['Longitude']],
                radius=5,
                color=color,
                fill=True,
                fill_color=color,
                fill_opacity=0.8,
                popup=folium.Popup(popup_html, max_width=280)
            ).add_to(m)
        
        m.save(map_path)
        return {"map_url": map_url, "stats": stats}

if __name__ == '__main__':
    generate_visualizations()
