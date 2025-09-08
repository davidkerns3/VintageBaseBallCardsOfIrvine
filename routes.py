import os
import uuid
from decimal import Decimal
import paypalrestsdk
from flask import render_template, request, redirect, url_for, flash, session, jsonify
from werkzeug.utils import secure_filename
from sqlalchemy import and_, or_
from app import app, db
from models import Card, CartItem, Order, OrderItem, SportType, GradingCompany, CardCondition, CardCategory
from forms import CardForm, SearchForm, CheckoutForm

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in {'png', 'jpg', 'jpeg', 'gif'}

@app.route('/')
def index():
    # Get featured cards
    featured_cards = Card.query.filter_by(is_available=True).order_by(Card.date_added.desc()).limit(8).all()
    
    # Get some statistics
    total_cards = Card.query.filter_by(is_available=True).count()
    baseball_cards = Card.query.filter_by(sport=SportType.BASEBALL, is_available=True).count()
    basketball_cards = Card.query.filter_by(sport=SportType.BASKETBALL, is_available=True).count()
    football_cards = Card.query.filter_by(sport=SportType.FOOTBALL, is_available=True).count()
    graded_cards = Card.query.filter(Card.grading_company != GradingCompany.UNGRADED, Card.is_available == True).count()
    
    return render_template('index.html', 
                         featured_cards=featured_cards,
                         total_cards=total_cards,
                         baseball_cards=baseball_cards,
                         basketball_cards=basketball_cards,
                         football_cards=football_cards,
                         graded_cards=graded_cards)

@app.route('/catalog')
def catalog():
    form = SearchForm()
    page = request.args.get('page', 1, type=int)
    per_page = 12
    
    # Build query
    query = Card.query.filter_by(is_available=True)
    
    # Apply filters
    search_query = request.args.get('query', '')
    if search_query:
        search_term = f"%{search_query.lower()}%"
        query = query.filter(or_(
            Card.player_name.ilike(search_term),
            Card.team.ilike(search_term),
            Card.brand.ilike(search_term)
        ))
    
    sport = request.args.get('sport', '')
    if sport:
        query = query.filter(Card.sport == SportType(sport))
    
    category = request.args.get('category', '')
    if category:
        query = query.filter(Card.category == CardCategory(category))
    
    year_min = request.args.get('year_min', type=int)
    if year_min:
        query = query.filter(Card.year >= year_min)
    
    year_max = request.args.get('year_max', type=int)
    if year_max:
        query = query.filter(Card.year <= year_max)
    
    grading_company = request.args.get('grading_company', '')
    if grading_company:
        query = query.filter(Card.grading_company == GradingCompany(grading_company))
    
    price_min = request.args.get('price_min', type=float)
    if price_min:
        query = query.filter(Card.price >= price_min)
    
    price_max = request.args.get('price_max', type=float)
    if price_max:
        query = query.filter(Card.price <= price_max)
    
    rookie_only = request.args.get('rookie_only', type=bool)
    if rookie_only:
        query = query.filter(Card.rookie_card == True)
    
    # Order by date added (newest first)
    query = query.order_by(Card.date_added.desc())
    
    # Paginate
    cards = query.paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return render_template('catalog.html', cards=cards, form=form)

@app.route('/card/<int:card_id>')
def card_detail(card_id):
    card = Card.query.get_or_404(card_id)
    
    # Get related cards (same player or same year/brand)
    related_cards = Card.query.filter(
        and_(
            Card.id != card_id,
            Card.is_available == True,
            or_(
                Card.player_name == card.player_name,
                and_(Card.year == card.year, Card.brand == card.brand)
            )
        )
    ).limit(4).all()
    
    return render_template('card_detail.html', card=card, related_cards=related_cards)

@app.route('/add_to_cart/<int:card_id>')
def add_to_cart(card_id):
    card = Card.query.get_or_404(card_id)
    
    if not card.is_available:
        flash('This card is no longer available.', 'error')
        return redirect(url_for('card_detail', card_id=card_id))
    
    # Get or create session ID
    if 'session_id' not in session:
        session['session_id'] = str(uuid.uuid4())
    
    # Check if item already in cart
    cart_item = CartItem.query.filter_by(
        session_id=session['session_id'],
        card_id=card_id
    ).first()
    
    if cart_item:
        cart_item.quantity += 1
    else:
        cart_item = CartItem()
        cart_item.session_id = session['session_id']
        cart_item.card_id = card_id
        cart_item.quantity = 1
        db.session.add(cart_item)
    
    db.session.commit()
    flash(f'{card.player_name} card added to cart!', 'success')
    
    return redirect(url_for('card_detail', card_id=card_id))

@app.route('/cart')
def cart():
    if 'session_id' not in session:
        return render_template('cart.html', cart_items=[], total=0)
    
    cart_items = CartItem.query.filter_by(session_id=session['session_id']).all()
    total = sum(item.card.price * item.quantity for item in cart_items)
    
    return render_template('cart.html', cart_items=cart_items, total=total)

@app.route('/remove_from_cart/<int:item_id>')
def remove_from_cart(item_id):
    cart_item = CartItem.query.get_or_404(item_id)
    
    if cart_item.session_id == session.get('session_id'):
        db.session.delete(cart_item)
        db.session.commit()
        flash('Item removed from cart.', 'success')
    
    return redirect(url_for('cart'))

@app.route('/checkout', methods=['GET', 'POST'])
def checkout():
    if 'session_id' not in session:
        flash('Your cart is empty.', 'error')
        return redirect(url_for('catalog'))
    
    cart_items = CartItem.query.filter_by(session_id=session['session_id']).all()
    if not cart_items:
        flash('Your cart is empty.', 'error')
        return redirect(url_for('catalog'))
    
    form = CheckoutForm()
    total = sum(item.card.price * item.quantity for item in cart_items)
    
    if form.validate_on_submit():
        # Create order
        order = Order()
        order.customer_name = form.customer_name.data
        order.customer_email = form.customer_email.data
        order.customer_phone = form.customer_phone.data
        order.shipping_address = form.shipping_address.data
        order.total_amount = total
        db.session.add(order)
        db.session.flush()  # Get the order ID
        
        # Create order items
        for cart_item in cart_items:
            order_item = OrderItem()
            order_item.order_id = order.id
            order_item.card_id = cart_item.card_id
            order_item.quantity = cart_item.quantity
            order_item.price_at_time = cart_item.card.price
            db.session.add(order_item)
        
        # Clear cart
        CartItem.query.filter_by(session_id=session['session_id']).delete()
        
        db.session.commit()
        
        flash(f'Order #{order.id} placed successfully! We will contact you soon.', 'success')
        return redirect(url_for('index'))
    
    return render_template('checkout.html', form=form, cart_items=cart_items, total=total)

@app.route('/create-paypal-payment', methods=['POST'])
def create_paypal_payment():
    if 'session_id' not in session:
        return jsonify({'error': 'Cart is empty'}), 400
    
    cart_items = CartItem.query.filter_by(session_id=session['session_id']).all()
    if not cart_items:
        return jsonify({'error': 'Cart is empty'}), 400
    
    total = sum(item.card.price * item.quantity for item in cart_items)
    
    # Create PayPal payment
    payment = paypalrestsdk.Payment({
        "intent": "sale",
        "payer": {
            "payment_method": "paypal"
        },
        "redirect_urls": {
            "return_url": url_for('paypal_success', _external=True),
            "cancel_url": url_for('paypal_cancel', _external=True)
        },
        "transactions": [{
            "item_list": {
                "items": [{
                    "name": f"{item.card.player_name} - {item.card.year} {item.card.brand}",
                    "sku": str(item.card.id),
                    "price": str(item.card.price),
                    "currency": "USD",
                    "quantity": item.quantity
                } for item in cart_items]
            },
            "amount": {
                "total": str(total),
                "currency": "USD"
            },
            "description": "Vintage Sports Cards Purchase"
        }]
    })
    
    if payment.create():
        # Store payment ID in session for later verification
        session['paypal_payment_id'] = payment.id
        
        # Find approval URL
        for link in payment.links:
            if link.rel == "approval_url":
                return jsonify({'approval_url': link.href})
        
        return jsonify({'error': 'No approval URL found'}), 500
    else:
        app.logger.error(f"PayPal payment creation failed: {payment.error}")
        return jsonify({'error': 'Payment creation failed'}), 500

@app.route('/paypal-success')
def paypal_success():
    payment_id = session.get('paypal_payment_id')
    payer_id = request.args.get('PayerID')
    
    if not payment_id or not payer_id:
        flash('Payment verification failed.', 'error')
        return redirect(url_for('cart'))
    
    # Get the payment object
    payment = paypalrestsdk.Payment.find(payment_id)
    
    # Execute the payment
    if payment.execute({"payer_id": payer_id}):
        # Payment successful, create order
        cart_items = CartItem.query.filter_by(session_id=session['session_id']).all()
        total = sum(item.card.price * item.quantity for item in cart_items)
        
        # Create order record
        order = Order()
        order.customer_name = "PayPal Customer"  # Will be updated with form data
        order.customer_email = payment.payer.payer_info.email if hasattr(payment.payer, 'payer_info') else "paypal@customer.com"
        order.customer_phone = ""
        order.shipping_address = "PayPal Address - Contact customer for details"
        order.total_amount = total
        order.status = 'paid'
        db.session.add(order)
        db.session.flush()
        
        # Create order items
        for cart_item in cart_items:
            order_item = OrderItem()
            order_item.order_id = order.id
            order_item.card_id = cart_item.card_id
            order_item.quantity = cart_item.quantity
            order_item.price_at_time = cart_item.card.price
            db.session.add(order_item)
        
        # Clear cart
        CartItem.query.filter_by(session_id=session['session_id']).delete()
        
        # Clear PayPal payment ID from session
        session.pop('paypal_payment_id', None)
        
        db.session.commit()
        
        flash(f'Payment successful! Order #{order.id} has been placed.', 'success')
        return redirect(url_for('order_confirmation', order_id=order.id))
    else:
        app.logger.error(f"PayPal payment execution failed: {payment.error}")
        flash('Payment execution failed. Please try again.', 'error')
        return redirect(url_for('cart'))

@app.route('/paypal-cancel')
def paypal_cancel():
    # Clear PayPal payment ID from session
    session.pop('paypal_payment_id', None)
    flash('Payment was cancelled.', 'info')
    return redirect(url_for('cart'))

@app.route('/order-confirmation/<int:order_id>')
def order_confirmation(order_id):
    order = Order.query.get_or_404(order_id)
    return render_template('order_confirmation.html', order=order)

@app.route('/admin')
def admin():
    cards = Card.query.order_by(Card.date_added.desc()).all()
    orders = Order.query.order_by(Order.date_created.desc()).all()
    return render_template('admin.html', cards=cards, orders=orders)

@app.route('/admin/add_card', methods=['GET', 'POST'])
def add_card():
    form = CardForm()
    
    if form.validate_on_submit():
        # Handle front image upload
        image_filename = None
        if form.image.data:
            file = form.image.data
            if allowed_file(file.filename):
                filename = secure_filename(file.filename)
                # Add unique identifier to prevent conflicts
                name, ext = os.path.splitext(filename)
                unique_filename = f"{name}_front_{uuid.uuid4().hex[:8]}{ext}"
                
                # Ensure upload directory exists
                upload_dir = app.config['UPLOAD_FOLDER']
                os.makedirs(upload_dir, exist_ok=True)
                
                file_path = os.path.join(upload_dir, unique_filename)
                file.save(file_path)
                image_filename = unique_filename

        # Handle back image upload
        back_image_filename = None
        if form.back_image.data:
            file = form.back_image.data
            if allowed_file(file.filename):
                filename = secure_filename(file.filename)
                # Add unique identifier to prevent conflicts
                name, ext = os.path.splitext(filename)
                unique_filename = f"{name}_back_{uuid.uuid4().hex[:8]}{ext}"
                
                # Ensure upload directory exists
                upload_dir = app.config['UPLOAD_FOLDER']
                os.makedirs(upload_dir, exist_ok=True)
                
                file_path = os.path.join(upload_dir, unique_filename)
                file.save(file_path)
                back_image_filename = unique_filename
        
        # Create card
        card = Card()
        card.player_name = form.player_name.data
        card.team = form.team.data
        card.year = form.year.data
        card.brand = form.brand.data
        card.card_number = form.card_number.data
        card.sport = SportType(form.sport.data)
        card.grading_company = GradingCompany(form.grading_company.data)
        card.grade = form.grade.data if form.grade.data else None
        card.condition = CardCondition(form.condition.data) if form.condition.data else None
        card.price = form.price.data
        card.rookie_card = form.rookie_card.data
        card.description = form.description.data
        card.image_filename = image_filename
        card.back_image_filename = back_image_filename
        
        db.session.add(card)
        db.session.commit()
        
        flash('Card added successfully!', 'success')
        return redirect(url_for('admin'))
    
    return render_template('add_card.html', form=form)

@app.route('/admin/toggle_availability/<int:card_id>')
def toggle_availability(card_id):
    card = Card.query.get_or_404(card_id)
    card.is_available = not card.is_available
    db.session.commit()
    
    status = "available" if card.is_available else "unavailable"
    flash(f'Card marked as {status}.', 'success')
    
    return redirect(url_for('admin'))



@app.route('/graded-cards')
def graded_cards():
    page = request.args.get('page', 1, type=int)
    per_page = 12
    
    # Get only graded cards
    query = Card.query.filter(
        Card.is_available == True,
        Card.grading_company != GradingCompany.UNGRADED
    ).order_by(Card.date_added.desc())
    
    cards = query.paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return render_template('graded_cards.html', cards=cards)

@app.route('/ungraded-cards') 
def ungraded_cards():
    page = request.args.get('page', 1, type=int)
    per_page = 12
    
    # Get only ungraded cards
    query = Card.query.filter(
        Card.is_available == True,
        Card.grading_company == GradingCompany.UNGRADED
    ).order_by(Card.date_added.desc())
    
    cards = query.paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return render_template('ungraded_cards.html', cards=cards)

@app.route('/full-collection')
def full_collection():
    # Get all available cards
    all_cards = Card.query.filter_by(is_available=True).all()
    
    # Categorize cards
    rookie_cards = [card for card in all_cards if card.rookie_card]
    graded_collection = [card for card in all_cards if card.grading_company != GradingCompany.UNGRADED]
    baseball_legends = [card for card in all_cards if card.sport == SportType.BASEBALL and not card.rookie_card]
    basketball_legends = [card for card in all_cards if card.sport == SportType.BASKETBALL and not card.rookie_card]
    
    # Calculate stats
    total_cards = len(all_cards)
    baseball_cards = len([card for card in all_cards if card.sport == SportType.BASEBALL])
    basketball_cards = len([card for card in all_cards if card.sport == SportType.BASKETBALL])
    graded_cards = len(graded_collection)
    total_value = sum(card.price for card in all_cards)
    
    return render_template('full_collection.html',
                         rookie_cards=rookie_cards,
                         graded_collection=graded_collection,
                         baseball_legends=baseball_legends,
                         basketball_legends=basketball_legends,
                         total_cards=total_cards,
                         baseball_cards=baseball_cards,
                         basketball_cards=basketball_cards,
                         graded_cards=graded_cards,
                         total_value=total_value)

@app.route('/featured-cards')
def featured_cards():
    # Get all available cards with player summaries, ordered by year and significance
    featured_cards = Card.query.filter_by(is_available=True).filter(
        Card.player_summary.isnot(None)
    ).order_by(Card.price.desc()).all()
    
    return render_template('featured_cards.html', featured_cards=featured_cards)

@app.route('/leader-cards')
def leader_cards():
    # Famous statistical leaders from our collection (batting, pitching, etc.)
    leader_names = [
        'Mickey Mantle',    # Home run leader, Triple Crown
        'Ted Williams',     # Last .400 hitter, batting champion  
        'Pete Rose',        # All-time hits leader
        'Hank Aaron',       # Home run king
        'Willie Mays',      # Say Hey Kid, power hitter
        'Roberto Clemente', # Batting champion, 3000 hits
        'Carl Yastrzemski', # Triple Crown winner
        'Tony Oliva',       # Multiple batting champion
        'Al Kaline',        # Batting champion
        'Frank Robinson',   # Triple Crown winner
        'Harmon Killebrew', # Home run leader
        'Willie McCovey',   # Home run champion
        'Orlando Cepeda',   # MVP, slugger
        'Lou Brock',        # Stolen base leader
        'Joe Morgan',       # 2-time MVP
        'Reggie Jackson',   # Mr. October
        'Sandy Koufax',     # Pitching legend, ERA leader
        'Whitey Ford',      # World Series wins leader
        'Warren Spahn',     # Wins leader for lefties
        'Ferguson Jenkins', # Strikeout leader
        'Juan Marichal',    # ERA leader
        'Hoyt Wilhelm',     # Saves leader
        'Nolan Ryan',       # Strikeout king
        'Tom Seaver',       # Cy Young winner
        'Johnny Bench',     # Catching leader
        'Ernie Banks',      # MVP, home run leader
        'Brooks Robinson',  # Fielding leader
        'Willie Stargell',  # Home run leader (if in collection)
        'Harmon Killebrew', # Home run leader
        'Frank Howard'      # Home run leader (if in collection)
    ]
    
    # Get statistical leader cards from our collection (all sports)
    leader_cards_results = Card.query.filter(
        Card.is_available == True,
        Card.player_name.in_(leader_names)
    ).order_by(Card.price.desc()).all()
    
    return render_template('leader_cards.html', leader_cards=leader_cards_results)

@app.context_processor
def utility_processor():
    def get_cart_count():
        if 'session_id' not in session:
            return 0
        return CartItem.query.filter_by(session_id=session['session_id']).count()
    
    return dict(get_cart_count=get_cart_count)
