create table korisnik(
	korisnik_id serial primary key not null,
	ime varchar(30) not null,
	prezime varchar(30) not null,
	datum_rodenja date not null,
	email varchar(40),
	broj_mobitela varchar(20) not null,
	datum_prijave timestamp not null
);

create table zupanija(
	zupanija_id serial primary key not null,
	naziv varchar(70) not null,
	broj_stanovnika int not null,
	povrsina decimal(8,2)
);

create table grad(
	grad_id serial primary key not null,
	naziv varchar(50) not null,
	postanski_broj int not null,
	zupanija int references zupanija(zupanija_id) not null
);

create table muzej(
	muzej_id serial primary key not null,
	naziv varchar(70) not null,
	opis text,
	adresa varchar (150) not null,
	radno_vrijeme varchar(200),
	telefon varchar(20),
	web varchar(150),
	grad int references grad(grad_id) not null
);

create table galerija(
	galerija_id serial primary key not null,
	naziv varchar(70) not null,
	adresa varchar (150) not null,
	radno_vrijeme varchar(200),
	telefon varchar(20),
	web varchar(150),
	grad int references grad(grad_id) not null
);

create table plaza(
	plaza_id serial primary key not null,
	naziv varchar(50) not null,
	lokacija varchar(150) not null,
	tip_plaze varchar(70),
	sadrzaji varchar(200),
	grad int references grad(grad_id) not null
);

create table znamenitost(
	znamenitost_id serial primary key not null,
	naziv varchar(50) not null,
	lokacija varchar(150) not null,
	opis text,
	radno_vrijeme varchar(200),
	grad int references grad(grad_id) not null
);

create table dogadaj(
	dogadaj_id serial primary key not null,
	naziv varchar(100) not null,
	opis text,
	lokacija varchar (150) not null,
	datum_pocetka timestamp not null,
	datum_zavrsetka timestamp not null,
	cijena_ulaznice decimal(8,2),
	web varchar(150),
	grad int references grad(grad_id) not null
);

create table restoran(
	restoran_id serial primary key not null,
	naziv varchar(50) not null,
	adresa varchar(150) not null,
	tip_kuhinje varchar(100),
	telefon varchar(20),
	email varchar(50),
	web varchar(150),
	cjenovni_rang text,
	grad int references grad(grad_id) not null
);

create table smjestaj(
	smjestaj_id serial primary key not null,
	naziv varchar(70) not null,
	opis text,
	adresa varchar(150) not null,
	tip varchar(50) not null,
	zvjezdice int not null check(zvjezdice between 1 and 5),
	cijena_nocenja decimal(8,2) not null,
	telefon varchar(20),
	web varchar(150),
	grad int references grad(grad_id) not null
);

create table status(
	status_id serial primary key not null,
	naziv varchar(30) not null
);

create table ulaznica (
    ulaznica_id serial primary key,
    korisnik int not null references korisnik(korisnik_id),
    dogadaj int references dogadaj(dogadaj_id),
    muzej int references muzej(muzej_id),
    galerija int references galerija(galerija_id),
    datum_kupnje timestamp not null,
    broj_ulaznica int not null,
    cijena_ukupno decimal(8,2) not null,
    status int references status(status_id) not null,

    check (
        (dogadaj is not null)::int +
        (muzej is not null)::int +
        (galerija is not null)::int = 1
    )
);

create table recenzija (
    recenzija_id serial primary key,
    korisnik int not null references korisnik(korisnik_id),
    restoran int references restoran(restoran_id),
    smjestaj int references smjestaj(smjestaj_id),
    muzej int references muzej(muzej_id),
    galerija int references galerija(galerija_id),
    dogadaj int references dogadaj(dogadaj_id),
    ocjena int not null check(ocjena between 1 and 5),
    komentar text,
    datum_recenzije timestamp not null,

    check (
        (restoran is not null)::int +
        (smjestaj is not null)::int +
        (muzej is not null)::int +
        (galerija is not null)::int +
        (dogadaj is not null)::int = 1
    )
);

create table rezervacija_smjestaja (
    rs_id serial primary key,
    korisnik int not null references korisnik(korisnik_id),
    smjestaj int not null references smjestaj(smjestaj_id),
    datum_rezervacije timestamp not null,
    datum_dolaska date not null,
    datum_odlaska date not null,
    broj_gostiju int not null,
    status int references status(status_id) not null
);

create table rezervacija_restorana (
    rr_id serial primary key,
    korisnik int not null references korisnik(korisnik_id),
    restoran int not null references restoran(restoran_id),
    datum_rezervacije timestamp not null,
    broj_osoba int not null,
    status int references status(status_id) not null
);

create table novost (
    novost_id serial primary key,
    naslov varchar(150) not null,
    sadrzaj text not null,
    datum_objave timestamp not null,
    grad int references grad(grad_id) not null
);