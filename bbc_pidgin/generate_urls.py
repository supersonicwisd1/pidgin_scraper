"""
Generate a list of BBC Pidgin article URLs from multiple sections
This creates a pre-defined URL list for scraping
"""
import requests
from bs4 import BeautifulSoup
import re
import time
import random

def get_article_urls_from_page(url, headers):
    """Extract article URLs from a BBC Pidgin page"""
    article_urls = set()

    try:
        print(f"Fetching: {url}")
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.content, 'html.parser')

        # Find all links
        links = soup.find_all('a', href=True)

        # Filter for article URLs (new pattern)
        article_pattern = re.compile(r'/pidgin/articles/c\w+')

        for link in links:
            href = link.get('href')
            if article_pattern.search(href):
                # Make full URL if relative
                if href.startswith('/'):
                    full_url = f"https://www.bbc.com{href}"
                else:
                    full_url = href
                article_urls.add(full_url)

        print(f"  Found {len(article_urls)} articles")

    except Exception as e:
        print(f"  Error: {e}")

    return article_urls


def main():
    """Main function to generate URL list"""
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }

    # BBC Pidgin topic base URLs
    topic_bases = [
        ('Nigeria', 'https://www.bbc.com/pidgin/topics/c2dwqd1zr92t'),
        ('Africa', 'https://www.bbc.com/pidgin/topics/c404v061z85t'),
        ('World', 'https://www.bbc.com/pidgin/topics/c0823e52dd0t'),
        ('Video', 'https://www.bbc.com/pidgin/topics/c3l19z3k1ert'),
        ('Sport', 'https://www.bbc.com/pidgin/topics/cjgn7gv77vrt'),
        ('Entertainment', 'https://www.bbc.com/pidgin/topics/cqywjyzk2vyt'),
    ]

    # Build comprehensive section list with pagination
    sections_to_check = [
        ('Homepage', 'https://www.bbc.com/pidgin'),
        ('Index', 'https://www.bbc.com/pidgin/index'),
        ('Popular', 'https://www.bbc.com/pidgin/popular/read'),
    ]

    # Add paginated versions of each topic (10 pages per topic)
    pages_per_topic = 10
    for topic_name, base_url in topic_bases:
        for page in range(1, pages_per_topic + 1):
            if page == 1:
                sections_to_check.append((f'{topic_name}', base_url))
            else:
                sections_to_check.append((f'{topic_name} p{page}', f'{base_url}?page={page}'))

    all_article_urls = set()

    print("="*80)
    print("BBC PIDGIN URL GENERATOR (WITH PAGINATION)")
    print("="*80)
    print(f"Checking {len(sections_to_check)} sections (including paginated)...\n")

    for section_name, section_url in sections_to_check:
        print(f"\n[{section_name}]")
        urls = get_article_urls_from_page(section_url, headers)
        all_article_urls.update(urls)
        print(f"Total unique articles so far: {len(all_article_urls)}")

        # Be polite
        time.sleep(random.uniform(1.5, 2.5))

    # Save to file
    output_file = 'urls.txt'
    with open(output_file, 'w') as f:
        for url in sorted(all_article_urls):
            f.write(f"{url}\n")

    print("\n" + "="*80)
    print(f"Saved {len(all_article_urls)} unique article URLs to {output_file}")
    print("="*80)

    # Show sample
    print("\nSample URLs:")
    for url in sorted(all_article_urls)[:5]:
        print(f"  - {url}")

    return len(all_article_urls)


if __name__ == "__main__":
    count = main()
    print(f"\nReady to scrape {count} articles!")
