"""
WTForms for the application
"""
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, TextAreaField, SelectField
from wtforms.validators import DataRequired, Email, EqualTo, Length, Optional
from wtforms.ext.sqlalchemy.fields import QuerySelectField

from app.models import User, Territory


class LoginForm(FlaskForm):
    """Login form"""
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember = BooleanField('Remember Me')


class RegisterForm(FlaskForm):
    """Registration form"""
    email = StringField('Email', validators=[DataRequired(), Email()])
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=80)])
    password = PasswordField('Password', validators=[
        DataRequired(),
        Length(min=6, message='Password must be at least 6 characters')
    ])
    confirm_password = PasswordField('Confirm Password', validators=[
        DataRequired(),
        EqualTo('password', message='Passwords must match')
    ])
    first_name = StringField('First Name', validators=[Optional(), Length(max=50)])
    last_name = StringField('Last Name', validators=[Optional(), Length(max=50)])


class TerritoryForm(FlaskForm):
    """Territory form"""
    name = StringField('Territory Name', validators=[DataRequired(), Length(max=100)])
    description = TextAreaField('Description', validators=[Optional()])
    zip_codes = StringField('Zip Codes', validators=[Optional(), Length(max=500)],
                           description='Comma-separated zip codes')
    city = StringField('City', validators=[Optional(), Length(max=100)])
    state = StringField('State', validators=[Optional(), Length(max=2)],
                       description='2-letter state code')
    active = BooleanField('Active', default=True)
    notes = TextAreaField('Notes', validators=[Optional()])


class UserForm(FlaskForm):
    """User form for admin"""
    email = StringField('Email', validators=[DataRequired(), Email()])
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=80)])
    password = PasswordField('Password', validators=[
        DataRequired(),
        Length(min=6, message='Password must be at least 6 characters')
    ])
    first_name = StringField('First Name', validators=[Optional(), Length(max=50)])
    last_name = StringField('Last Name', validators=[Optional(), Length(max=50)])
    role = SelectField('Role', choices=[('user', 'User'), ('admin', 'Admin')],
                      validators=[DataRequired()])
    active = BooleanField('Active', default=True)


class AssignmentForm(FlaskForm):
    """Assignment form for assigning users to territories"""
    user = QuerySelectField('User',
                           query_factory=lambda: User.query.filter_by(active=True).order_by(User.email).all(),
                           get_label='email',
                           validators=[DataRequired()])
    territory = QuerySelectField('Territory',
                                query_factory=lambda: Territory.query.filter_by(active=True).order_by(Territory.name).all(),
                                get_label='name',
                                validators=[DataRequired()])
    notes = TextAreaField('Notes', validators=[Optional()])
