import scrapy


class SiahuatSpider(scrapy.Spider):
    name = "siahuat"
    allowed_domains = ["store.siahuat.com"]
    start_urls = ["https://store.siahuat.com/search?_text=A-STAR&page=1"]

    def parse(self, response):
        # Extract product cards from the search results page
        products = response.css('div.MuiCard-root')
        
        for product in products:
            # Extract product information from the card
            product_name = product.css('a[href*="/product/"] p::text').get()
            product_url = product.css('a[href*="/product/"]::attr(href)').get()
            price = product.xpath('.//span[contains(@class, "MuiTypography-h5")]/text()').get()
            code = product.xpath('.//span[contains(@class, "MuiTypography-caption")]/text()').re_first(r'code:\s*(\S+)')
            image_alt = product.css('img::attr(alt)').get()
            
            if product_url:
                # Make URL absolute if it's relative
                product_url = response.urljoin(product_url)
                
                yield scrapy.Request(
                    product_url,
                    callback=self.parse_product_detail,
                    meta={
                        'product_name': product_name,
                        'price': price,
                        'code': code,
                        'image_alt': image_alt
                    }
                )
        
        # Handle pagination (5 pages total)
        current_page = response.meta.get('page', 1)
        if current_page < 5:
            next_page = current_page + 1
            next_url = f"https://store.siahuat.com/search?_text=A-STAR&page={next_page}"
            yield scrapy.Request(
                next_url,
                callback=self.parse,
                meta={'page': next_page}
            )
    
    def parse_product_detail(self, response):
        """Extract detailed product information from the product page"""
        product_name = response.meta.get('product_name')
        price = response.meta.get('price')
        code = response.meta.get('code')
        
        # Extract image URL from the img tag
        image_url = response.css('img::attr(src)').get()
        
        # Extract overview/description
        overview = response.css('p::text, div.product-description::text').getall()
        overview = ' '.join([text.strip() for text in overview if text.strip()])
        
        # Extract specs (usually in a table or list)
        specs = {}
        spec_rows = response.css('tr')
        for row in spec_rows:
            spec_key = row.css('td:nth-child(1)::text').get()
            spec_value = row.css('td:nth-child(2)::text').get()
            if spec_key and spec_value:
                specs[spec_key.strip()] = spec_value.strip()
        
        yield {
            'product_name': product_name,
            'price': price,
            'code': code,
            'product_url': response.url,
            'image_url': image_url,
            'overview': overview,
            'specs': specs
        }
