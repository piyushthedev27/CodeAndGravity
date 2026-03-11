import os
import json

base_dir = r"d:\Piyush Dev\Development\Python\Automated Physics"
manifest_path = os.path.join(base_dir, "config", "simulations_manifest.json")
config_dir = os.path.join(base_dir, "config")

def generate_descriptions():
    if not os.path.exists(manifest_path):
        print(f"Manifest not found at {manifest_path}")
        return

    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    versions = ["v1", "v2", "v3", "v4", "v5"]
    
    # Generic hashtags requested by user
    hashtags = "#shorts #physics #trending #simulation #codeandgravity #science"

    for v in versions:
        status_path = os.path.join(config_dir, f"status.{v}.json")
        if not os.path.exists(status_path):
            print(f"Status file not found: {status_path}")
            continue

        with open(status_path, "r", encoding="utf-8") as f:
            status_data = json.load(f)

        manifest_list = manifest.get(v, [])
        # Create a lookup for manifest entries by number
        manifest_lookup = {sim["num"]: sim for sim in manifest_list}

        updated_count = 0
        for sim_id, status_entry in status_data.items():
            manifest_entry = manifest_lookup.get(sim_id)
            if manifest_entry:
                title = manifest_entry.get("title", status_entry.get("title", "Simulation"))
                mood = manifest_entry.get("mood", "cool")
                special = manifest_entry.get("special_mechanic", "Check out this amazing physics interaction.")
                
                # Construct description
                description = f"Watch this {mood} physics simulation: {title}. {special}\n\n{hashtags}"
                
                status_entry["description"] = description
                updated_count += 1
            else:
                # Fallback if not in manifest
                if "description" not in status_entry or not status_entry["description"]:
                   status_entry["description"] = f"Amazing physics simulation: {status_entry.get('title', 'Simulation')}\n\n{hashtags}"
                   updated_count += 1

        with open(status_path, "w", encoding="utf-8") as f:
            json.dump(status_data, f, indent=4, ensure_ascii=False)
        
        print(f"Updated {updated_count} descriptions in {status_path}")

if __name__ == "__main__":
    generate_descriptions()
    print("Done generating descriptions.")
