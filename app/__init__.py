from flask import Flask, session
from flask import session as Session


app = Flask(__name__)
app.config.from_object('config')
#Session(app)


#from app import views, models, tools
from app import views, tools










