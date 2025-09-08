from app import db
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Text, DateTime, Boolean, Enum
import enum

class SportType(enum.Enum):
    BASEBALL = "baseball"
    BASKETBALL = "basketball"
    FOOTBALL = "football"

class GradingCompany(enum.Enum):
    PSA = "PSA"
    BGS = "BGS"
    SGC = "SGC"
    UNGRADED = "Ungraded"

class CardCondition(enum.Enum):
    MINT = "Mint"
    NEAR_MINT = "Near Mint"
    EXCELLENT = "Excellent"
    VERY_GOOD = "Very Good"
    GOOD = "Good"
    FAIR = "Fair"
    POOR = "Poor"

class CardCategory(enum.Enum):
    STANDARD = "Standard"
    ROOKIE = "Rookie Card"
    SPECIALTY = "Specialty"
    NOVELTY = "Novelty"
    REPRINT = "Reprint"
    AUTOGRAPH = "Autographed"
    MEMORABILIA = "Memorabilia"

class Card(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    
    # Basic card information
    player_name = db.Column(db.String(100), nullable=False)
    team = db.Column(db.String(50), nullable=False)
    year = db.Column(db.Integer, nullable=False)
    brand = db.Column(db.String(50), nullable=False)  # Topps, Fleer, etc.
    card_number = db.Column(db.String(20), nullable=False)
    sport = db.Column(db.Enum(SportType), nullable=False)
    category = db.Column(db.Enum(CardCategory), nullable=False, default=CardCategory.STANDARD)
    
    # Condition and grading
    grading_company = db.Column(db.Enum(GradingCompany), nullable=False, default=GradingCompany.UNGRADED)
    grade = db.Column(db.String(10))  # 10, 9.5, 9, etc. for graded cards
    condition = db.Column(db.Enum(CardCondition))  # For ungraded cards
    
    # Pricing and availability
    price = db.Column(db.Float, nullable=False)
    is_available = db.Column(db.Boolean, default=True)
    
    # Additional details
    description = db.Column(db.Text)
    rookie_card = db.Column(db.Boolean, default=False)
    quality_score = db.Column(db.Integer)  # 0-10 quality score
    certification_info = db.Column(db.String(200))  # Additional certification details
    
    # Player biographical information
    player_summary = db.Column(db.Text)  # Career highlights and biography
    fun_fact = db.Column(db.Text)  # Interesting facts about the player
    
    # Images
    image_filename = db.Column(db.String(200))
    back_image_filename = db.Column(db.String(200))
    
    # Metadata
    date_added = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Card {self.year} {self.brand} {self.player_name} #{self.card_number}>'

class CartItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.String(100), nullable=False)
    card_id = db.Column(db.Integer, db.ForeignKey('card.id'), nullable=False)
    quantity = db.Column(db.Integer, default=1)
    date_added = db.Column(db.DateTime, default=datetime.utcnow)
    
    card = db.relationship('Card', backref='cart_items')

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    
    # Customer information
    customer_name = db.Column(db.String(100), nullable=False)
    customer_email = db.Column(db.String(120), nullable=False)
    customer_phone = db.Column(db.String(20))
    
    # Shipping address
    shipping_address = db.Column(db.Text, nullable=False)
    
    # Order details
    total_amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='pending')
    
    # Metadata
    date_created = db.Column(db.DateTime, default=datetime.utcnow)
    
class OrderItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'), nullable=False)
    card_id = db.Column(db.Integer, db.ForeignKey('card.id'), nullable=False)
    quantity = db.Column(db.Integer, default=1)
    price_at_time = db.Column(db.Float, nullable=False)
    
    order = db.relationship('Order', backref='items')
    card = db.relationship('Card', backref='order_items')
