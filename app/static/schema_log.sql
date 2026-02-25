drop table if exists log;
create table log (
	id integer primary key autoincrement,
	data text not null,
	ora text not null,
	badge text,
	verso text,
	causale text,
	sede text
);
