
from urllib.parse import urljoin
import pandas as pd
import requests
from bs4 import BeautifulSoup
import pprint


current_url = "https://books.toscrape.com/"
headers = {
    "User-Agent" :"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/149.0.0.0 Safari/537.36"
}
scraped_book = []

while current_url:
    print(f"scraping: {current_url}")
    try: 
        response = requests.get(current_url, headers=headers, timeout= 10)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        products = soup.find_all("article", class_="product_pod")

        for product in products:

            title_tag = product.find("h3").find("a")
            title = title_tag["title"] if title_tag and title_tag.has_attr("title") else "N/A"

            price_tag = product.find("p", class_="price_color")
            price = price_tag.text.strip() if price_tag else "N/A"
            clean_price = "".join(char for char in price if char.isdigit() or char == ".")

            instock_tag = product.find("p", class_="instock availability")
            if instock_tag:
                raw_stock = instock_tag.text.strip().lower()
                is_instock = "in stock" in raw_stock
            else:
                is_instock = False

            scraped_book.append({
                "Title": title,
                "Price": clean_price,
                "Availability": is_instock
            })

        next_button = soup.find("li", class_="next")
        if next_button:
            next_page_url = next_button.find("a")["href"]
            current_url = urljoin(current_url, next_page_url)
        else:
            current_url = None

        df = pd.DataFrame(scraped_book)
        df.to_csv("books.csv", index=False, encoding="utf-8")
        print(f"Success! Successfully scraped {len(scraped_book)} books and saved to 'books.csv'.")

    except requests.exceptions.RequestException as e:
        print(f"Network Error: {e}")
    except Exception as e:
        print(f"An error occured during paarsing/saving: {e}")