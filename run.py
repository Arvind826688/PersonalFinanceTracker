# run.py
from app import create_app, db # Import db if you need to access it here (e.g., for shell context)
from app.models import User, Transaction # Import models for shell context

app = create_app()

# Optional: Shell context processor to make db and models available in 'flask shell'
@app.shell_context_processor
def make_shell_context():
    return {'db': db, 'User': User, 'Transaction': Transaction}

if __name__ == '__main__':
    # Debug mode should be enabled based on FLASK_ENV=development
    app.run(debug=app.config['ENV'] == 'development')