# coding: utf-8

import os
basedir = os.path.abspath(os.path.dirname(__file__))
SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(basedir, 'app.db')

FILEMEZZI = 'mezzi.txt'
PATH_DATI = '/home/pi/share_pi'

DEBUG = True
THREAD = True
SECRET_KEY = 'development key'
SESSION_TYPE = 'filesystem'

#HOST='10.0.0.15'  # macchina host del programma
HOST='10.0.0.17'  # macchina host del programma
SERVER = '10.0.0.17' # macchina server (RASPBERRY)
SHARE = 'pishare' # cartella condivisione con i file dati
DOMAIN = 'IPEM'
USERNAME = 'admin'
PASSWORD = 'admin'
USERNAME_2 = 'movimenta'
PASSWORD_2 = 'ipem1'
USERNAME_3 = 'admin3'
PASSWORD_3 = 'admin3'

DEBUG=True # modo debug attivo/disattivo
FILE_MEZZI = 'mezzi.txt' # file autobotti nel deposito
FILE_TELE = 'carplates.txt' # file telecamere
FILE_PESO = 'mezzi_storico.txt' # file storico pesate
FILE_BADGE = 'eAccess_log.csv' # file storico badge


MAIL_SERVER = 'smtp.gmail.com'
MAIL_PORT = 465
MAIL_USE_TLS = False
MAIL_USE_SSL = True
MAIL_USERNAME = 'a.abate@ipem.it'
MAIL_PASSWORD = '1,.-LeNa'

MAIL_SUBJECT_PREFIX = '[ACCESSI]'
MAIL_SENDER = 'a.abate@ipem.it'
MAIL_TO = 'alberto.abate@gmail.com'
MAIL_OBJECT = 'IPEM - Controllo Accessi'
MAIL_TEXT = 'Si è verificato un problema'

