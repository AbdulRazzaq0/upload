import undetected_chromedriver as uc
import pickle
import time

# Launch undetected browser
driver = uc.Chrome()
driver.get("https://www.youtube.com")

input("🔐 Please log into your YouTube account manually, then press Enter to save cookies...")

# Save cookies
with open("youtube_cookies.pkl", "wb") as file:
    pickle.dump(driver.get_cookies(), file)

print("✅ Cookies saved successfully.")
# driver.quit()  # optional: close browser
