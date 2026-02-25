from flask import Flask, request, session, g, redirect, url_for, abort, render_template, flash, jsonify
#from wtforms import Form
from flask_wtf import FlaskForm as Form
from wtforms.fields.html5 import DateField
from app import app
from flask_bootstrap import Bootstrap
from flask_mail import Mail, Message
from datetime import datetime,timedelta
#from werkzeug import secure_filename
#from models import Log
import os, time,sys
import importlib
import pandas as pd
from pathlib import Path, PureWindowsPath
#from shutil import copy
from app import tools
from operator import itemgetter
#from prettytable import PrettyTable
import urllib
from smb.SMBHandler import SMBHandler

importlib.reload(sys)  

mail = Mail(app)
bootstrap = Bootstrap(app)


path_app = os.path.abspath(os.path.dirname(__file__))


path_file_dati = '//'+app.config['USERNAME']+':'+app.config['PASSWORD']+'@'+app.config['SERVER']+os.sep+app.config['SHARE']
opener = urllib.request.build_opener(SMBHandler)


#print smb.exists('mezzi.txt')
#path_dati = app.config['PATH_DATI']
oggi = datetime.now()



@app.before_first_request
def before_first_request():
    #g.db = tools.connect_db()
    session.permanent = True
    app.permanent_session_lifetime = timedelta(minutes=60)
    session.modified = True
    setup_session()

#@app.before_request
#def before_request():
	


@app.teardown_request
def teardown_request(exception):
	db = getattr(g, 'db', None)
	if db is not None:
		db.close()

def check_file(tipo_f,filtri,campi_par):
	f_name = app.config['FILE_'+tipo_f]
	if filtri[0]['data_scelta_inizio_p'] == '': filtri[0]['data_scelta_inizio_p'] = filtri[0]['data_p']

	global opener
	global path_file_dati

	smb = PureWindowsPath(path_file_dati+os.sep+f_name)
	logs = []
	if smb:			
		t0 = time.time() # start timer
		f_input = opener.open('smb:'+path_file_dati+os.sep+f_name)
		lines = f_input.readlines()
		lines = [l.decode().strip("'").replace("\r\n","").split(";") for l in lines] # convert byte to str

		f_input.close()

		if tipo_f != 'BADGE': df = pd.DataFrame(lines, columns=campi_par) # carica DataFrame escluso BADGE perche deve farlo dopo

		t1 = time.time() # end timer
		print('TEMPO LETTURA',t1-t0)

		if tipo_f == 'MEZZI':
			for row in df.itertuples():
				logs.append(row)
				#print(row)

		elif tipo_f == 'PESO':
			ris_df=df[(df.data == filtri[0]['data_scelta_inizio_p'])]
			nr_ordine = ''
			for row in ris_df.itertuples():
				if nr_ordine != row.ordine:	
					ora_tara = ora_lordo = ''
					if row.fase == 'TARA': ora_tara = row.ora
					if row.fase == 'LORDO': ora_lordo = row.ora
					#print data,ora_tara,ora_lordo,ordine,targa_motrice,targa_rimorchio,autista
					logs.append(dict(data=row.data,
							ingresso=ora_tara.replace(".",":"),
							uscita=ora_lordo.replace(".",":"),
							ordine=row.ordine,
							motrice=row.targa_motrice.replace(" ", ""),
							rimorchio=row.targa_rimorchio.replace(" ", ""),
							autista=row.autista,
							netto=row.peso))
					nr_ordine = row.ordine

			logs = tools.filtra_peso(logs)
			logs = sorted(logs, key=itemgetter('data','ingresso'))


		# 06/02/2020;15:47:31.815;Ipem_1.Uscita_autobotti.Retro;DH173AJ;ITA;MOTRICE
		elif tipo_f == 'TELE':
			data = datetime.strptime(filtri[0]['data_scelta_inizio_p'], "%d/%m/%y")
			data = data.strftime('%d/%m/%Y')
			ris_df=df[(df.data == data)]
			nr_targa = ''
			for row in ris_df.itertuples():
				#print('ROW',row)				
				ora,null1 = row.ora.split('.')
				null2,verso,pos = row.telecamera.split('.') # verso= Uscita_autobotti,Ingresso_autobotti - pos= Retro,Avanti
				telecamera,null3 = verso.split('_')
				data = datetime.strptime(row.data, "%d/%m/%Y")
				data = data.strftime('%d/%m/%y')
				tipo = row.tipo.replace('\r','')

				diz_tmp = {'targa':'','tipo':'','data':'','ingresso':'','uscita':''}
				diz_tmp['targa'] = row.targa
				diz_tmp['tipo'] = tipo
				diz_tmp['data'] = data.strip()
				diz_tmp[telecamera.lower()] = ora.strip()
				if nr_targa != row.targa:
				  logs.append(diz_tmp)
				  nr_targa = row.targa
			logs = tools.filtra_tele2(logs)
			logs = sorted(logs, key=itemgetter('data','targa')) # sort dictionary by fields: data,targa
     

		elif tipo_f == 'BADGE':
			#logs = tools.carica_badge(filtri,lines)
			# 27/07/2015;10:49:39;Autobotti;6;Tipo_Varco;Nome_Varco;Codice
			#['19/11/2020 12:59:15', 'Antonio ', 'Mauro', 'Personale terzo', 'Lettore Uscita Varco Personale terzo', '9586178']
						
			
			tmp_logs = []
			for row in lines:
				
				data,ora = row[0].split(' ') # separo data e ora
				data = datetime.strptime(data, "%d/%m/%Y")
				data = data.strftime('%d/%m/%y')
				if row[3] not in ['Ingresso Autobotti','Uscita Autobotti']:	
					tmp_logs.append(dict(
						data = data.strip(),
						ora = ora.strip(),
						nome = row[1].strip(),
						cognome = row[2].strip(),
						tipo = row[3],
						varco = row[4],
						codice = row[5]))

			campi_par = ['data','ora','nome','cognome','tipo','varco','codice']
			df = pd.DataFrame(tmp_logs, columns=campi_par)
			ris_df=df[(df.data == filtri[0]['data_scelta_inizio_p'])]
			
			print('RIS_DF')
			print(ris_df)

			tmp_logs = []
			for row in ris_df.itertuples():
				tmp_logs.append(dict(
					data=row.data.strip(),
					ora=row.ora.strip(),
					nome=row.nome.strip(),
					cognome=row.cognome.strip(),
					tipo=row.tipo,
					varco=row.varco,
					codice=row.codice))
			logs = sorted(tmp_logs, key=itemgetter('data','ora'))


			
	return logs

def setup_session():
	#keys = ['MEZZI_MTIME','TELE_MTIME','PESO_MTIME','BADGE_MTIME','FILTRO_DATA_INIZIO','FILTRO_DATA_FINE','BADGE_LOGS','MEZZI_LOGS','TELE_LOGS','PESO_LOGS']
	keys = ['FILTRO_DATA_INIZIO','FILTRO_DATA_FINE']
	#if not session.get('LOGGED_IN'):
	session['LOGGED_IN'] = False
	for k in keys:
		if not session.get(k):
			session[k] = ''

def setup_filtri(data_p):
	if not session.get('FILTRO_DATA_INIZIO'):
		session['FILTRO_DATA_INIZIO'] = ''
		data_scelta_inizio_p = data_p

	if session.get('FILTRO_DATA_INIZIO'):
		if session['FILTRO_DATA_INIZIO'] != '':
			data_scelta_inizio_p = session['FILTRO_DATA_INIZIO']
		else:
			data_scelta_inizio_p = data_p


	if not session.get('FILTRO_DATA_FINE'):
		session['FILTRO_DATA_FINE'] = ''
		data_scelta_fine_p = data_p

	if session.get('FILTRO_DATA_FINE'):
		if session['FILTRO_DATA_FINE'] != '':
			data_scelta_fine_p = session['FILTRO_DATA_FINE']
		else:
			data_scelta_fine_p = data_p

	filtri = tools.filtro_data(data_p,data_scelta_inizio_p,data_scelta_fine_p)
	return filtri

def setup_flash(f_name,logs,msg=''):
	if f_name == 'MEZZI':
		if logs == []:
			flash("Non sono presenti autisti")
		else:
			flash("Presenti"+" "+str(len(logs))+" "+"autisti")

	elif f_name == 'BADGE':
		msg_head = "** BADGE **"+" "
		if logs == []:
			flash(msg_head+"Nessun badge da rilevare")
		else:
			flash(msg_head+str(len(logs))+" "+"letture badge rilevate")
	
	elif f_name == 'PESO':
		msg_head = "** PESATE **"+" "
		if logs == []:
			flash(msg_head+"Nessun automezzo da pesare")
		else:
			peso = 0.0	
			for log in logs:
				#print('LOG_FLASH',log)
				if log['netto'] not in [0,'']:
					peso += float(log['netto'])
				
			flash(msg_head+str(len(logs))+" "+"pesate"+" - "+ "{:.2f}".format(peso)+" "+"Ton")

	elif f_name == 'TELE':
		msg_head = "** TELECAMERE **"+" "
		if logs == []:
			flash(msg_head+"Nessun automezzo da rilevare")
		else:
			flash(msg_head+str(len(logs))+" "+"targhe rilevate")

	elif f_name == 'NOMATCH':
		msg_head = "** ERRORI **"+" "
		if logs == []:
			flash(msg_head+"Nessun errore")
		else:
			flash(msg_head+str(len(logs))+" "+"errori")

	elif f_name == 'MATCH':
		msg_head = "** MATCH **"+" "
		if logs == []:
			flash(msg_head+"Nessun match")
		else:
			flash(msg_head+str(len(logs))+" "+msg)

class ExampleForm(Form):
    dt_begin = DateField('DatePicker', format='%Y-%m-%d', default=datetime.today)
    dt_end = DateField('DatePicker', format='%Y-%m-%d', default=datetime.today)

@app.route('/data', methods=['POST','GET'])
def show_data():

	form = ExampleForm()
	if form.validate():
		session['FILTRO_DATA_INIZIO'] = form.dt_begin.data.strftime('%d/%m/%y')
		session['FILTRO_DATA_FINE'] = form.dt_end.data.strftime('%d/%m/%y')
		if session['FILTRO_DATA_FINE'] == '': session['FILTRO_DATA_FINE'] = session['FILTRO_DATA_INIZIO']
	else:
		session['FILTRO_DATA_INIZIO'] = ''
		session['FILTRO_DATA_FINE'] = ''
	return render_template('show_data.html', form=form)
	#return render_template('show_data.html',error=error)


@app.route("/mail")
def index(data_p=oggi.strftime("%d/%m/%y")):
	if session['FILTRO_DATA_INIZIO'] != '':
		data_scelta_inizio_p = session['FILTRO_DATA_INIZIO']
	else:
		data_scelta_inizio_p = data_p

	filtri = tools.filtro_data(data_p,data_scelta_inizio_p)

	msg = Message(
           app.config['MAIL_OBJECT'],
	       sender=app.config['MAIL_SENDER'],
	       recipients= [app.config['MAIL_TO']])
	msg.body = app.config['MAIL_TEXT']

	logs_peso = check_file('PESO',filtri)
	logs_tele = check_file('TELE',filtri)	
	logs_match,logs_nomatch = tools.carica_match2(logs_tele,logs_peso)
	

	if logs_nomatch != []:	
		campi = ["data","ordine","motrice","rimorchio","Ingresso_TELE","Ingresso_PESO","Uscita_TELE","Uscita_PESO","tipo"]
		table = tools.dict_to_table(campi,logs_nomatch)
		msg.html = table
		mail.send(msg)
		ris = "Email Inviata"
		
	else:
		ris = "Nessun Errore Rilevato - email NON INVIATA"
	
	flash(ris) 
	return ris
	

@app.route('/')
def show_home():
	filtri = tools.filtro_data()
	#print 'SESSION',session.keys()
	resp = render_template('layout.html', logs=[], filtri=filtri)
	return resp


# route for handling the login page logic
@app.route('/login', methods=['GET', 'POST'])
def login():
	ok_log = False
	if request.method == 'POST':
		if (request.form['username'] == app.config['USERNAME'] and request.form['password'] == app.config['PASSWORD']): ok_log = True
		elif (request.form['username'] == app.config['USERNAME_2'] and request.form['password'] == app.config['PASSWORD_2']): ok_log = True
		elif (request.form['username'] == app.config['USERNAME_3'] and request.form['password'] == app.config['PASSWORD_3']): ok_log = True

		if ok_log:	
			session['LOGGED_IN'] = True
			flash('Accesso eseguito...')
			#time.sleep(1)
			return redirect(url_for('show_home'))
		else:
			flash('Credenziali non corrette. Riprova.')

	return render_template('show_login.html')

@app.route('/logout')
def logout():
	#session.pop('LOGGED_IN',None)
	session['LOGGED_IN'] = False
	flash('Ti sei scollegato.Arrivederci!')
	return redirect(url_for('show_home'))

@app.route('/mezzi')
def show_mezzi():
	filtri = tools.filtro_data()
	campi = ['targa_motrice','targa_rimorchio','autista','data','ora']
	logs = check_file('MEZZI',filtri,campi)
	#print('FILTRI_MEZZI',filtri)
	#print('LOGS_MEZZI',logs)
	setup_flash('MEZZI',logs)
	resp = render_template('show_mezzi.html', logs=logs, filtri=filtri)
	return resp


#@app.route('/logs')
@app.route('/logs/<tipo_p>')
def show_logs(data_p=oggi.strftime("%d/%m/%y"),tipo_p=""):
	#if session['LOGGED_IN'] == False:
	#	return redirect(url_for('login'))

	filtri = setup_filtri(data_p)
	msg = ''
	campi = []
	f_template = 'show_logs.html'

	if tipo_p == 'peso':
		campi = ['data','ora','fase','ordine','targa_motrice','targa_rimorchio','autista','peso']
		logs = check_file(tipo_p.upper(),filtri,campi)
		campi = ['data','ingresso','uscita','ordine','motrice','rimorchio','autista','netto']

	elif tipo_p == 'badge':
		campi = ['data','nome','cognome','tipo','varco','codice']			
		logs = check_file(tipo_p.upper(),filtri,campi)

	elif tipo_p == 'tele':
		campi = ['data','ora','telecamera','targa','paese','tipo']			
		logs = check_file(tipo_p.upper(),filtri,campi)
		campi = ['targa','tipo','data','ingresso','uscita']

	elif tipo_p == 'match' or tipo_p == 'nomatch':
		t0 = time.time()
		campi = ['data','ora','fase','ordine','targa_motrice','targa_rimorchio','autista','peso']
		logs_peso = check_file('PESO',filtri,campi)
		#print('LOGS_PESO',logs_peso)
		campi = ['data','ingresso','uscita','ordine','motrice','rimorchio','autista','netto']

		campi = ['data','ora','telecamera','targa','paese','tipo']			
		logs_tele = check_file('TELE',filtri,campi)
		#print('LOGS_TELE',logs_tele)
		campi = ['targa','tipo','data','ingresso','uscita']


		t1 = time.time()
		#print 'TIME MATCH',str(t1-t0)
	
		logs_match,logs_nomatch = tools.carica_match_2(logs_tele,logs_peso)
		campi = ['data','ordine','motrice','rimorchio','Ingresso_TELE','Ingresso_PESO','Uscita_TELE','Uscita_PESO']

		if len(logs_match) == len(logs_peso):
			msg = "OK"
		else:
			msg = "("+str(len(logs_peso))+") "+" "+str(len(logs_peso)-len(logs_match))+" "+ "ERRORI"

		if tipo_p == 'match':
			logs = logs_match

		if tipo_p == 'nomatch':
			logs = logs_nomatch
			campi = ['data','ordine','motrice','rimorchio','Ingresso_TELE','Ingresso_PESO','Uscita_TELE','Uscita_PESO','tipo']	

	
	setup_flash(tipo_p.upper(),logs,msg)
	resp = render_template(f_template, logs=logs, campi=campi, filtri=filtri)

	return resp



if __name__ == '__main__':

	app.run(host='10.0.0.15')
