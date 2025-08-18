from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField, IntegerField, FloatField, SelectField, TextAreaField
from wtforms.validators import DataRequired, Email, EqualTo, ValidationError, NumberRange, Length
from models import User

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Senha', validators=[DataRequired()])
    remember_me = BooleanField('Lembrar-me')
    submit = SubmitField('Entrar')

class RegistrationForm(FlaskForm):
    username = StringField('Nome de usuário', validators=[DataRequired(), Length(min=4, max=20)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Senha', validators=[DataRequired(), Length(min=6)])
    password2 = PasswordField('Repita a senha', validators=[DataRequired(), EqualTo('password')])
    
    # Personal information
    age = IntegerField('Idade', validators=[DataRequired(), NumberRange(min=18, max=120)])
    sex = SelectField('Sexo', choices=[('1', 'Masculino'), ('0', 'Feminino')], validators=[DataRequired()])
    city = StringField('Cidade', validators=[DataRequired()])
    state = StringField('Estado', validators=[DataRequired()])
    weight = FloatField('Peso (kg)', validators=[DataRequired(), NumberRange(min=30, max=300)])
    height = FloatField('Altura (cm)', validators=[DataRequired(), NumberRange(min=100, max=250)])
    
    # Health information
    family_history = BooleanField('Histórico familiar de doenças cardíacas?')
    eating_habits = SelectField('Hábitos alimentares', choices=[
        ('saudavel', 'Saudável'),
        ('moderado', 'Moderado'),
        ('pobre', 'Pobre')
    ], validators=[DataRequired()])
    physical_activity = SelectField('Nível de atividade física', choices=[
        ('sedentario', 'Sedentário'),
        ('leve', 'Leve'),
        ('moderado', 'Moderado'),
        ('intenso', 'Intenso')
    ], validators=[DataRequired()])
    tobacco_use = BooleanField('Faz uso de tabaco?')
    alcohol_use = SelectField('Uso de álcool', choices=[
        ('nunca', 'Nunca'),
        ('social', 'Socialmente'),
        ('moderado', 'Moderado'),
        ('excessivo', 'Excessivo')
    ], validators=[DataRequired()])
    preexisting_conditions = TextAreaField('Doenças pré-existentes')
    medications = TextAreaField('Medicamentos em uso')
    
    submit = SubmitField('Registrar')
    
    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Nome de usuário já está em uso. Escolha outro.')
    
    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Email já está registrado. Faça login ou use outro email.')

class QuestionnaireForm(FlaskForm):
    # Heart disease specific parameters
    chest_pain_type = SelectField('Tipo de dor no peito', choices=[
        ('0', 'Angina típica'),
        ('1', 'Angina atípica'),
        ('2', 'Dor não anginosa'),
        ('3', 'Assintomático')
    ], validators=[DataRequired()])
    
    resting_bp = IntegerField('Pressão arterial em repouso (mm Hg)', 
                             validators=[DataRequired(), NumberRange(min=80, max=200)])
    
    cholesterol = IntegerField('Colesterol sérico (mg/dl)', 
                              validators=[DataRequired(), NumberRange(min=100, max=600)])
    
    fasting_blood_sugar = SelectField('Açúcar no sangue em jejum > 120 mg/dl?', choices=[
        ('0', 'Não'),
        ('1', 'Sim')
    ], validators=[DataRequired()])
    
    resting_ecg = SelectField('Resultados eletrocardiográficos em repouso', choices=[
        ('0', 'Normal'),
        ('1', 'Anormalidade da onda ST-T'),
        ('2', 'Hipertrofia ventricular esquerda')
    ], validators=[DataRequired()])
    
    max_heart_rate = IntegerField('Frequência cardíaca máxima alcançada', 
                                 validators=[DataRequired(), NumberRange(min=60, max=220)])
    
    exercise_angina = SelectField('Angina induzida por exercício?', choices=[
        ('0', 'Não'),
        ('1', 'Sim')
    ], validators=[DataRequired()])
    
    st_depression = FloatField('Depressão ST induzida por exercício', 
                              validators=[DataRequired(), NumberRange(min=0, max=10)])
    
    st_slope = SelectField('Inclinação do segmento ST do pico do exercício', choices=[
        ('0', 'Ascendente'),
        ('1', 'Plana'),
        ('2', 'Descendente')
    ], validators=[DataRequired()])
    
    major_vessels = SelectField('Número de vasos principais (0-3) coloridos por fluoroscopia', choices=[
        ('0', '0'),
        ('1', '1'),
        ('2', '2'),
        ('3', '3')
    ], validators=[DataRequired()])
    
    thalassemia = SelectField('Thal: 3 = normal; 6 = defeito fixo; 7 = defeito reversível', choices=[
        ('1', 'Normal'),
        ('2', 'Defeito fixo'),
        ('3', 'Defeito reversível')
    ], validators=[DataRequired()])
    
    # Additional information
    symptoms = TextAreaField('Outros sintomas que você tem sentido')
    habits = TextAreaField('Mudanças recentes nos hábitos de vida')
    environmental_factors = SelectField('Nível de poluição na sua região', choices=[
        ('baixo', 'Baixo'),
        ('moderado', 'Moderado'),
        ('alto', 'Alto')
    ], validators=[DataRequired()])
    
    submit = SubmitField('Calcular Risco Cardíaco')
