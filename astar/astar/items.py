# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy


class AstarItem(scrapy.Item):
    # Sia Huat product card information
    product_name = scrapy.Field()
    price = scrapy.Field()
    code = scrapy.Field()
    product_url = scrapy.Field()
    
    # Sia Huat detailed product information
    image_url = scrapy.Field()
    overview = scrapy.Field()
    specs = scrapy.Field()


class StarredaItem(scrapy.Item):
    # Star Industrial product information
    product_id = scrapy.Field()
    product_name = scrapy.Field()
    product_url = scrapy.Field()
    image_links = scrapy.Field()
    overview = scrapy.Field()
    specs = scrapy.Field()
