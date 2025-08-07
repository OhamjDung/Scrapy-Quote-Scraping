# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy

class DihscraperItem(scrapy.Item):
    # define the fields for your item here like:
    name = scrapy.Field()
    pass

class BookItem(scrapy.Item):
    DOB = scrapy.Field()
    POB  = scrapy.Field()
    text  = scrapy.Field() 
    author  = scrapy.Field() 
    tags  = scrapy.Field()
    Country = scrapy.Field()
    Description  = scrapy.Field()