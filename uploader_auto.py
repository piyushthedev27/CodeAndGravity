import os
import time
import datetime
import json
import re
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from webdriver_manager.chrome import ChromeDriverManager
# --- CONFIGURATION ---
VERSION = "v4" # <--- CHANGE THIS TO v1, v2, OR v3
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
CHROME_PROFILE_PATH = os.path.join(SCRIPT_DIR, "automation_profile")
PROFILE_NAME = "AutomatedUpload"
VIDEO_FOLDER = os.path.join(SCRIPT_DIR, "exports", VERSION)
STATUS_FILE = os.path.join(SCRIPT_DIR, "config", f"status.{VERSION}.json")
SCHEDULE_FILE = os.path.join(SCRIPT_DIR, "config", "schedule.json")
# ---------------------
def load_status():
    """Loads the status.json file."""
    if os.path.exists(STATUS_FILE):
        with open(STATUS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_status(data):
    """Saves the data to status.json."""
    with open(STATUS_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def mark_uploaded(data, num):
    """Marks a video as uploaded in the JSON data."""
    if num in data:
        data[num]["uploaded"] = True
        data[num]["uploaded_at"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        save_status(data)

def mark_scheduled(data, num, schedule_time):
    """Marks a video as scheduled in the JSON data."""
    if num in data:
        data[num]["uploaded"] = True # We mark it true so it doesn't try to upload again
        data[num]["scheduled"] = True
        data[num]["scheduled_at"] = schedule_time
        save_status(data)

def get_next_schedule_slot(status_data):
    """Calculates the next available date and time slot.
    Rules:
    - Finds the latest already scheduled date, or uses today.
    - 2 videos per day max.
    - Specific times: 09:00 and 17:00.
    - Skips weekends (Saturday, Sunday).
    - Ensures the slot is at least 1 hour in the future.
    """
    now = datetime.datetime.now()

    # Collect all already-scheduled datetimes from status.json
    scheduled_dts = []
    for item in status_data.values():
        if item.get("scheduled") and item.get("scheduled_at"):
            try:
                # Format is "YYYY-MM-DD HH:MM"
                dt = datetime.datetime.strptime(item["scheduled_at"], "%Y-%m-%d %H:%M")
                scheduled_dts.append(dt)
            except ValueError:
                continue

    # Determine the starting date
    if scheduled_dts:
        latest_scheduled_dt = max(scheduled_dts)
        start_date = latest_scheduled_dt.date()
    else:
        start_date = now.date()

    # Define the daily slots we want to use
    daily_slots = ["09:00", "17:00"]

    # We only look ahead up to 60 days to avoid infinite loops just in case
    for i in range(60):
        check_date = start_date + datetime.timedelta(days=i)
        
        # Skip weekends (5=Saturday, 6=Sunday)
        if check_date.weekday() >= 5:
            continue

        for slot in daily_slots:
            slot_time = datetime.datetime.strptime(f"{check_date} {slot}", "%Y-%m-%d %H:%M")

            # YouTube requires scheduling at least 1 hour in the future
            if slot_time < now + datetime.timedelta(hours=1):
                continue

            # Check if this exact slot is already taken
            if slot_time in scheduled_dts:
                continue

            # Found an available slot!
            return slot_time.strftime("%Y-%m-%d"), slot_time.strftime("%H:%M")

    return None, None

def set_text_js(driver, element, text):
    """Sets text via JavaScript to support emojis/non-BMP characters."""
    # Clear existing text
    driver.execute_script("arguments[0].innerText = '';", element)
    # Set new text
    driver.execute_script("arguments[0].innerText = arguments[1];", element, text)
    # Trigger input events so YouTube registers the change
    driver.execute_script("""
        var event = new Event('input', { bubbles: true, cancelable: true });
        arguments[0].dispatchEvent(event);
    """, element)
    time.sleep(1)
def check_login(driver):
    """Checks if the user is logged into YouTube Studio."""
    print("Checking login status...")
    driver.get("https://studio.youtube.com")
    time.sleep(3)
    
    while True:
        try:
            current_url = driver.current_url
            if "login" in current_url.lower() or "signin" in current_url.lower():
                print("\n" + "!"*50)
                print("ACTION REQUIRED: Please log in to YouTube in the opened Chrome window.")
                print("The script will resume once you reach the YouTube Studio Dashboard.")
                print("!"*50 + "\n")
                
                # Wait for user to log in manually
                while "login" in driver.current_url.lower() or "signin" in driver.current_url.lower():
                    time.sleep(2)
                print("Login detected!")
                time.sleep(2)
                continue # Re-check to ensure we are on the dashboard
                
            if "studio.youtube.com" in current_url:
                print("Successfully authenticated.")
                break
        except Exception as e:
            print(f"Waiting for browser... (If you closed the window, please restart the script)")
            time.sleep(2)

def upload_video(driver, video_path, title, description, schedule_dt=None):
    """Automation logic for YouTube Studio upload (Direct or Scheduled)."""
    print(f"\n--- Processing: {os.path.basename(video_path)} ---")
    
    # Ensure we are on the dashboard
    if "studio.youtube.com" not in driver.current_url:
        print("Navigating to dashboard...")
        driver.get("https://studio.youtube.com")
        time.sleep(5)
    # Handle any potential blocking modals/popups (e.g. "What's new")
    try:
        dismiss_btns = driver.find_elements(By.XPATH, "//ytcp-button[contains(., 'Dismiss') or contains(., 'Close') or contains(., 'Got it')]")
        for btn in dismiss_btns:
            if btn.is_displayed():
                print("Dismissing popup...")
                btn.click()
                time.sleep(2)
    except:
        pass
    
    # Click 'CREATE' button
    print("Finding 'CREATE' button...")
    create_xpaths = [
        "//ytcp-button[@id='create-icon']",
        "//*[@id='create-icon']",
        "//ytcp-button[contains(., 'CREATE')]",
        "//button[contains(., 'Create')]"
    ]
    
    create_btn = None
    for xpath in create_xpaths:
        try:
            create_btn = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, xpath))
            )
            if create_btn:
                print(f"Found Create button using: {xpath}")
                create_btn.click()
                break
        except:
            continue
            
    if not create_btn:
        raise Exception("Could not find the 'CREATE' button after multiple attempts.")
    
    # Click 'Upload videos'
    print("Clicking 'Upload videos'...")
    upload_xpaths = [
        "//tp-yt-paper-item[.//yt-formatted-string[contains(text(), 'Upload')]]",
        "//tp-yt-paper-item[.//div[contains(text(), 'Upload')]]",
        "//*[contains(text(), 'Upload videos')]"
    ]
    
    upload_clicked = False
    for xpath in upload_xpaths:
        try:
            upload_btn = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, xpath))
            )
            upload_btn.click()
            upload_clicked = True
            break
        except:
            continue
            
    if not upload_clicked:
        raise Exception("Could not find 'Upload' item in the Create menu.")
    
    # Upload File
    print("Selecting file...")
    file_input = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.XPATH, "//input[@type='file']"))
    )
    file_input.send_keys(os.path.abspath(video_path))
    
    print("File selected. Waiting for upload dialog...")
    
    # Set Title
    print("Setting title...")
    title_xpaths = [
        "//div[@id='title-textarea']//div[@id='textbox']",
        "//ytcp-social-suggestions-textbox[@id='title-textarea']//div[@id='textbox']",
        "//div[@aria-label='Add a title that describes your video (type @ to mention a channel)']"
    ]
    
    title_box = None
    for xpath in title_xpaths:
        try:
            title_box = WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.XPATH, xpath))
            )
            break
        except:
            continue
            
    if not title_box:
        raise Exception("Could not find the Title textbox.")
    
    time.sleep(2)
    set_text_js(driver, title_box, title)
    print(f"Title set: {title}")
    
    # Set Description
    print("Setting description...")
    desc_xpaths = [
        "//div[@id='description-textarea']//div[@id='textbox']",
        "//ytcp-social-suggestions-textbox[@id='description-textarea']//div[@id='textbox']",
        "//div[@aria-label='Tell viewers about your video (type @ to mention a channel)']"
    ]
    
    desc_box = None
    for xpath in desc_xpaths:
        try:
            desc_box = driver.find_element(By.XPATH, xpath)
            break
        except:
            continue
            
    if desc_box:
        set_text_js(driver, desc_box, description)
        print("Description set.")
    else:
        print("Warning: Could not find Description box.")
    
    # Select "No, it's not made for kids" (Mandatory)
    print("Setting audience (No, it's not made for kids)...")
    try:
        # YouTube uses a scrollable container inside the dialog
        driver.execute_script("document.querySelector('#scrollable-content').scrollTo(0, 1000);")
        time.sleep(3)
        
        not_for_kids_xpaths = [
            "//tp-yt-paper-radio-button[@name='VIDEO_MADE_FOR_KIDS_NOT_MFK']",
            "//tp-yt-paper-radio-button[@name='VIDEO_MADE_FOR_KIDS_NOT_MADE_FOR_KIDS']",
            "//tp-yt-paper-radio-button[contains(., \"No, it's not 'Made for Kids'\")]"
        ]
        
        selected = False
        for xpath in not_for_kids_xpaths:
            try:
                # Target the radio button
                radio_btn = WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.XPATH, xpath))
                )
                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", radio_btn)
                time.sleep(2)
                
                # Sometimes clicking the main element doesn't work for paper-radio-button
                # Try clicking the radio container inside it
                try:
                    radio_container = radio_btn.find_element(By.ID, "radioContainer")
                    driver.execute_script("arguments[0].click();", radio_container)
                except:
                    # Fallback to direct script click on the radio button itself
                    driver.execute_script("arguments[0].click();", radio_btn)
                
                print("Audience clicked. Verifying...")
                time.sleep(1)
                
                # Check if it's actually selected (using aria-checked or checked property)
                is_checked = radio_btn.get_attribute("aria-checked") == "true" or radio_btn.get_attribute("checked")
                if is_checked:
                    print("Audience successfully set to 'Not for kids'.")
                    selected = True
                    break
                else:
                    print("Selection not registered, trying next XPath...")
            except:
                continue
                
        if not selected:
            print("Warning: Could not verify 'Not for kids' selection. Proceeding anyway...")
            
    except Exception as e:
        print(f"Warning: Could not handle audience selection: {str(e)}")
    
    # Progress through 'Next' buttons
    # Flow: Details -> Video elements -> Checks -> Visibility
    # So we click 'Next' 3 times
    for i in range(3):
        print(f"Clicking 'Next' ({i+1}/3)...")
        try:
            # Wait for next button and click it
            next_btn = WebDriverWait(driver, 15).until(
                EC.element_to_be_clickable((By.ID, "next-button"))
            )
            driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", next_btn)
            time.sleep(1)
            next_btn.click()
            
            # Brief wait for UI transition
            time.sleep(3)
            
            # Handle potential "Check" or "Video elements" delay
            if i == 2: # After 3rd click, we should be headed to Visibility
                print("Checking if we reached Visibility tab...")
                try:
                    WebDriverWait(driver, 10).until(
                        EC.presence_of_element_located((By.XPATH, "//div[contains(text(), 'Visibility') or contains(text(), 'Save or publish')]"))
                    )
                except:
                    print("Visibility header not found yet, waiting a bit longer...")
                    time.sleep(3)
        except Exception as e:
            print(f"Error clicking Next ({i+1}): {str(e)}")
            # Try a click via JS as fallback
            try:
                driver.execute_script("document.getElementById('next-button').click();")
                time.sleep(2)
            except:
                pass
    
    # Visibility / Scheduling
    if schedule_dt:
        target_date, target_time = schedule_dt
        print(f"Scheduling for: {target_date} at {target_time}...")

        try:
            # STEP 1: Click the "Schedule" radio button to expand the date/time pickers
            print("Clicking 'Schedule' radio button...")
            schedule_radio_xpaths = [
                "//tp-yt-paper-radio-button[@name='SCHEDULE']",
                "//tp-yt-paper-radio-button[@name='SCHEDULED']",
                "//tp-yt-paper-radio-button[contains(., 'Schedule')]",
                "//ytcp-visibility-radio-button[@value='SCHEDULED']",
                "//*[@id='schedule-radio-button']",
                "//div[@id='schedule-section']//tp-yt-paper-radio-button"
            ]
            schedule_radio = None
            for xpath in schedule_radio_xpaths:
                try:
                    schedule_radio = WebDriverWait(driver, 5).until(
                        EC.presence_of_element_located((By.XPATH, xpath))
                    )
                    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", schedule_radio)
                    time.sleep(1)
                    
                    # Try clicking the label or container if direct click fails
                    try:
                        radio_label = schedule_radio.find_element(By.ID, "radioLabel")
                        driver.execute_script("arguments[0].click();", radio_label)
                    except:
                        driver.execute_script("arguments[0].click();", schedule_radio)
                        
                    print(f"  Clicked Schedule radio via: {xpath}")
                    time.sleep(2)
                    break
                except:
                    continue

            if not schedule_radio:
                raise Exception("Could not find the 'Schedule' radio button.")

            # STEP 2: Set the Date
            print(f"  Setting date: {target_date}...")
            # Convert to MM/DD/YYYY which is the YouTube Studio format
            dt_obj = datetime.datetime.strptime(target_date, "%Y-%m-%d")
            date_str_yt = dt_obj.strftime("%b %d, %Y")  # e.g. "Feb 25, 2026"

            date_input_xpaths = [
                "//ytcp-date-picker//input",
                "//input[@placeholder='MM/DD/YYYY']",
                "//input[contains(@class, 'date')]",
            ]
            date_input = None
            for xpath in date_input_xpaths:
                try:
                    date_input = WebDriverWait(driver, 8).until(
                        EC.element_to_be_clickable((By.XPATH, xpath))
                    )
                    break
                except:
                    continue

            if date_input:
                date_input.click()
                time.sleep(0.5)
                date_input.send_keys(Keys.CONTROL + "a")
                date_input.send_keys(Keys.BACKSPACE)
                # Type in MM/DD/YYYY format
                date_input.send_keys(dt_obj.strftime("%m/%d/%Y"))
                date_input.send_keys(Keys.ENTER)
                time.sleep(1)
                print(f"  Date entered.")
            else:
                print("  Warning: Date input not found.")

            # STEP 3: Set the Time
            print(f"  Setting time: {target_time}...")
            # Convert 24h "HH:MM" to 12h "HH:MM AM/PM" for YouTube
            time_obj = datetime.datetime.strptime(target_time, "%H:%M")
            time_str_12h = time_obj.strftime("%I:%M %p")  # e.g. "05:00 PM"

            time_input_xpaths = [
                "//ytcp-datetime-picker//input[@aria-label='Hour']",
                "//input[@aria-label='Hour']",
                "//ytcp-form-input-text[.//input[@aria-label='Hour']]//input",
                "//input[@class='time-picker-input']",
                "//ytcp-datetime-picker//ytcp-form-input-text//input",
            ]
            time_input = None
            for xpath in time_input_xpaths:
                try:
                    time_input = WebDriverWait(driver, 8).until(
                        EC.element_to_be_clickable((By.XPATH, xpath))
                    )
                    break
                except:
                    continue

            if time_input:
                # Type the time (Youtube usually wants exact format like "5:00 PM")
                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", time_input)
                time_input.click()
                time.sleep(1)
                
                # Clear and type
                time_input.send_keys(Keys.CONTROL + "a")
                time_input.send_keys(Keys.BACKSPACE)
                time_input.send_keys(time_str_12h)
                time_input.send_keys(Keys.ENTER)
                time.sleep(1)
                
                # Double check - sometimes needed to close the dropdown
                driver.execute_script("document.body.click();")
                time.sleep(1)
                print(f"  Time entered: {time_str_12h}")
            else:
                print("  Warning: Time input not found. YouTube may use its own current time.")

            print(f"Schedule set: {target_date} at {target_time}")

        except Exception as e:
            print(f"Warning: Scheduling UI error: {str(e)}")
            print("Proceeding — video may have defaulted to a different visibility.")

    else:
        # Set Visibility to Public (Direct Upload)
        print("Setting visibility to Public...")
        try:
            # First ensure "Save or publish" is selected if it's a separate top-level radio
            try:
                save_publish_radio = driver.find_element(By.XPATH, "//tp-yt-paper-radio-button[@name='SAVE_OR_PUBLISH']")
                if save_publish_radio.get_attribute("aria-checked") != "true":
                    driver.execute_script("arguments[0].click();", save_publish_radio)
                    time.sleep(1)
            except:
                pass

            public_radio_xpaths = [
                "//tp-yt-paper-radio-button[@name='PUBLIC']",
                "//tp-yt-paper-radio-button[contains(., 'Public')]",
                "//*[@id='public-radio-button']"
            ]
            
            public_radio = None
            for xpath in public_radio_xpaths:
                try:
                    public_radio = WebDriverWait(driver, 10).until(
                        EC.element_to_be_clickable((By.XPATH, xpath))
                    )
                    # Click via JS for reliability
                    driver.execute_script("arguments[0].click();", public_radio)
                    print(f"Visibility set to Public via: {xpath}")
                    break
                except:
                    continue
        except Exception as e:
            print(f"Error setting visibility: {str(e)}")
    
    # Wait for upload, processing, and checks to complete
    print("Waiting for upload, processing, and CHECKS to finish...")
    start_wait = time.time()
    while True:
        try:
            # More aggressive XPATHs for the status info
            status_xpaths = [
                "//span[contains(@class, 'progress-label')]",
                "//div[contains(@class, 'footer-progress-info')]",
                "//ytcp-video-upload-progress",
                "//div[contains(@class, 'progress-info-area')]"
            ]
            
            status_text = ""
            for xpath in status_xpaths:
                elements = driver.find_elements(By.XPATH, xpath)
                if elements and elements[0].text.strip():
                    status_text = elements[0].text
                    break
            
            # If no status text found, check if the Checks tab has a "complete" icon
            if not status_text:
                try:
                    # YouTube often shows a checkmark icon when finished
                    checks_tab = driver.find_element(By.XPATH, "//ytcp-stepper-item[@step-name='CHECK']//div[contains(@class, 'step-badge')]")
                    if "finished" in checks_tab.get_attribute("class") or "complete" in checks_tab.get_attribute("class"):
                        print("\nChecks complete (detected via icon).")
                        break
                except:
                    pass
            # Keywords that mean we should keep waiting
            waiting_keywords = ["Uploading", "Processing", "Checking", "minute left", "minutes left", "Checks running"]
            
            should_wait = any(kw.lower() in status_text.lower() for kw in waiting_keywords)
            
            if should_wait:
                print(f"Status: {status_text}                      ", end="\r")
                time.sleep(10)
            elif status_text and ("complete" in status_text.lower() or "finished" in status_text.lower()):
                print(f"\nFinal Status: {status_text} - Complete.")
                break
            elif time.time() - start_wait > 30 and not status_text:
                # If we've waited 30s and still see nothing, assume it's settled or moved on
                print("\nNo status detected for 30s - Assuming ready.")
                break
            else:
                if status_text:
                    print(f"Status: {status_text} - Proceeding.")
                break
                
        except Exception as e:
            time.sleep(5)
            continue
    # Final Publish / Schedule Button
    print("Clicking 'Schedule' or 'Publish'...")
    try:
        # Both use #done-button
        done_btn = WebDriverWait(driver, 15).until(
            EC.element_to_be_clickable((By.ID, "done-button"))
        )
        done_btn.click()
        print("Successfully completed flow!")
    except Exception as e:
        print(f"Error clicking finish button: {str(e)}")
    
    time.sleep(10)
    
    # Go back to dashboard to clear any modals
    driver.get("https://studio.youtube.com")
    time.sleep(3)
def main():
    options = Options()
    options.add_argument(f"--user-data-dir={CHROME_PROFILE_PATH}")
    options.add_argument(f"--profile-directory={PROFILE_NAME}")
    
    # Fix for DevToolsActivePort error
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--remote-debugging-port=9222")
    
    # Background options
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    
    try:
        # Initial login check
        check_login(driver)
        
        # User Mode Selection
        print("\n" + "="*30)
        print("UPLOAD MODE SELECTION")
        print("1. Direct Upload (Public)")
        print("2. Scheduled Upload (based on schedule.json)")
        print("="*30)
        choice = input("Select mode (1 or 2): ").strip()
        mode = "SCHEDULED" if choice == "2" else "DIRECT"
        print(f"Mode set to: {mode}\n")

        status_data = load_status()
        pending_ids = [k for k, v in status_data.items() if v.get('recorded') and not v.get('uploaded')]
        
        if not pending_ids:
            print("No new recorded videos to upload.")
            return

        for video_id in pending_ids:
            video = status_data[video_id]
            video_path = video.get('export_path')
            
            if not video_path or not os.path.exists(video_path):
                video_path = os.path.join(VIDEO_FOLDER, video.get('file', ''))
                if not os.path.exists(video_path):
                    print(f"Warning: File not found for {video_id}: {video_path}")
                    continue
                
            try:
                if mode == "SCHEDULED":
                    date_str, time_str = get_next_schedule_slot(status_data)
                    if not date_str:
                        print("Error: Could not find an available scheduling slot.")
                        break
                    
                    upload_video(driver, video_path, video['title'], video['description'], schedule_dt=(date_str, time_str))
                    mark_scheduled(status_data, video_id, f"{date_str} {time_str}")
                    print(f"Scheduled: {video['title']} ({video_id}) for {date_str} {time_str}")
                else:
                    upload_video(driver, video_path, video['title'], video['description'])
                    mark_uploaded(status_data, video_id)
                    print(f"Published: {video['title']} ({video_id})")
                
            except Exception as e:
                print(f"Process failed for {video_id}: {str(e)}")
                driver.get("https://studio.youtube.com")
                time.sleep(5)
            
            time.sleep(3)
            
    finally:
        print("\nAll tasks finished. Closing browser...")
        driver.quit()
if __name__ == "__main__":
    main()
