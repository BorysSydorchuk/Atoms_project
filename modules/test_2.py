"""
Test script: reads all products from the database and prints them
"""
from load_django import *
from parser_app.models import Product


products = Product.objects.all()

for product in products:
    print(product.id, product.title, product.source)