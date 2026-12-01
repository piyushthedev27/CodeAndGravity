import os
import sys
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
from chrome_driver import service as chrome_service
try: sys.stdout.reconfigure(encoding='utf-8', errors='replace')  # titles contain emoji; cp1252 consoles crash on them
except Exception: pass
# --- CONFIGURATION ---
VERSION = sys.argv[1] if len(sys.argv) > 1 else "v1"  # usage: python tools/youtube_upload.py v1
SCRIPT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # project root (this file lives in tools/)
CHROME_PROFILE_PATH = os.path.join(SCRIPT_DIR, "automation_profile")
PROFILE_NAME = "AutomatedUpload"
VIDEO_FOLDER = os.path.join(SCRIPT_DIR, "exports", VERSION)
STATUS_FILE = os.path.join(SCRIPT_DIR, "config", f"status.{VERSION}.json")
SCHEDULE_FILE = os.path.join(SCRIPT_DIR, "config", "schedule.json")
CHANNEL_ID = "UCBdYaXe_y7O38bzZJSzQxTA"      # @codeandgravity; another channel's script must set its own id here (KathaFold schedule_new.py does)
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

def set_schedule(driver, date_str, time_str):
    """New Studio UI: collapsed 'Schedule' card -> date dropdown + time box. Fill both, then read them back."""
    _d = datetime.datetime.strptime(date_str, "%Y-%m-%d"); want_date = f"{_d:%b} {_d.day}, {_d:%Y}"   # Oct 22, 2026 / Nov 1, 2026 (Studio does not pad the day)
    want_time = datetime.datetime.strptime(time_str, "%H:%M").strftime("%I:%M %p").lstrip("0")   # 5:00 PM
    print(f"Scheduling for: {want_date} at {want_time}...")
    driver.execute_script("arguments[0].click();", WebDriverWait(driver, 15).until(
        EC.presence_of_element_located((By.ID, "second-container-expand-button"))))
    time.sleep(2)
    sched = driver.find_element(By.XPATH, "//ytcp-visibility-scheduler[not(@hidden)]")
    # time box: the visible <input> whose value looks like '12:00 AM'
    time_in = next(i for i in sched.find_elements(By.TAG_NAME, "input") if i.is_displayed() and re.search(r"\d+:\d+", i.get_attribute("value") or ""))
    def type_into(box, text):
        driver.execute_script("arguments[0].focus(); arguments[0].select();", box)      # JS focus: overlays can't intercept it
        box.send_keys(Keys.CONTROL + "a"); box.send_keys(text); box.send_keys(Keys.ENTER); time.sleep(1.5)
    type_into(time_in, want_time)
    # date: click the date dropdown, then type into the box that opens (the one holding a date like 'Oct 23, 2026')
    trig = next(e for e in sched.find_elements(By.XPATH, ".//*[self::ytcp-text-dropdown-trigger or @id='datepicker-trigger' or self::ytcp-dropdown-trigger]") if e.is_displayed())
    driver.execute_script("arguments[0].click();", trig); time.sleep(1.5)
    date_in = next(i for i in driver.find_elements(By.TAG_NAME, "input") if i.is_displayed() and re.search(r"[A-Za-z]{3} \d{1,2}, \d{4}", i.get_attribute("value") or ""))
    type_into(date_in, want_date)
    # read back what Studio now has
    text = sched.text
    got_time = next(i.get_attribute("value") for i in sched.find_elements(By.TAG_NAME, "input") if i.is_displayed() and re.search(r"\d+:\d+", i.get_attribute("value") or ""))
    if want_date not in text or re.sub(r"\s", "", got_time).lower() != re.sub(r"\s", "", want_time).lower():
        driver.save_screenshot(os.path.join(SCRIPT_DIR, "qa_out", "schedule_mismatch.png"))
        raise Exception(f"Schedule not set: wanted {want_date} {want_time}, page shows {text!r} / {got_time!r}")
    print(f"Schedule set and verified: {want_date} {got_time}")


def upload_video(driver, video_path, title, description, schedule_dt=None, visibility="PUBLIC", thumbnail=None, made_for_kids=False):   # visibility: PUBLIC / UNLISTED / PRIVATE (long videos use tools/upload_long.py)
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
    
    # Open the upload dialog directly (the Create -> Upload menu changes often; this URL is stable)
    print("Opening upload dialog...")
    driver.get("https://www.youtube.com/upload")
    WebDriverWait(driver, 30).until(EC.presence_of_element_located((By.XPATH, "//input[@type='file']")))

    # Upload File
    print("Selecting file...")
    file_input = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.XPATH, "//input[@type='file']"))
    )
    if CHANNEL_ID not in driver.current_url:      # one Google login holds both channels: never upload to the wrong one
        raise Exception(f"Upload page is not on channel {CHANNEL_ID} ({driver.current_url}); NOT uploading")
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

    if thumbnail:                                              # long videos only; needs a phone-verified channel
        try:
            driver.find_element(By.CSS_SELECTOR, "ytcp-uploads-dialog input#file-loader, ytcp-uploads-dialog input[type='file'][accept*='image']").send_keys(os.path.abspath(thumbnail))
            time.sleep(5)
            print("Thumbnail file sent (check it in Studio).")
        except Exception as e:
            print(f"Warning: thumbnail NOT set, add it by hand in Studio ({type(e).__name__}).")

    # Audience (mandatory): "not made for kids" unless the caller says otherwise
    audience = "Made for kids" if made_for_kids else "Not for kids"
    print(f"Setting audience ({audience})...")
    selected = False
    try:
        # YouTube uses a scrollable container inside the dialog
        driver.execute_script("document.querySelector('#scrollable-content').scrollTo(0, 1000);")
        time.sleep(3)
        
        audience_xpaths = ["//tp-yt-paper-radio-button[@name='VIDEO_MADE_FOR_KIDS_MFK']"] if made_for_kids else [
            "//tp-yt-paper-radio-button[@name='VIDEO_MADE_FOR_KIDS_NOT_MFK']",
            "//tp-yt-paper-radio-button[@name='VIDEO_MADE_FOR_KIDS_NOT_MADE_FOR_KIDS']",
            "//tp-yt-paper-radio-button[contains(., \"No, it's not 'Made for Kids'\")]"
        ]
        
        for xpath in audience_xpaths:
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
                    print(f"Audience successfully set to '{audience}'.")
                    selected = True
                    break
                else:
                    print("Selection not registered, trying next XPath...")
            except:
                continue
                
        if not selected:
            print(f"Warning: Could not verify '{audience}' selection.")
            
    except Exception as e:
        print(f"Warning: Could not handle audience selection: {str(e)}")
    
    if made_for_kids and not selected: raise Exception("could not select 'Made for kids'; NOT continuing")
    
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
            try: driver.save_screenshot(os.path.join(SCRIPT_DIR, "logs", f"next_fail_{i+1}.png"))   # what the dialog looked like when 'Next' was not clickable
            except Exception: pass
            # Try a click via JS as fallback
            try:
                driver.execute_script("document.getElementById('next-button').click();")
                time.sleep(2)
            except:
                pass
    
    # Visibility / Scheduling
    if schedule_dt:
        set_schedule(driver, *schedule_dt)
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
                f"//tp-yt-paper-radio-button[@name='{visibility}']",
                f"//tp-yt-paper-radio-button[contains(., '{visibility.title()}')]"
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
        if time.time() - start_wait > 1200: raise Exception("upload/checks did not finish in 20 minutes; NOT publishing (stalled upload)")   # a stalled upload used to hang the whole run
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
            
            low = status_text.lower()                              # HD is the last background step: the file is up and playable, and this text can sit there for 20+ minutes
            if "processing up to hd" in low and "uploading" not in low and "check" not in low.replace("checks complete", ""):
                print(f"\nStatus: {status_text} - upload done, only HD processing left. Proceeding.")
                break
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
                if not status_text: time.sleep(2); continue            # progress text not on screen yet: leaving now can strand a Draft
                print(f"Status: {status_text} - Proceeding.")
                break
                
        except Exception as e:
            time.sleep(5)
            continue
    # SAFETY GATE: never publish/schedule unless the dialog really shows our title and the button does what we expect.
    os.makedirs(os.path.join(SCRIPT_DIR, "qa_out"), exist_ok=True)
    driver.save_screenshot(os.path.join(SCRIPT_DIR, "qa_out", f"upload_{os.path.basename(video_path)}.png"))
    dialog_text = driver.execute_script("return document.querySelector('ytcp-uploads-dialog').innerText;")
    if title.strip() not in dialog_text:
        raise Exception(f"Title not shown in the upload dialog; NOT publishing.")
    btn_text = driver.execute_script("return document.querySelector('#done-button').innerText;").strip().lower()
    want = "schedule" if schedule_dt else "publish"
    if want not in btn_text and not (not schedule_dt and (btn_text == "done" or (visibility != "PUBLIC" and btn_text == "save"))):
        raise Exception(f"Primary button says {btn_text!r}, expected {want!r}; NOT clicking it.")
    print(f"Verified: title is in the dialog and the button says {btn_text!r}.")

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
    
    service = chrome_service()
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
        choice = os.environ.get("UPLOAD_MODE") or input("Select mode (1 or 2): ").strip()   # UPLOAD_MODE=2 -> scheduled, no prompt (used when run by Claude)
        mode = "SCHEDULED" if choice == "2" else "DIRECT"
        print(f"Mode set to: {mode}\n")

        status_data = load_status()
        pending_ids = [k for k, v in status_data.items() if v.get('recorded') and not v.get('uploaded')]
        if len(sys.argv) > 2: pending_ids = [k for k in pending_ids if k in sys.argv[2:]]   # e.g. python tools/youtube_upload.py v1 01
        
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
                    plan = video.get("plan_slot")          # explicit best-time slot chosen for this video (YYYY-MM-DD HH:MM)
                    if plan and datetime.datetime.strptime(plan, "%Y-%m-%d %H:%M") >= datetime.datetime.now() + datetime.timedelta(hours=1):
                        date_str, time_str = plan.split(" ")
                    else:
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
