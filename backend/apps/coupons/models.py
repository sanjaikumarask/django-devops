from django.db import models
from django.conf import settings
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator

class Coupon(models.Model):
    DISCOUNT_TYPES = (
        ('FLAT', 'Flat Amount'),
        ('PERCENTAGE', 'Percentage'),
    )

    code = models.CharField(max_length=50, unique=True, db_index=True)
    discount_type = models.CharField(max_length=10, choices=DISCOUNT_TYPES, default='PERCENTAGE')
    value = models.DecimalField(max_digits=10, decimal_places=2, help_text="Amount or Percentage")
    
    min_purchase_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    max_discount_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, help_text="For percentage types")
    
    start_date = models.DateTimeField(default=timezone.now)
    end_date = models.DateTimeField(null=True, blank=True)
    
    active = models.BooleanField(default=True)
    usage_limit = models.PositiveIntegerField(null=True, blank=True, help_text="Total times this coupon can be used")
    used_count = models.PositiveIntegerField(default=0)
    
    limit_per_user = models.PositiveIntegerField(default=1, help_text="Times a single user can use this")

    def is_valid(self, user, total_amount=0):
        now = timezone.now()
        
        if not self.active:
            return False, "Coupon is inactive"
            
        if self.start_date > now:
            return False, "Coupon not yet active"
            
        if self.end_date and self.end_date < now:
            return False, "Coupon has expired"
            
        if self.usage_limit and self.used_count >= self.usage_limit:
            return False, "Coupon usage limit reached"
            
        if total_amount < self.min_purchase_amount:
            return False, f"Minimum purchase of {self.min_purchase_amount} required"
            
        # Check per user limit
        from .models import UserCouponUsage
        user_usage = UserCouponUsage.objects.filter(user=user, coupon=self).count()
        if user_usage >= self.limit_per_user:
            return False, "You have already used this coupon"
            
        return True, "Valid"

    def calculate_discount(self, total_amount):
        if self.discount_type == 'FLAT':
            discount = self.value
        else:
            discount = (self.value / 100) * total_amount
            if self.max_discount_amount:
                discount = min(discount, self.max_discount_amount)
        
        return min(discount, total_amount)

    def __str__(self):
        return f"{self.code} ({self.discount_type})"

class UserCouponUsage(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    coupon = models.ForeignKey(Coupon, on_delete=models.CASCADE)
    order_id = models.CharField(max_length=50, null=True, blank=True) # Linked after order creation
    used_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "User Coupon Usage"
