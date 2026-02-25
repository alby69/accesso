
"""
campi = ['targa_motrice','targa_rimorchio','autista','data','ora']
filtro_campi = ['data','ora']

def carica_righe(filtri,campi,filtro_campi,lines):
	data_p = filtri[0]['data_p']
	tmp_logs = []
	
	for line in lines:
		line = line.replace('\r','')
		line = line.replace('\n','')
		if len(line) > 1:
			diz_campi = {}
			parts = line.split(';')
			for i in range(len(parts)):
				diz_campi[campi[i]] = parts[i]
			tmp_logs.append(diz_campi)

	for i in range(len(filtro_campi)):
		tmp_logs = sorted(tmp_logs, key=itemgetter(filtro_campi[i]))

	return tmp_logs
"""
	
def carica_mezzi(filtri,lines):
	data_p = filtri[0]['data_p']
	tmp_logs = []

	for line in lines:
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

	tmp_logs = sorted(tmp_logs, key=itemgetter('data','ora'))
	return tmp_logs

def carica_peso(filtri,lines):
	data_scelta_p = filtri[0]['data_scelta_p']
	tmp_logs = []		
	for line in lines:
		line = line.replace('\n','')
		if len(line) > 1:
			#30/07/15; 7.26.36;TARA;15ORD08472;CR 640 SJ;XA 720 CB;CATANZARO A.
			#data,ora,fase,ordine,targa_motrice,targa_rimorchio,autista,peso = line[:-1].split(';') # line[:-1] per togliere il CR
			parts = line[:-1].split(';')
			peso = ''
			data = parts[0]
			ora_o,ora_m,ora_s = parts[1].split('.')
			ora = '%02d:%02d:%02d' % (int(ora_o),int(ora_m),int(ora_s))
			fase = parts[2]
			ordine = parts[3]
			motrice = parts[4].replace(' ','')
			rimorchio = parts[5].replace(' ','')
			autista = parts[6]
			if len(parts) > 7: peso = parts[7]

			ora_tara = ora_lordo = ''
			if fase == 'TARA': ora_tara = ora
			if fase == 'LORDO': ora_lordo = ora
			
			if data.strip() == data_scelta_p:
				#print data,ora_tara,ora_lordo,ordine,targa_motrice,targa_rimorchio,autista
				tmp_logs.append(dict(data=data,
							ingresso=ora_tara,
							uscita=ora_lordo,
							ordine=ordine,
							motrice=motrice,
							rimorchio=rimorchio,
							autista=autista,
							netto=peso))
				
	tmp_logs = filtra_peso(tmp_logs)
	tmp_logs = sorted(tmp_logs, key=itemgetter('data','ingresso'))

	return tmp_logs

def carica_badge(filtri,lines):
	data_scelta_p = filtri[0]['data_scelta_p']
	tmp_logs = []
	curr_rec = ''		
	for line in lines:
		line = line.replace('\n','')
		if len(line) > 1:
        	# 27/07/2015;10:49:39;Autobotti;6;Tipo_Varco;Nome_Varco;Codice
			data,ora,nome,cognome,tipo,varco,codice = line[:-1].split(';')			
			data = datetime.strptime(data, "%d/%m/%Y")
			data = data.strftime('%d/%m/%y')
			if data.strip() == data_scelta_p and tipo not in ['Ingresso Autobotti','Uscita Autobotti']:
				if curr_rec == '' or curr_rec <> line:
					#print line
					tmp_logs.append(dict(data=data.strip(),
								ora=ora.strip(),
								nome=nome.strip(),
								cognome=cognome.strip(),
								tipo=tipo,
								varco=varco,
								codice=codice))
					curr_rec = line			
	tmp_logs = sorted(tmp_logs, key=itemgetter('ora'))
	
	return tmp_logs

def carica_tele(filtri,lines):
	data_scelta_p = filtri[0]['data_scelta_p']
	tmp_logs = []		
	for line in lines:
	  	if line <> '':
        	# 27/07/2015;10:49:39.587;Ipem_1.Uscita_autobotti.Retro;AA30568;ITA;MOTRICE
			data,ora,telecamera,targa,paese,tipo = line[:-1].split(';') # line[:-1] per togliere il CR
			ora,null1 = ora.split('.')
			null2,verso,pos = telecamera.split('.') # verso= Uscita_autobotti,Ingresso_autobotti - pos= Retro,Avanti
			telecamera,null3 = verso.split('_')
			#telecamera = telecamera+'_'+pos
			data = datetime.strptime(data, "%d/%m/%Y")
			data = data.strftime('%d/%m/%y')
			tipo = tipo.replace('\r','')


			#if data.strip() == data_scelta_p and pos == 'Avanti':
			if data.strip() == data_scelta_p:
				diz_tmp = {'targa':'','tipo':'','data':'','ingresso':'','uscita':''}
				diz_tmp['targa'] = targa
				diz_tmp['tipo'] = tipo
				diz_tmp['data'] = data.strip()
				diz_tmp[telecamera.lower()] = ora.strip()     

				tmp_logs.append(diz_tmp)

	#logs = tools.filtra_targa(logs)
	tmp_logs = filtra_tele(tmp_logs)

	tmp_logs = sorted(tmp_logs, key=itemgetter('data','targa')) # sort dictionary by fields: data,targa,ora

	#print 'SONO IN CARICA TELE'
	#for tmp in tmp_logs:
	#	print tmp

	return tmp_logs
	

