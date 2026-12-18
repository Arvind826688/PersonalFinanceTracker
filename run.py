# run.py
from app import create_app, db  # Import db for the shell context
from app.models import User, Transaction  # Imported for 'flask shell'

app = create_app()


# Shell context processor to make db and models available in 'flask shell'
@app.shell_context_processor
def make_shell_context():
    return {'db': db, 'User': User, 'Transaction': Transaction}


if __name__ == '__main__':
    app.run(debug=True)
