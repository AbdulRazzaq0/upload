import time
import os
import pickle
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# === Configuration ===
VIDEO_PATH = "video.mp4"
VIDEO_TITLE = "My Test Video Title"
VIDEO_DESCRIPTION = "This is an automated upload using Selenium & undetected_chromedriver"
COOKIES_FILE = "cookies.pkl"

# === Initialize Driver ===
driver = uc.Chrome()
wait = WebDriverWait(driver, 60)

# === Load YouTube and Inject Cookies ===
driver.get("https://www.youtube.com/")
time.sleep(5)

# Load cookies from file
if os.path.exists(COOKIES_FILE):
    with open(COOKIES_FILE, "rb") as file:
        cookies = pickle.load(file)
        for cookie in cookies:
            if 'sameSite' in cookie:
                del cookie['sameSite']  # fix for some Chrome versions
            driver.add_cookie(cookie)
else:
    print("❌ Cookies not found. Run login_and_save_cookies.py first.")
    driver.quit()
    exit()

# Refresh with logged-in session
driver.get("https://studio.youtube.com")
time.sleep(5)

print("✅ Logged in using cookies")
print("🔍 Current URL:", driver.current_url)

# === Start Upload ===
driver.get("https://www.youtube.com/upload")
time.sleep(5)

# Upload the video file
try:
    file_input = wait.until(EC.presence_of_element_located((By.XPATH, "//input[@type='file']")))
    file_input.send_keys(os.path.abspath(VIDEO_PATH))
    print("📤 Video file submitted")
except Exception as e:
    print("❌ Failed to find upload input:", e)
    driver.save_screenshot("upload_input_error.png")
    driver.quit()
    exit()

# === Fill in Title and Description ===
try:
    title_input = wait.until(EC.presence_of_element_located((By.ID, "textbox")))
    title_input.clear()
    title_input.send_keys(VIDEO_TITLE)
    print("📝 Title set")

    # Description
    desc_xpath = '(//ytcp-social-suggestions-textbox[@label="Description"]//div[@id="textbox"])[1]'
    description_input = wait.until(EC.presence_of_element_located((By.XPATH, desc_xpath)))
    description_input.send_keys(VIDEO_DESCRIPTION)
    print("📝 Description set")

except Exception as e:
    print("❌ Failed to set title/description:", e)
    driver.save_screenshot("text_fields_error.png")
    driver.quit()
    exit()

time.sleep(2)

# === Click 'Next' 3 Times ===
for i in range(3):
    try:
        print(f"➡️ Clicking Next button #{i+1}")
        next_button = wait.until(EC.element_to_be_clickable((By.ID, "next-button")))
        driver.execute_script("arguments[0].click();", next_button)
        time.sleep(2)
    except Exception as e:
        print(f"❌ Failed to click Next #{i+1}:", e)
        driver.save_screenshot(f"next_button_{i+1}_error.png")
        driver.quit()
        exit()

# === Set Visibility to Public ===
try:
    public_radio = wait.until(EC.element_to_be_clickable((By.NAME, "PUBLIC")))
    public_radio.click()
    print("🌍 Visibility set to Public")

    done_button = wait.until(EC.element_to_be_clickable((By.ID, "done-button")))
    done_button.click()
    print("✅ Done clicked, video should be processing")
except Exception as e:
    print("❌ Failed to set visibility or click Done:", e)
    driver.save_screenshot("visibility_error.png")
    driver.quit()
    exit()

# === Wait for Processing and Finish ===
time.sleep(10)
driver.save_screenshot("final_status.png")
print("🎉 Upload completed")

# === Clean Exit ===
try:
    driver.quit()
except Exception as e:
    print("⚠️ Browser close issue:", e)
