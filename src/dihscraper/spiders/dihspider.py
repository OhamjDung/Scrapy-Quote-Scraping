# import scrapy
# import unicodedata
# from dihscraper.items import BookItem


# class DihspiderSpider(scrapy.Spider):
#     name = "dihspider"
#     allowed_domains = ["quotes.toscrape.com"]
#     start_urls = ["https://quotes.toscrape.com/"]

#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)
#         self.seen_quotes = set()
#         self.seen_authors = set()
#         self.pending_quotes = {}  

#     def parse(self, response):
#         def normalize(text):
#             text = text.strip()
#             text = unicodedata.normalize("NFKD", text)
#             return text

#         quotes = response.css("div.quote")
#         for quote in quotes:
#             text = quote.css('span.text::text').get()
#             norm_text = normalize(text)
#             author = quote.css('span small.author::text').get()
#             tags = quote.css('div.tags a.tag::text').getall()
#             about = quote.css('span a::attr(href)').get()
#             about_link = response.urljoin(about)

#             # Skip exact duplicate quotes
#             if norm_text in self.seen_quotes:
#                 continue
#             self.seen_quotes.add(norm_text)

#             if author not in self.seen_authors:
#                 self.seen_authors.add(author)
#                 yield response.follow(
#                     about_link,
#                     self.author_parse,
#                     meta={
#                         "text": text,
#                         "author": author,
#                         "tags": tags,
#                     }
#                 )
#             else:

#                 book_item = BookItem()
#                 book_item["text"] = text
#                 book_item["author"] = author
#                 book_item["tags"] = tags
#                 book_item["DOB"] = None
#                 book_item["POB"] = None
#                 book_item["Description"] = None
#                 yield book_item

#         next_page = response.css('li.next a::attr(href)').get()
#         if next_page:
#             yield response.follow(next_page, self.parse)

#     def author_parse(self, response):
#         author = response.meta["author"]
#         text = response.meta["text"]
#         tags = response.meta["tags"]

#         dob = response.css('span.author-born-date::text').get()
#         pob = response.css('span.author-born-location::text').get()
#         description = response.css('div.author-description::text').get()

#         book_item = BookItem()
#         book_item["text"] = text
#         book_item["author"] = author
#         book_item["tags"] = tags
#         book_item["DOB"] = dob
#         book_item["POB"] = pob
#         book_item["Description"] = description.strip() if description else None
#         yield book_item

import scrapy
import unicodedata
from dihscraper.items import BookItem


class DihspiderSpider(scrapy.Spider):
    name = "dihspider"
    allowed_domains = ["quotes.toscrape.com"]
    start_urls = ["https://quotes.toscrape.com/"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.seen_quotes = set()
        self.seen_authors = set()
        self.pending_quotes = {}  # { author_name: [ {text, tags}, ... ] }

    def parse(self, response):
        def normalize(text):
            text = text.strip()
            return unicodedata.normalize("NFKD", text)

        quotes = response.css("div.quote")
        for quote in quotes:
            text = quote.css('span.text::text').get()
            norm_text = normalize(text)
            author = quote.css('span small.author::text').get()
            tags = quote.css('div.tags a.tag::text').getall()
            about = quote.css('span a::attr(href)').get()
            about_link = response.urljoin(about)

            # Skip exact duplicate quotes
            if norm_text in self.seen_quotes:
                continue
            self.seen_quotes.add(norm_text)

            # Add quote to pending list
            self.pending_quotes.setdefault(author, []).append({
                "text": text,
                "tags": tags
            })

            # Visit the author page only once
            if author not in self.seen_authors:
                self.seen_authors.add(author)
                yield response.follow(
                    about_link,
                    callback=self.author_parse,
                    meta={"author": author}
                )

        # Continue to next page
        next_page = response.css('li.next a::attr(href)').get()
        if next_page:
            yield response.follow(next_page, self.parse)

    def author_parse(self, response):
        author = response.meta["author"]
        dob = response.css('span.author-born-date::text').get()
        pob = response.css('span.author-born-location::text').get()
        description = response.css('div.author-description::text').get()
        description = description.strip() if description else None

        for quote in self.pending_quotes.get(author, []):
            book_item = BookItem()
            book_item["text"] = quote["text"]
            book_item["author"] = author
            book_item["tags"] = quote["tags"]
            book_item["DOB"] = dob
            book_item["POB"] = pob
            book_item["Description"] = description
            yield book_item
