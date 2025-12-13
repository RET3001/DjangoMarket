from django.db import migrations

class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.RunSQL(
            sql="""
            CREATE TABLE IF NOT EXISTS shop_product (
                id SERIAL PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                description TEXT,
                price NUMERIC(10,2) NOT NULL DEFAULT 0.00,
                stock INTEGER NOT NULL DEFAULT 0,
                image_url VARCHAR(1024),
                created_at TIMESTAMP WITH TIME ZONE DEFAULT now()
            );
            """,
            reverse_sql="DROP TABLE IF EXISTS shop_product;"
        ),
        migrations.RunSQL(
            sql="""
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    username VARCHAR(150) UNIQUE NOT NULL,
                    password VARCHAR(128) NOT NULL
                );
                """,
            reverse_sql="DROP TABLE IF EXISTS users;"
        ),
        migrations.RunSQL(
            sql="""
                CREATE TABLE IF NOT EXISTS cart (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER DEFAULT 1,
            
                CONSTRAINT fk_user
                    FOREIGN KEY (user_id)
                    REFERENCES users(id)
                    ON DELETE CASCADE,
            
                CONSTRAINT fk_product
                    FOREIGN KEY (product_id)
                    REFERENCES shop_product(id)
                    ON DELETE CASCADE
            );
            """,
            reverse_sql="DROP TABLE IF EXISTS cart;"
        ),
        migrations.RunSQL(
            sql="""
                CREATE TABLE IF NOT EXISTS orders (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                total_price NUMERIC(10, 2) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """,
            reverse_sql="DROP TABLE IF EXISTS orders;"
        ),
        migrations.RunSQL(
            sql="""
                CREATE TABLE IF NOT EXISTS order_items (
                id SERIAL PRIMARY KEY,
                order_id INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
                product_id INTEGER NOT NULL,
                price NUMERIC(10, 2) NOT NULL,
                quantity INTEGER NOT NULL
            );
            """,
            reverse_sql="DROP TABLE IF EXISTS order_items;"
        ),
        migrations.RunSQL(
            sql="""
                CREATE TABLE IF NOT EXISTS reviews (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id) on DELETE CASCADE,
                product_id INTEGER NOT NULL REFERENCES shop_product(id) on DELETE CASCADE,
                rating INTEGER NOT NULL
            );  
            """,
            reverse_sql="DROP TABLE IF EXISTS reviews;"
        )
    ]