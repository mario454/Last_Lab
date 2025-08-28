from flask import Flask, app, redirect, url_for, render_template, request, jsonify
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, PasswordField
from wtforms.validators import DataRequired, Length, Email


app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_secret_key' # For encrypt data which get from form

# # Make class for Registeration extends from FlaskForm class
# class RegisterationForm(FlaskForm):
#     username = StringField('Useranme: ', validators=[DataRequired(), Length(min=4, max=20)])
#     email = StringField('Email: ', validators=[DataRequired(), Email()])
#     password = PasswordField('Password: ', validators=[DataRequired(), Length(min=4, max=20)])
#     submit = SubmitField('Register') # Submit Button


# @app.route('/')
# def home():
#     return "Welcome to the Home Page"

# @app.route('/register', methods=['GET', 'POST'])
# def register():
#     form = RegisterationForm() # Object (Instance) from class
#     if form.validate_on_submit(): # Everything is valid (Validators matched)
#         return redirect(url_for('home')) # Ater POST (If data entered)
    
#     return render_template('register.html', form=form) # GET (At the first when open route before entering data)


# # register()
#     ## Request -> GET
#     ## Validate on Submit (any transmit data)-> POST 


# Connection With DB


from flask_sqlalchemy import SQLAlchemy # Install ORM
from flask_migrate import Migrate #To make migratione
# 1- Initialize DB
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
db = SQLAlchemy(app) # Object of SQLAlchemy and it's app
migrate = Migrate(app, db)

# This class will convert to Table in DB, inherite from db.Model
class Job(db.Model):
    id=db.Column(db.Integer, primary_key=True)
    title=db.Column(db.String(50), nullable=False)
    company=db.Column(db.String(50), nullable=False)
    location=db.Column(db.String(50), nullable=False)
    
    def __repr__(self): # Retuen entered data
        return f"Job('{self.title}', '{self.company}', '{self.company}')"


@app.route('/')
def home():
    return render_template('base.html')

# Show Existing Jobs
@app.route('/jobs')
def jobs():
    job_list = Job.query.all() # All data that exist in table Job
    return render_template('jobs.html', jobs=job_list)

# Add New Job 
@app.route('/job/create', methods=['GET', 'POST'])
def create():
    if request.method == 'POST':
        # Get data from submitted form
        title = request.form['title']
        company = request.form['company']
        location = request.form['location']
        if not (title or company or location):
            return "All fields are required!", 400
            #return redirect(url_for('create'))
        
        job = Job(title=title, company=company, location=location)
        db.session.add(job) # Open session with DB 
        db.session.commit() # To add new data (Row) in DB
        return redirect(url_for('jobs'))
    
    return render_template('create_job.html') # GET


# APIs

# Get all jobs 
@app.route('/api/jobs', methods=['GET'])
def get_jobs():
    jobs = Job.query.all() # All rows which in tabele Job from DB
    # Data send by API as list of objects
    data = []
    for job in jobs:
        _job = { # Object 
            'id': job.id,
            'title': job.title,
            'company': job.company,
            'location': job.location,
        }
        data.append(_job) # List of Objects which returns from API
    return jsonify(data) # Return JSON format

# Get job dynamically
@app.route('/api/job/<id>', methods=['GET'])
def get_job(id):
    job = Job.query.get_or_404(id) # Search for this job by id if exist get it else return ERROR 404 (Not Found)
    data = {
        'id': job.id,
        'title': job.title,
        'company': job.company,
        'location': job.location,
    }
    return jsonify(data)

# Update job
@app.route('/api/job/<id>', methods=['PUT'])
def update_job(id):
    job = Job.query.get_or_404(id)
    if request.method == 'PUT': 
        data = request.get_json() # Data gotten from Request, data var is body which written as Dict
        job.title = data['title']
        job.company = data['company']
        job.location = data['location']

        db.session.commit() # This Change will saved in DB by this line 
        return jsonify({
            'message':'Job updates successfuly'
        }), 200

# Insert job
@app.route('/api/job/add', methods=["POST"])
def add_job():
    data = request.get_json()
    new_job = Job(
        title = data['title'],
        company = data['company'],
        location = data['location']
    )

    db.session.add(new_job)
    db.session.commit()

    return jsonify({
        'message':'Job Added successfuly'
    }), 201

# Delete job
@app.route('/api/job/<id>', methods=["DELETE"])
def delete_job(id):
    job = Job.query.get_or_404(id)
    db.session.delete(job)
    db.session.commit()
    return jsonify({
        'message':'Job deleted successfuly'
    }), 200

