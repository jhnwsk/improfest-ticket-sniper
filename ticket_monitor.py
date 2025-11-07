#!/usr/bin/env python3
"""
Improfest Workshop Ticket Monitor
Monitors Facebook group for workshop ticket sales
"""

import requests
import json
import time
import re
from datetime import datetime
from bs4 import BeautifulSoup
from typing import List, Dict, Set
import sys


class WorkshopTicketMonitor:
    def __init__(self, config_path: str = "config.json"):
        """Initialize the ticket monitor with configuration."""
        self.config = self.load_config(config_path)
        self.seen_post_ids: Set[str] = set()
        self.session = requests.Session()
        self.setup_session()

    def load_config(self, config_path: str) -> Dict:
        """Load configuration from JSON file."""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"❌ Configuration file '{config_path}' not found!")
            print("Please create config.json with your settings.")
            sys.exit(1)
        except json.JSONDecodeError as e:
            print(f"❌ Error parsing configuration file: {e}")
            sys.exit(1)

    def setup_session(self):
        """Setup requests session with cookies and headers."""
        # Set user agent to mimic a real browser
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'pl-PL,pl;q=0.9,en-US;q=0.8,en;q=0.7',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })

        # Add cookies from config
        cookies = self.config.get('cookies', {})
        if not cookies:
            print("⚠️  Warning: No cookies configured. Requests will likely fail.")
            print("Please add your Facebook cookies to config.json")

        for name, value in cookies.items():
            self.session.cookies.set(name, value, domain='.facebook.com')

    def fetch_group_page(self) -> str:
        """Fetch the Facebook group page HTML."""
        group_url = self.config['group_url']
        try:
            print(f"🔍 Fetching group page: {group_url}")
            response = self.session.get(group_url, timeout=30)

            if response.status_code == 200:
                return response.text
            else:
                print(f"❌ Failed to fetch page. Status code: {response.status_code}")
                if response.status_code == 401 or response.status_code == 403:
                    print("⚠️  Authentication failed. Your cookies may have expired.")
                    print("Please update your cookies in config.json")
                return None

        except requests.exceptions.Timeout:
            print("❌ Request timed out. Facebook may be slow or blocking requests.")
            return None
        except requests.exceptions.RequestException as e:
            print(f"❌ Network error: {e}")
            return None

    def parse_posts(self, html: str) -> List[Dict]:
        """Parse posts from HTML content."""
        if not html:
            return []

        soup = BeautifulSoup(html, 'html.parser')
        posts = []

        # Facebook's HTML structure changes frequently
        # We'll try multiple selectors to find posts

        # Try to find posts using common patterns
        post_elements = (
            soup.find_all('div', {'data-ad-preview': 'message'}) or
            soup.find_all('div', {'class': re.compile(r'.*userContentWrapper.*')}) or
            soup.find_all('div', {'role': 'article'}) or
            soup.find_all('div', {'data-testid': re.compile(r'.*post.*')})
        )

        if not post_elements:
            print("⚠️  Could not find post elements in HTML. Facebook may have changed structure.")
            print("   Or the page requires JavaScript to load content.")
            return []

        for element in post_elements:
            try:
                # Extract post text
                text_element = element.find('div', {'data-ad-preview': 'message'})
                if not text_element:
                    # Try alternative selectors
                    text_element = (
                        element.find('div', {'class': re.compile(r'.*userContent.*')}) or
                        element.find('div', {'dir': 'auto'})
                    )

                if text_element:
                    text = text_element.get_text(strip=True)

                    # Try to extract post ID
                    post_id = None
                    if element.get('id'):
                        post_id = element.get('id')
                    elif element.get('data-id'):
                        post_id = element.get('data-id')
                    else:
                        # Use text hash as fallback
                        post_id = str(hash(text[:100]))

                    # Extract timestamp if available
                    timestamp_elem = element.find('abbr', {'data-utime': True})
                    timestamp = None
                    if timestamp_elem:
                        timestamp = timestamp_elem.get('data-utime')

                    # Extract author if available
                    author_elem = element.find('a', {'class': re.compile(r'.*profileLink.*')})
                    author = author_elem.get_text(strip=True) if author_elem else "Unknown"

                    posts.append({
                        'id': post_id,
                        'text': text,
                        'author': author,
                        'timestamp': timestamp
                    })
            except Exception as e:
                print(f"⚠️  Error parsing post element: {e}")
                continue

        return posts

    def matches_workshop(self, text: str) -> List[str]:
        """Check if post text mentions target workshops."""
        text_lower = text.lower()
        matches = []

        for workshop in self.config['target_workshops']:
            # Create flexible pattern that handles various formats
            workshop_pattern = re.escape(workshop.lower())
            # Replace spaces with flexible whitespace pattern
            workshop_pattern = workshop_pattern.replace(r'\ ', r'\s+')

            if re.search(workshop_pattern, text_lower):
                matches.append(workshop)

        # Also check for sale/selling keywords in Polish and English
        sale_keywords = ['sprzedam', 'sprzedaż', 'sprzedam:', 'sell', 'selling', 'for sale', 'na sprzedaż']
        has_sale_keyword = any(keyword in text_lower for keyword in sale_keywords)

        # Only return matches if there's also a sale keyword
        if matches and has_sale_keyword:
            return matches

        return []

    def format_post(self, post: Dict, matched_workshops: List[str]) -> str:
        """Format post information for display."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        output = [
            "\n" + "="*80,
            f"🎫 WORKSHOP TICKET FOUND! [{timestamp}]",
            "="*80,
            f"Workshops: {', '.join(matched_workshops)}",
            f"Author: {post['author']}",
        ]

        if post.get('timestamp'):
            post_time = datetime.fromtimestamp(int(post['timestamp']))
            output.append(f"Posted: {post_time.strftime('%Y-%m-%d %H:%M:%S')}")

        output.extend([
            "-"*80,
            "Post content:",
            post['text'][:500] + ("..." if len(post['text']) > 500 else ""),
            "="*80 + "\n"
        ])

        return "\n".join(output)

    def check_for_tickets(self):
        """Check the group for new ticket posts."""
        html = self.fetch_group_page()
        if not html:
            return

        posts = self.parse_posts(html)
        print(f"📊 Found {len(posts)} posts on page")

        new_matches = 0
        for post in posts:
            # Skip if we've already seen this post
            if post['id'] in self.seen_post_ids:
                continue

            # Check if post matches workshops
            matched_workshops = self.matches_workshop(post['text'])
            if matched_workshops:
                print(self.format_post(post, matched_workshops))
                new_matches += 1

            # Mark as seen
            self.seen_post_ids.add(post['id'])

        if new_matches == 0:
            print(f"✓ No new workshop tickets found (checked {len(posts)} posts)")

    def run(self):
        """Main monitoring loop."""
        check_interval = self.config.get('check_interval_seconds', 300)

        print("="*80)
        print("🎭 Improfest Workshop Ticket Monitor Started")
        print("="*80)
        print(f"Monitoring workshops: {', '.join(self.config['target_workshops'])}")
        print(f"Check interval: {check_interval} seconds ({check_interval//60} minutes)")
        print(f"Group: {self.config['group_url']}")
        print("="*80)
        print("\nPress Ctrl+C to stop monitoring\n")

        try:
            while True:
                try:
                    self.check_for_tickets()
                except Exception as e:
                    print(f"❌ Error during check: {e}")
                    import traceback
                    traceback.print_exc()

                print(f"\n⏰ Next check in {check_interval} seconds...")
                print(f"   (at {(datetime.now().timestamp() + check_interval)})")
                time.sleep(check_interval)

        except KeyboardInterrupt:
            print("\n\n🛑 Monitoring stopped by user")
            print("="*80)


def main():
    """Main entry point."""
    monitor = WorkshopTicketMonitor()
    monitor.run()


if __name__ == "__main__":
    main()
