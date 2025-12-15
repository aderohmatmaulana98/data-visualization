import os
from flask import Flask, send_file, request, jsonify
import visualize
import uuid
import traceback # Import traceback to get detailed error info

# Generate visualizations on startup
visualize.generate_visualizations()

app = Flask(__name__, static_url_path='/static')

@app.route("/")
def index():
    return send_file('src/index.html')

@app.route("/geo_data")
def geo_data():
    """Endpoint to serve geographic data. Now with robust error handling."""
    try:
        road_condition = request.args.get('road_condition', 'All')
        accident_occurred = request.args.get('accident_occurred', 'All')
        
        # This is where the error likely happened before
        data = visualize.generate_geo_visualization(road_condition, accident_occurred)
        
        # Add a cache-busting query parameter to the map URL
        if data.get('map_url'): # Use .get() for safety
            data['map_url'] = f"{data['map_url']}?v={uuid.uuid4()}"
            
        return jsonify(data)
    except Exception as e:
        # If anything goes wrong, log the full error and send a proper JSON error response
        print("\n--- AN ERROR OCCURRED IN /geo_data ---")
        print(traceback.format_exc())
        print("--- END OF ERROR ---\n")
        return jsonify({"error": "An internal server error occurred."}), 500

def main():
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 80)))

if __name__ == "__main__":
    main()