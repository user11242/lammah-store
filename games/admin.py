from django.contrib import admin
from .models import Game, Order, GameImage, OrderItem

class GameImageInline(admin.TabularInline):
    model = GameImage
    extra = 1
    max_num = 5

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('game', 'quantity', 'price_at_order')

@admin.register(Game)
class GameAdmin(admin.ModelAdmin):
    list_display = ('admin_thumbnail', 'name', 'slug', 'age_min', 'players_min', 'playtime_min')
    prepopulated_fields = {'slug': ('name',)}
    inlines = [GameImageInline]

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer_name', 'city', 'total_price', 'status', 'created_at')
    list_filter = ('status', 'city', 'created_at')
    search_fields = ('customer_name', 'phone_number', 'address_details')
    list_editable = ('status',)
    inlines = [OrderItemInline]
