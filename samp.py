#sample code for the loginless session cart system


@app.route("/")
def index():
    get_guest()
    cart = session.get("cart", {})

    return render_template_string("""
    <h1>Simple Shop</h1>

    <p><strong>Guest ID:</strong> {{ guest_id }}</p>

    <h2>Products</h2>
    <ul>
    {% for pid, product in products.items() %}
        <li>
            {{ product.name }} - ${{ product.price }}
            <form action="{{ url_for('add_to_cart') }}" method="post" style="display:inline;">
                <input type="hidden" name="product_id" value="{{ pid }}">
                <button type="submit">Add to cart</button>
            </form>
        </li>
    {% endfor %}
    </ul>

    <h2>Your Cart</h2>
    {% if cart %}
        <ul>
        {% for pid, qty in cart.items() %}
            <li>{{ products[pid].name }} x {{ qty }}</li>
        {% endfor %}
        </ul>
    {% else %}
        <p>Cart is empty</p>
    {% endif %}
    """,
    products=PRODUCTS,
    cart=cart,
    guest_id=session["guest_id"]
    )