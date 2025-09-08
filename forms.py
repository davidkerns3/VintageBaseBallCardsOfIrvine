from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, IntegerField, FloatField, SelectField, TextAreaField, BooleanField, SubmitField
from wtforms.validators import DataRequired, NumberRange, Email, Length
from models import SportType, GradingCompany, CardCondition

class CardForm(FlaskForm):
    player_name = StringField('Player Name', validators=[DataRequired(), Length(max=100)])
    team = StringField('Team', validators=[DataRequired(), Length(max=50)])
    year = IntegerField('Year', validators=[DataRequired(), NumberRange(min=1950, max=2024)])
    brand = StringField('Brand', validators=[DataRequired(), Length(max=50)])
    card_number = StringField('Card Number', validators=[DataRequired(), Length(max=20)])
    sport = SelectField('Sport', choices=[(sport.value, sport.value.title()) for sport in SportType], validators=[DataRequired()])
    
    grading_company = SelectField('Grading Company', choices=[(company.value, company.value) for company in GradingCompany], validators=[DataRequired()])
    grade = StringField('Grade', validators=[Length(max=10)])
    condition = SelectField('Condition', choices=[(condition.value, condition.value) for condition in CardCondition])
    
    price = FloatField('Price ($)', validators=[DataRequired(), NumberRange(min=0)])
    rookie_card = BooleanField('Rookie Card')
    description = TextAreaField('Description')
    
    image = FileField('Front Image', validators=[FileAllowed(['jpg', 'jpeg', 'png', 'gif'], 'Images only!')])
    back_image = FileField('Back Image (Optional)', validators=[FileAllowed(['jpg', 'jpeg', 'png', 'gif'], 'Images only!')])
    
    submit = SubmitField('Add Card')

class SearchForm(FlaskForm):
    query = StringField('Search Cards')
    sport = SelectField('Sport', choices=[('', 'All Sports')] + [(sport.value, sport.value.title()) for sport in SportType])
    year_min = IntegerField('Year From')
    year_max = IntegerField('Year To')
    grading_company = SelectField('Grading', choices=[('', 'All')] + [(company.value, company.value) for company in GradingCompany])
    price_min = FloatField('Price From ($)')
    price_max = FloatField('Price To ($)')
    rookie_only = BooleanField('Rookie Cards Only')
    
class CheckoutForm(FlaskForm):
    customer_name = StringField('Full Name', validators=[DataRequired(), Length(max=100)])
    customer_email = StringField('Email', validators=[DataRequired(), Email(), Length(max=120)])
    customer_phone = StringField('Phone Number', validators=[Length(max=20)])
    shipping_address = TextAreaField('Shipping Address', validators=[DataRequired()])
    submit = SubmitField('Place Order')
