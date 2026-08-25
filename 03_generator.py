import os
import random
import re
import unicodedata
from datetime import datetime, date, timedelta
from faker import Faker

fake = Faker("hr_HR")
random.seed()

SQL_DIR = "sql"
os.makedirs(SQL_DIR, exist_ok=True)

# ---------------------------
# VELIČINE
# ---------------------------
BROJ_GRADOVA = 105

BROJ_KORISNIKA = 500_000

BROJ_RESTORANA = 12_000
BROJ_SMJESTAJA = 35_000
BROJ_MUZEJA = 1_000
BROJ_GALERIJA = 800
BROJ_PLAZA = 1_200
BROJ_ZNAMENITOSTI = 6_000
BROJ_DOGADAJA = 80_000
BROJ_NOVOSTI = 250_000

BROJ_ULAZNICA = 6_000_000
BROJ_REZ_SMJESTAJA = 3_500_000
BROJ_REZ_RESTORANA = 3_500_000
BROJ_RECENZIJA = 12_000_000

BATCH_SIZE = 5000

MIN_OPIS_SMJESTAJ = 2200
MIN_OPIS_MUZEJ = 1800
MIN_OPIS_ZNAMENITOST = 1800
MIN_OPIS_DOGADAJ = 2200
MIN_NOVOST = 6000
MIN_RECENZIJA = 2800


STATUS_NA_CEKANJU = 1
STATUS_POTVRDENA = 2
STATUS_OTKAZANA = 3
STATUS_ZAVRSENA = 4
STATUS_ISKORISTENA = 5


# ============================================================
# OPĆE POMOĆNE FUNKCIJE
# ============================================================

def sql_str(v):
    if v is None:
        return "NULL"
    return "'" + str(v).replace("'", "''") + "'"


def sql_decimal(v):
    return f"{float(v):.2f}"


def ascii_text(text):
    text = unicodedata.normalize("NFKD", str(text))
    return "".join(c for c in text if not unicodedata.combining(c))


def slug(text):
    s = ascii_text(text.lower())
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s or "objekt"


def telefon():
    prefiks = random.choice(["91", "92", "95", "97", "98", "99"])
    return f"+385 {prefiks} {random.randint(100,999)} {random.randint(1000,9999)}"


def web(naziv, i):
    return f"https://www.{slug(naziv)}-{i}.hr"[:150]


def email_objekta(naziv, i):
    domena = slug(naziv)[:24]
    return f"info.{i}@{domena}.hr"[:50]


def random_grad():
    # Veći turistički centri dobivaju malo veću vjerojatnost.
    popularni = [36, 37, 61, 66, 71, 73, 81, 82, 83, 85, 86, 87, 88, 91, 101]
    if random.random() < 0.42:
        return random.choice(popularni)
    return random.randint(1, BROJ_GRADOVA)


def random_obalni_grad():
    obalni = [
        36, 37, 38, 39, 40, 42, 44,
        61, 62, 63, 64, 65,
        71, 72, 73, 74, 75,
        81, 82, 83, 84, 85,
        86, 87, 88, 89, 90,
        91, 92, 93, 94, 95
    ]
    return random.choice(obalni)


def write_batches(path, table, columns, count, row_builder):
    with open(path, "w", encoding="utf-8") as f:
        for start in range(0, count, BATCH_SIZE):
            end = min(start + BATCH_SIZE, count)
            f.write(f"INSERT INTO {table} ({columns})\nVALUES\n")
            rows = [row_builder(i) for i in range(start, end)]
            f.write(",\n".join(rows))
            f.write(";\n\n")

            if end % 100000 == 0 or end == count:
                print(f"{table}: {end:,} / {count:,}")


def sastavi_dugi_tekst(grupe, min_znakova, uvod=None):
    """Sastavlja smislen tekst i sigurno završava bez beskonačne petlje."""
    dijelovi = []
    if uvod:
        dijelovi.append(uvod)

    # Svaki krug bira novu kombinaciju rečenica.
    krug = 0
    while len(" ".join(dijelovi)) < min_znakova:
        for grupa in grupe:
            dijelovi.append(random.choice(grupa))
        krug += 1

        # Dodatna raznolikost i zaštita od nenamjerne beskonačne petlje.
        dijelovi.append(
            f"Detalji zapisa razlikuju se ovisno o terminu, sezoni i potrebama posjetitelja; "
            f"ova procjena odnosi se na kombinaciju sadržaja broj {random.randint(100000, 999999)}."
        )
        if krug > 50:
            break

    return " ".join(dijelovi)


# ============================================================
# NAZIVI I TEKSTUALNI PREDLOŠCI
# ============================================================

MOTIVI = [
    "Adria", "Aurora", "Bonaca", "Lavanda", "Maslina", "Riva", "Lanterna",
    "Panorama", "Libertas", "Mare", "Horizont", "Jadran", "Biser", "Feral",
    "Pinija", "Miramar", "Dalmacija", "Istra", "Kvarner", "Velebit",
    "Zagorje", "Slavonija", "Podravina", "Baranja", "Zeleni vrt", "Sunčani kutak"
]

TIPOVI_SMJESTAJA = [
    "hotel", "apartman", "vila", "pansion", "hostel",
    "boutique hotel", "studio apartman", "kuća za odmor", "kamp"
]

TIPOVI_KUHINJE = [
    "Hrvatska", "Mediteranska", "Dalmatinska", "Riblja", "Talijanska",
    "Slavonska", "Istarska", "Vegetarijanska", "Međunarodna", "Roštilj"
]

RANGOVI = [
    "Povoljni (10 € - 20 €)",
    "Srednji (20 € - 40 €)",
    "Visoki (40 € - 70 €)",
    "Luksuzni (70 €+)"
]

TIPOVI_PLAZA = ["šljunčana", "pješčana", "stjenovita", "betonska", "mješovita"]

SADRZAJI_PLAZA = [
    "tuševi, kabine za presvlačenje, kafić i parking",
    "ležaljke, suncobrani, beach bar i sanitarni čvor",
    "sportski sadržaji, dječje igralište, tuševi i ugostiteljska ponuda",
    "prirodni hlad, pristup moru, šetnica i obližnji restoran",
    "parking, spasilačka služba, ležaljke i sadržaji za obitelji"
]


SMJESTAJ_GRUPE = [
    [
        "Objekt je smješten na lokaciji koja omogućuje jednostavan pristup gradskim sadržajima, trgovinama, restoranima i važnijim prometnim pravcima.",
        "Položaj objekta dobar je za goste koji žele kombinirati razgledavanje, odmor i korištenje lokalnih sadržaja bez dugih svakodnevnih putovanja.",
        "Lokacija omogućuje fleksibilno planiranje boravka, od ranih jutarnjih obilazaka do večernjih izlazaka i posjeta kulturnim događanjima."
    ],
    [
        "Smještajne jedinice uređene su funkcionalno, s naglaskom na čistoću, udobnost i dovoljno prostora za osobne stvari.",
        "Interijer je praktičan i pregledan, a posebna pažnja posvećena je kvaliteti kreveta, rasvjeti, održavanju i osjećaju privatnosti.",
        "Prostor je prilagođen kraćim i duljim boravcima te gostima različitih dobnih skupina i navika putovanja."
    ],
    [
        "Gosti mogu računati na osnovne informacije o lokalnim sadržajima, mogućnost jednostavne komunikacije s domaćinom ili recepcijom te jasna pravila boravka.",
        "Usluga je organizirana tako da gostu olakša dolazak, prijavu, boravak i odlazak, uz dostupne informacije o prijevozu i okolnim sadržajima.",
        "Posebno se cijene urednost zajedničkih prostora, dostupnost osoblja i pravodobne informacije prije dolaska."
    ],
    [
        "Okolica nudi različite mogućnosti za šetnju, gastronomiju, kulturne sadržaje i izlete, pa objekt može poslužiti kao dobra polazišna točka za upoznavanje destinacije.",
        "U neposrednoj ili široj okolici moguće je pronaći sadržaje za obitelji, parove, individualne putnike i goste koji dolaze poslovno.",
        "Boravak se lako može kombinirati s posjetima znamenitostima, muzejima, događanjima i lokalnim restoranima."
    ]
]

MUZEJ_GRUPE = [
    [
        "Muzejski postav predstavlja povijest, kulturu i svakodnevni život lokalne zajednice kroz različita razdoblja.",
        "Zbirke obuhvaćaju predmete, dokumente, fotografije i interpretacijske sadržaje koji posjetiteljima približavaju razvoj mjesta i okolice.",
        "Stalni postav nadopunjuje se povremenim izložbama koje obrađuju specifične teme iz kulturne i društvene baštine."
    ],
    [
        "Posebna pažnja posvećena je razumljivom predstavljanju sadržaja, jasnim opisima izložaka i povezivanju predmeta s njihovim povijesnim kontekstom.",
        "Prostor je organiziran tako da posjetitelj može obilaziti izložbu vlastitim tempom i zadržati se uz dijelove koji ga posebno zanimaju.",
        "Interpretacija je prilagođena različitim skupinama posjetitelja, uključujući škole, obitelji, turiste i zainteresirane pojedince."
    ],
    [
        "Muzej povremeno organizira stručna vodstva, edukativne radionice, predavanja i tematske programe.",
        "Edukativni sadržaji omogućuju aktivnije upoznavanje baštine i dodatno objašnjavaju predmete koji se nalaze u zbirci.",
        "Program se tijekom godine može mijenjati ovisno o sezoni, gostujućim izložbama i suradnji s drugim ustanovama."
    ]
]

ZNAMENITOST_GRUPE = [
    [
        "Lokacija ima prepoznatljivu povijesnu, kulturnu ili krajobraznu vrijednost i često se nalazi na turističkim rutama grada.",
        "Znamenitost je dio lokalnog identiteta te privlači posjetitelje koji žele bolje razumjeti razvoj, tradiciju i izgled destinacije.",
        "Prostor je zanimljiv za samostalne obilaske, vođene ture i kraće posjete tijekom istraživanja grada."
    ],
    [
        "Posjetitelji ovdje mogu povezati informacije o lokalnoj povijesti s neposrednim doživljajem prostora i arhitekture.",
        "Posebnost lokacije proizlazi iz njezina položaja, sačuvanih elemenata i uloge koju je imala u životu lokalne zajednice.",
        "Mjesto pruža dobar kontekst za upoznavanje drugih obližnjih kulturnih i turističkih sadržaja."
    ]
]

DOGADAJ_GRUPE = [
    [
        "Program okuplja domaće i strane posjetitelje te kombinira kulturne, glazbene, gastronomske i zabavne sadržaje.",
        "Manifestacija je osmišljena za različite dobne skupine, a pojedini dijelovi programa održavaju se tijekom dana i večeri.",
        "Organizatori nastoje povezati lokalnu tradiciju, suvremene sadržaje i kvalitetno iskustvo posjetitelja."
    ],
    [
        "Program uključuje više aktivnosti i termina, što posjetiteljima omogućuje da odaberu sadržaje prema svojim interesima.",
        "Dio događanja može biti namijenjen obiteljima i djeci, dok su drugi sadržaji usmjereni na glazbu, umjetnost, gastronomiju ili lokalne običaje.",
        "Raspored se prilagođava lokaciji, očekivanom broju gostiju i vremenskim uvjetima."
    ],
    [
        "Događaj pridonosi turističkoj ponudi i potiče posjetitelje da se dulje zadrže u destinaciji.",
        "Uz glavni program često se uključuju lokalni ugostitelji, kulturne ustanove, udruge i drugi pružatelji usluga.",
        "Takva suradnja omogućuje raznovrsniji sadržaj i bolje predstavljanje lokalne zajednice."
    ]
]

NOVOST_GRUPE = [
    [
        "Turistička ponuda dodatno se razvija kroz nove programe, aktivnosti i poboljšanja sadržaja namijenjenih posjetiteljima.",
        "Lokalni dionici nastavljaju suradnju na razvoju sadržaja koji mogu unaprijediti iskustvo gostiju tijekom cijele godine.",
        "Posebna pažnja usmjerena je na kvalitetu informiranja, dostupnost sadržaja i povezivanje različitih dijelova turističke ponude."
    ],
    [
        "Planirane aktivnosti obuhvaćaju kulturne programe, događanja, gastronomiju, boravak na otvorenom i predstavljanje lokalne baštine.",
        "Programi su namijenjeni različitim skupinama gostiju, od obitelji i individualnih putnika do organiziranih grupa.",
        "Dio sadržaja provodi se sezonski, dok su druge aktivnosti dostupne tijekom većeg dijela godine."
    ],
    [
        "Očekuje se da će nove aktivnosti pridonijeti duljem zadržavanju posjetitelja i boljoj raspodjeli turističkog prometa.",
        "Razvoj ponude uključuje suradnju lokalnih ustanova, ugostitelja, iznajmljivača, organizatora događanja i drugih partnera.",
        "Naglasak ostaje na kvalitetnom iskustvu posjetitelja i održivom korištenju lokalnih resursa."
    ],
    [
        "Informacije o terminima, mogućim izmjenama i dodatnim sadržajima objavljuju se putem službenih komunikacijskih kanala.",
        "Posjetiteljima se preporučuje pravodobno provjeriti detalje programa i uvjete sudjelovanja, posebno tijekom razdoblja povećane potražnje.",
        "Dodatne informacije dostupne su putem turističkih informativnih točaka i digitalnih kanala."
    ]
]


# ============================================================
# RECENZIJE - TEMATSKI I DUGI TEKSTOVI
# ============================================================

RECENZIJE = {
    "restoran": {
        1: [
            "Hrana nije ostavila dobar dojam, a kvaliteta pripreme bila je ispod očekivanja.",
            "Vrijeme čekanja bilo je predugo, a usluga nedovoljno organizirana.",
            "Odnos cijene i kvalitete nije bio zadovoljavajući."
        ],
        2: [
            "Iskustvo u restoranu bilo je slabije od očekivanog.",
            "Dio hrane bio je korektan, ali ukupni dojam nije opravdao cijenu.",
            "Usluga i organizacija imaju dosta prostora za poboljšanje."
        ],
        3: [
            "Hrana i usluga bile su korektne, ali bez posebno upečatljivih elemenata.",
            "Ambijent je ugodan, iako postoje detalji koji bi mogli biti bolje organizirani.",
            "Ukupan dojam je prosječan i primjeren očekivanjima."
        ],
        4: [
            "Hrana je bila vrlo dobra, uredno poslužena i kvalitetno pripremljena.",
            "Osoblje je bilo ljubazno, a vrijeme čekanja prihvatljivo.",
            "Ambijent je ugodan i restoran ostavlja vrlo dobar ukupni dojam."
        ],
        5: [
            "Hrana je bila izvrsna, svježa i pažljivo pripremljena.",
            "Usluga je bila brza, profesionalna i vrlo ugodna.",
            "Ambijent, kvaliteta ponude i odnos prema gostima ostavili su odličan dojam."
        ]
    },
    "smjestaj": {
        1: [
            "Čistoća i održavanje prostora nisu bili na zadovoljavajućoj razini.",
            "Smještaj nije odgovarao očekivanjima i opisanoj razini usluge.",
            "Ukupan boravak bio je neugodan i zahtijevao bi značajna poboljšanja."
        ],
        2: [
            "Smještaj ima nekoliko dobrih strana, ali nedostaci su značajno utjecali na boravak.",
            "Udobnost i održavanje mogli bi biti bolji.",
            "Odnos cijene i ponuđene kvalitete nije potpuno opravdan."
        ],
        3: [
            "Smještaj je bio uredan i funkcionalan, ali bez posebnih pogodnosti.",
            "Boravak je protekao korektno i osnovne potrebe bile su zadovoljene.",
            "Lokacija i opći uvjeti odgovaraju prosječnoj ocjeni."
        ],
        4: [
            "Smještaj je bio čist, ugodan i dobro organiziran.",
            "Lokacija je praktična, a komunikacija jednostavna.",
            "Boravak je ostavio vrlo pozitivan dojam."
        ],
        5: [
            "Smještaj je bio izuzetno čist, udoban i vrlo dobro održavan.",
            "Sve informacije bile su jasne, a usluga kvalitetna i pouzdana.",
            "Boravak je u potpunosti ispunio očekivanja i ostavio odličan dojam."
        ]
    },
    "muzej": {
        1: [
            "Postav nije bio dovoljno zanimljiv ni jasno interpretiran.",
            "Informacije su bile oskudne i obilazak nije opravdao očekivanja.",
            "Organizacija sadržaja zahtijeva značajna poboljšanja."
        ],
        2: [
            "Muzej ima potencijala, ali postav djeluje nedovoljno razrađeno.",
            "Dio sadržaja je zanimljiv, no nedostaje jasniji kontekst.",
            "Ukupni dojam ostao je ispod očekivanja."
        ],
        3: [
            "Postav je korektan i sadrži nekoliko zanimljivih dijelova.",
            "Informacije su uglavnom razumljive, iako bi interpretacija mogla biti bogatija.",
            "Posjet je bio ugodan, ali bez posebno snažnog dojma."
        ],
        4: [
            "Postav je vrlo zanimljiv i dobro organiziran.",
            "Informacije su pregledne i pomažu razumjeti lokalnu povijest.",
            "Muzej vrijedi posjetiti tijekom boravka u gradu."
        ],
        5: [
            "Postav je izuzetno kvalitetan, zanimljiv i vrlo dobro interpretiran.",
            "Izloženi predmeti i popratne informacije stvaraju cjelovito iskustvo.",
            "Posjet je bio poučan, ugodan i vrijedan preporuke."
        ]
    },
    "galerija": {
        1: [
            "Izložba nije ostavila pozitivan dojam i sadržaj je djelovao slabo organizirano.",
            "Prostor i interpretacija radova nisu odgovarali očekivanjima.",
            "Ukupno iskustvo nije bilo zadovoljavajuće."
        ],
        2: [
            "Galerija ima zanimljivih elemenata, ali izložba nije dovoljno raznolika.",
            "Postav bi mogao biti jasnije organiziran.",
            "Dojam je ostao ispod očekivanja."
        ],
        3: [
            "Izložba je korektna i prostor je uredan.",
            "Nekoliko radova posebno se ističe, dok je ostatak sadržaja prosječnog dojma.",
            "Vrijedi kraćeg posjeta."
        ],
        4: [
            "Izložba je zanimljiva i prostor je vrlo ugodno uređen.",
            "Postav omogućuje kvalitetno razgledavanje radova.",
            "Galerija je dobar dio kulturne ponude grada."
        ],
        5: [
            "Izloženi radovi ostavili su snažan i vrlo pozitivan dojam.",
            "Galerija je izvrsno uređena, a postav kvalitetno osmišljen.",
            "Kulturno iskustvo bilo je iznimno ugodno i vrijedno preporuke."
        ]
    },
    "dogadaj": {
        1: [
            "Organizacija događaja bila je slaba i program nije ispunio očekivanja.",
            "Bilo je previše čekanja i nedovoljno jasnih informacija.",
            "Ukupan dojam događaja bio je razočaravajući."
        ],
        2: [
            "Program je imao nekoliko dobrih dijelova, ali organizacija je bila nedosljedna.",
            "Sadržaj nije u potpunosti opravdao očekivanja.",
            "Događaj bi uz bolju organizaciju mogao biti znatno kvalitetniji."
        ],
        3: [
            "Program je bio korektan i atmosfera uglavnom ugodna.",
            "Organizacija je funkcionirala bez većih problema, iako ima prostora za poboljšanje.",
            "Ukupan dojam je prosječan."
        ],
        4: [
            "Događaj je bio vrlo dobro organiziran i program zanimljiv.",
            "Atmosfera je bila ugodna, a informacije dovoljno jasne.",
            "Iskustvo je bilo vrlo pozitivno."
        ],
        5: [
            "Događaj je bio izvrsno organiziran od početka do kraja.",
            "Program je bio raznolik, atmosfera odlična i cijelo iskustvo vrlo ugodno.",
            "Manifestacija zaslužuje preporuku i ponovni posjet."
        ]
    }
}

DODATCI_RECENZIJA = [
    "Posebno je korisno što su informacije bile dostupne prije dolaska, pa je planiranje posjeta bilo jednostavno.",
    "Lokacija je bila lako dostupna i nije bilo većih poteškoća s pronalaskom ulaza ili glavnih sadržaja.",
    "Tijekom posjeta bilo je dovoljno vremena za razgledavanje i korištenje dostupnih sadržaja bez nepotrebne žurbe.",
    "Osoblje je na pitanja odgovaralo jasno i pristojno, što je dodatno utjecalo na ukupni dojam.",
    "Cijena je promatrana u odnosu na trajanje posjeta, kvalitetu sadržaja i ukupnu razinu usluge.",
    "Urednost prostora i način organizacije bili su važan dio ukupnog iskustva.",
    "Posjet je realiziran tijekom razdoblja povećane turističke aktivnosti, ali organizacija je uglavnom funkcionirala dobro.",
    "Dostupnost okolnih sadržaja olakšala je kombiniranje ovog posjeta s drugim aktivnostima tijekom dana.",
    "Ukupan dojam temelji se na kvaliteti sadržaja, usluzi, organizaciji, lokaciji i odnosu cijene i dobivenog iskustva.",
    "Iskustvo se može razlikovati ovisno o terminu posjeta, broju gostiju, sezoni i konkretnom programu toga dana."
]


def generiraj_recenziju(tip, ocjena):
    uvod = random.choice(RECENZIJE[tip][ocjena])
    dijelovi = [uvod]

    # Komentar ostaje tematski i ima dovoljno varijacija da backup
    # ne bude ekstremno kompresibilan.
    while len(" ".join(dijelovi)) < MIN_RECENZIJA:
        dijelovi.extend(random.sample(DODATCI_RECENZIJA, k=random.randint(4, 7)))
        dijelovi.append(random.choice(RECENZIJE[tip][ocjena]))
        dijelovi.append(
            f"Posjet je evidentiran kao iskustvo serije {random.randint(10000000, 99999999)}, "
            f"a procjena pojedinih elemenata kretala se između {random.randint(1,5)} i {random.randint(6,10)} od 10."
        )

    return " ".join(dijelovi)


# ============================================================
# GENERATORI OSNOVNIH TABLICA
# ============================================================

def generiraj_korisnike():
    def row(i):
        ime = fake.first_name()[:30]
        prezime = fake.last_name()[:30]
        datum_rodenja = fake.date_between(start_date="-80y", end_date="-16y")
        datum_prijave = fake.date_time_between(start_date="-7y", end_date="now")
        mail = ascii_text(f"{ime.lower()}.{prezime.lower()}.{i+1}@gmail.com")[:40]

        return (
            f"({sql_str(ime)}, {sql_str(prezime)}, {sql_str(datum_rodenja)}, "
            f"{sql_str(mail)}, {sql_str(telefon())}, {sql_str(datum_prijave)})"
        )

    write_batches(
        f"{SQL_DIR}/01_korisnici.sql",
        "korisnik",
        "ime, prezime, datum_rodenja, email, broj_mobitela, datum_prijave",
        BROJ_KORISNIKA,
        row
    )


def generiraj_restorane():
    vrste = ["Restoran", "Konoba", "Bistro", "Taverna", "Pizzeria", "Grill", "Trattoria"]

    def row(i):
        vrsta = random.choice(vrste)
        naziv = f"{vrsta} {random.choice(MOTIVI)} {i+1}"[:50]
        return (
            f"({sql_str(naziv)}, {sql_str(fake.street_address()[:150])}, "
            f"{sql_str(random.choice(TIPOVI_KUHINJE))}, {sql_str(telefon())}, "
            f"{sql_str(email_objekta(naziv, i+1))}, {sql_str(web(naziv, i+1))}, "
            f"{sql_str(random.choice(RANGOVI))}, {random_grad()})"
        )

    write_batches(
        f"{SQL_DIR}/02_restorani.sql",
        "restoran",
        "naziv, adresa, tip_kuhinje, telefon, email, web, cjenovni_rang, grad",
        BROJ_RESTORANA,
        row
    )


def generiraj_smjestaj():
    def row(i):
        tip = random.choice(TIPOVI_SMJESTAJA)
        naziv = f"{tip.title()} {random.choice(MOTIVI)} {i+1}"[:70]

        opis = sastavi_dugi_tekst(
            SMJESTAJ_GRUPE,
            MIN_OPIS_SMJESTAJ,
            f"{naziv} je {tip} namijenjen gostima koji žele udoban i praktičan boravak."
        )

        if tip in ["hotel", "boutique hotel", "vila"]:
            zv = random.choices([3, 4, 5], weights=[25, 50, 25])[0]
        elif tip in ["hostel", "kamp"]:
            zv = random.choices([1, 2, 3, 4], weights=[20, 35, 35, 10])[0]
        else:
            zv = random.choices([2, 3, 4, 5], weights=[15, 45, 30, 10])[0]

        baze = {
            "hostel": 25, "kamp": 30, "pansion": 45, "studio apartman": 55,
            "apartman": 65, "kuća za odmor": 90, "hotel": 95,
            "boutique hotel": 120, "vila": 160
        }
        cijena = baze.get(tip, 70) + zv * random.randint(15, 45)
        cijena *= random.uniform(0.85, 1.35)

        return (
            f"({sql_str(naziv)}, {sql_str(opis)}, {sql_str(fake.street_address()[:150])}, "
            f"{sql_str(tip)}, {zv}, {sql_decimal(cijena)}, {sql_str(telefon())}, "
            f"{sql_str(web(naziv, i+1))}, {random_grad()})"
        )

    write_batches(
        f"{SQL_DIR}/03_smjestaj.sql",
        "smjestaj",
        "naziv, opis, adresa, tip, zvjezdice, cijena_nocenja, telefon, web, grad",
        BROJ_SMJESTAJA,
        row
    )


def generiraj_muzeje():
    vrste = ["Gradski muzej", "Zavičajni muzej", "Muzej baštine", "Muzej povijesti", "Pomorski muzej"]

    def row(i):
        naziv = f"{random.choice(vrste)} {random.choice(MOTIVI)} {i+1}"[:70]
        opis = sastavi_dugi_tekst(MUZEJ_GRUPE, MIN_OPIS_MUZEJ, f"{naziv} predstavlja važan dio kulturne ponude.")
        rv = random.choice([
            "Uto-Ned 10:00-18:00, ponedjeljkom zatvoreno",
            "Pon-Pet 09:00-17:00, Sub 10:00-14:00",
            "Pon-Ned 09:00-20:00",
            "Uto-Pet 09:00-17:00, Sub-Ned 10:00-16:00"
        ])
        return (
            f"({sql_str(naziv)}, {sql_str(opis)}, {sql_str(fake.street_address()[:150])}, "
            f"{sql_str(rv)}, {sql_str(telefon())}, {sql_str(web(naziv, i+1))}, {random_grad()})"
        )

    write_batches(
        f"{SQL_DIR}/04_muzeji.sql",
        "muzej",
        "naziv, opis, adresa, radno_vrijeme, telefon, web, grad",
        BROJ_MUZEJA,
        row
    )


def generiraj_galerije():
    vrste = ["Galerija", "Likovni salon", "Umjetnički paviljon", "Galerija suvremene umjetnosti"]

    def row(i):
        naziv = f"{random.choice(vrste)} {random.choice(MOTIVI)} {i+1}"[:70]
        rv = random.choice([
            "Uto-Ned 10:00-18:00, ponedjeljkom zatvoreno",
            "Pon-Pet 09:00-17:00, Sub 10:00-14:00",
            "Pon-Ned 10:00-20:00",
            "Sri-Ned 11:00-19:00"
        ])
        return (
            f"({sql_str(naziv)}, {sql_str(fake.street_address()[:150])}, {sql_str(rv)}, "
            f"{sql_str(telefon())}, {sql_str(web(naziv, i+1))}, {random_grad()})"
        )

    write_batches(
        f"{SQL_DIR}/05_galerije.sql",
        "galerija",
        "naziv, adresa, radno_vrijeme, telefon, web, grad",
        BROJ_GALERIJA,
        row
    )


def generiraj_plaze():
    def row(i):
        naziv = f"Plaža {random.choice(MOTIVI)} {i+1}"[:50]
        lokacija = f"{random.choice(['Uvala', 'Obala', 'Šetnica', 'Kupalište', 'Punta'])} {fake.street_name()}"[:150]
        return (
            f"({sql_str(naziv)}, {sql_str(lokacija)}, {sql_str(random.choice(TIPOVI_PLAZA))}, "
            f"{sql_str(random.choice(SADRZAJI_PLAZA)[:200])}, {random_obalni_grad()})"
        )

    write_batches(
        f"{SQL_DIR}/06_plaze.sql",
        "plaza",
        "naziv, lokacija, tip_plaze, sadrzaji, grad",
        BROJ_PLAZA,
        row
    )


def generiraj_znamenitosti():
    vrste = ["Stari grad", "Tvrđava", "Crkva", "Vidikovac", "Kaštel", "Povijesna jezgra"]

    def row(i):
        naziv = f"{random.choice(vrste)} {random.choice(MOTIVI)} {i+1}"[:50]
        opis = sastavi_dugi_tekst(
            ZNAMENITOST_GRUPE,
            MIN_OPIS_ZNAMENITOST,
            f"{naziv} jedna je od prepoznatljivih turističkih lokacija."
        )
        lokacija = f"{random.choice(['Trg', 'Ulica', 'Šetnica', 'Stara jezgra', 'Predio'])} {fake.street_name()}"[:150]
        rv = random.choice([
            "Otvoreno cijeli dan",
            "Pon-Ned 08:00-22:00",
            "Pon-Ned 09:00-20:00",
            "Dostupno za razgledavanje tijekom dana"
        ])
        return f"({sql_str(naziv)}, {sql_str(lokacija)}, {sql_str(opis)}, {sql_str(rv)}, {random_grad()})"

    write_batches(
        f"{SQL_DIR}/07_znamenitosti.sql",
        "znamenitost",
        "naziv, lokacija, opis, radno_vrijeme, grad",
        BROJ_ZNAMENITOSTI,
        row
    )


def generiraj_dogadaje():
    vrste = [
        "Ljetni festival", "Festival vina", "Koncert na otvorenom",
        "Sajam tradicije", "Kulturna večer", "Glazbeni festival",
        "Gastronomski vikend", "Adventski program"
    ]

    def row(i):
        naziv = f"{random.choice(vrste)} {random.choice(MOTIVI)} {i+1}"[:100]
        opis = sastavi_dugi_tekst(
            DOGADAJ_GRUPE,
            MIN_OPIS_DOGADAJ,
            f"{naziv} dio je turističkog i kulturnog programa destinacije."
        )
        pocetak = datetime.now() + timedelta(days=random.randint(-2200, 730))
        pocetak = pocetak.replace(
            hour=random.randint(9, 21),
            minute=random.choice([0, 15, 30, 45]),
            second=0,
            microsecond=0
        )
        zavrsetak = pocetak + timedelta(hours=random.choice([2,3,4,5,6,8,12,24,48,72]))
        cijena = 0 if random.random() < 0.18 else random.randint(5, 80)
        lokacija = f"{random.choice(['Trg', 'Dvorana', 'Park', 'Riva', 'Centar', 'Kulturni dom'])} {fake.street_name()}"[:150]

        return (
            f"({sql_str(naziv)}, {sql_str(opis)}, {sql_str(lokacija)}, "
            f"{sql_str(pocetak)}, {sql_str(zavrsetak)}, {sql_decimal(cijena)}, "
            f"{sql_str(web(naziv, i+1))}, {random_grad()})"
        )

    write_batches(
        f"{SQL_DIR}/08_dogadaji.sql",
        "dogadaj",
        "naziv, opis, lokacija, datum_pocetka, datum_zavrsetka, cijena_ulaznice, web, grad",
        BROJ_DOGADAJA,
        row
    )


def generiraj_novosti():
    naslovi = [
        "Nova turistička ponuda",
        "Najavljen kulturni program",
        "Uređenje javnih sadržaja",
        "Povećan interes posjetitelja",
        "Novi sadržaji za turističku sezonu",
        "Predstavljen program događanja",
        "Unaprjeđenje turističke infrastrukture"
    ]

    def row(i):
        naslov = f"{random.choice(naslovi)} - izdanje {i+1}"[:150]
        sadrzaj = sastavi_dugi_tekst(
            NOVOST_GRUPE,
            MIN_NOVOST,
            f"{naslov}. Objavljene su nove informacije vezane uz turističku ponudu i aktivnosti destinacije."
        )
        datum = datetime.now() - timedelta(days=random.randint(0, 2500))
        datum = datum.replace(
            hour=random.randint(7, 21),
            minute=random.choice([0, 15, 30, 45]),
            second=0,
            microsecond=0
        )
        return f"({sql_str(naslov)}, {sql_str(sadrzaj)}, {sql_str(datum)}, {random_grad()})"

    write_batches(
        f"{SQL_DIR}/09_novosti.sql",
        "novost",
        "naslov, sadrzaj, datum_objave, grad",
        BROJ_NOVOSTI,
        row
    )


# ============================================================
# AKTIVNOSTI KORISNIKA
# ============================================================

def generiraj_ulaznice():
    def row(_):
        tip = random.choices(["dogadaj", "muzej", "galerija"], weights=[55,30,15])[0]
        dogadaj = "NULL"
        muzej = "NULL"
        galerija = "NULL"

        if tip == "dogadaj":
            dogadaj = str(random.randint(1, BROJ_DOGADAJA))
            jed = random.randint(5, 80)
        elif tip == "muzej":
            muzej = str(random.randint(1, BROJ_MUZEJA))
            jed = random.randint(4, 18)
        else:
            galerija = str(random.randint(1, BROJ_GALERIJA))
            jed = random.randint(3, 14)

        datum = datetime.now() - timedelta(days=random.randint(0, 2200))
        datum = datum.replace(
            hour=random.randint(8,22),
            minute=random.choice([0,15,30,45]),
            second=0,
            microsecond=0
        )

        broj = random.choices([1,2,3,4,5,6], weights=[20,45,12,17,3,3])[0]

        if random.random() < 0.04:
            status = STATUS_OTKAZANA
        elif datum < datetime.now() - timedelta(days=14):
            status = STATUS_ISKORISTENA
        else:
            status = random.choices(
                [STATUS_POTVRDENA, STATUS_NA_CEKANJU],
                weights=[90,10]
            )[0]

        return (
            f"({random.randint(1,BROJ_KORISNIKA)}, {dogadaj}, {muzej}, {galerija}, "
            f"{sql_str(datum)}, {broj}, {sql_decimal(jed*broj)}, {status})"
        )

    write_batches(
        f"{SQL_DIR}/10_ulaznice.sql",
        "ulaznica",
        "korisnik, dogadaj, muzej, galerija, datum_kupnje, broj_ulaznica, cijena_ukupno, status",
        BROJ_ULAZNICA,
        row
    )


def generiraj_rez_smjestaja():
    def row(_):
        danas = date.today()
        dolazak = danas + timedelta(days=random.randint(-1100,365))
        nocenja = random.choices(
            [1,2,3,4,5,6,7,10,14,21],
            weights=[8,15,20,18,12,8,10,4,3,2]
        )[0]
        odlazak = dolazak + timedelta(days=nocenja)

        prije = random.choices(
            [3,7,14,30,60,90,120,180],
            weights=[8,15,20,25,15,10,5,2]
        )[0]
        dr = datetime.combine(dolazak - timedelta(days=prije), datetime.min.time())
        dr = dr.replace(
            hour=random.randint(8,22),
            minute=random.choice([0,15,30,45])
        )

        if random.random() < 0.06:
            status = STATUS_OTKAZANA
        elif odlazak < danas:
            status = STATUS_ZAVRSENA
        elif dolazak <= danas <= odlazak:
            status = STATUS_POTVRDENA
        else:
            status = random.choices(
                [STATUS_POTVRDENA, STATUS_NA_CEKANJU, STATUS_OTKAZANA],
                weights=[80,15,5]
            )[0]

        gosti = random.choices([1,2,3,4,5,6], weights=[15,40,15,20,6,4])[0]

        return (
            f"({random.randint(1,BROJ_KORISNIKA)}, {random.randint(1,BROJ_SMJESTAJA)}, "
            f"{sql_str(dr)}, {sql_str(dolazak)}, {sql_str(odlazak)}, {gosti}, {status})"
        )

    write_batches(
        f"{SQL_DIR}/11_rezervacije_smjestaja.sql",
        "rezervacija_smjestaja",
        "korisnik, smjestaj, datum_rezervacije, datum_dolaska, datum_odlaska, broj_gostiju, status",
        BROJ_REZ_SMJESTAJA,
        row
    )


def generiraj_rez_restorana():
    def row(_):
        datum = datetime.now() + timedelta(days=random.randint(-900,120))
        datum = datum.replace(
            hour=random.randint(11,22),
            minute=random.choice([0,15,30,45]),
            second=0,
            microsecond=0
        )

        sada = datetime.now()
        if datum < sada:
            status = random.choices(
                [STATUS_ZAVRSENA, STATUS_OTKAZANA],
                weights=[94,6]
            )[0]
        elif datum.date() == sada.date():
            status = random.choices(
                [STATUS_POTVRDENA, STATUS_NA_CEKANJU, STATUS_OTKAZANA],
                weights=[85,10,5]
            )[0]
        else:
            status = random.choices(
                [STATUS_POTVRDENA, STATUS_NA_CEKANJU, STATUS_OTKAZANA],
                weights=[75,20,5]
            )[0]

        osobe = random.choices(
            [1,2,3,4,5,6,8,10,12],
            weights=[8,35,12,25,6,7,4,2,1]
        )[0]

        return (
            f"({random.randint(1,BROJ_KORISNIKA)}, {random.randint(1,BROJ_RESTORANA)}, "
            f"{sql_str(datum)}, {osobe}, {status})"
        )

    write_batches(
        f"{SQL_DIR}/12_rezervacije_restorana.sql",
        "rezervacija_restorana",
        "korisnik, restoran, datum_rezervacije, broj_osoba, status",
        BROJ_REZ_RESTORANA,
        row
    )


def generiraj_recenzije():
    tipovi = ["restoran", "smjestaj", "muzej", "galerija", "dogadaj"]
    tezine = [30, 35, 10, 5, 20]

    def row(_):
        tip = random.choices(tipovi, weights=tezine)[0]
        restoran = "NULL"
        smjestaj = "NULL"
        muzej = "NULL"
        galerija = "NULL"
        dogadaj = "NULL"

        if tip == "restoran":
            restoran = str(random.randint(1, BROJ_RESTORANA))
        elif tip == "smjestaj":
            smjestaj = str(random.randint(1, BROJ_SMJESTAJA))
        elif tip == "muzej":
            muzej = str(random.randint(1, BROJ_MUZEJA))
        elif tip == "galerija":
            galerija = str(random.randint(1, BROJ_GALERIJA))
        else:
            dogadaj = str(random.randint(1, BROJ_DOGADAJA))

        ocjena = random.choices([1,2,3,4,5], weights=[4,8,18,38,32])[0]
        komentar = generiraj_recenziju(tip, ocjena)

        datum = datetime.now() - timedelta(days=random.randint(0,1800))
        datum = datum.replace(
            hour=random.randint(8,23),
            minute=random.choice([0,10,15,20,30,45,50]),
            second=0,
            microsecond=0
        )

        return (
            f"({random.randint(1,BROJ_KORISNIKA)}, {restoran}, {smjestaj}, {muzej}, "
            f"{galerija}, {dogadaj}, {ocjena}, {sql_str(komentar)}, {sql_str(datum)})"
        )

    write_batches(
        f"{SQL_DIR}/13_recenzije.sql",
        "recenzija",
        "korisnik, restoran, smjestaj, muzej, galerija, dogadaj, ocjena, komentar, datum_recenzije",
        BROJ_RECENZIJA,
        row
    )


# ============================================================
# MAIN
# ============================================================

def main():
    print("=" * 70)
    print("FINALNI GENERATOR TURISTIČKE BAZE")
    print("=" * 70)
    print("SQL datoteke spremaju se u mapu:", SQL_DIR)
    print("Generator može proizvesti desetke GB SQL podataka.")
    print()

    koraci = [
        ("korisnici", generiraj_korisnike),
        ("restorani", generiraj_restorane),
        ("smještaj", generiraj_smjestaj),
        ("muzeji", generiraj_muzeje),
        ("galerije", generiraj_galerije),
        ("plaže", generiraj_plaze),
        ("znamenitosti", generiraj_znamenitosti),
        ("događaji", generiraj_dogadaje),
        ("novosti", generiraj_novosti),
        ("ulaznice", generiraj_ulaznice),
        ("rezervacije smještaja", generiraj_rez_smjestaja),
        ("rezervacije restorana", generiraj_rez_restorana),
        ("recenzije", generiraj_recenzije),
    ]

    for naziv, funkcija in koraci:
        print(f"\n--- Generiram: {naziv} ---")
        funkcija()

    print("\n" + "=" * 70)
    print("GOTOVO.")
    print("Pokreni SQL datoteke redom od 01 do 13.")
    print("=" * 70)


if __name__ == "__main__":
    main()
