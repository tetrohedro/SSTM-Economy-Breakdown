"""
Script to analyze wealth & activity distribution of users on sstm.moe forum.
"""

import requests
import time
from dataclasses import dataclass, asdict
from typing import Optional, List
import json
import random
import re
from bs4 import BeautifulSoup
from datetime import datetime

# Cookie from the curl command (authenticated session)
COOKIES = {
    "ips4_IPSSessionFront": "REDACTED_FOR_PRIVACY",
    "ips4_ipsTimezone": "REDACTED_FOR_PRIVACY",
    "ips4_device_key": "REDACTED_FOR_PRIVACY",
    "ips4_member_id": "REDACTED_FOR_PRIVACY",
    "ips4_login_key": "REDACTED_FOR_PRIVACY",
    "ips4_loggedIn": "REDACTED_FOR_PRIVACY",
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:140.0) Gecko/20100101 Firefox/140.0",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
    "Accept-Encoding": "gzip, deflate",
    "Referer": "https://sstm.moe/",
}

BASE_URL = "https://sstm.moe/profile/"
THROTTLE_DELAY = 0.5  # seconds between requests

# Create a session to maintain cookies across redirects
session = requests.Session()
session.headers.update(HEADERS)
session.cookies.update(COOKIES)


@dataclass
class User:
    """Dataclass representing a forum user's profile."""
    user_id: int
    username: str
    content_count: int  # 内容数 - total posts/content
    days_won: int  # 赢得天数 - days won (most liked content)
    jiecao: float  # 节操 - main virtual currency
    fuyuan: int  # 福缘 - fortune/luck points
    feathers: float  # 羽毛 - feathers currency
    jiecao_bank: float  # 节操值 - bank balance
    join_date: Optional[str] = None  # ISO format date string
    last_visit: Optional[str] = None  # Last activity timestamp


def fetch_page(user_id: int) -> Optional[str]:
    """Fetch the profile page for a given user ID. Returns HTML or None if not found."""
    url = f"{BASE_URL}{user_id}-x/"  # Using 'x' as placeholder, will redirect to actual username
    try:
        response = session.get(url, allow_redirects=True)
        if response.status_code == 200:
            return response.text
        return None
    except requests.RequestException as e:
        print(f"Error fetching user {user_id}: {e}")
        return None


def user_exists(user_id: int) -> bool:
    """Check if a user exists by fetching their profile page."""
    html = fetch_page(user_id)
    if html is None:
        return False
    soup = BeautifulSoup(html, 'html.parser')
    profile_header = soup.find('div', id='elProfileHeader')
    return profile_header is not None


def parse_number(text: str) -> float:
    """Parse a number from text, removing commas and non-numeric characters."""
    if not text:
        return 0.0
    cleaned = re.sub(r'[^\d.-]', '', text.replace(',', ''))
    try:
        return float(cleaned) if cleaned else 0.0
    except ValueError:
        return 0.0


def parse_user(html: str, user_id: int) -> Optional[User]:
    """Parse user information from the profile HTML page."""
    soup = BeautifulSoup(html, 'html.parser')

    # Check if valid profile page
    profile_header = soup.find('div', id='elProfileHeader')
    if not profile_header:
        return None

    # Extract username from title (format: "username - SS同盟")
    username = "Unknown"
    if soup.title and soup.title.string:
        title_parts = soup.title.string.split(' - ')
        if title_parts:
            username = title_parts[0].strip()

    # Extract content count (内容数)
    content_count = 0
    content_heading = soup.find('h4', string='内容数')
    if content_heading:
        parent_li = content_heading.find_parent('li')
        if parent_li:
            text = parent_li.get_text(strip=True)
            text = text.replace('内容数', '').strip()
            content_count = int(parse_number(text))

    # Extract days won (赢得天数)
    days_won = 0
    days_heading = soup.find('h4', string='赢得天数')
    if days_heading:
        parent_li = days_heading.find_parent('li')
        if parent_li:
            span = parent_li.find('span', {'data-ipstooltip': True})
            if span:
                days_won = int(parse_number(span.get_text()))
            else:
                text = parent_li.get_text(strip=True)
                text = text.replace('赢得天数', '').strip()
                days_won = int(parse_number(text))

    # Extract join date (加入)
    join_date = None
    join_heading = soup.find('h4', string='加入')
    if join_heading:
        parent_li = join_heading.find_parent('li')
        if parent_li:
            time_tag = parent_li.find('time')
            if time_tag and time_tag.get('datetime'):
                join_date = time_tag['datetime']

    # Extract last visit (最后访问)
    last_visit = None
    last_visit_heading = soup.find('h4', string='最后访问')
    if last_visit_heading:
        parent_li = last_visit_heading.find_parent('li')
        if parent_li:
            time_tag = parent_li.find('time')
            if time_tag and time_tag.get('datetime'):
                last_visit = time_tag['datetime']

    # Helper function to extract currency from economy section
    def extract_currency(label: str) -> float:
        currency_label = soup.find('strong', string=label)
        if currency_label:
            parent_item = currency_label.find_parent('li')
            if parent_item:
                value_span = parent_item.find('span', class_='ipsDataItem_main')
                if value_span:
                    return parse_number(value_span.get_text())
        return 0.0

    # Extract currencies
    jiecao = extract_currency('节操')
    fuyuan = int(extract_currency('福缘'))
    feathers = extract_currency('羽毛')
    jiecao_bank = extract_currency('节操值')

    return User(
        user_id=user_id,
        username=username,
        content_count=content_count,
        days_won=days_won,
        jiecao=jiecao,
        fuyuan=fuyuan,
        feathers=feathers,
        jiecao_bank=jiecao_bank,
        join_date=join_date,
        last_visit=last_visit
    )


def fetch_user(user_id: int) -> Optional[User]:
    """Fetch and parse a single user's profile. Returns User or None if not found."""
    html = fetch_page(user_id)
    if html is None:
        return None
    return parse_user(html, user_id)


def find_max_user_id(low: int = 417399, high: int = 418000) -> int:
    """
    Binary search to find the maximum valid user ID in the given range.
    Returns the largest user ID that corresponds to a valid user.
    """
    print(f"Binary searching for max user ID between {low} and {high}...")
    result = low

    while low <= high:
        mid = (low + high) // 2
        print(f"  Checking user ID {mid}...", end=" ", flush=True)

        exists = user_exists(mid)
        time.sleep(THROTTLE_DELAY)

        if exists:
            print("exists")
            result = mid
            low = mid + 1
        else:
            print("not found")
            high = mid - 1

    print(f"Max user ID found: {result}")
    return result


def sample_users(num_samples: int, max_user_id: int, skip_ids: set = None) -> List[User]:
    """
    Randomly sample users from ID 1 to max_user_id.
    Skips IDs in skip_ids (known invalid users like ID 2).
    """
    if skip_ids is None:
        skip_ids = set(range(1, 10))  # Skip first few IDs which may be special/invalid

    users = []
    attempted = set()

    all_valid_ids = [i for i in range(1, max_user_id + 1) if i not in skip_ids]
    sample_ids = random.sample(all_valid_ids, min(num_samples * 2, len(all_valid_ids)))

    print(f"\nSampling {num_samples} users from {len(all_valid_ids)} possible IDs...")

    for user_id in sample_ids:
        if len(users) >= num_samples:
            break

        if user_id in attempted:
            continue
        attempted.add(user_id)

        print(f"  Fetching user {user_id} ({len(users)+1}/{num_samples})...", end=" ", flush=True)
        user = fetch_user(user_id)
        time.sleep(THROTTLE_DELAY)

        if user:
            users.append(user)
            print(f"OK - {user.username}")
        else:
            print("not found, skipping")

    return users


def save_users_to_json(users: List[User], filename: str = "users_data.json"):
    """Save the list of users to a JSON file."""
    data = {
        "collected_at": datetime.now().isoformat(),
        "total_users": len(users),
        "users": [asdict(user) for user in users]
    }

    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"\nSaved {len(users)} users to {filename}")


def main():
    """Main function to collect user data."""
    # Step 1: Find the maximum valid user ID
    max_user_id = find_max_user_id(417399, 418000)

    # Step 2: Sample random users
    num_samples = 500  # Adjust as needed
    users = sample_users(num_samples, max_user_id)

    # Step 3: Save to JSON
    save_users_to_json(users)

    # Print summary
    if users:
        print("\n--- Summary ---")
        print(f"Total users collected: {len(users)}")
        print(f"Avg content count: {sum(u.content_count for u in users) / len(users):.1f}")
        print(f"Avg 节操 (jiecao): {sum(u.jiecao for u in users) / len(users):.2f}")
        print(f"Avg 福缘 (fuyuan): {sum(u.fuyuan for u in users) / len(users):.1f}")
        print(f"Avg 羽毛 (feathers): {sum(u.feathers for u in users) / len(users):.2f}")
        print(f"Avg 节操值 (bank): {sum(u.jiecao_bank for u in users) / len(users):.2f}")


if __name__ == "__main__":
    # Test with a single user first
    print("Testing with user 151441...")
    test_user = fetch_user(151441)
    if test_user:
        print(f"User: {test_user.username}")
        print(f"  ID: {test_user.user_id}")
        print(f"  Content count: {test_user.content_count}")
        print(f"  Days won: {test_user.days_won}")
        print(f"  节操 (jiecao): {test_user.jiecao}")
        print(f"  福缘 (fuyuan): {test_user.fuyuan}")
        print(f"  羽毛 (feathers): {test_user.feathers}")
        print(f"  节操值 (bank): {test_user.jiecao_bank}")
        print(f"  Join date: {test_user.join_date}")
        print(f"  Last visit: {test_user.last_visit}")
    else:
        print("Failed to fetch test user")

    print("\n" + "="*50)

    # Run the main collection
    main()
