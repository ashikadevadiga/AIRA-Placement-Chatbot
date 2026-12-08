import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

def scrape_website(url):
    parsed = urlparse(url)
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"

    robot = RobotFileParser()
    robot.set_url(robots_url)

    try:
        robot.read()
        if not robot.can_fetch("CampusPlacementBot", url):
            print("Scraping is not permitted:", url)
            return None
    except Exception:
        print("Could not verify robots.txt. Skipping:", url)
        return None

    headers = {"User-Agent": "CampusPlacementBot/1.0"}
    response = requests.get(url, headers=headers, timeout=15)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()

    return soup.get_text(separator=" ", strip=True)


if __name__ == "__main__":
    url = "https://www.geeksforgeeks.org/"
    text = scrape_website(url)

    if text:
        with open("website_data.txt", "w", encoding="utf-8") as file:
            file.write(text)

        print("Website content saved successfully!")
