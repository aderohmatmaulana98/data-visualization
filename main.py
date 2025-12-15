import os
from flask import Flask, send_file, request, jsonify
import visualize
import uuid
import traceback

# --- Inisialisasi Aplikasi ---
app = Flask(__name__, static_url_path='/static')

# --- Rute Frontend Utama ---
@app.route("/")
def index():
    return send_file('src/index.html')

# --- Endpoint API untuk Data Chart.js ---

@app.route("/api/v1/filter_options")
def filter_options():
    try:
        data = visualize.get_filter_options()
        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/v1/vehicle_distribution")
def vehicle_distribution_data():
    try:
        data = visualize.get_vehicle_distribution_data()
        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/v1/avg_speed_distribution")
def avg_speed_distribution_data():
    try:
        data = visualize.get_avg_speed_distribution_data()
        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/v1/monthly_accident_trend")
def monthly_accident_trend_data():
    try:
        year = request.args.get('year', 'All')
        month = request.args.get('month', 'All')
        data = visualize.get_monthly_accident_trend_data(selected_year=year, selected_month=month)
        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/v1/accidents_by_road_condition")
def accidents_by_road_condition_data():
    try:
        data = visualize.get_accidents_by_road_condition_data()
        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/v1/accidents_by_time_of_day")
def accidents_by_time_of_day_data():
    try:
        data = visualize.get_accidents_by_time_of_day_data()
        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/v1/accidents_by_vehicle_type")
def accidents_by_vehicle_type_data():
    try:
        data = visualize.get_accidents_by_vehicle_type_data()
        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/v1/speed_vs_vehicle_count")
def speed_vs_vehicle_count_data():
    try:
        data = visualize.get_speed_vs_vehicle_count_data()
        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/v1/accidents_by_day_of_week")
def accidents_by_day_of_week_data():
    try:
        data = visualize.get_accidents_by_day_of_week_data()
        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- Endpoint Data Peta (Disederhanakan) ---
@app.route("/geo_data")
def geo_data():
    """Endpoint untuk menyajikan data geografis untuk peta Folium."""
    try:
        road_condition = request.args.get('road_condition', 'All')
        accident_occurred = request.args.get('accident_occurred', 'All')
        
        # Logika tema telah dihapus
        data = visualize.generate_geo_visualization(road_condition, accident_occurred)
        
        if data.get('map_url'):
            data['map_url'] = f"{data['map_url']}?v={uuid.uuid4()}" # Cache-busting
            
        return jsonify(data)
    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"error": "Terjadi kesalahan server internal."}), 500

# --- Startup Server ---
def main():
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 8080)), debug=True)

if __name__ == "__main__":
    print("--- Coded by Gemini: Memulai Server API Flask untuk Chart.js ---")
    main()
