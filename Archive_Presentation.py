import os
import shutil
from datetime import datetime

def archive_current_state():
    # Setup paths
    base_dir = os.path.dirname(os.path.abspath(__file__))
    archive_root = os.path.join(base_dir, "archives")
    csv_dir = os.path.join(base_dir, "CSV")
    html_file = os.path.join(base_dir, "Inspire_Rentals_Presentation.html")
    config_file = os.path.join(base_dir, "dashboard_config.json")
    
    # Create timestamped folder name
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    archive_dir = os.path.join(archive_root, f"Presentation_Snapshot_{timestamp}")
    
    print(f"--- ARCHIVING PRESENTATION STATE: {timestamp} ---")
    
    try:
        # Create directories
        os.makedirs(archive_dir, exist_ok=True)
        
        # Copy HTML
        if os.path.exists(html_file):
            shutil.copy2(html_file, os.path.join(archive_dir, "Inspire_Rentals_Presentation.html"))
            print(f"  [OK] Archived HTML presentation.")
        
        # Copy Config
        if os.path.exists(config_file):
            shutil.copy2(config_file, os.path.join(archive_dir, "dashboard_config.json"))
            print(f"  [OK] Archived configuration.")
            
        # Copy CSV folder
        if os.path.exists(csv_dir):
            shutil.copytree(csv_dir, os.path.join(archive_dir, "CSV"), dirs_exist_ok=True)
            print(f"  [OK] Archived source CSV data.")
            
        print(f"\nArchive complete. Location: {archive_dir}")
        print("You can now safely modify the live data for the next update cycle.")
        
    except Exception as e:
        print(f"  [Error] Archival failed: {e}")

if __name__ == "__main__":
    archive_current_state()
