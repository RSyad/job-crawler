# Job Crawler

This project is a Python-based web scraper that extracts job listings from a job portal using Selenium.  
It collects job titles, companies, locations, full descriptions, and posting URLs, and saves them into a CSV file with a dynamic, date-based filename.

---

## Features

- Search and scrape job listings from a job portal
- Collect job title, company, location, description, and URL
- Export results to a CSV file in a `results/` folder
- Automatic filename generation with the current date
- Pagination support until the last page or a user-defined limit
- Interactive command-line prompts for search parameters
- Graceful interruption handling (Ctrl+C closes browser safely)
- Progress bar and styled console output for better readability

---

## Requirements

- Python 3.8 or later  
- Google Chrome (latest stable recommended)  

### Python Dependencies

Install the required packages:

```bash
pip install -r requirements.txt
```

---

## Usage

1. Clone this repository or copy the script into a working directory.  
2. Ensure a `results/` folder exists (created automatically if missing).  
3. Run the script:

```bash
python job_crawler.py
```

4. Enter the required details when prompted:
   - **Job title** (e.g., `Data Engineer`)  
   - **Location** (e.g., `Malaysia`)  
   - **Maximum number of pages** (leave blank to scrape all)

---

## Example

### Input

```
Enter the job title to search (e.g., Artificial Intelligence): Data Engineer
Enter the location to search (e.g., Malaysia): Malaysia
Enter the maximum number of pages to scrape (leave blank for all pages): 3
```

### Output File

```
results/Data_Engineer_Jobs_Malaysia_20250930.csv
```

### CSV Sample

| No. | Job Title                  | Company   | Location       | Description                          | URL                       |
|-----|----------------------------|-----------|----------------|--------------------------------------|---------------------------|
| 1   | Data Engineer              | ABC Tech  | Malaysia       | Responsible for building pipelines... | https://example.com/job/123 |
| 2   | Application Support Engineer | XYZ Corp | Kuala Lumpur   | Monitor systems and troubleshoot...   | https://example.com/job/456 |

## Notes

- The script pauses for up to **60 seconds** on first load to allow solving CAPTCHA if required.  
- Avoid scraping excessively to prevent being blocked by the website.  
