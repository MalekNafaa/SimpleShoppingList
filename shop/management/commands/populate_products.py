from django.core.management.base import BaseCommand
from shop.models import Category, Product

class Command(BaseCommand):
    help = 'Populates the database with sample categories and products'

    def handle(self, *args, **options):
        # Create categories
        categories = [
            {'name': 'Electronics', 'slug': 'electronics'},
            {'name': 'Clothing', 'slug': 'clothing'},
            {'name': 'Books', 'slug': 'books'},
            {'name': 'Home', 'slug': 'home'},
        ]
        
        created_categories = []
        for cat_data in categories:
            category, created = Category.objects.get_or_create(
                slug=cat_data['slug'],
                defaults={'name': cat_data['name']}
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created category: {category.name}'))
            created_categories.append(category)

        # Create sample products
        products = [
            {
                'name': 'Wireless Earbuds',
                'slug': 'wireless-earbuds',
                'description': 'High-quality wireless earbuds with noise cancellation',
                'price': '99.99',
                'category_slug': 'electronics',
            },
            {
                'name': 'Cotton T-Shirt',
                'slug': 'cotton-t-shirt',
                'description': 'Comfortable 100% cotton t-shirt',
                'price': '19.99',
                'category_slug': 'clothing',
            },
            {
                'name': 'Python Programming Book',
                'slug': 'python-programming-book',
                'description': 'Comprehensive guide to Python programming',
                'price': '39.99',
                'category_slug': 'books',
            },
            {
                'name': 'Desk Lamp',
                'slug': 'desk-lamp',
                'description': 'Adjustable LED desk lamp',
                'price': '29.99',
                'category_slug': 'home',
            },
            {
                'name': 'Smartphone Stand',
                'slug': 'smartphone-stand',
                'description': 'Adjustable stand for smartphones and tablets',
                'price': '14.99',
                'category_slug': 'electronics',
            },
        ]

        for product_data in products:
            category = next((cat for cat in created_categories if cat.slug == product_data['category_slug']), None)
            if not category:
                self.stdout.write(self.style.ERROR(f"Category {product_data['category_slug']} not found!"))
                continue

            _, created = Product.objects.get_or_create(
                slug=product_data['slug'],
                defaults={
                    'category': category,
                    'name': product_data['name'],
                    'description': product_data['description'],
                    'price': product_data['price'],
                    'available': True,
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created product: {product_data["name"]}'))

        self.stdout.write(self.style.SUCCESS('Successfully populated database with sample data!'))
