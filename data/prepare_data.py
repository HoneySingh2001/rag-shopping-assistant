import json
import random
from pathlib import Path

def generate_realistic_amazon_data(output_path: str, n: int = 2000):
    """Generate realistic Amazon-style product data."""

    catalog = [
        {
            "category": "Headphones",
            "products": [
                ("Sony WH-1000XM5", "Industry-leading noise canceling with Auto NC Optimizer. Up to 30-hour battery life with quick charging.", 349.99, 4.8, 45231),
                ("Bose QuietComfort 45", "Legendary Bose noise cancellation with high-fidelity audio and comfortable fit.", 279.99, 4.7, 32100),
                ("Apple AirPods Pro 2nd Gen", "Active noise cancellation with Transparency mode and Adaptive Audio.", 249.99, 4.8, 89432),
                ("Samsung Galaxy Buds2 Pro", "Hi-Fi sound with intelligent ANC and 360 Audio for immersive experience.", 149.99, 4.5, 21000),
                ("JBL Tune 760NC", "Active noise cancelling with JBL Pure Bass Sound and 35-hour battery.", 99.99, 4.4, 15600),
                ("Anker Soundcore Q45", "Multi-mode active noise cancellation with LDAC Hi-Res wireless audio.", 79.99, 4.4, 18900),
                ("Sennheiser HD 450BT", "Active noise cancellation with aptX codec support and 30-hour battery.", 119.99, 4.3, 9800),
                ("Beats Studio3", "Pure Adaptive Noise Canceling technology with 22-hour battery life.", 199.99, 4.3, 27600),
            ]
        },
        {
            "category": "Laptops",
            "products": [
                ("Apple MacBook Air M2", "Supercharged by M2 chip with 18-hour battery life and 13.6-inch Liquid Retina display.", 1099.99, 4.9, 56700),
                ("Dell XPS 15", "15.6-inch OLED display with Intel Core i7 and NVIDIA GeForce RTX 4060.", 1599.99, 4.7, 23400),
                ("Lenovo ThinkPad X1 Carbon", "Ultra-lightweight business laptop with military-grade durability and 15-hour battery.", 1349.99, 4.8, 18900),
                ("HP Spectre x360", "2-in-1 convertible with OLED display, Intel Evo platform and 17-hour battery.", 1299.99, 4.6, 14500),
                ("ASUS ROG Strix G15", "Gaming laptop with AMD Ryzen 9, RTX 3070 Ti and 15.6-inch 300Hz display.", 1199.99, 4.6, 19800),
                ("Acer Aspire 5", "Slim laptop with AMD Ryzen 5, Full HD IPS display and fast SSD storage.", 449.99, 4.3, 34500),
                ("Microsoft Surface Laptop 5", "Thin and light laptop with Intel Core i5 and PixelSense touchscreen.", 999.99, 4.5, 12300),
                ("Lenovo IdeaPad 3", "Everyday laptop with AMD Ryzen 5, 8GB RAM and 256GB SSD for students.", 399.99, 4.2, 28900),
            ]
        },
        {
            "category": "Smartphones",
            "products": [
                ("Samsung Galaxy S24 Ultra", "200MP camera with S Pen, Snapdragon 8 Gen 3 and 5000mAh battery.", 1299.99, 4.8, 67800),
                ("Apple iPhone 15 Pro", "Titanium design with A17 Pro chip, 48MP main camera and Action Button.", 999.99, 4.9, 123400),
                ("Google Pixel 8 Pro", "Google AI features with 50MP camera, 7 years of updates and Tensor G3.", 899.99, 4.7, 34500),
                ("OnePlus 12", "Hasselblad camera with Snapdragon 8 Gen 3 and 100W SUPERVOOC charging.", 699.99, 4.6, 18900),
                ("Samsung Galaxy A54", "50MP OIS camera with IP67 water resistance and 5000mAh battery.", 349.99, 4.5, 45600),
                ("Motorola Edge 40 Pro", "144Hz pOLED display with Snapdragon 8 Gen 2 and 125W TurboPower charging.", 599.99, 4.4, 12300),
                ("Nothing Phone 2", "Unique Glyph Interface with Snapdragon 8+ Gen 1 and clean Android experience.", 499.99, 4.3, 9800),
                ("Xiaomi 13T Pro", "Leica optics with 1-inch sensor, Dimensity 9200+ and 144Hz AMOLED display.", 649.99, 4.5, 15600),
            ]
        },
        {
            "category": "Cameras",
            "products": [
                ("Sony Alpha A7 IV", "Full-frame mirrorless with 33MP sensor, 4K 60fps video and real-time tracking.", 2499.99, 4.9, 12300),
                ("Canon EOS R6 Mark II", "24.2MP full-frame with up to 40fps burst, in-body stabilization and eye tracking.", 2299.99, 4.8, 9800),
                ("Nikon Z6 III", "24.5MP full-frame mirrorless with partially stacked sensor and 6K RAW video.", 1999.99, 4.7, 7600),
                ("Fujifilm X-T5", "40.2MP APS-C sensor with Film Simulations, IBIS and compact retro design.", 1699.99, 4.8, 8900),
                ("GoPro Hero 12 Black", "5.3K60 video with HyperSmooth 6.0 stabilization and waterproof to 33ft.", 349.99, 4.6, 34500),
                ("DJI Osmo Action 4", "4K120 video with 10-bit color, magnetic quick-release and -20C cold resistance.", 199.99, 4.5, 21000),
                ("Canon EOS M50 Mark II", "24.1MP APS-C with 4K video, Dual Pixel CMOS AF and vlogging-friendly design.", 599.99, 4.4, 18900),
                ("Sony ZV-E10", "24.2MP APS-C mirrorless designed for vlogging with directional 3-capsule mic.", 548.99, 4.5, 15600),
            ]
        },
        {
            "category": "Smart Home",
            "products": [
                ("Amazon Echo Dot 5th Gen", "Compact smart speaker with Alexa, improved audio and temperature sensor.", 49.99, 4.7, 89400),
                ("Google Nest Hub 2nd Gen", "7-inch smart display with Sleep Sensing, Google Assistant and ambient EQ.", 99.99, 4.5, 45600),
                ("Philips Hue Starter Kit", "Smart LED bulbs with 16 million colors, voice control and app scheduling.", 199.99, 4.6, 34500),
                ("Ring Video Doorbell 4", "1080p HD video with Color Pre-Roll, two-way talk and motion detection.", 149.99, 4.4, 67800),
                ("Nest Learning Thermostat", "Learns your schedule, programs itself and can save energy automatically.", 249.99, 4.7, 56700),
                ("TP-Link Kasa Smart Plug", "WiFi outlet with energy monitoring, voice control and away mode.", 29.99, 4.6, 123400),
                ("Arlo Pro 4 Security Camera", "2K wireless security camera with color night vision and 160-degree view.", 199.99, 4.5, 23400),
                ("Amazon Fire TV Stick 4K", "Supports 4K Ultra HD with Dolby Vision, HDR10+ and Alexa Voice Remote.", 49.99, 4.7, 234500),
            ]
        },
        {
            "category": "Gaming",
            "products": [
                ("PlayStation 5", "Next-gen gaming with ultra-high-speed SSD, haptic feedback and 4K gaming.", 499.99, 4.9, 89400),
                ("Xbox Series X", "4K gaming at up to 120fps with 1TB SSD and backward compatibility.", 499.99, 4.8, 78900),
                ("Nintendo Switch OLED", "7-inch OLED screen with enhanced audio and 64GB internal storage.", 349.99, 4.8, 123400),
                ("Steam Deck OLED", "Handheld gaming PC with OLED display, AMD APU and long battery life.", 549.99, 4.7, 34500),
                ("Razer DeathAdder V3", "Ultra-lightweight gaming mouse with Focus Pro 30K sensor and 90-hour battery.", 99.99, 4.7, 23400),
                ("Logitech G Pro X Keyboard", "Tenkeyless gaming keyboard with swappable pro-grade switches.", 149.99, 4.6, 18900),
                ("SteelSeries Arctis Nova Pro", "Multi-system gaming headset with active noise cancellation and hot-swap battery.", 249.99, 4.7, 15600),
                ("ASUS ROG Swift 27-inch Monitor", "1440p 165Hz gaming monitor with G-Sync and 1ms response time.", 399.99, 4.6, 12300),
            ]
        },
        {
            "category": "Tablets",
            "products": [
                ("Apple iPad Pro M2", "11-inch Liquid Retina display with M2 chip, ProMotion and Thunderbolt port.", 799.99, 4.8, 45600),
                ("Samsung Galaxy Tab S9", "11-inch Dynamic AMOLED 2X with Snapdragon 8 Gen 2 and IP68 rating.", 699.99, 4.7, 23400),
                ("Apple iPad Air M1", "10.9-inch Liquid Retina with M1 chip, USB-C and Touch ID in top button.", 599.99, 4.8, 56700),
                ("Amazon Fire HD 10", "10.1-inch 1080p display with octa-core processor and 12-hour battery.", 139.99, 4.3, 89400),
                ("Lenovo Tab P12 Pro", "12.6-inch AMOLED display with Snapdragon 870 and quad JBL speakers.", 499.99, 4.4, 12300),
                ("Microsoft Surface Pro 9", "2-in-1 tablet with 13-inch PixelSense Flow display and Intel Core i5.", 999.99, 4.6, 18900),
                ("Samsung Galaxy Tab A8", "10.5-inch LCD with 7040mAh battery, quad speakers and expandable storage.", 229.99, 4.3, 34500),
                ("Apple iPad Mini 6th Gen", "8.3-inch Liquid Retina with A15 Bionic, USB-C and landscape stereo speakers.", 499.99, 4.7, 45600),
            ]
        },
        {
            "category": "Wearables",
            "products": [
                ("Apple Watch Series 9", "Advanced health sensors with Double Tap gesture, Always-On Retina display.", 399.99, 4.8, 67800),
                ("Samsung Galaxy Watch 6", "Advanced sleep coaching with BioActive sensor and Sapphire Crystal glass.", 299.99, 4.6, 34500),
                ("Fitbit Charge 6", "Built-in GPS with Google Maps, heart rate monitoring and 7-day battery.", 159.99, 4.4, 45600),
                ("Garmin Fenix 7", "Premium multisport GPS watch with solar charging and 18-day battery life.", 699.99, 4.8, 23400),
                ("Apple Watch Ultra 2", "Rugged titanium case with precision dual-frequency GPS and 60-hour battery.", 799.99, 4.9, 18900),
                ("Whoop 4.0", "Continuous health monitoring with strain, recovery and sleep tracking.", 239.99, 4.3, 12300),
                ("Oura Ring Gen 3", "Smart ring with sleep tracking, heart rate monitoring and temperature sensing.", 299.99, 4.5, 15600),
                ("Polar Vantage V3", "Elite multisport watch with dual-frequency GPS and optical heart rate.", 599.99, 4.7, 9800),
            ]
        },
    ]

    brands = {
        "Headphones": ["Sony", "Bose", "Apple", "Samsung", "JBL", "Anker", "Sennheiser", "Beats"],
        "Laptops": ["Apple", "Dell", "Lenovo", "HP", "ASUS", "Acer", "Microsoft", "LG"],
        "Smartphones": ["Samsung", "Apple", "Google", "OnePlus", "Motorola", "Nothing", "Xiaomi", "Realme"],
        "Cameras": ["Sony", "Canon", "Nikon", "Fujifilm", "GoPro", "DJI", "Olympus", "Panasonic"],
        "Smart Home": ["Amazon", "Google", "Philips", "Ring", "Nest", "TP-Link", "Arlo", "Wyze"],
        "Gaming": ["Sony", "Microsoft", "Nintendo", "Valve", "Razer", "Logitech", "SteelSeries", "ASUS"],
        "Tablets": ["Apple", "Samsung", "Amazon", "Lenovo", "Microsoft", "Huawei", "TCL", "Xiaomi"],
        "Wearables": ["Apple", "Samsung", "Fitbit", "Garmin", "Whoop", "Oura", "Polar", "Suunto"],
    }

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    count = 0

    with open(output_path, "w", encoding="utf-8") as f:
        # First write all real products
        for cat_data in catalog:
            category = cat_data["category"]
            for title, desc, base_price, rating, reviews in cat_data["products"]:
                # Add price variation
                price = round(base_price * random.uniform(0.85, 1.15), 2)
                product = {
                    "id": f"B{count:07d}",
                    "title": title,
                    "description": desc,
                    "price": price,
                    "category": category,
                    "brand": title.split()[0],
                    "rating": rating,
                    "review_count": reviews,
                    "image_url": None,
                    "url": f"https://amazon.com/dp/B{count:07d}",
                    "features": [
                        f"Category: {category}",
                        f"Rating: {rating}/5 stars",
                        f"{reviews:,} customer reviews",
                    ],
                }
                f.write(json.dumps(product) + "\n")
                count += 1

        # Fill remaining with variations
        while count < n:
            cat_data = random.choice(catalog)
            category = cat_data["category"]
            base_title, base_desc, base_price, base_rating, base_reviews = random.choice(cat_data["products"])
            brand = random.choice(brands[category])
            variants = ["Pro", "Plus", "Max", "Lite", "SE", "Ultra", "Mini", "Air"]

            price = round(base_price * random.uniform(0.6, 1.4), 2)
            rating = round(min(5.0, base_rating + random.uniform(-0.3, 0.3)), 1)
            reviews = int(base_reviews * random.uniform(0.3, 1.5))

            product = {
                "id": f"B{count:07d}",
                "title": f"{brand} {base_title.split()[-1]} {random.choice(variants)} {random.randint(2, 5)}",
                "description": base_desc,
                "price": price,
                "category": category,
                "brand": brand,
                "rating": rating,
                "review_count": reviews,
                "image_url": None,
                "url": f"https://amazon.com/dp/B{count:07d}",
                "features": [
                    f"Category: {category}",
                    f"Rating: {rating}/5 stars",
                    f"{reviews:,} customer reviews",
                ],
            }
            f.write(json.dumps(product) + "\n")
            count += 1

    print(f"✅ Generated {count} realistic Amazon products at {output_path}")
    print(f"   Categories: {', '.join(set(c['category'] for c in catalog))}")


if __name__ == "__main__":
    generate_realistic_amazon_data("data/products.jsonl", n=2000)