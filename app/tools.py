#!flask/bin/python
import os
import csv
import sqlite3
#import smtplib
#import imaplib
from flask import Flask, g, flash
from datetime import datetime,timedelta
from operator import itemgetter

def init_db(filename='schema.sql'):
	with closing(connect_db()) as db:
		with app.open_resource(filename, mode='r') as f:
			db.cursor().executescript(f.read())
		db.commit()


def connect_db():
	con = sqlite3.connect('./app.db')
	con.row_factory = sqlite3.Row
	return con


def convert_to_logs_db(tipo_f,tmp_logs):
	logs = []
	if tipo_f == 'PESO':	
		# campi_peso: data,ingresso,uscita,ordine,motrice,rimorchio,autista,netto
		for tmp_log in tmp_logs:
			# campi_log: 'tipo_log','data','ora','ordine','autista','targa','tipo_targa','verso','peso'
			tmp_diz = {}
			tmp_diz['tipo_log']=tipo_f
			tmp_diz['data']=tmp_log['data']
			tmp_diz['ora']=tmp_log['ingresso']
			tmp_diz['ordine']=tmp_log['ordine']
			tmp_diz['autista']=tmp_log['autista']
			tmp_diz['targa']=tmp_log['motrice']
			tmp_diz['tipo_targa']='M' # M:Motrice, R:Rimorchio
			tmp_diz['verso']='I' # I: Ingresso, U:Uscita
			tmp_diz['peso']=tmp_log['netto']
			logs.append(tmp_diz)

			tmp_diz = {}
			tmp_diz['tipo_log']=tipo_f
			tmp_diz['data']=tmp_log['data']
			tmp_diz['ora']=tmp_log['uscita']
			tmp_diz['ordine']=tmp_log['ordine']
			tmp_diz['autista']=tmp_log['autista']
			tmp_diz['targa']=tmp_log['motrice']
			tmp_diz['tipo_targa']='M' # M:Motrice, R:Rimorchio
			tmp_diz['verso']='U' # I: Ingresso, U:Uscita
			tmp_diz['peso']=tmp_log['netto']
			logs.append(tmp_diz)

	return logs

def stat_db(filtri):

	diz = filtri[0]
	data_filtro = datetime.strptime(diz['data_p'],'%Y-%m-%d')
	inizio_mese = data_filtro.replace(day=1)
	fine_mese = inizio_mese.replace(month=data_filtro.month+1) - timedelta(days=1)
	if diz['badge_p']:
		logs = Log.query.join(User).filter(User.badge==int(diz['badge_p']), Log.timestamp.between(inizio_mese,fine_mese)).order_by(Log.timestamp,Log.verso).all()
	else:
		logs = Log.query.join(User).filter(Log.timestamp.between(inizio_mese,fine_mese)).order_by(Log.timestamp,Log.verso).all()
	return logs


def select_db(filtri):

	diz = filtri[0]
	timestamp = make_timestamp(diz['data_p'],diz['ora_p'])
	timestamp_inizio = make_timestamp(diz['data_p'],'00:00') # creo inizio del giorno
	
	if diz['sede_p'] == '':
		logs = Log.query.join(User).filter(Log.timestamp.between(timestamp_inizio,timestamp)).order_by(Log.sede,User.surname,Log.timestamp.desc(),Log.verso).all()
	else:
		logs = Log.query.join(User).filter(Log.sede==diz['sede_p'], Log.timestamp.between(timestamp_inizio,timestamp)).order_by(Log.sede,User.surname,Log.timestamp.desc(),Log.verso).all()

	return logs

def modification_date(path,filename):
	# data e ora di modifica di un file
    t = os.path.getmtime(path+os.sep+filename)
    return datetime.fromtimestamp(t)


def filtro_data(data_p = datetime.now().strftime("%d/%m/%y"),data_scelta_inizio_p='',data_scelta_fine_p=''):
	ora_p = datetime.now().strftime("%H:%M")
	filtri = []
	filtri.append(dict(data_p=data_p,ora_p=ora_p,data_scelta_inizio_p=data_scelta_inizio_p,data_scelta_fine_p=data_scelta_fine_p))
	return filtri

def dict_to_table(campi,logs):

	length = len(logs)
	items = ['<table style="width:300px">', '<tr>']

	for k in campi:
	    items.append('<td>%s</td>' % k)
	items.append('</tr>')

	for i in range(length):
	    items.append('<tr>')
	    for k in campi:
	        items.append('<td>%s</td>' % logs[i][k])
	    items.append('</tr>')

	items.append('</table>')

	return '\n'.join(items)


def search(key,value,logs):
	# cerca i diz che hanno key=value	
	return [log for log in logs if log[key] == value]

def cerca_diz(dicts,key,value):
    ris = {}
    indice = 0
    tmp_indice = 0
    #print 'DENTRO CERCA DIZ',key,value
    if dicts:     
      for item in dicts:
        tmp_indice += 1
        if item[key] == value:
          ris = item
          indice = tmp_indice			
      #ris = (item for item in dicts if item[key] == value).next()
    return ris,indice

def filtra_diz(dicts,filtro):
    ris = {}
    indice = 0
    tmp_indice = 0
    if dicts:     
      for item in dicts:
        tmp_indice += 1
        nr_trovati = 0
        for k in filtro.keys():		
          if item[k] == filtro[k]:
            nr_trovati += 1
        if nr_trovati == len(filtro):
          ris = item
          indice = tmp_indice
          return ris,indice			

    return ris,indice

def cerca_targa_simile(dicts,key,value):
    # Se trova targa simile o uguale NON LA PRENDE
    ris = {}
    if dicts:     
      for item in dicts:
        if not confronta_targa(value,item[key]):
          ris = item
          break

    return ris

def match_diz(list_diz_a,list_diz_b):
	for diz_a in list_diz_a:
		for diz_b in list_diz_b:
			print('DIZ_A',diz_a)
			print('DIZ_B',diz_b)
			for key, value in diz_a.viewitems() & diz_b.viewitems():
				#print key,value
				pass

def confronta_targa(targa_a,targa_b):
	ok = 0
	ris = False
	if len(targa_a) == len(targa_b):
		len_targa = len(targa_a)
		for i in range(len_targa):
			if targa_a[i] == targa_b[i]:
				ok += 1
				#print targa_a[i],targa_b[i]
		if ok >= len_targa-1: ris = True

	return ris



def carica_match_2(logs_tele,logs_peso):
	logs_match = []
	ls_ordini = []
	ls_targhe = []
	intervallo = 10
	id_tele_pesati = []
	logs_tele_non_pesati = []

	# TELE {'targa':'','tipo':'','data':'','ingresso':'','uscita':''}
	# PESO {'data','ingresso','uscita','ordine','motrice','rimorchio','autista','netto'}

	#print('LEN_PESO',len(logs_peso))
	#print('LEN_TELE',len(logs_tele))

	set_targhe_tele = set([line_tele['targa'] for line_tele in logs_tele])
	set_targhe_tele.discard('')

	set_targhe_peso = set([line_peso['motrice'] for line_peso in logs_peso])
	set_targhe_peso.update([line_peso['rimorchio'] for line_peso in logs_peso])
	set_targhe_peso.discard('')

	#print('SET_TARGHE_PESO',len(set_targhe_peso))
	#print(set_targhe_peso)

	#print('SET_TARGHE_TELE',len(set_targhe_tele))
	#print(set_targhe_tele)

	set_tele_pesate = (set_targhe_peso & set_targhe_tele)
	#print('SET_INTERSEZIONE',len(set_tele_pesate))
	# prelevo i log di logs_tele che sono in set_tele_pesate	
	logs_tele_pesate = [log for log in logs_tele if log['targa'] in set_tele_pesate]

	#print(set_intersezione_targhe)

	set_tele_ma_non_pesate = (set_targhe_tele - set_targhe_peso)
	#print('SET_TELE_MA_NON_PESATE',len(set_tele_ma_non_pesate))

	# prelevo i log di logs_tele che sono in set_tele_ma_non_pesate	
	logs_tele_ma_non_pesate = [log for log in logs_tele if log['targa'] in set_tele_ma_non_pesate]
	#print('LOGS_TELE_NON_PESATE')
	#print(logs_tele_ma_non_pesate)
	
	logs_tele_non_pesati = []
	for log_tele in logs_tele_ma_non_pesate:
		# elimino le targhe tele simili (rilevazioni errate) alle set_targhe_peso pesate
		ris = False
		targa_a = log_tele['targa']
		for targa_b in set_targhe_peso:					
			ris = confronta_targa(str(targa_a),str(targa_b))
			if ris:
				#print('TARGA SIMILE',targa_a,targa_b)
				break

		if ris == False:
			diz_tmp = {'data':'','ordine':'','motrice':'','rimorchio':'','Ingresso_TELE':'','Uscita_TELE':'','Ingresso_PESO':'','Uscita_PESO':''}
			diz_tmp['data'] = log_tele['data']
			diz_tmp['ordine'] = ''
			diz_tmp['Ingresso_PESO'] = ''
			diz_tmp['Uscita_PESO'] = ''
			diz_tmp['Ingresso_TELE'] = log_tele['ingresso']
			diz_tmp['Uscita_TELE'] = log_tele['uscita']
			if log_tele['tipo'] == 'MOTRICE': diz_tmp['motrice'] = log_tele['targa']
			if log_tele['tipo'] == 'RIMORCHIO': diz_tmp['rimorchio'] = log_tele['targa']

			logs_tele_non_pesati.append(diz_tmp)


	#print('LOGS_TELE_NON_PESATE_SENZA_TARGHE_SIMILI')
	#print(logs_tele_non_pesati)
 
	#print(set_tele_ma_non_pesate)

	set_unione_targhe = (set_targhe_peso | set_targhe_tele)
	#print('SET_UNIONE',len(set_unione_targhe))
	#print(set_unione_targhe)

	for line_peso in logs_peso:
		diz_tmp = {	'data':line_peso['data'],
				'ordine':line_peso['ordine'],
				'motrice':line_peso['motrice'],
				'rimorchio':line_peso['rimorchio'],
				'Ingresso_TELE':'',
				'Uscita_TELE':'',
				'Ingresso_PESO':line_peso['ingresso'],
				'Uscita_PESO':line_peso['uscita']
		}
		#print('LINE',line_peso)

		id_tele = 0
	
		for line_tele in logs_tele_pesate:
			ris = False
			id_tele += 1
			if line_tele['targa'] in [line_peso['motrice'],line_peso['rimorchio']]:
				id_tele_pesati.append(id_tele-1)
				verso = ''
				if line_tele['ingresso'] != '' and line_peso['ingresso'] != '': verso = 'ingresso'
				if line_tele['uscita'] != '' and line_peso['uscita'] != '': verso = 'uscita'
				if verso != '':
					ris = in_tempo(line_peso[verso],line_tele[verso],intervallo)
					if ris:
						if line_tele['ingresso'] != '' and diz_tmp['Ingresso_TELE'] == '':
							diz_tmp['Ingresso_TELE'] = line_tele['ingresso']
							logs_match.append(diz_tmp)

						if line_tele['uscita'] != '' and diz_tmp['Uscita_TELE'] == '':
							diz_tmp['Uscita_TELE'] = line_tele['uscita']
							logs_match.append(diz_tmp)
	print('LOGS_MATCH')
	#print(logs_match)

	# elimino i duplicati
	new_logs_match = [i for n, i in enumerate(logs_match) if i not in logs_match[n + 1:]] 

	logs_match = new_logs_match

	logs_match,logs_nomatch = filtra_notele(logs_match,logs_tele_non_pesati)

	logs_match = sorted(logs_match, key=itemgetter('data','Ingresso_TELE'))

	return logs_match,logs_nomatch


def in_tempo(d1,d2,intervallo):
	ris = ''
	if d1:
		t = datetime.strptime(d1,'%H:%M:%S')
		t_start = t - timedelta(minutes=intervallo)
		t_end = t + timedelta(minutes=intervallo)				
		ris = time_inrange(d2,t_start.strftime('%H:%M:%S'),t_end.strftime('%H:%M:%S'))
	return ris

def carica_mezzi(filtri,lines,sort_fields=['data','ora']):
	data_p = filtri[0]['data_p']
	tmp_logs = []

	for line in lines:
		line = line.decode("utf-8")
		line = line.replace('\r','')
		line = line.replace('\n','')
		if len(line) > 1:
			targa_motrice,targa_rimorchio,autista,data,ora = line.split(';')
			#print targa_motrice,targa_rimorchio,autista,data,ora        
			tmp_logs.append(dict(targa_motrice=targa_motrice,
							targa_rimorchio=targa_rimorchio,
							autista=autista,
							data=data,
							ora=ora.strip()))

	tmp_logs = sorted(tmp_logs, key=itemgetter(sort_fields[0],sort_fields[1]))
	return tmp_logs



def filtra_peso(lines):
    logs = []
    for line in lines:
      #print data,ingresso,uscita,ordine,motrice,rimorchio,autista		
      diz_tmp = {'data':'','ingresso':'','uscita':'','ordine':'','motrice':'','rimorchio':'','autista':'','netto':''}
      ris,indice = cerca_diz(logs,'ordine',line['ordine'])

      if line['netto'] != '':
          netto = str(float(line['netto'])/1000)
      else:
          netto = ''
 
      if ris == {}:
        diz_tmp['data'] = line['data']
        diz_tmp['ordine'] = line['ordine']
        diz_tmp['ingresso'] = line['ingresso']
        diz_tmp['uscita'] = line['uscita']
        diz_tmp['motrice'] = line['motrice']
        diz_tmp['rimorchio'] = line['rimorchio']
        diz_tmp['autista'] = line['autista']
        diz_tmp['peso'] = netto

        logs.append(diz_tmp)
      else:
        if logs[indice-1]['ingresso'] == '': logs[indice-1]['ingresso'] = line['ingresso']
        if logs[indice-1]['uscita'] == '': logs[indice-1]['uscita'] = line['uscita']
        logs[indice-1]['netto'] = netto
    #for log in logs:
    #  print log
    return logs


def filtra_tele2(lines):
    logs = []

    for line in lines:
      #print 'LINE TELE',line['targa'],line['tipo'],line['ingresso'],line['uscita']
      diz_tmp = {'targa':'','tipo':'','data':'','ingresso':'','uscita':''}
      ris,indice = cerca_diz(logs,'targa',line['targa'])
      if ris != {}:
        #print 'RIS',ris['targa'],ris['tipo'],ris['ingresso'],ris['uscita']
        if ris['ingresso'] == '' and line['ingresso'] != '':
          logs[indice-1]['ingresso'] = line['ingresso']        
        if ris['uscita'] == '' and line['uscita'] != '':
          logs[indice-1]['uscita'] = line['uscita']			
      else:
        #print 'LIN',line['targa'],line['tipo'],line['ingresso'],line['uscita']
        logs.append(line)
 

    return logs


def filtra_notele(logs,logs_non_pesati):
	logs_match = []
	logs_nomatch = []	
	for i in range(len(logs)):
		if (logs[i]['Ingresso_TELE'] != '' and logs[i]['Uscita_TELE'] != ''):
			logs_match.append(logs[i])
		elif (logs[i]['Uscita_TELE'] == '' and logs[i]['Uscita_PESO'] == ''):
			logs[i]['tipo'] = 'IN PESATA'
			#logs_nomatch.append(logs[i])	 
		elif (logs[i]['Uscita_TELE'] == '' and logs[i]['Uscita_PESO'] != ''):
			logs[i]['tipo'] = 'ERRORE'
			logs_nomatch.append(logs[i])
		else:
			logs[i]['tipo'] = ''
			logs_nomatch.append(logs[i])

	# filtro i NON PESATI con intervallo
	#print 'LEN NON PESATI PRIMA',len(logs_non_pesati)
	logs_non_pesati = filtro_non_pesati(logs,logs_non_pesati)
	#print 'LEN NON PESATI DOPO',len(logs_non_pesati)

	for log in logs_non_pesati:
		log['tipo'] = 'NON PESATI'
		logs_nomatch.append(log)

	return logs_match,logs_nomatch


def filtro_non_pesati(logs_match,logs_non_pesati):
	new_logs_non_pesati = []
	intervallo = 2
	id_rimuovi_non_pesati = []
	for log_match in logs_match:
		for i in range(len(logs_non_pesati)):	
			for label in ['Ingresso_TELE','Uscita_TELE']:

				if log_match[label] != '': 		
					t = datetime.strptime(log_match[label],'%H:%M:%S')
					t_start = t - timedelta(minutes=intervallo)
					t_end = t + timedelta(minutes=intervallo)				
					ris = time_inrange(logs_non_pesati[i][label],t_start.strftime('%H:%M:%S'),t_end.strftime('%H:%M:%S'))
					if ris == True:
						if i not in id_rimuovi_non_pesati:
							id_rimuovi_non_pesati.append(i)
				

	for i in range(len(logs_non_pesati)):
		if i not in id_rimuovi_non_pesati:
			new_logs_non_pesati.append(logs_non_pesati[i])

	return new_logs_non_pesati

def filtra_errori(list_targhe,logs_nomatch):

    for i in range(len(logs_nomatch)):
      for targa in list_targhe:
        ris = confronta_targa(targa,logs_nomatch[i]['targa'])
        #ris,indice = cerca_diz(logs_nomatch,'targa',targa)
        #ris = cerca_targa_simile(logs_nomatch,'targa',targa)
        if ris == {}:
          del logs_nomatch[i]

    return logs_nomatch

def filtra_targa(lines):
    diz_targhe = []
    for line in lines:
      #print line
      diz_tmp = {'targa':'','data':'','telecamera':[],'ora':[]}
      ris = cerca_diz(diz_targhe,'targa',line['targa'])
      if ris == {}:
        diz_tmp['targa'] = line['targa']
        diz_tmp['data'] = line['data']
        diz_tmp['telecamera'].append(line['telecamera'])
        diz_tmp['ora'].append(line['ora'])
        diz_targhe.append(diz_tmp)
      else:
        if line['telecamera'] not in ris['telecamera']: 
          ris['telecamera'].append(line['telecamera'])
        if line['ora'] not in ris['ora']: 
          ris['ora'].append(line['ora'])
    return diz_targhe

def make_timestamp(data,ora):
	y,m,d = data.split('-')
	ore,minuti = ora.split(':')
	return datetime(int(y), int(m), int(d),int(ore),int(minuti))


def date_inrange(dt,dt_start,dt_end):
	ris = False
	if dt != '' and dt_start != '' and dt_end != '':
		t = datetime.strptime(dt,'%d/%m/%y')
		s = datetime.strptime(dt_start,'%d/%m/%y')
		e = datetime.strptime(dt_end,'%d/%m/%y')
		if (s <= t <= e):
			ris = True
	return ris

def time_diff(t1,t2,FMT='%H:%M:%S'):
	return datetime.strptime(t1,FMT) - datetime.strptime(t2,FMT)

def time_inrange(time,start,end):
	ris = False
	if time != '' and start != '' and end != '':
		t = datetime.strptime(time,'%H:%M:%S')
		s = datetime.strptime(start,'%H:%M:%S')
		e = datetime.strptime(end,'%H:%M:%S')
		if (s < t < e):
			ris = True
	return ris

if __name__ == '__main__':
  
  #mtime = modification_date('//'+'10.0.0.17'+os.sep+'pishare','carplates.txt')
  #print 'MTIME',mtime
  targa_a = 'DK729XA'
  targa_b = 'DX729XA'
  ris = confronta_targa(targa_a,targa_b)
  print(targa_a,targa_b,ris)

  """
  path = os.path.abspath(os.path.dirname(__file__))
  filename='mezzi.txt'
  f_input = open(path+os.sep+filename, 'rb')
  lines = f_input.readlines()
  f_input.close()
  for line in lines:
    print line
  """

