from itemadapter import ItemAdapter

class DihscraperPipeline:
    def process_item(self, item, spider):
        adapter = ItemAdapter(item)

        pob = adapter.get('POB')  # e.g., 'in Ulm, Germany'
        if pob:
            # Remove 'in ' prefix
            pob_clean = pob.replace("in ", "", 1).strip()

            # Extract the country (after the last comma)
            if ',' in pob_clean:
                country = pob_clean.split(',')[-1].strip()
            else:
                country = 'Unknown'

            adapter['POB'] = pob_clean
            adapter['Country'] = country

        return item

import mysql.connector

class SaveToMySQLPipeline:
    
    def __init__(self):
        self.conn = mysql.connector.connect(
            host = 'localhost',
            user = 'root',
            password = 'Monopoly123@',
            database = 'quotes'
        )

        self.cur = self.conn.cursor()

    # get this working and then you can start to try out like different datatypes

        self.cur.execute("""
            CREATE TABLE IF NOT EXISTS quotes(
                DOB text,
                POB text,
                Country text, 
                Description text,
                quote_text text,
                author text,
                tags text,
                UNIQUE (quote_text(255), author(255))
            )
            """)
        

    def process_item(self, item, spider):

        import json

        self.cur.execute("""insert ignore into quotes (
                DOB,
                POB,
                Country,
                Description,
                quote_text,
                author,
                tags
                ) values (
                    %s,
                    %s,
                    %s,
                    %s,
                    %s,
                    %s,
                    %s
                ) 
        """, (
            item['DOB'],
            item['POB'],
            item['Country'],
            item['Description'],
            item['text'],
            item['author'],
            json.dumps(item['tags'])
        )
        )

        self.conn.commit()
        return item
    
    def close_spider(self, spider):
        self.cur.close()
        self.conn.close()
