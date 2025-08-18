from flask import render_template, redirect, url_for, request, flash, jsonify
from flask_login import login_user, logout_user, current_user, login_required
from app import db
from models import User, Result
from forms import LoginForm, RegistrationForm, QuestionnaireForm
from ml_model import heart_model
import logging

def register_routes(app):
    
    @app.route('/')
    def index():
        return render_template('index.html')
    
    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for('dashboard'))
        
        form = LoginForm()
        if form.validate_on_submit():
            user = User.query.filter_by(email=form.email.data).first()
            if user and user.check_password(form.password.data):
                login_user(user, remember=form.remember_me.data)
                next_page = request.args.get('next')
                flash('Login realizado com sucesso!', 'success')
                return redirect(next_page) if next_page else redirect(url_for('dashboard'))
            else:
                flash('Email ou senha inválidos.', 'danger')
        
        return render_template('login.html', form=form)
    
    @app.route('/register', methods=['GET', 'POST'])
    def register():
        if current_user.is_authenticated:
            return redirect(url_for('dashboard'))
        
        form = RegistrationForm()
        if form.validate_on_submit():
            user = User(
                username=form.username.data,
                email=form.email.data,
                age=form.age.data,
                sex=int(form.sex.data),
                city=form.city.data,
                state=form.state.data,
                weight=form.weight.data,
                height=form.height.data,
                family_history=form.family_history.data,
                eating_habits=form.eating_habits.data,
                physical_activity=form.physical_activity.data,
                tobacco_use=form.tobacco_use.data,
                alcohol_use=form.alcohol_use.data,
                preexisting_conditions=form.preexisting_conditions.data,
                medications=form.medications.data
            )
            user.set_password(form.password.data)
            
            try:
                db.session.add(user)
                db.session.commit()
                flash('Conta criada com sucesso! Agora você pode fazer login.', 'success')
                return redirect(url_for('login'))
            except Exception as e:
                db.session.rollback()
                logging.error(f"Erro ao criar usuário: {e}")
                flash('Erro ao criar conta. Tente novamente.', 'danger')
        
        return render_template('register.html', form=form)
    
    @app.route('/logout')
    @login_required
    def logout():
        logout_user()
        flash('Logout realizado com sucesso.', 'info')
        return redirect(url_for('index'))
    
    @app.route('/dashboard')
    @login_required
    def dashboard():
        recent_results = current_user.results.order_by(Result.timestamp.desc()).limit(5).all()
        return render_template('dashboard.html', user=current_user, recent_results=recent_results)
    
    @app.route('/questionnaire', methods=['GET', 'POST'])
    @login_required
    def questionnaire():
        form = QuestionnaireForm()
        
        if form.validate_on_submit():
            try:
                # Prepare data for ML model
                user_data = {
                    'age': current_user.age,
                    'sex': current_user.sex,
                    'cp': int(form.chest_pain_type.data),
                    'trestbps': form.resting_bp.data,
                    'chol': form.cholesterol.data,
                    'fbs': int(form.fasting_blood_sugar.data),
                    'restecg': int(form.resting_ecg.data),
                    'thalach': form.max_heart_rate.data,
                    'exang': int(form.exercise_angina.data),
                    'oldpeak': form.st_depression.data,
                    'slope': int(form.st_slope.data),
                    'ca': int(form.major_vessels.data),
                    'thal': int(form.thalassemia.data)
                }
                
                # Get prediction (already returns percentage)
                risk_percentage = heart_model.predict_risk(user_data)
                
                if risk_percentage is None:
                    flash('Erro no modelo de predição. Tente novamente.', 'danger')
                    return render_template('questionnaire.html', form=form)
                
                # Ensure it's a Python float, not numpy type
                risk_percentage = float(risk_percentage)
                risk_category = heart_model.get_risk_category(risk_percentage)
                feedback = heart_model.generate_feedback(risk_percentage, user_data)
                
                # Save result - ensure all values are Python native types
                result = Result(
                    user_id=int(current_user.id),
                    risk_percentage=float(risk_percentage),
                    risk_category=str(risk_category),
                    feedback=str(feedback),
                    chest_pain_type=int(form.chest_pain_type.data),
                    resting_bp=int(form.resting_bp.data),
                    cholesterol=int(form.cholesterol.data),
                    fasting_blood_sugar=int(form.fasting_blood_sugar.data),
                    resting_ecg=int(form.resting_ecg.data),
                    max_heart_rate=int(form.max_heart_rate.data),
                    exercise_angina=int(form.exercise_angina.data),
                    st_depression=float(form.st_depression.data),
                    st_slope=int(form.st_slope.data),
                    major_vessels=int(form.major_vessels.data),
                    thalassemia=int(form.thalassemia.data),
                    symptoms=str(form.symptoms.data or ''),
                    habits=str(form.habits.data or ''),
                    environmental_factors=str(form.environmental_factors.data or '')
                )
                
                db.session.add(result)
                db.session.commit()
                
                flash('Avaliação de risco concluída com sucesso!', 'success')
                return redirect(url_for('result', result_id=result.id))
                
            except Exception as e:
                db.session.rollback()
                logging.error(f"Erro ao processar questionário: {e}")
                flash('Erro ao processar avaliação. Tente novamente.', 'danger')
        
        return render_template('questionnaire.html', form=form)
    
    @app.route('/result/<int:result_id>')
    @login_required
    def result(result_id):
        result = Result.query.filter_by(id=result_id, user_id=current_user.id).first()
        if not result:
            flash('Resultado não encontrado.', 'danger')
            return redirect(url_for('dashboard'))
        
        return render_template('result.html', result=result)
    
    @app.route('/history')
    @login_required
    def history():
        page = request.args.get('page', 1, type=int)
        results = current_user.results.order_by(Result.timestamp.desc()).paginate(
            page=page, per_page=10, error_out=False
        )
        return render_template('history.html', results=results)
    
    @app.route('/profile')
    @login_required
    def profile():
        bmi = current_user.get_bmi()
        return render_template('profile.html', user=current_user, bmi=bmi)
    
    @app.errorhandler(404)
    def not_found_error(error):
        return render_template('errors/404.html'), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return render_template('errors/500.html'), 500
