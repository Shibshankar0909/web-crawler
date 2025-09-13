import requests
from bs4 import BeautifulSoup
import json
import urllib.parse
import pdfplumber

def download_and_read_pdf(pdf_url):
    try:
        # Download the PDF
        response = requests.get(pdf_url)
        if response.status_code == 200:
            # Save temporarily
            pdf_filename = "temp.pdf"
            with open(pdf_filename, "wb") as f:
                f.write(response.content)
            
            # Open and extract text
            all_text = ""
            with pdfplumber.open(pdf_filename) as pdf:
                for page in pdf.pages:
                    all_text += page.extract_text() + "\n"
            
            return all_text.strip()
        else:
            print(f"Failed to download PDF: {pdf_url}")
            return None

    except Exception as e:
        print(f"Error processing PDF {pdf_url}: {e}")
        return None

# Target URL
url = "https://www.hdfcbank.com/personal/pay/cards/credit-cards/infinia-credit-card"  # Replace with your target URL
pdf_base_url = "https://www.hdfcbank.com/content/bbp/repositories/723fb80a-2dde-42a3-9793-7ae1be57c87f/?path="

# Fetch the page content
response = requests.get(url)
if response.status_code != 200:
    raise Exception(f"Failed to load page: {response.status_code}")

html_content = response.text
soup = BeautifulSoup(html_content, "html.parser")

class CardsData:
    def __init__(self):
        self.texts = []
        self.links = []

def parse_element(element, cards):
    # Special case for <a> tag
    if element.name == "a":
        href = element.attrs.get("href", "").strip()
        if href and href.startswith("http") and href.endswith("pdf"):
            cards.links.append(href)
        if href and not href.startswith("http") and href.endswith("pdf"):
            cards.links.append(pdf_base_url+href)
            pdf_text = download_and_read_pdf(pdf_base_url+href)

            if pdf_text:
                print("PDF content extracted successfully:")
                print(pdf_text[:100])  # Print first 500 chars
            else:
                print("Failed to extract PDF content.")
    else:
        # For other meaningful tags
        if element.name in ["p", "h1", "h2", "h3", "h4", "h5", "h6", "li"]:
            text = element.get_text(strip=True)
            if text:
                cards.texts.append(text)

    # Recursively parse children
    for child in element.children:
        if child.name:
            parse_element(child, cards)


# Find all divs with class 'card-detail'
card_detail_divs = soup.find_all("div", class_="card-detail")

# Collect data
all_cards = []
for div in card_detail_divs:
    cards = CardsData()
    parse_element(div, cards)
    all_cards.append({
        "texts": cards.texts,
        "links": cards.links
    })

# Save as structured JSON
import json
with open("card_texts_links.json", "w", encoding="utf-8") as f:
    json.dump({"cards": all_cards}, f, indent=4, ensure_ascii=False)

print("Extraction completed. Saved to card_texts_links.json")