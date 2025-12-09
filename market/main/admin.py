from django.contrib import admin, messages
from django.urls import path
from django.shortcuts import render, redirect
from django import forms
from django.db import connection

class ProductAddForm(forms.Form):
    name = forms.CharField(label="Название", max_length=255, widget=forms.TextInput(attrs={'placeholder': 'Название товара'}))
    description = forms.CharField(label="Описание", widget=forms.Textarea(attrs={'rows':4}), required=False)
    price = forms.DecimalField(label="Цена", max_digits=10, decimal_places=2)
    stock = forms.IntegerField(label="Количество на складе", min_value=0, initial=0)
    image_url = forms.URLField(label="URL изображения", required=False)

class MyAdminSite(admin.AdminSite):
    site_header = "Магазин — Администрирование"

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('add-product/', self.admin_view(self.add_product_view), name='add-product'),
            path('products/', self.admin_view(self.show_products)),
            path('delete_product/', self.admin_view(self.delete_product)),
        ]
        return custom_urls + urls

    def add_product_view(self, request):
        if request.method == 'POST':
            form = ProductAddForm(request.POST)
            if form.is_valid():
                data = form.cleaned_data
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        INSERT INTO shop_product (name, description, price, stock, image_url, created_at)
                        VALUES (%s, %s, %s, %s, %s, now())
                        """,
                        [data['name'], data['description'], data['price'], data['stock'], data['image_url'] or None]
                    )
                messages.success(request, "Товар успешно добавлен.")
                return redirect('admin:add-product')
        else:
            form = ProductAddForm()

        context = {
            **self.each_context(request),
            'title': 'Добавить товар',
            'form': form,
        }
        return render(request, 'admin/add_product.html', context)

    # функция для показа товаров, хранящихся в базе данных
    def show_products(self, request):
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT * FROM shop_product
                """
            )
            products = cursor.fetchall()

        context = {
            'products': products,
        }
        return render(request, 'admin/products.html', context)

    def delete_product(self, request):
        if request.method == "POST":
            product = request.POST.get("id")
            with connection.cursor() as cursor:
                cursor.execute(
                    "DELETE FROM shop_product WHERE id=%s",
                    [product]
                )
            return redirect("/admin/products")

custom_admin_site = MyAdminSite(name='custom_admin')

