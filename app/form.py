# app/forms.py
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField, SelectField, FloatField, DateField, TextAreaField
from wtforms.validators import DataRequired, Email, EqualTo, ValidationError, Length, Optional
from app.models import User
from datetime import date

# Default categories - you might want to make this user-configurable later
DEFAULT_CATEGORIES = [
    ('Food', 'Food'), ('Transport', 'Transport'), ('Entertainment', 'Entertainment'),
    ('Utilities', 'Utilities'), ('Rent/Mortgage', 'Rent/Mortgage'), ('Salary', 'Salary'),
    ('Shopping', 'Shopping'), ('Health', 'Health'), ('Other', 'Other')
]

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember_me = BooleanField('Remember Me')
    submit = SubmitField('Sign In')

class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=64)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    password2 = PasswordField(
        'Repeat Password', validators=[DataRequired(), EqualTo('password', message='Passwords must match.')])
    submit = SubmitField('Register')

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user is not None:
            raise ValidationError('Please use a different username.')

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user is not None:
            raise ValidationError('Please use a different email address.')

class TransactionForm(FlaskForm):
    type = SelectField('Type', choices=[('expense', 'Expense'), ('income', 'Income')], validators=[DataRequired()])
    category = StringField('Category', validators=[DataRequired(), Length(max=50)]) # Simple StringField for now
    # Alternatively, use SelectField if you have predefined categories:
    # category = SelectField('Category', choices=DEFAULT_CATEGORIES, validators=[DataRequired()])
    amount = FloatField('Amount', validators=[DataRequired()])
    date = DateField('Date', format='%Y-%m-%d', default=date.today, validators=[DataRequired()])
    notes = TextAreaField('Notes', validators=[Optional(), Length(max=200)])
    submit = SubmitField('Save Transaction')

class FilterForm(FlaskForm):
    start_date = DateField('Start Date', format='%Y-%m-%d', validators=[Optional()])
    end_date = DateField('End Date', format='%Y-%m-%d', validators=[Optional()])
    transaction_type = SelectField('Type', choices=[('', 'All'), ('income', 'Income'), ('expense', 'Expense')], default='')
    category = StringField('Category (Optional)', validators=[Optional(), Length(max=50)])
    submit = SubmitField('Filter')