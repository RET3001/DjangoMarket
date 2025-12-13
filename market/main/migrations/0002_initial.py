from django.db import migrations

class Migration(migrations.Migration):

    dependencies = [
        ('main', '0001_initial'),
    ]

    operations = [
        # migrations.RunSQL(
        #     sql="ALTER TABLE order_items ADD COLUMN is_rated BOOLEAN NOT NULL DEFAULT FALSE;",
        #     reverse_sql="ALTER TABLE order_items DROP COLUMN is_rated;"
        # ),
        migrations.RunSQL(
            sql="ALTER TABLE reviews ALTER COLUMN rating TYPE NUMERIC(3,2)USING rating::NUMERIC(3,2);",
            reverse_sql="ALTER TABLE reviews DROP COLUMN rating;"
        )
    ]
