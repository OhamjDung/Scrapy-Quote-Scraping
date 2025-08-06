import scrapy


class PuhspiderSpider(scrapy.Spider):
    name = "puhspider"
    allowed_domains = ["books.toscrape.com"]
    start_urls = ["https://books.toscrape.com"]

    def parse(self, response):
        books = response.css("article.product_pod")
        for book in books:
            book_ur = book.css('h3 a::attr(href)')
            if "catalogue" in book_ur:
                book_url = 'https://books.toscrape.com/' + book_ur
            else:
                book_url = "https://books.toscrape.com/catalogue/" + book_ur

            yield response.follow(book_url, callback = self.parse_book)

        next_page = response.css('li.next a::attr(href)').get()

        if next_page is not None:
            if "catalogue" in next_page:
                next_page_url = 'https://books.toscrape.com/' + next_page
            else:
                next_page_url = "https://books.toscrape.com/catalogue/" + next_page

            yield response.follow(next_page_url, self.parse)

    def parse_book(self, response):
       pass

        
