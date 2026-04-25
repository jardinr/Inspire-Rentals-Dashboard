import http.server
import json
import os
import tempfile
import base64
from lease_parser import parse_lease

class LeaseHandler(http.server.BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        # Handle CORS
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

    def do_GET(self):
        if self.path == '/config':
            try:
                config_path = os.path.join(os.path.dirname(__file__), 'dashboard_config.json')
                if os.path.exists(config_path):
                    with open(config_path, 'r') as f:
                        config_data = json.load(f)
                else:
                    # Fallback default configuration
                    config_data = {
                        "GLOBAL_CONFIG": {
                            "PHASE2_RECOVERY_RATIO": 0.60,
                            "PHASE3_RECOVERY_RATIO": 0.40,
                            "FACILITY_BUFFER_PCT":   0.20,
                            "PHASE1_SPACE_SPLIT":    0.40,
                            "PHASE2_SPACE_SPLIT":    0.60
                        },
                        "CITY_CONFIG": {
                            "CT":  { "name": "Cape Town",    "movingCostSqm": 180, "quietWindow": "May – August" },
                            "JHB": { "name": "Johannesburg", "movingCostSqm": 150, "quietWindow": "December (Annual Shutdown)" }
                        },
                        "DEFAULTS": {
                            "rent": 50, "ctSqm": 3000, "jhbSqm": 10000, "sublet": 85, "recovery": 35, "ctWaste": 40, "jhbWaste": 45
                        }
                    }
                
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps(config_data).encode())
            except Exception as e:
                self.send_response(500)
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(str(e).encode())
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        if self.path == '/parse':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            
            try:
                data = json.loads(post_data)
                pdf_base64 = data['pdf']
                
                # Save to temp file
                with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp:
                    tmp.write(base64.b64decode(pdf_base64))
                    tmp_path = tmp.name
                
                # Run parser
                print(f"Processing uploaded PDF: {tmp_path}")
                result = parse_lease(tmp_path)
                
                # Calculate rate if possible
                if result and "monthly_rental" in result and "facility_area" in result:
                    result["calculated_rate"] = round(result["monthly_rental"] / result["facility_area"], 2)
                
                os.unlink(tmp_path)
                
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps(result).encode())
            except Exception as e:
                print(f"Error processing upload: {e}")
                self.send_response(500)
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(str(e).encode())
        elif self.path == '/reset':
            try:
                import shutil
                base_path = os.path.dirname(__file__)
                src = os.path.join(base_path, 'CSV', 'liquidation_targets_v1_baseline.csv')
                dst = os.path.join(base_path, 'CSV', 'liquidation_targets_v1.csv')
                
                if os.path.exists(src):
                    shutil.copyfile(src, dst)
                    result = {"status": "success", "message": "Inventory reset to baseline state."}
                    print("Inventory Hard Reset: SUCCESS")
                else:
                    result = {"status": "error", "message": "Baseline backup not found."}
                    print("Inventory Hard Reset: FAILED (Baseline missing)")
                
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps(result).encode())
            except Exception as e:
                self.send_response(500)
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps({"status": "error", "message": str(e)}).encode())

if __name__ == "__main__":
    port = 5000
    server = http.server.HTTPServer(('localhost', port), LeaseHandler)
    print(f"====================================================")
    print(f" INSPIRE RENTALS LEASE BRIDGE")
    print(f"====================================================")
    print(f" Running at: http://localhost:{port}")
    print(f" Status:     READY to process PDF uploads")
    print(f"====================================================")
    print(f" Keep this window open during your presentation.")
    server.serve_forever()
