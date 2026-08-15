from django.db import models

# Create your models here.

class Product(models.Model):

    url = models.CharField(max_length=500, null=True, blank=True)
    source = models.CharField(max_length=25, null=True, blank=True)  # bs4 / selenium / playwright

    title = models.CharField(max_length=500, null=True, blank=True)
    color = models.CharField(max_length=100, null=True, blank=True)
    memory = models.CharField(max_length=100, null=True, blank=True)
    manufacturer = models.CharField(max_length=100, null=True, blank=True)

    price = models.CharField(max_length=50, null=True, blank=True)
    price_promo = models.CharField(max_length=50, null=True, blank=True)

    photos = models.JSONField(null=True, blank=True)            # list of image URLs
    product_code = models.CharField(max_length=50, null=True, blank=True)
    reviews_count = models.CharField(max_length=50, null=True, blank=True)

    screen_diagonal = models.CharField(max_length=100, null=True, blank=True)
    display_resolution = models.CharField(max_length=100, null=True, blank=True)

    characteristics = models.JSONField(null=True, blank=True)   # dict of all specs

    def __str__(self):
        return f"Title: {self.title}"

    class Meta:
        verbose_name = "Product"
