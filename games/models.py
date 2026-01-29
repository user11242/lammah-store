from django.db import models
from django.utils.html import format_html

class Game(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    short_description = models.TextField()
    detailed_description = models.TextField(blank=True, null=True)
    age_min = models.PositiveIntegerField(default=7)
    players_min = models.PositiveIntegerField(default=2)
    players_max = models.PositiveIntegerField(default=8)
    playtime_min = models.PositiveIntegerField(default=10)
    playtime_max = models.PositiveIntegerField(default=30)
    image = models.ImageField(upload_to='games/', blank=True, null=True)

    def __str__(self):
        return self.name

    def admin_thumbnail(self):
        if self.image:
            return format_html('<img src="{}" width="50" height="50" style="object-fit: cover; border-radius: 5px;" />', self.image.url)
        return "No Image"
    admin_thumbnail.short_description = 'Thumbnail'


class GameImage(models.Model):
    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='games/gallery/')
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"Image for {self.game.name}"


class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'قيد الانتظار'),
        ('confirmed', 'تم التأكيد'),
        ('shipped', 'تم الشحن'),
        ('delivered', 'تم التوصيل'),
        ('cancelled', 'ملغي'),
    ]

    CITY_CHOICES = [
        ('amman', 'عمان'),
        ('zarqa', 'الزرقاء'),
        ('irbid', 'إربد'),
        ('balqa', 'البلقاء'),
        ('madaba', 'مأدبا'),
        ('mafraq', 'المفرق'),
        ('jerash', 'جرش'),
        ('ajloun', 'عجلون'),
        ('karak', 'الكرك'),
        ('tafileh', 'الطفيلة'),
        ('maan', 'معان'),
        ('aqaba', 'العقبة'),
    ]

    customer_name = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=20)
    city = models.CharField(max_length=50, choices=CITY_CHOICES, default='amman')
    address_details = models.TextField()
    
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    delivery_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order #{self.id} - {self.customer_name}"

    class Meta:
        ordering = ['-created_at']

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    game = models.ForeignKey(Game, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    price_at_order = models.DecimalField(max_digits=10, decimal_places=2, default=7.00)

    def __str__(self):
        return f"{self.quantity} x {self.game.name} (Order #{self.order.id})"
