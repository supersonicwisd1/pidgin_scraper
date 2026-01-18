"""
BBC Pidgin News Scraper 
Scrapes articles from pre-defined URL list
"""

import requests
from bs4 import BeautifulSoup
import csv
import json
import time
import random
from datetime import datetime
import re


class BBCPidginScraper:
    def __init__(self, url_file='urls.txt', output_format='csv'):
        self.url_file = url_file
        self.output_format = output_format
        self.data = []
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        self.processed_urls = set()
        self.failed_urls = []

    def load_urls(self):
        """Load article URLs from file"""
        urls = []
        try:
            with open(self.url_file, 'r') as f:
                urls = [line.strip() for line in f if line.strip()]
            print(f"Loaded {len(urls)} URLs from {self.url_file}")
        except FileNotFoundError:
            print(f"Error: {self.url_file} not found!")
            print("Run generate_bbc_urls.py first to create the URL list.")
        return urls

    def extract_sentences(self, text):
        """Split text into sentences"""
        sentences = re.split(r'[.!?]+', text)
        return [s.strip() for s in sentences if len(s.strip()) > 20]

    def scrape_article(self, article_url):
        """Scrape a single BBC Pidgin article"""
        try:
            print(f"Scraping: {article_url}")
            response = requests.get(article_url, headers=self.headers, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')

            article_body = soup.find('main')

            if not article_body:
                print("Could not find main content")
                self.failed_urls.append(article_url)
                return 0

            # Extract all paragraphs
            paragraphs = article_body.find_all('p')

            if not paragraphs:
                print("No paragraphs found")
                self.failed_urls.append(article_url)
                return 0

            # Extract date if available
            time_tag = soup.find('time')
            date = time_tag.get('datetime') if time_tag else None

            texts_from_article = 0

            for p in paragraphs:
                text = p.get_text(strip=True)

                # Skip if too short
                if len(text) < 30:
                    continue

                # Split into sentences
                sentences = self.extract_sentences(text)

                for sentence in sentences:
                    if 30 <= len(sentence) <= 500:  # Good length range
                        self.data.append({
                            'source': 'BBC_Pidgin',
                            'text': sentence,
                            'date': date,
                            'url': article_url
                        })
                        texts_from_article += 1

            self.processed_urls.add(article_url)
            print(f"Extracted {texts_from_article} texts")

            # Polite delay
            time.sleep(random.uniform(1, 2))

            return texts_from_article

        except Exception as e:
            print(f"Error: {e}")
            self.failed_urls.append(article_url)
            return 0

    def scrape_from_url_list(self, max_articles=None):
        """Scrape articles from the URL list"""
        print("\n" + "="*80)
        print("BBC PIDGIN SCRAPER - URL List Mode")
        print("="*80 + "\n")

        # Load URLs
        urls = self.load_urls()

        if not urls:
            print("No URLs to scrape!")
            return

        # Limit if specified
        urls_to_scrape = urls[:max_articles] if max_articles else urls

        print(f"Scraping {len(urls_to_scrape)} articles...\n")

        # Scrape each article
        for i, url in enumerate(urls_to_scrape, 1):
            print(f"\n[{i}/{len(urls_to_scrape)}]")
            self.scrape_article(url)
            print(f"Total texts collected: {len(self.data)}")

        # Summary
        print("\n" + "="*80)
        print("SCRAPING SUMMARY")
        print("="*80)
        print(f"Articles processed: {len(self.processed_urls)}/{len(urls_to_scrape)}")
        print(f"Articles failed: {len(self.failed_urls)}")
        print(f"Total texts extracted: {len(self.data)}")
        print("="*80 + "\n")

    def save_data(self, filename='data/bbc_pidgin_data'):
        """Save collected data to file"""
        if not self.data:
            print("No data to save!")
            return

        if self.output_format == 'csv':
            filepath = f"{filename}.csv"
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=['source', 'text', 'date', 'url'])
                writer.writeheader()
                writer.writerows(self.data)
            print(f"Data saved to {filepath}")

        elif self.output_format == 'json':
            filepath = f"{filename}.json"
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
            print(f"Data saved to {filepath}")

        print(f"Total records: {len(self.data)}")

        # Save failed URLs for debugging
        if self.failed_urls:
            failed_file = f"{filename}_failed_urls.txt"
            with open(failed_file, 'w') as f:
                for url in self.failed_urls:
                    f.write(f"{url}\n")
            print(f"Failed URLs saved to {failed_file}")


def main():
    """Main execution function"""
    print("="*80)
    print("BBC PIDGIN SCRAPER")
    print("="*80)

    scraper = BBCPidginScraper(
        url_file='urls.txt',
        output_format='csv'
    )

    # Scrape all articles from the URL list (all 1109 URLs)
    # To test with limited articles, add: max_articles=100
    scraper.scrape_from_url_list(max_articles=100)  # Full-scale production run

    # Save the data
    scraper.save_data('data/bbc_pidgin_data')

    print("\n" + "="*80)
    print("SCRAPING COMPLETE!")
    print("="*80)


if __name__ == "__main__":
    main()
