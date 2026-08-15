"""
Test script: writes one test product to the database
"""
from load_django import *
from parser_app.models import Product


product, created = Product.objects.get_or_create(
    title='Test product',
    source='test',
)

print(f'Created: {created}, ID: {product.id}')