import scrapy


class StarredaSpider(scrapy.Spider):
    name = "starreda"
    allowed_domains = ["starreda.com"]
    
    # List of product IDs to scrape
    product_ids = [
        "1001/2", "1001/4", "1001/5", "1002/2", "1002/4", "1002/5",
        "1317", "1318", "1510A", "1512A", "1514A", "1517A", "1520A",
        "1817", "1829/1830", "1831/1832", "1837/1838", "2001A", "2002A",
        "2003A", "2004A", "2011", "2011C", "2012", "2012C", "205", "252B",
        "309", "314", "5912", "608", "612", "613", "614", "615", "617",
        "618", "619", "619A", "620", "627", "628", "629", "630", "631",
        "635", "637", "638", "639", "677", "679", "680", "681", "682",
        "683", "684", "686", "688", "693", "693A", "694", "694A", "695",
        "695A", "697", "698", "699", "700", "813", "818", "820", "821",
        "824", "827", "828", "829", "881", "884", "888", "894", "895",
        "896", "974", "975", "976", "977", "980"
    ]
    
    def start_requests(self):
        """Generate requests for each product ID"""
        for product_id in self.product_ids:
            url = f"https://starreda.com/product/{product_id}/"
            yield scrapy.Request(url, callback=self.parse, meta={'product_id': product_id})

    def parse(self, response):
        """Extract product information from the product page"""
        product_id = response.meta.get('product_id')
        
        # Extract product title
        product_name = response.css('h1.product_title.entry-title::text').get()
        
        # Extract image links from the product gallery
        image_links = response.css('div.images img::attr(src)').getall()
        # Also try to get from picture tags if available
        if not image_links:
            image_links = response.css('picture img::attr(src)').getall()
        
        # Extract overview/description
        overview = response.css('div.woocommerce-product-details__short-description, div.product-short-description').getall()
        if not overview:
            # Try generic description
            overview = response.css('div.product_description').getall()
        overview_text = ''.join(overview).strip() if overview else ''
        
        # Extract specifications from product details table
        specs = {}
        spec_tables = response.css('table.attributes-table tr, tr.woocommerce-product-attributes-item')
        
        if spec_tables:
            for row in spec_tables:
                spec_label = row.css('th, td.label::text').get()
                spec_value = row.css('td:not(.label)::text').getall()
                
                if spec_label and spec_value:
                    spec_label_text = spec_label.strip()
                    spec_value_text = ' '.join([v.strip() for v in spec_value if v.strip()])
                    specs[spec_label_text] = spec_value_text
        
        # If no specs found in tables, try to extract from description lists
        if not specs:
            spec_items = response.css('dl.product-specs dt, dl.specifications dt')
            for dt in spec_items:
                label = dt.css('::text').get()
                dd = dt.xpath('following-sibling::dd[1]')
                value = dd.css('::text').get()
                if label and value:
                    specs[label.strip()] = value.strip()
        
        yield {
            'product_id': product_id,
            'product_name': product_name,
            'product_url': response.url,
            'image_links': image_links,
            'overview': overview_text,
            'specs': specs
        }
