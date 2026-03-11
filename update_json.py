import os
import json
import glob
import re
from datetime import datetime

base_dir = r"d:\Piyush Dev\Development\Python\Automated Physics"
exports_dir = os.path.join(base_dir, "exports")
config_dir = os.path.join(base_dir, "config")

# Regex to parse something like 01_orbital_slingshot_v1_20260310_230449.webm
# We need the prefix `01`, date `20260310`, time `230449`
pattern = re.compile(r"^(\d{2})_.*_v\d+_(\d{8})_(\d{6})\.webm$")

for v_folder in ["v1", "v2", "v3", "v4", "v5"]:
    json_path = os.path.join(config_dir, f"status.{v_folder}.json")
    if not os.path.exists(json_path):
        continue
    
    with open(json_path, "r") as f:
        data = json.load(f)
    
    updated = False
    v_export_dir = os.path.join(exports_dir, v_folder)
    if os.path.exists(v_export_dir):
        for webm_file in os.listdir(v_export_dir):
            if webm_file.endswith(".webm"):
                match = pattern.match(webm_file)
                if match:
                    sim_id = match.group(1)
                    date_str = match.group(2)
                    time_str = match.group(3)
                    
                    # Format date to YYYY-MM-DD
                    formatted_date = f"{date_str[:4]}-{date_str[4:6]}-{date_str[6:]}"
                    # Format time to HH:MM:SS
                    formatted_time = f"{time_str[:2]}:{time_str[2:4]}:{time_str[4:]}"
                    
                    if sim_id in data:
                        data[sim_id]["recorded"] = True
                        data[sim_id]["file"] = webm_file
                        data[sim_id]["date"] = formatted_date
                        data[sim_id]["export_path"] = f"exports/{v_folder}/{webm_file}"
                        data[sim_id]["recorded_at"] = f"{formatted_date} {formatted_time}"
                        updated = True
    
    if updated:
        with open(json_path, "w") as f:
            json.dump(data, f, indent=4)
        print(f"Updated {json_path}")
    else:
        print(f"No updates for {json_path}")

print("Done")
