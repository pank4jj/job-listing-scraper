import csv
import logging
import requests
from bs4 import BeautifulSoup

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

URL = "https://realpython.github.io/fake-jobs/"
OUTPUT_FILE = "jobs.csv"

def fetch_page(url):
    logging.info(f"Fetching page: {url}")
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        return response.text
    except requests.RequestException as e:
        logging.error(f"Error fetching page {url}: {e}")
        return None

def parse_jobs(html_content):

    if not html_content:
        return []
    
    soup = BeautifulSoup(html_content, "html.parser")
    results_container = soup.find(id="ResultsContainer")
    if not results_container:
        logging.error("Could not find ResultsContainer in the HTML structure.")
        return []
    job_cards = results_container.find_all("div", class_="card-content")
    logging.info(f"Successfully found {len(job_cards)} job cards to parse.")
    
    jobs = []
    for index, card in enumerate(job_cards, start=1):
        try:
        
            title_elem = card.find("h2", class_="title")
            title = title_elem.text.strip() if title_elem else "N/A"
            
           
            company_elem = card.find("h3", class_="company")
            company = company_elem.text.strip() if company_elem else "N/A"
            
            
            location_elem = card.find("p", class_="location")
            location = location_elem.text.strip() if location_elem else "N/A"
            
          
            detail_url = "N/A"
            footer = card.find("footer", class_="card-footer")
            if footer:
           
                links = footer.find_all("a")
                for link in links:
                    if link.text.strip().lower() == "apply":
                        detail_url = link.get("href", "").strip()
                        break
                if detail_url == "N/A" and len(links) >= 2:
                    detail_url = links[1].get("href", "").strip()
            
            jobs.append({
                "Job Title": title,
                "Company": company,
                "Location": location,
                "Detail Page URL": detail_url
            })
            
        except Exception as e:
            logging.warning(f"Error parsing card #{index}: {e}")
            
    return jobs

def save_to_csv(jobs, filepath):
    if not jobs:
        logging.warning("No job records to save.")
        return
        
    fieldnames = ["Job Title", "Company", "Location", "Detail Page URL"]
    try:
        with open(filepath, mode="w", newline="", encoding="utf-8") as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(jobs)
        logging.info(f"Successfully exported {len(jobs)} jobs to {filepath}")
    except IOError as e:
        logging.error(f"Failed to write data to CSV file at {filepath}: {e}")

def main():
    logging.info("Starting Web Scraper...")
    html = fetch_page(URL)
    if html:
        jobs = parse_jobs(html)
        save_to_csv(jobs, OUTPUT_FILE)
        logging.info("Web Scraper execution finished.")
    else:
        logging.error("Failed to scrap jobs: HTML content could not be retrieved.")

if __name__ == "__main__":
    main()
