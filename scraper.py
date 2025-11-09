import time
import csv
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
import pandas as pd
LINKEDIN_EMAIL = "your linkedin email id"   
LINKEDIN_PASSWORD = "Your linkedin password"
PROFILE_URLS = [
    "https://www.linkedin.com/in/aiswarya-a-pillai-6a6439258/?originalSubdomain=in", 
    "https://www.linkedin.com/in/able-gerard-saji/?originalSubdomain=in", 
    "https://www.linkedin.com/in/amitha-aji-0850972bb/?originalSubdomain=in", 
    "https://www.linkedin.com/in/abna-basheer/?originalSubdomain=in", 
    "https://www.linkedin.com/in/aathira-k-gautham-b976542bb/?originalSubdomain=in", 
    "https://www.linkedin.com/in/aswath-salim-8730982bb/?originalSubdomain=in", 
    "https://www.linkedin.com/in/adil-baby-317246263/", 
    "https://www.linkedin.com/in/abiramrameshkumar/", 
    "https://www.linkedin.com/in/adithyakshenoy/", 
    "https://www.linkedin.com/in/amalanish/", 
    "https://www.linkedin.com/in/adarsh-s-bb16512bb/",
]

OUTPUT_CSV = "my_scraped_data.csv"

def init_driver():
    options = webdriver.ChromeOptions()
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    return driver

def linkedin_login(driver, email, password):
    driver.get("https://www.linkedin.com/login")
    wait = WebDriverWait(driver, 20)
    email_input = wait.until(EC.presence_of_element_located((By.ID, "username")))
    pass_input = driver.find_element(By.ID, "password")
    email_input.clear()
    email_input.send_keys(email)
    pass_input.clear()
    pass_input.send_keys(password)
    pass_input.send_keys(Keys.RETURN)
    try:
        wait.until(EC.presence_of_element_located((By.ID, "global-nav-search")))
        print("Login successful")
    except Exception as e:
        print("Login may have failed or page structure changed:", e)

def parse_profile_html(html):
    soup = BeautifulSoup(html, "html.parser")
    data = {}
    name_tag = soup.find("h1")
    data['name'] = name_tag.get_text(strip=True) if name_tag else ""
    headline = soup.find("div", {"class": "text-body-medium"})
    if not headline:
        headline = soup.find("div", {"class": "pv-text-details__left-panel"})
    data['headline'] = headline.get_text(strip=True) if headline else ""
    loc = soup.find("span", {"class": "text-body-small"})
    data['location'] = loc.get_text(strip=True) if loc else ""
    about = soup.find("section", {"id": "about"})
    if about:
        data['about'] = about.get_text(separator=" ", strip=True)
    else:
        data['about'] = ""
    exp_section = soup.find("section", {"id": "experience"})
    if exp_section:
        roles = [r.get_text(separator=" ", strip=True) for r in exp_section.find_all("li")]
        data['experience'] = " || ".join(roles[:5])
    else:
        data['experience'] = ""
    return data

def scrape_profiles(driver, urls):
    profiles = []
    wait = WebDriverWait(driver, 15)
    for i, url in enumerate(urls, 1):
        print(f"[{i}/{len(urls)}] Opening {url}")
        try:
            driver.get(url)
            wait.until(EC.presence_of_element_located((By.TAG_NAME, "main")))
            time.sleep(2)  
            html = driver.page_source
            data = parse_profile_html(html)
            data['url'] = url
            profiles.append(data)
            print("  -> scraped:", data.get('name')[:50])
        except Exception as e:
            print("  Error scraping", url, e)
            profiles.append({"url": url, "name": "", "headline": "", "location": "", "about": "", "experience": ""})
    return profiles

def save_to_csv(profiles, out_file):
    df = pd.DataFrame(profiles)
    df.to_csv(out_file, index=False)
    print("Saved", out_file)

def main():
    driver = init_driver()
    try:
        linkedin_login(driver, LINKEDIN_EMAIL, LINKEDIN_PASSWORD)
        time.sleep(3)
        profiles = scrape_profiles(driver, PROFILE_URLS)
        save_to_csv(profiles, OUTPUT_CSV)
    finally:
        driver.quit()

if __name__ == "__main__":
    main()
