from django.db import connection
from django.contrib.auth.hashers import make_password, check_password
from django.shortcuts import render, redirect, HttpResponse
from django.contrib import messages

def registration(request):
    if request.method == "POST":
        username = request.POST["username"]
        password1 = request.POST["password"]
        password2 = request.POST["password-confirmation"]

        if password1 != password2:
            messages.error(request, "Пароли не совпадают!")
        else:
            with connection.cursor() as cursor:
                cursor.execute("SELECT id FROM users WHERE username = %s", [username])
                existing_user = cursor.fetchone()

                if existing_user:
                    messages.error(request, "Пользователь с таким именем уже существует!")
                else:
                    hashed_password = make_password(password1)
                    cursor.execute(
                        "INSERT INTO users (username, password) "
                        "VALUES (%s, %s) RETURNING id",
                        [username, hashed_password]
                    )
                    user_id = cursor.fetchone()[0]

                    request.session['user_id'] = user_id
                    request.session['username'] = username
                    return redirect("/")

    return render(request, "main/registration.html")

def user_login(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]

        with connection.cursor() as cursor:
            cursor.execute("SELECT id, password FROM users WHERE username = %s", [username])
            row = cursor.fetchone()

        if row and check_password(password, row[1]):
            request.session['user_id'] = row[0]
            request.session['username'] = username
            return redirect("/")
        else:
            messages.error(request, "Неправильный логин или пароль")

    return render(request, "main/login.html")

def user_logout(request):
    request.session.flush()  # удаляем все данные сессии
    return redirect("/")

def cart_content(request, user_id):

    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT c.id, c.quantity, p.name, p.price, p.stock, p.image_url FROM cart c
            JOIN shop_product p ON p.id = c.product_id
            WHERE c.user_id = %s
            AND p.stock > 0
            """,
            [user_id]
        )
        products = cursor.fetchall()

        cursor.execute(
            """
            SELECT DISTINCT ON (p.id) p.*, oi.is_rated
            FROM orders o
            JOIN order_items oi ON o.id = oi.order_id 
            JOIN shop_product p ON p.id = oi.product_id
            WHERE o.user_id = %s
            """,
            [user_id]
        )
        orders = cursor.fetchall()
        print(orders)
    context = {
        'products': products,
        'orders': orders
    }
    return render(request, 'main/cart.html', context)

def cart(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('/login/')
    if request.method == "POST":
        product_id = request.POST.get('id')
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT stock FROM shop_product WHERE id = %s",
                [product_id]
            )
            row = cursor.fetchone()

            if not row or row[0] <= 0:
                response = cart_content(request, user_id)
                return response

            stock = row[0]
            cursor.execute(
                """
                SELECT id, quantity FROM cart
                WHERE user_id = %s AND product_id = %s
                """,
                [user_id, product_id]
            )
            cart_row = cursor.fetchone()
            if cart_row:
                cart_id, quantity = cart_row

                if quantity < stock:
                    cursor.execute(
                        "UPDATE cart SET quantity = quantity + 1 WHERE id = %s",
                        [cart_id]
                    )
            else:
                cursor.execute(
                    """
                    INSERT INTO cart (user_id, product_id, quantity)
                    VALUES (%s, %s, 1)
                    """,
                    [user_id, product_id]
                )
    response = cart_content(request, user_id)
    return response

def delete_from_cart(request):
    user_id = request.session.get('user_id')
    cart_id = request.POST.get('id')
    with connection.cursor() as cursor:
        cursor.execute(
            """
            DELETE FROM cart WHERE id = %s
            """,
            [cart_id]
        )
    response = cart_content(request, user_id)
    return response

def main(requset):
    query = requset.GET.get('q')
    with connection.cursor() as cursor:
        if query:
            cursor.execute(
                """
                SELECT *
                FROM shop_product
                WHERE name ILIKE %s
                """,
                [f"%{query}%"])
        else:
            cursor.execute(
                """
                SELECT p.*, ROUND(AVG(r.rating), 2)
                FROM shop_product p
                LEFT JOIN reviews r ON r.product_id = p.id
                GROUP BY p.id;
                """
            )
        products = cursor.fetchall()
        print(products)
    context = {
        'products': products,
        'query': query,
    }
    return render(requset, 'main/main.html', context=context)

def pay(request):
    user_id = request.session.get('user_id')
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO orders (user_id, total_price)
                VALUES (
                    %s,
                    (
                        SELECT SUM(c.quantity * p.price)
                        FROM cart c
                        JOIN shop_product p ON p.id = c.product_id
                        WHERE c.user_id = %s
                    )
                )
                RETURNING id;
                """,
                [user_id, user_id]
            )
            order_id = cursor.fetchone()[0]
            cursor.execute(
                """
                SELECT c.product_id, c.quantity, p.stock
                FROM cart c
                JOIN shop_product p ON p.id = c.product_id
                WHERE c.user_id = %s
                FOR UPDATE
                """,
                [user_id]
            )
            cart_items = cursor.fetchall()

            if not cart_items:
                return HttpResponse({"error": "Корзина пустая"}, status=400)

            for product_id, quantity, stock in cart_items:
                if stock < quantity:
                    return HttpResponse({
                        "error": f"Недостаточно товара на складе. product_id={product_id}"
                    }, status=400)
            cursor.execute(
                """
                INSERT INTO order_items (order_id, product_id, quantity, price)
                SELECT 
                    %s,
                    c.product_id,
                    c.quantity,
                    p.price
                FROM cart c
                JOIN shop_product p ON p.id = c.product_id
                WHERE c.user_id = %s
                """,
                [order_id, user_id]
            )
            cursor.execute(
                """
                UPDATE shop_product
                SET stock = stock - c.quantity
                FROM cart c
                WHERE shop_product.id = c.product_id
                AND c.user_id = %s
                """,
                [user_id]
            )
            cursor.execute(
                """
                DELETE FROM cart WHERE user_id = %s
                """,
                [user_id]
            )

        response = cart_content(request, user_id)
        return response
    except:
        return HttpResponse({"unsuccess": "Товаров в корзине нет"})

def rate_product(request):
    user_id = request.session.get('user_id')
    product_id = request.POST.get('product_id')
    key = 'rating-' + str(product_id)
    rating = request.POST.get(key)
    with connection.cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO reviews (product_id, user_id, rating)
            VALUES (%s, %s, %s)
            """,
            [product_id, user_id, rating]
        )
        cursor.execute(
            """
            UPDATE order_items oi
            SET is_rated = TRUE
            FROM orders o
            WHERE oi.order_id = o.id AND o.user_id = %s AND oi.product_id = %s;
            """,
            [user_id, product_id]
        )
    response = cart_content(request, user_id)
    return response



