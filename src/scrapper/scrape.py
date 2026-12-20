import logging
from dataclasses import dataclass
from selenium.common.exceptions import WebDriverException
from flask import request
from selenium import webdriver
from selenium.webdriver.common.by import By
from src.exception import CustomException
from bs4 import BeautifulSoup as bs
import pandas as pd
import os, sys
import time
from selenium.webdriver.chrome.options import Options
from urllib.parse import quote


logger = logging.getLogger(__name__)


class ScrapeStopped(Exception):
    """A collection run stopped with an explanation suitable for the UI."""


@dataclass
class ScrapeReport:
    stage: str = "Product search"
    page_title: str = ""
    product_links: int | None = None
    products_checked: int = 0
    review_links: int = 0
    review_rows: int = 0

    def summary(self):
        links = "not counted" if self.product_links is None else self.product_links
        return (
            f"Last step: {self.stage}\n"
            f"Page title: {self.page_title or '(unavailable)'}\n"
            f"Product links found: {links}\n"
            f"Products checked: {self.products_checked}\n"
            f"Review links found: {self.review_links}\n"
            f"Review rows read: {self.review_rows}"
        )


class ScrapeReviews:
    def __init__(self,
                 product_name:str,
                 no_of_products:int):
        options = Options()
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument('--headless')
        options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        # Start a new Chrome browser session
        self.driver = webdriver.Chrome(options=options)

        self.product_name = product_name
        self.no_of_products = no_of_products
        self.report = ScrapeReport()

    def _open_page(self, url, stage, wait_seconds=0):
        self.report.stage = stage
        self.report.page_title = ""
        self.driver.get(url)
        if wait_seconds:
            time.sleep(wait_seconds)
        title = " ".join(self.driver.title.split())[:160]
        self.report.page_title = title
        if title.casefold() == "site maintenance":
            raise ScrapeStopped(f"Myntra returned its Site Maintenance page during {stage.lower()}. Live collection stopped.")
        if title.casefold().startswith(("access denied", "403 forbidden", "403 - forbidden")):
            raise ScrapeStopped(f"The {stage.lower()} page reported that access was denied. Collection stopped.")

    def scrape_product_urls(self, product_name):
        try:
            search_string = product_name.replace(" ","-")
            # no_of_products = int(self.request.form['prod_no'])

            encoded_query = quote(search_string)
            # Navigate to the URL
            url = f"https://www.myntra.com/{search_string}?rawQuery={encoded_query}"
            self._open_page(url, "Product search", wait_seconds=5)
            
            myntra_text = self.driver.page_source
            myntra_html = bs(myntra_text, "html.parser")
            pclass = myntra_html.findAll("ul", {"class": "results-base"})

            product_urls = []
            for i in pclass:
                href = i.find_all("a", href=True)

                for product_no in range(len(href)):
                    t = href[product_no]["href"]
                    product_urls.append(t)

            return product_urls

        except ScrapeStopped:
            raise
        except Exception as e:
            raise CustomException(e, sys)

    def extract_reviews(self, product_link):
        try:
            productLink = "https://www.myntra.com/" + product_link
            self._open_page(productLink, "Product details", wait_seconds=2)
            prodRes = self.driver.page_source
            prodRes_html = bs(prodRes, "html.parser")
            title_h = prodRes_html.findAll("title")

            if title_h:
                self.product_title = title_h[0].text
            else:
                self.product_title = "Unknown Product"

            self.product_rating_value = "N/A"
            overallRating = prodRes_html.findAll(
                "div", {"class": "index-overallRating"}
            )
            for i in overallRating:
                div_elem = i.find("div")
                if div_elem:
                    self.product_rating_value = div_elem.text
            
            self.product_price = "N/A"
            price = prodRes_html.findAll("span", {"class": "pdp-price"})
            for i in price:
                self.product_price = i.text
            product_reviews = prodRes_html.find(
                "a", {"class": "detailed-reviews-allReviews"}
            )

            if not product_reviews or not product_reviews.get("href"):
                return None
            return product_reviews
        except ScrapeStopped:
            raise
        except Exception as e:
            raise CustomException(e, sys)
        
    def scroll_to_load_reviews(self):
        # Change the window size to load more data
        self.driver.set_window_size(1920, 1080)

        # Get the initial height of the page
        last_height = self.driver.execute_script("return document.body.scrollHeight")
        
        scroll_count = 0
        max_scrolls = 5  # Limit scrolls to prevent hanging on products with thousands of reviews
        
        while scroll_count < max_scrolls:
            # Scroll down by a small amount
            self.driver.execute_script("window.scrollBy(0, 1000);")
            time.sleep(1.5)  # Slightly faster sleep
            
            # Calculate the new height after scrolling
            new_height = self.driver.execute_script("return document.body.scrollHeight")
            
            # Break the loop if no new content is loaded
            if new_height == last_height:
                break
            
            last_height = new_height
            scroll_count += 1



    def extract_products(self, product_reviews: list):
        try:
            t2 = product_reviews["href"]
            Review_link = "https://www.myntra.com" + t2
            self._open_page(Review_link, "Customer reviews")
            
            self.scroll_to_load_reviews()
            
            review_page = self.driver.page_source

            review_html = bs(review_page, "html.parser")
            review = review_html.findAll(
                "div", {"class": "detailed-reviews-userReviewsContainer"}
            )

            user_rating = []
            for i in review:
                user_rating = i.findAll(
                    "div", {"class": "user-review-main user-review-showRating"}
                )
                user_comment = i.findAll(
                    "div", {"class": "user-review-reviewTextWrapper"}
                )
                user_name = i.findAll("div", {"class": "user-review-left"})

            reviews = []
            for i in range(len(user_rating)):
                try:
                    rating = (
                        user_rating[i]
                        .find("span", class_="user-review-starRating")
                        .get_text()
                        .strip()
                    )
                except:
                    rating = "No rating Given"
                try:
                    comment = user_comment[i].text
                except:
                    comment = "No comment Given"
                try:
                    name = user_name[i].find("span").text
                except:
                    name = "No Name given"
                try:
                    date = user_name[i].find_all("span")[1].text
                except:
                    date = "No Date given"

                mydict = {
                    "Product Name": self.product_title,
                    "Over_All_Rating": self.product_rating_value,
                    "Price": self.product_price,
                    "Date": date,
                    "Rating": rating,
                    "Name": name,
                    "Comment": comment,
                }
                reviews.append(mydict)  #  a list of all dictionary elements

            review_data = pd.DataFrame(
                reviews,
                columns=[
                    "Product Name",
                    "Over_All_Rating",
                    "Price",
                    "Date",
                    "Rating",
                    "Name",
                    "Comment",
                ],
            )

            return review_data

        except ScrapeStopped:
            raise
        except Exception as e:
            raise CustomException(e, sys)
        
    
    def skip_products(self, search_string, no_of_products, skip_index):
        product_urls: list = self.scrape_product_urls(search_string, no_of_products + 1)

        product_urls.pop(skip_index)

    def get_review_data(self) -> pd.DataFrame:
        try:
            product_urls = self.scrape_product_urls(product_name=self.product_name)
            self.report.product_links = len(product_urls)
            if not product_urls:
                raise ScrapeStopped("The search page returned no recognizable product links.")

            product_details = []
            for product_url in product_urls:
                self.report.products_checked += 1
                review = self.extract_reviews(product_url)
                if review is None:
                    continue

                self.report.review_links += 1
                frame = self.extract_products(review)
                if frame.empty:
                    continue

                self.report.review_rows += len(frame)
                product_details.append(frame)
                if len(product_details) >= self.no_of_products:
                    break

            if not self.report.review_links:
                raise ScrapeStopped("The product pages checked had no recognizable review links.")
            if not product_details:
                raise ScrapeStopped("The review pages opened, but no review rows could be read.")

            self.report.stage = "Saving collected reviews to CSV"
            data = pd.concat(product_details, axis=0)
            data.to_csv("data.csv", index=False)
            return data

        except ScrapeStopped as exc:
            logger.warning("%s\n%s", exc, self.report.summary())
            raise
        except Exception:
            logger.exception("Review collection failed.\n%s", self.report.summary())
            raise
        finally:
            try:
                self.driver.quit()
            except WebDriverException:
                logger.warning("The browser session could not be closed.", exc_info=True)
