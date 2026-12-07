"""Entry point: `python app.py` (comando documentado no README)."""
import logging

from loja import create_app
from loja.config.settings import Settings

app = create_app()

if __name__ == "__main__":
    logging.getLogger(__name__).info("Servidor iniciado em http://%s:%s", Settings.HOST, Settings.PORT)
    app.run(host=Settings.HOST, port=Settings.PORT, debug=Settings.DEBUG)
