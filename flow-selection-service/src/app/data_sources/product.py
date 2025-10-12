from app.api.v1.schemas.product import Product
from decimal import Decimal

DEFAULT_PRODUCTS = [
    Product(
        name="Большой кредит",
        max_amount=500000,
        term_days=365,
        interest_rate_daily=Decimal('1.5')
    ),
    Product(
        name="Кредит поменьше",
        max_amount=200000,
        term_days=180,
        interest_rate_daily=Decimal('2.0')
    ),
        Product(
        name="Ваще маленький кредит",
        max_amount=100000,
        term_days=90,
        interest_rate_daily=Decimal('4.3')
    )
]

class ProductRepository:
    def __init__(self, products):
        self.known_phones = set()
        self.products = list(products) if products else []

    def get_products(self):
        return self.products
    
    def add_client(self, client):
        self.known_phones.add(client)
        
    def is_pioneer(self, client):
        return client not in self.known_phones


product_repository = ProductRepository(products=DEFAULT_PRODUCTS)
