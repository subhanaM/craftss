from django.core.management.base import BaseCommand
from django.utils.text import slugify
from shop.models import Category, Product

class Command(BaseCommand):
    help = 'Seeds the database with default Categories and Products'

    def handle(self, *args, **kwargs):
        self.stdout.write('Clearing existing categories and products...')
        Product.objects.all().delete()
        Category.objects.all().delete()

        # Define Categories
        categories_data = [
            'Resin Clock',
            'Gift Hampers',
            'Bouquet',
            'Customized Mug',
            'Chocolate Hampers',
            'Frames',
            'Customized Keychain',
            'Personalized Pillow'
        ]

        categories = {}
        for name in categories_data:
            slug = slugify(name)
            category = Category.objects.create(name=name, slug=slug)
            categories[name] = category
            self.stdout.write(f'Created category: {name}')

        # Define Products
        products_data = [
            # Resin Clock
            {
                'category': 'Resin Clock',
                'name': 'Ruby Gold Geode Resin Clock',
                'description': 'An exquisite handcrafted geode wall clock made with rich crimson red and marble white resin. Accentuated with real metallic gold leaf boundaries and polished brass Roman numerals. Silent sweep motion.',
                'price': 3699.00,
                'image_url': '/static/images/ruby_gold_resin_clock.jpg'
            },
            {
                'category': 'Resin Clock',
                'name': 'Midnight Wave Resin Clock',
                'description': 'A stunning 14-inch handcrafted wall clock featuring a high-gloss midnight black epoxy resin body. The lower portion displays a textured black shoreline with highly detailed white foaming ocean waves, accented by real gold leaf borders and minimalist gold markers.',
                'price': 3899.00,
                'image_url': '/static/images/black_wave_resin_clock.jpg'
            },
            {
                'category': 'Resin Clock',
                'name': 'Luxury Gold Crystal Geode Clock',
                'description': 'An opulent round geode wall clock styled with a beautiful white resin base. Encircled by a thick border of golden crushed crystals, glitter, and gold leaf flake texture. Featuring elegant polished brass Roman numerals and filigree hands.',
                'price': 4599.00,
                'image_url': '/static/images/luxury_gold_crystal_clock.jpg'
            },
            # Gift Hampers
            {
                'category': 'Gift Hampers',
                'name': 'Bespoke Tulle Crate Gift Hamper',
                'description': 'A premium handcrafted wooden crate hamper elegantly wrapped in soft pastel tulle and decorated with a dried rose bundle. Custom-filled with luxury treats, seasonal fresh fruits, and premium artisanal chocolates.',
                'price': 3299.00,
                'image_url': '/static/images/premium_crate_gift_hamper.jpg'
            },
            {
                'category': 'Gift Hampers',
                'name': 'Luxury Pink Personalized Hamper',
                'description': 'A luxurious pink personalized gift box featuring a custom name-engraved pink travel tumbler, a heart-print drinking glass jar, a premium soy wax candle, a gold bow necklace and earring set, and a matching pink leather journal.',
                'price': 4299.00,
                'image_url': '/static/images/pink_custom_gift_box.jpg'
            },
            {
                'category': 'Gift Hampers',
                'name': 'Sweet Romance Chocolate & Jewelry Hamper',
                'description': 'An elegant white gift box combining the sweetness of premium chocolates (Cadbury Silk Oreo, KitKat, and Kinder Bueno) with a silver-plated pendant necklace and white roses. Perfectly packaged with a satin bow.',
                'price': 2199.00,
                'image_url': '/static/images/chocolate_necklace_gift_box.jpg'
            },
            # Bouquet
            {
                'category': 'Bouquet',
                'name': 'Classic Red Roses Bouquet',
                'description': 'A stunning and classic arrangement of deep red premium roses nestled in luxury matte black wrapping and tied with a matching satin ribbon. Perfect for expressing deep love and affection.',
                'price': 1599.00,
                'image_url': '/static/images/red_roses_bouquet.jpg'
            },
            {
                'category': 'Bouquet',
                'name': 'Blush Rose & Daisy Bouquet',
                'description': 'A delightful and soft arrangement of fresh pink and white roses, accented by chamomile daisies and green eucalyptus leaves, wrapped in premium cream paper with a "For You" tag.',
                'price': 1799.00,
                'image_url': '/static/images/blush_rose_bouquet.jpg'
            },
            # Customized Keychain
            {
                'category': 'Customized Keychain',
                'name': 'Custom Resin Initial Letter Keychain',
                'description': 'Handcrafted resin alphabet keychain personalized with your choice of initial letter, custom cursive name lettering, vibrant colored glitter accents, and a matching gold key ring.',
                'price': 349.00,
                'image_url': '/static/images/custom_resin_letter_keychain.jpg'
            },
            {
                'category': 'Customized Keychain',
                'name': 'Custom Resin Baby Favor Keychain',
                'description': 'Beautiful handcrafted blue epoxy resin keychain featuring a custom-engraved gold acrylic teddy bear or rocking horse, finished with a matching blue ribbon. Perfect for baby showers, birthday parties, or customized gifts.',
                'price': 399.00,
                'image_url': '/static/images/blue_resin_keychains.jpg'
            },
            # Chocolate Hampers Additions
            {
                'category': 'Chocolate Hampers',
                'name': 'Ferrero Heart Rose Box',
                'description': 'An exquisite heart-shaped gift box overflowing with golden Ferrero Rocher truffles and lined with premium red roses. Tied with a luxurious red satin ribbon.',
                'price': 2599.00,
                'image_url': '/static/images/ferrero_heart_rose_box.jpg'
            },
            {
                'category': 'Chocolate Hampers',
                'name': 'Multi-Tiered Luxury Chocolate Tower',
                'description': 'A spectacular multi-tiered chocolate tower cake made with a premium selection of Cadbury Dairy Milk, KitKat, Snickers, Galaxy, and golden Ferrero Rocher truffles, accented with white baby\'s breath flowers.',
                'price': 2999.00,
                'image_url': '/static/images/chocolate_bars_tower.jpg'
            },
            # Personalized Pillow
            {
                'category': 'Personalized Pillow',
                'name': 'Custom Photo Print Pillow',
                'description': 'A soft and cozy white throw pillow featuring your chosen photo printed on a beautiful brush-stroke background. Removable, washable velvet cover.',
                'price': 899.00,
                'image_url': '/static/images/custom_photo_pillow.jpg'
            },
            # Customized Mug Additions
            {
                'category': 'Customized Mug',
                'name': 'Personalized Photo Coffee Mug',
                'description': 'A premium white ceramic coffee mug customized with your favorite photo, custom name lettering, and a cute pink heart details. Dishwasher and microwave safe.',
                'price': 499.00,
                'image_url': '/static/images/custom_photo_mug.jpg'
            },
            # Frames
            {
                'category': 'Frames',
                'name': 'Anniversary Calendar Photo Frame',
                'description': 'A beautiful personalized poster frame showcasing a heart-shaped photo collage of your favorite memories. Features custom cursive names and a highlighted calendar month marking your special date with a red heart.',
                'price': 1499.00,
                'image_url': '/static/images/anniversary_calendar_frame.jpg'
            },
            {
                'category': 'Frames',
                'name': "LED Father's Day Pearl Shadow Box",
                'description': 'A premium square shadow box frame featuring built-in warm white LED lights. Custom printed with a heartfelt message and surrounded by multiple family photos. Beautifully detailed with a bed of elegant ivory pearls.',
                'price': 2299.00,
                'image_url': '/static/images/fathers_day_shadow_box.jpg'
            },
            {
                'category': 'Frames',
                'name': '3D Rose Heart Anniversary Frame',
                'description': 'An elegant white rectangular frame bordered by a collage of your couple photos and a personalized message. Highlighted by a gorgeous 3D textured heart made of handcrafted glittery red roses.',
                'price': 2499.00,
                'image_url': '/static/images/rose_heart_anniversary_frame.jpg'
            }
        ]

        for p_data in products_data:
            category_obj = categories[p_data['category']]
            slug = slugify(p_data['name'])
            Product.objects.create(
                category=category_obj,
                name=p_data['name'],
                slug=slug,
                description=p_data['description'],
                price=p_data['price'],
                image_url=p_data['image_url']
            )
            self.stdout.write(f"Created product: {p_data['name']}")

        self.stdout.write(self.style.SUCCESS('Database seeding finished successfully!'))
