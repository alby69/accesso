drop table if exists utente;
create table utente (
	id integer primary key autoincrement,
	nome text not null,
	cognome text not null,
	badge integer
);
