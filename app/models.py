from app import db

db.metadata.bind=db.engine


class Log(db.Model):
	#id,tipo_log,data,ora,ordine,autista,targa,tipo_targa,verso,peso
	id = db.Column(db.Integer, primary_key = True)
	tipo_log = db.Column(db.String(4)) # TELE,PESO
	data = db.Column(db.Date)
	ora = db.Column(db.Time)
	ordine = db.Column(db.String(30))
	autista = db.Column(db.String(30))
	targa = db.Column(db.String(30))
	tipo_targa = db.Column(db.String(30)) #Motrice,Rimorchio,...
	verso = db.Column(db.Integer) #1=Ingresso, 0=Uscita
	peso = db.Column(db.Float)



"""
class User(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    name = db.Column(db.String(30))
    surname = db.Column(db.String(30), index = True)
    badge = db.Column(db.SmallInteger, unique=True)
    role = db.Column(db.String(10))
    #logs = db.relationship('Log', backref = 'utente')
    logs = db.relationship('Log', backref = 'utente', lazy = 'dynamic')

    def __repr__(self):
        return '<User %r>' % self.surname


class Log(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    sede = db.Column(db.SmallInteger)
    verso = db.Column(db.SmallInteger)
    causale = db.Column(db.String(4))
    timestamp = db.Column(db.DateTime)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))

    def __repr__(self):
        return '<Log %r>' % self.timestamp
"""
