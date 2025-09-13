from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import pandas as pd
import time
import random

def scrape_page(url, driver):
    driver.get(url)
    time.sleep(random.uniform(5, 8)) 
   
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    time.sleep(6) 
   
    try:
        WebDriverWait(driver, 60).until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, "div.job_seen_beacon")))
    except:
        print("No job containers found - page may be blocked or empty")
        return []
    
    soup = BeautifulSoup(driver.page_source, 'html.parser')
    jobs = soup.find_all('div', class_='job_seen_beacon')
    all_jobs = []
    
    for index, job in enumerate(jobs):
        try:
           
            title_elem = job.find('a', class_='jcs-JobTitle') or job.find('h2', {'data-testid': 'job-title'})
            title = title_elem.get_text(strip=True) if title_elem else 'N/A'
            if 'Indeed' in title:  # Skip ads
                continue
            
            
            company_elem = job.find('span', {'data-testid': 'company-name'}) or job.find('a', class_='company_overview_link') or job.find('span', class_='css-1jxf684')
            company = company_elem.get_text(strip=True) if company_elem else 'N/A'
            
            location_elem = job.find('div', {'data-testid': 'text-location'}) or job.find('div', class_='companyLocation')
            location = location_elem.get_text(strip=True) if location_elem else 'N/A'
            
            salary_elem = job.find('div', {'data-testid': 'attribute_snippet_testid'}) or job.find('div', class_='salary-snippet') or job.find('span', class_='salaryText') or job.find('div', class_='estimated-salary')
            salary = salary_elem.get_text(strip=True) if salary_elem and ('₹' in salary_elem.get_text() or '$' in salary_elem.get_text()) else 'N/A'
            
            all_jobs.append({'Title': title, 'Company': company, 'Location': location, 'Salary': salary})
            print(f"Scraped Job - Title: {title}, Company: {company}, Location: {location}, Salary: {salary}")
        except Exception as e:
            print(f"Error for job: {e}")
            continue
    return all_jobs

options = webdriver.ChromeOptions()
options.add_argument('--no-sandbox')
options.add_argument('--disable-dev-shm-usage')
options.add_argument('--disable-blink-features=AutomationControlled')
options.add_argument('--window-size=1920,1080')
options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36')
options.add_argument('--disable-logging')
options.add_argument('--log-level=3')

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

all_jobs = []
base_url = 'https://in.indeed.com/jobs?q=developer&l=Chennai%2C+Tamil+Nadu&radius=25&from=searchOnDesktopSerp%2Cwhereautocomplete&vjk=56c1fa262cfeb169'
for page in range(0, 30, 10):
    url = base_url + str(page)
    print(f'Scraping: {url}')
    try:
        jobs = scrape_page(url, driver)
        all_jobs.extend(jobs)
        if len(jobs) == 0:
            print("No jobs on this page - stopping to avoid blocks")
            break
    except Exception as e:
        print(f'▲ Skipping page {page} due to error: {e}')
        time.sleep(5)
        try:
            jobs = scrape_page(url, driver)
            all_jobs.extend(jobs)
        except:
            pass

driver.quit()

if all_jobs:
    df = pd.DataFrame(all_jobs, columns=['Title', 'Company', 'Location', 'Salary'])
    df.to_excel('jobs_no_ratings.xlsx', index=False)
    print(f'✅ Scraping complete. ({len(all_jobs)}) jobs saved to jobs_no_ratings.xlsx')
else:
    print("No jobs scraped - check connection or try adjusting URL")