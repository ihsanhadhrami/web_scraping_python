from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.common.exceptions import TimeoutException, NoSuchElementException, WebDriverException
import time
import pandas as pd
from datetime import datetime
import logging
import sys
import os

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('web_scraping.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# Configuration
CONFIG = {
    'page_load_timeout': 10,
    'element_wait_timeout': 10,
    'implicit_wait': 3,
    'output_dir': 'output'
}


def setup_chrome_options(headless=False):
    """Setup and return Chrome options with anti-detection measures."""
    chrome_options = Options()
    
    if headless:
        chrome_options.add_argument('--headless')
    
    # Anti-detection measures
    chrome_options.add_argument('--disable-blink-features=AutomationControlled')
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    
    # Additional stability options
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--window-size=1920,1080')
    
    # Add user agent to appear more like a real browser
    chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
    
    return chrome_options


def init_driver(headless=False):
    """Initialize and return Chrome WebDriver with error handling."""
    try:
        logger.info("Initializing Chrome WebDriver...")
        chrome_options = setup_chrome_options(headless=headless)
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        driver.set_page_load_timeout(CONFIG['page_load_timeout'])
        driver.implicitly_wait(CONFIG['implicit_wait'])
        logger.info("WebDriver initialized successfully")
        return driver
    except WebDriverException as e:
        logger.error(f"Failed to initialize WebDriver: {e}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error initializing WebDriver: {e}")
        raise


def ensure_output_directory():
    """Ensure output directory exists."""
    output_dir = CONFIG['output_dir']
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        logger.info(f"Created output directory: {output_dir}")
    return output_dir

# Define websites with their specific selectors
websites = {
    'Indeed Malaysia': {
        'url': 'https://malaysia.indeed.com/jobs?q=Python+Automation+Developer&l=Malaysia&start=0',
        'selectors': {
            'job_card': 'div.job_seen_beacon',
            'title': 'h2.jobTitle',
            'company': 'span[data-testid="company-name"]',
            'location': 'div[data-testid="text-location"]',
            'salary': 'div.salary-snippet'
        },
        'max_jobs': 30
    }
}


def scrape_jobs():
    """Main function to scrape job listings from all configured websites."""
    all_jobs_data = []
    driver = None
    
    try:
        # Initialize the Chrome driver
        driver = init_driver(headless=False)
        
        # Loop through each website
        for site_name, site_info in websites.items():
            logger.info(f"\n{'='*60}")
            logger.info(f"Scraping: {site_name}")
            logger.info(f"{'='*60}\n")
            
            try:
                driver.get(site_info['url'])
                logger.info(f"Navigated to {site_name}")
                
                # Wait for page to load
                time.sleep(3)
                
                logger.info(f"Page loaded successfully!")
                
                # Wait for job cards to load
                wait = WebDriverWait(driver, CONFIG['element_wait_timeout'])
                job_cards = wait.until(EC.presence_of_all_elements_located(
                    (By.CSS_SELECTOR, site_info['selectors']['job_card'])
                ))
                
                logger.info(f"Found {len(job_cards)} job listings")
                
                # Extract job information (limit to max_jobs if specified)
                max_jobs = site_info.get('max_jobs', len(job_cards))
                jobs_to_process = min(max_jobs, len(job_cards))
                logger.info(f"Processing {jobs_to_process} job listings")
                
                for i, job in enumerate(job_cards[:jobs_to_process], 1):
                    try:
                        # Extract title
                        try:
                            title = job.find_element(By.CSS_SELECTOR, site_info['selectors']['title']).text.strip()
                            if not title:
                                title = 'Not available'
                        except NoSuchElementException:
                            title = 'Not available'
                        
                        # Extract company and location
                        try:
                            company = job.find_element(By.CSS_SELECTOR, site_info['selectors']['company']).text.strip()
                            if not company:
                                company = 'Not available'
                        except NoSuchElementException:
                            company = 'Not available'
                        
                        try:
                            location = job.find_element(By.CSS_SELECTOR, site_info['selectors']['location']).text.strip()
                            if not location:
                                location = 'Not available'
                        except NoSuchElementException:
                            location = 'Not available'
                        
                        # Try to extract salary (may not always be present)
                        try:
                            salary = job.find_element(By.CSS_SELECTOR, site_info['selectors']['salary']).text.strip()
                            if not salary:
                                salary = 'Not specified'
                        except NoSuchElementException:
                            salary = 'Not specified'
                        
                        logger.info(f"{i}. {title}")
                        logger.info(f"   Company: {company}")
                        logger.info(f"   Location: {location}")
                        logger.info(f"   Salary: {salary}")
                        
                        # Add to jobs data list with source website
                        all_jobs_data.append({
                            'Source': site_name,
                            'Job Title': title,
                            'Company': company,
                            'Location': location,
                            'Salary': salary,
                            'Scraped_Date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                        })
                    except Exception as e:
                        logger.warning(f"{i}. Error extracting job data: {e}")
                        continue
                
                logger.info(f"✓ Successfully scraped {len([j for j in all_jobs_data if j['Source'] == site_name])} jobs from {site_name}")
                
            except TimeoutException:
                logger.error(f"✗ Timeout while loading {site_name}. The page took too long to load.")
                continue
            except WebDriverException as e:
                logger.error(f"✗ WebDriver error scraping {site_name}: {e}")
                continue
            except Exception as e:
                logger.error(f"✗ Unexpected error scraping {site_name}: {e}")
                continue
        
        return all_jobs_data
        
    except WebDriverException as e:
        logger.error(f"WebDriver error during scraping: {e}")
        return all_jobs_data
    except Exception as e:
        logger.error(f"Critical error during scraping: {e}")
        return all_jobs_data
    finally:
        # Ensure driver is closed even if an error occurs
        if driver:
            try:
                driver.quit()
                logger.info("WebDriver closed successfully")
            except Exception as e:
                logger.error(f"Error closing WebDriver: {e}")


def export_to_excel(data):
    """Export job data to Excel file with error handling."""
    if not data:
        logger.warning("No job data to export")
        return None
    
    try:
        # Ensure output directory exists
        output_dir = ensure_output_directory()
        
        # Create DataFrame
        df = pd.DataFrame(data)
        
        # Generate filename with timestamp
        filename = os.path.join(
            output_dir, 
            f'all_job_listings_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
        )
        
        # Export to Excel
        df.to_excel(filename, index=False, engine='openpyxl')
        
        logger.info(f"\n{'='*60}")
        logger.info(f"✓ Successfully exported {len(data)} jobs to {filename}")
        logger.info(f"{'='*60}")
        
        return filename
        
    except ImportError:
        logger.error("openpyxl not installed. Install it with: pip install openpyxl")
        return None
    except PermissionError as e:
        logger.error(f"Permission denied writing to file: {e}")
        return None
    except Exception as e:
        logger.error(f"Error exporting data to Excel: {e}")
        return None


def main():
    """Main entry point for the script."""
    try:
        logger.info("Starting job scraping script...")
        
        # Scrape jobs from all websites
        jobs_data = scrape_jobs()
        
        # Export to Excel
        if jobs_data:
            export_to_excel(jobs_data)
        else:
            logger.warning("No job data was collected from any website")
        
        logger.info("Script completed successfully")
        return 0
        
    except KeyboardInterrupt:
        logger.info("Script interrupted by user")
        return 1
    except Exception as e:
        logger.error(f"Unhandled exception in main: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())








    





