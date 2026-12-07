"""Entry point. Uso documentado: `python seed.py` e depois `python app.py`."""
from app_factory import create_app

app = create_app()

if __name__ == '__main__':
    app.run(host=app.config['HOST'], port=app.config['PORT'], debug=app.config['DEBUG'])
