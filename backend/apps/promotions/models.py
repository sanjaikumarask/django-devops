from django.db import models

class Promotion(models.Model):
    BANNER_TYPES = (
        ('HOME_CAROUSEL', 'Home Main Carousel'),
        ('TRENDING', 'Trending Section'),
        ('CATEGORY_HIGHLIGHT', 'Category Highlight'),
        ('OFFER_BANNER', 'Static Offer Banner'),
    )

    TARGET_TYPES = (
        ('PRODUCT', 'Specific Product'),
        ('CATEGORY', 'Specific Category'),
        ('URL', 'External URL'),
        ('NONE', 'No Action'),
    )

    title = models.CharField(max_length=255)
    subtitle = models.CharField(max_length=255, blank=True, null=True)
    image = models.ImageField(upload_to='promotions/')
    
    banner_type = models.CharField(max_length=20, choices=BANNER_TYPES, default='HOME_CAROUSEL')
    
    target_type = models.CharField(max_length=15, choices=TARGET_TYPES, default='NONE')
    target_id = models.CharField(max_length=100, blank=True, null=True, help_text="Product or Category ID/Slug")
    
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['display_order', '-created_at']

    def __str__(self):
        return f"{self.title} ({self.get_banner_type_display()})"
