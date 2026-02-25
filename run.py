#!./venv/bin/python3
from app import app
#from flask.ext.script import Manager

app.run(app.config['HOST'], debug = app.config['DEBUG'], threaded = app.config['THREAD'])

#manager = Manager(app)

#if __name__ == "__main__":
#    manager.run()
