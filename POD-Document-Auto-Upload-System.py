# SSL Fix - ADD THIS AT THE VERY TOP
import ssl

ssl._create_default_https_context = ssl._create_unverified_context

import os

os.environ['PYTHONHTTPSVERIFY'] = '0'

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import easyocr
from PIL import Image
import sqlite3
import re
import time
from datetime import datetime

# ============ SETTINGS ============
LOGIN_URL = "https://nccsroadexpress.com/NCCS/"
FORM_URL = ""

USERNAME = ""
PASSWORD = ""

IMAGE_FOLDER = r"E:\pod"
DATABASE_PATH = r"E:\pod\cn_database.db"

# ⚡ OCR Speed Setting

OCR_MAX_WIDTH = 1400  



print("\n" + "=" * 60)
print("🚀 NCCS POD AUTO - FAST OCR + UPLOAD")
print("=" * 60)
print(f"📁 Folder: {IMAGE_FOLDER}")
print("=" * 60)

# 🔧 Initialize EasyOCR
print("\n🔄 Loading OCR engine...")
reader = easyocr.Reader(['en'], gpu=False)
print("✅ OCR ready!")


# ============ DATABASE ============
def create_database():
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS cn_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            image_path TEXT NOT NULL,
            image_name TEXT NOT NULL,
            cn_number TEXT NOT NULL,
            detection_method TEXT DEFAULT 'full_image',
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            uploaded_at TIMESTAMP,
            UNIQUE(image_path, cn_number)
        )
    ''')

    conn.commit()
    conn.close()


def add_cn_to_db(image_path, cn_number, method="full_image"):
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()

    try:
        cursor.execute(
            "INSERT OR IGNORE INTO cn_data (image_path, image_name, cn_number, detection_method) VALUES (?, ?, ?, ?)",
            (image_path, os.path.basename(image_path), str(cn_number), method)
        )
        conn.commit()
        inserted = cursor.rowcount > 0
    except:
        inserted = False

    conn.close()
    return inserted


def get_pending_uploads():
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()

    cursor.execute('''
        SELECT image_path, cn_number
        FROM cn_data 
        WHERE status = 'pending'
        ORDER BY image_path
    ''')

    results = cursor.fetchall()
    conn.close()

    image_cn_mapping = {}
    for row in results:
        image_path = row[0]
        cn = row[1]

        if image_path not in image_cn_mapping:
            image_cn_mapping[image_path] = []
        image_cn_mapping[image_path].append(cn)

    return image_cn_mapping


def update_cn_status(cn_number, status):
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE cn_data SET status = ?, uploaded_at = ? WHERE cn_number = ?",
        (status, datetime.now(), str(cn_number))
    )

    conn.commit()
    conn.close()


def get_stats():
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT status, COUNT(*) FROM cn_data GROUP BY status")
    stats = dict(cursor.fetchall())

    cursor.execute("SELECT COUNT(DISTINCT image_path) FROM cn_data")
    total_images = cursor.fetchone()[0]

    cursor.execute("SELECT detection_method, COUNT(*) FROM cn_data GROUP BY detection_method")
    method_stats = dict(cursor.fetchall())

    conn.close()
    return stats, total_images, method_stats


def clear_database():
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM cn_data")
    conn.commit()
    conn.close()


# ============ IMAGE RESIZE HELPER ============

def get_resized_image_path(image_path):
    
    try:
        img = Image.open(image_path)
        orig_width, orig_height = img.size

        
        if orig_width <= OCR_MAX_WIDTH:
            return image_path, False 

        # Resize with aspect ratio maintained
        ratio = OCR_MAX_WIDTH / orig_width
        new_width = OCR_MAX_WIDTH
        new_height = int(orig_height * ratio)

        img_resized = img.resize((new_width, new_height), Image.LANCZOS)

        
        base, ext = os.path.splitext(image_path)
        temp_path = base + "_temp_ocr" + ext
        img_resized.save(temp_path, quality=95)

        return temp_path, True

    except Exception as e:
        return image_path, False  


def cleanup_temp(temp_path):
    """OCR ke baad temp file delete karo"""
    try:
        if os.path.exists(temp_path):
            os.remove(temp_path)
    except:
        pass


# ============ OCR METHODS ============

def run_ocr_once(image_path):
   
    temp_created = False
    ocr_path = image_path

    try:
        # Step 1: Resize if needed
        ocr_path, temp_created = get_resized_image_path(image_path)

        # Step 2: Single OCR call 
        results = reader.readtext(ocr_path)

        return results

    except Exception as e:
        return []

    finally:
      
        if temp_created and ocr_path != image_path:
            cleanup_temp(ocr_path)


def method1_from_results(ocr_results):
   
    try:
        all_text = ""
        for detection in ocr_results:
            text = detection[1]
            all_text += " " + text

        # Find CN pattern: 9 digits starting with 100
        cn_pattern = r'10[0-9]{7}'
        cn_numbers = re.findall(cn_pattern, all_text)

        # Also try without spaces
        all_text_no_space = all_text.replace(" ", "")
        cn_numbers += re.findall(cn_pattern, all_text_no_space)

        valid_cns = list(set(cn_numbers))
        return valid_cns

    except Exception as e:
        return []


def method2_from_results(ocr_results, image_path):

    try:
        img = Image.open(image_path)
        img_width, img_height = img.size

        numbers_with_score = []

        for detection in ocr_results:
            bbox = detection[0]
            text = detection[1]

            center_x = (bbox[0][0] + bbox[2][0]) / 2
            center_y = (bbox[0][1] + bbox[2][1]) / 2

            clean_text = text.replace(" ", "").replace("-", "").replace(".", "")

            found_numbers = re.findall(r'\d{6,8}', clean_text)

            for num in found_numbers:
                # Skip invalid numbers
                if num.startswith('0'):
                    continue
                if num in ['123456', '654321', '111111', '000000']:
                    continue
                if (num.startswith('2020') or num.startswith('2021') or num.startswith('2022') or
                        num.startswith('2023') or num.startswith('2024') or num.startswith('2025') or
                        num.startswith('2026')):
                    continue

                # Position score — top-right preferred
                x_score = center_x / img_width
                y_score = 1 - (center_y / img_height)
                position_score = (x_score * 0.6) + (y_score * 0.4)

                numbers_with_score.append({
                    'number': num,
                    'score': position_score,
                    'x': center_x,
                    'y': center_y
                })

        if not numbers_with_score:
            return []

        # Sort by score (highest = top-right)
        numbers_with_score.sort(key=lambda x: x['score'], reverse=True)

        # ✅ Sirf TOP scored CN return karo
        return [numbers_with_score[0]['number']]

    except Exception as e:
        return []


def extract_cn_numbers(image_path):
   

    # ⚡ SINGLE OCR CALL for both methods
    ocr_results = run_ocr_once(image_path)

    if not ocr_results:
        return [], "none", "none"

    # METHOD 1: Standard 100XXXXXXX CN numbers
    cns1 = method1_from_results(ocr_results)

    if cns1:
       
        return cns1, "full_image", f"M1({len(cns1)})"

    # M1 fail — M2 try karo 
    cns2 = method2_from_results(ocr_results, image_path)

    if cns2:
        return cns2, "manual_slip", f"M2({len(cns2)})"

    return [], "none", "none"


def scan_images():
    print("\n" + "=" * 60)
    print("📷 STEP 1: SCANNING IMAGES (FAST OCR)")
    print("=" * 60)
    print("   ⚡ Single OCR pass per image (no double scanning)")
    print("   ⚡ Auto resize for large images")
    print("   M1 = Standard CN (100XXXXXXX) → Fast track")
    print("   M2 = Manual Slip (6-8 digits)  → Only if M1 fails")
    print("-" * 60)

    if not os.path.exists(IMAGE_FOLDER):
        print(f"❌ Folder not found: {IMAGE_FOLDER}")
        return 0, {}

    extensions = ('.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.gif')

    images = []
    for file in os.listdir(IMAGE_FOLDER):
        if file.lower().endswith(extensions) and not file.startswith("_temp"):
            images.append(os.path.join(IMAGE_FOLDER, file))

    if not images:
        print(f"❌ No images found!")
        return 0, {}

    print(f"\n📁 Found {len(images)} images")
    print("-" * 60)

    total_cn = 0
    new_cn = 0
    scan_results = {}

    for i, image_path in enumerate(images):
        image_name = os.path.basename(image_path)
        print(f"\n[{i + 1}/{len(images)}] 🔍 {image_name}")

        cn_numbers, primary_method, method_info = extract_cn_numbers(image_path)

        scan_results[image_name] = {
            "found": len(cn_numbers),
            "new": 0,
            "exists": 0,
            "method": method_info
        }

        if cn_numbers:
            print(f"   ✅ Found: {len(cn_numbers)} CNs [{method_info}]")

            for cn in cn_numbers:
                total_cn += 1
                if add_cn_to_db(image_path, cn, primary_method):
                    new_cn += 1
                    scan_results[image_name]["new"] += 1
                    print(f"      ✓ {cn}")
                else:
                    scan_results[image_name]["exists"] += 1
                    print(f"      ⚠ {cn} (exists)")
        else:
            print(f"   ⚠ No CN found")

    print("\n" + "=" * 60)
    print("📊 SCAN COMPLETE")
    print("=" * 60)
    print(f"   Images scanned: {len(images)}")
    print(f"   Total CN found: {total_cn}")
    print(f"   New CN added: {new_cn}")
    print("=" * 60)

    return new_cn, scan_results


# ============ SELENIUM ============
def create_driver():
    chrome_options = Options()
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    driver = webdriver.Chrome(options=chrome_options)
    driver.maximize_window()
    return driver


def do_login(driver):
    print("\n🔐 Logging in...")
    driver.get(LOGIN_URL)
    time.sleep(3)

    try:
        wait = WebDriverWait(driver, 10)
        wait.until(EC.presence_of_element_located((By.ID, 'un'))).send_keys(USERNAME)
        driver.find_element(By.ID, 'pw').send_keys(PASSWORD)
        driver.find_element(By.ID, 'sbt').click()
        time.sleep(5)
        print("  ✅ Logged in!")
        return True
    except:
        print("  ❌ Login failed!")
        return False


def check_browser(driver):
    try:
        _ = driver.current_url
        return True
    except:
        return False


def check_already_exists(driver):
    try:
        return len(driver.find_elements(By.CSS_SELECTOR, "input[value*='Already Exist']")) > 0
    except:
        return False


def upload_cn(driver, image_path, cn):
    try:
        driver.get(FORM_URL)
        time.sleep(3)

        try:
            driver.switch_to.alert.accept()
        except:
            pass

        wait = WebDriverWait(driver, 15)

        driver.find_element(By.ID, 'myfile').send_keys(image_path)
        time.sleep(2)

        cn_field = wait.until(EC.presence_of_element_located((By.ID, 'cnno')))
        cn_field.clear()
        cn_field.send_keys(str(cn))
        cn_field.send_keys(Keys.ENTER)
        time.sleep(7)

        if check_already_exists(driver):
            return "exists"

        sign_field = wait.until(EC.presence_of_element_located((By.ID, 'rcvd_by')))
        sign_field.clear()
        sign_field.send_keys("sign")
        time.sleep(1)

        wait.until(EC.element_to_be_clickable((By.ID, 'dnload'))).click()
        time.sleep(7)

        if check_already_exists(driver):
            return "exists"

        wait.until(EC.element_to_be_clickable((By.ID, 'sbt'))).click()
        time.sleep(5)

        try:
            alert = WebDriverWait(driver, 5).until(EC.alert_is_present())
            alert_text = alert.text.lower()
            alert.accept()
            if "error" in alert_text or "fail" in alert_text:
                return "failed"
        except:
            pass

        return "success"

    except:
        if check_already_exists(driver):
            return "exists"
        return "failed"


def run_uploads():
    IMAGE_CN_MAPPING = get_pending_uploads()

    if not IMAGE_CN_MAPPING:
        print("\n⚠️ No pending uploads!")
        return {}

    total_images = len(IMAGE_CN_MAPPING)
    total_cns = sum(len(cns) for cns in IMAGE_CN_MAPPING.values())

    print("\n" + "=" * 60)
    print("🚀 STEP 2: UPLOADING TO WEBSITE")
    print("=" * 60)
    print(f"📊 Pending: {total_images} Images | {total_cns} CNs")
    print("-" * 60)

    driver = create_driver()
    do_login(driver)
    driver.get(FORM_URL)
    time.sleep(3)

    image_results = {}
    failed_cns = []
    current = 0

    for image_path, cn_numbers in IMAGE_CN_MAPPING.items():
        image_name = os.path.basename(image_path)

        image_results[image_name] = {
            "total": len(cn_numbers),
            "success": 0,
            "exists": 0,
            "failed": 0,
            "failed_cns": []
        }

        print(f"\n📷 {image_name} ({len(cn_numbers)} CNs)")

        for cn in cn_numbers:
            current += 1

            if not check_browser(driver):
                driver = create_driver()
                do_login(driver)

            print(f"   [{current}/{total_cns}] {cn}", end=" ")

            result = upload_cn(driver, image_path, cn)

            if result == "success":
                image_results[image_name]["success"] += 1
                update_cn_status(cn, "uploaded")
                print("✅")
            elif result == "exists":
                image_results[image_name]["exists"] += 1
                update_cn_status(cn, "exists")
                print("⚠️ exists")
            else:
                image_results[image_name]["failed"] += 1
                image_results[image_name]["failed_cns"].append(cn)
                failed_cns.append((image_path, cn))
                print("❌")

        r = image_results[image_name]
        print(f"   └─ ✅{r['success']} ⚠️{r['exists']} ❌{r['failed']}")

    # Retry failed
    if failed_cns:
        print(f"\n🔄 RETRYING {len(failed_cns)} FAILED CNs...")

        for image_path, cn in failed_cns:
            image_name = os.path.basename(image_path)

            if not check_browser(driver):
                driver = create_driver()
                do_login(driver)

            print(f"   RETRY {cn}", end=" ")
            result = upload_cn(driver, image_path, cn)

            if result == "success":
                image_results[image_name]["success"] += 1
                image_results[image_name]["failed"] -= 1
                if cn in image_results[image_name]["failed_cns"]:
                    image_results[image_name]["failed_cns"].remove(cn)
                update_cn_status(cn, "uploaded")
                print("✅")
            elif result == "exists":
                image_results[image_name]["exists"] += 1
                image_results[image_name]["failed"] -= 1
                if cn in image_results[image_name]["failed_cns"]:
                    image_results[image_name]["failed_cns"].remove(cn)
                update_cn_status(cn, "exists")
                print("⚠️")
            else:
                update_cn_status(cn, "failed")
                print("❌ still failed")

    driver.quit()

    return image_results


def show_final_summary(image_results):
    if not image_results:
        return

    total_success = sum(r["success"] for r in image_results.values())
    total_exists = sum(r["exists"] for r in image_results.values())
    total_failed = sum(r["failed"] for r in image_results.values())
    total_cns = total_success + total_exists + total_failed

    print("\n" + "=" * 70)
    print("📊 FINAL SUMMARY - PER IMAGE")
    print("=" * 70)
    print(f"\n{'Image':<20} {'Total':<8} {'Success':<10} {'Exists':<10} {'Failed':<8}")
    print("-" * 70)

    for image_name, data in image_results.items():
        print(f"{image_name:<20} {data['total']:<8} {data['success']:<10} {data['exists']:<10} {data['failed']:<8}")

    print("-" * 70)
    print(f"{'TOTAL':<20} {total_cns:<8} {total_success:<10} {total_exists:<10} {total_failed:<8}")
    print("=" * 70)

    has_failed = False
    for image_name, data in image_results.items():
        if data["failed_cns"]:
            if not has_failed:
                print("\n❌ FAILED CNs:")
                has_failed = True
            print(f"   {image_name}: {data['failed_cns']}")

    if not has_failed:
        print("\n🎉 ALL UPLOADS SUCCESSFUL!")


def show_menu():
    while True:
        print("\n" + "-" * 40)
        print("📋 OPTIONS:")
        print("-" * 40)
        print("1. 📷 Scan Again (New Images)")
        print("2. 🚀 Upload Pending")
        print("3. 📊 View Database Stats")
        print("4. 🗑️ Clear Database")
        print("5. ❌ Exit")
        print("-" * 40)

        choice = input("Select (1-5): ").strip()

        if choice == "1":
            new_cn, scan_results = scan_images()
            if new_cn > 0:
                print("\n🚀 Starting upload...")
                image_results = run_uploads()
                show_final_summary(image_results)

        elif choice == "2":
            image_results = run_uploads()
            show_final_summary(image_results)

        elif choice == "3":
            stats, total_images, method_stats = get_stats()
            print(f"\n📊 DATABASE STATS:")
            print(f"   Total Images: {total_images}")
            print("\n   By Status:")
            for s, c in stats.items():
                emoji = "⏳" if s == "pending" else "✅" if s == "uploaded" else "⚠️" if s == "exists" else "❌"
                print(f"      {emoji} {s}: {c}")
            print("\n   By Detection Method:")
            for m, c in method_stats.items():
                print(f"      🔍 {m}: {c}")

        elif choice == "4":
            if input("⚠️ Clear all data? (yes/no): ").lower() == "yes":
                clear_database()
                print("✅ Database cleared!")

        elif choice == "5":
            print("\n👋 Goodbye!")
            break


# ============ MAIN - AUTO START ============
def main():
    create_database()

    # STEP 1: Auto Scan
    new_cn, scan_results = scan_images()

    # STEP 2: Auto Upload — 
    image_results = run_uploads()

    # STEP 3: Final Summary
    show_final_summary(image_results)

    # STEP 4: Menu
    show_menu()


if __name__ == "__main__":
    main()