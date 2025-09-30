import os
import csv
import time
import datetime
import signal
import sys
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import questionary
from tqdm import tqdm
from colorama import init, Fore, Style
import pyfiglet

# Initialize colorama for colored console output
init(autoreset=True)

# Global variable to handle browser cleanup
driver = None

def signal_handler(sig, frame):
    """Handle Ctrl+C to gracefully close the browser and exit."""
    print(f"\n{Fore.RED}Script interrupted by user. Closing browser and saving progress...")
    if driver:
        driver.quit()
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)

def scrape_jora_selenium(job_query, location_query, max_pages=None):
    """
    Scrapes full job descriptions and saves them to a CSV with a dynamically generated, dated filename.
    Continues scraping until no more pages are available or max_pages is reached (if specified).
    """
    
    options = webdriver.ChromeOptions()
    options.add_argument("start-maximized")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    
    # Get the current date and format it as YYYYMMDD
    current_date = datetime.date.today().strftime('%Y%m%d')
	
	# Ensure results folder exists
    results_dir = os.path.join(".", "results")
    os.makedirs(results_dir, exist_ok=True)
	
    # Construct the filename inside results folder
    file_name = os.path.join(
        results_dir,
        f"{job_query.replace(' ', '_')}_Jobs_{location_query.replace(' ', '_')}_{current_date}.csv"
    )
    
    start_time = time.time()
    job_count = 0
    page = 1

    with open(file_name, 'w', newline='', encoding='utf-8') as csv_file:
        print(f"{Fore.GREEN}CSV file will be saved as: {file_name}")
        csv_writer = csv.writer(csv_file)
        csv_writer.writerow(['No.', 'Job Title', 'Company', 'Location', 'Description', 'URL'])

        search_url = f"https://my.jora.com/j?q={job_query.replace(' ', '+')}&l={location_query.replace(' ', '+')}"
        driver.get(search_url)

        print(f"\n{Fore.YELLOW}{'='*50}")
        print(f"{Fore.YELLOW}Browser is open. You have up to 60 seconds to solve any CAPTCHA.")
        print(f"{Fore.YELLOW}The script will resume automatically.")
        print(f"{Fore.YELLOW}{'='*50}\n")

        try:
            WebDriverWait(driver, 60).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "div.job-card"))
            )
            print(f"{Fore.GREEN}✅ Job listings detected! Resuming scraping...")
        except TimeoutException:
            print(f"{Fore.RED}❌ FAILED: Could not find job listings after 60 seconds.")
            driver.quit()
            return

        while True:
            if max_pages and page > max_pages:
                print(f"{Fore.YELLOW}Reached maximum page limit ({max_pages}). Stopping.")
                break

            print(f"{Fore.CYAN}Scraping page {page}...")
            main_window = driver.current_window_handle
            
            try:
                job_cards = driver.find_elements(By.CSS_SELECTOR, "div.job-card")
                if not job_cards:
                    print(f"{Fore.YELLOW}No job listings found on this page.")
                    break

                # Progress bar for jobs on the current page
                for job in tqdm(job_cards, desc=f"Page {page} jobs", unit="job"):
                    job_count += 1
                    print(f"{Fore.BLUE}  Scraping job #{job_count}...")
                    
                    try:
                        title_element = job.find_element(By.CSS_SELECTOR, 'h2.job-title a.job-link')
                        title = title_element.text.strip()
                        link = title_element.get_attribute('href')
                    except NoSuchElementException:
                        title, link = 'N/A', 'N/A'
                    
                    try:
                        company = job.find_element(By.CSS_SELECTOR, 'span.job-company').text.strip()
                    except NoSuchElementException:
                        company = 'N/A'

                    try:
                        location = job.find_element(By.CSS_SELECTOR, 'a.job-location').text.strip()
                    except NoSuchElementException:
                        location = 'N/A'
                    
                    full_description = 'N/A'
                    if link and link != 'N/A':
                        try:
                            driver.execute_script("window.open(arguments[0]);", link)
                            driver.switch_to.window(driver.window_handles[1])
                            
                            description_container = WebDriverWait(driver, 10).until(
                                EC.presence_of_element_located((By.CSS_SELECTOR, "#job-description-container"))
                            )
                            full_description = description_container.text.strip()
                        
                        except TimeoutException:
                            full_description = "Could not find description container."
                        except Exception as e:
                            full_description = f"An error occurred: {e}"
                        finally:
                            driver.close()
                            driver.switch_to.window(main_window)
                    
                    csv_writer.writerow([job_count, title, company, location, full_description, link])

                # --- Pagination ---
                driver.switch_to.window(main_window)
                try:
                    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                    time.sleep(1)

                    next_button_selector = (By.CSS_SELECTOR, "a.next-page-button")
                    next_button = WebDriverWait(driver, 5).until(
                        EC.element_to_be_clickable(next_button_selector)
                    )
                    driver.execute_script("arguments[0].click();", next_button)
                    
                    WebDriverWait(driver, 10).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, "div.job-card"))
                    )
                    page += 1
                except (NoSuchElementException, TimeoutException):
                    print(f"{Fore.YELLOW}No 'Next' button found. Reached the end.")
                    break
            
            except Exception as e:
                print(f"{Fore.RED}An unexpected error occurred on page {page}: {e}")
                break

    driver.quit()
    driver = None  # Reset driver after quitting

    # Summary report
    end_time = time.time()
    elapsed_time = end_time - start_time
    minutes, seconds = divmod(elapsed_time, 60)
    print(f"\n{Fore.GREEN}{'='*50}")
    print(f"{Fore.GREEN}Scraping Complete!")
    print(f"{Fore.GREEN}Total Jobs Scraped: {job_count}")
    print(f"{Fore.GREEN}Total Pages Processed: {page - 1}")
    print(f"{Fore.GREEN}Time Taken: {int(minutes)} minutes {int(seconds)} seconds")
    print(f"{Fore.GREEN}Output Saved To: {file_name}")
    print(f"{Fore.GREEN}{'='*50}")

# --- Main Execution ---
if __name__ == "__main__":
    # Display big title using pyfiglet
    title = pyfiglet.figlet_format("Job Crawler", font="slant")
    print(f"{Fore.CYAN}{title}")
    print(f"{Fore.CYAN}Welcome to the Job Crawler! Let's find some jobs!\n")

    # Interactive prompts using questionary
    job_title = questionary.text(
        "Enter the job title to search (e.g., Artificial Intelligence):",
        default="Artificial Intelligence"
    ).ask().strip()

    location = questionary.text(
        "Enter the location to search (e.g., Malaysia):",
        default="Malaysia"
    ).ask().strip()

    max_pages = questionary.text(
        "Enter the maximum number of pages to scrape (leave blank for all pages):"
    ).ask().strip()

    # Validate inputs
    if not job_title or not location:
        print(f"{Fore.RED}Error: Job title and location cannot be empty.")
        sys.exit(1)

    # Convert max_pages to integer or None
    max_pages = int(max_pages) if max_pages.isdigit() else None

    # Run the scraper
    scrape_jora_selenium(job_title, location, max_pages)