from flask import Flask
from database import init_db
from routes import main_bp

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max
app.secret_key = 'some_secret_key_for_flash_messages'

# Initialize Database
init_db()

# Register Blueprints
app.register_blueprint(main_bp)

if __name__ == '__main__':
    # Make sure uploads directory exists
    import os
    if not os.path.exists('uploads'):
        os.makedirs('uploads')
        
    app.run(host='0.0.0.0', port=5000, debug=True, load_dotenv=False)
