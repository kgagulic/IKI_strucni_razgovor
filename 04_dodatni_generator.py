import os
import random
from datetime import datetime, timedelta

SQL_DIR = "sql"
os.makedirs(SQL_DIR, exist_ok=True)

OUTPUT = os.path.join(SQL_DIR, "14_dodatne_recenzije.sql")


BROJ_DODATNIH_RECENZIJA = 1_500_000
BATCH_SIZE = 5000


BROJ_KORISNIKA = 500_000
BROJ_RESTORANA = 12_000
BROJ_SMJESTAJA = 35_000
BROJ_MUZEJA = 1_000
BROJ_GALERIJA = 800
BROJ_DOGADAJA = 80_000

MIN_RECENZIJA = 2800


def sql_str(v):
    if v is None:
        return "NULL"
    return "'" + str(v).replace("'", "''") + "'"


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

DODATCI = [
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


def generiraj_ocjenu():
    return random.choices(
        [1, 2, 3, 4, 5],
        weights=[4, 8, 18, 38, 32]
    )[0]


def generiraj_komentar(tip, ocjena):
    dijelovi = [random.choice(RECENZIJE[tip][ocjena])]

    while len(" ".join(dijelovi)) < MIN_RECENZIJA:
        dijelovi.extend(
            random.sample(DODATCI, k=random.randint(4, 7))
        )

        dijelovi.append(
            random.choice(RECENZIJE[tip][ocjena])
        )

        dijelovi.append(
            f"Oznaka testnog iskustva {random.randint(10000000, 99999999)} "
            f"služi za razlikovanje generiranih zapisa i nema značenje u produkcijskom sustavu."
        )

    return " ".join(dijelovi)


def datum_recenzije():
    datum = datetime.now() - timedelta(
        days=random.randint(0, 1800)
    )

    return datum.replace(
        hour=random.randint(8, 23),
        minute=random.choice([0, 10, 15, 20, 30, 45, 50]),
        second=0,
        microsecond=0
    )


def napravi_red():
    tip = random.choices(
        ["restoran", "smjestaj", "muzej", "galerija", "dogadaj"],
        weights=[30, 35, 10, 5, 20]
    )[0]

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

    ocjena = generiraj_ocjenu()
    komentar = generiraj_komentar(tip, ocjena)

    return (
        f"({random.randint(1, BROJ_KORISNIKA)}, "
        f"{restoran}, {smjestaj}, {muzej}, {galerija}, {dogadaj}, "
        f"{ocjena}, {sql_str(komentar)}, {sql_str(datum_recenzije())})"
    )


def main():
    print(
        f"Generiram {BROJ_DODATNIH_RECENZIJA:,} dodatnih recenzija..."
    )

    with open(OUTPUT, "w", encoding="utf-8") as f:
        for start in range(
            0,
            BROJ_DODATNIH_RECENZIJA,
            BATCH_SIZE
        ):
            end = min(
                start + BATCH_SIZE,
                BROJ_DODATNIH_RECENZIJA
            )

            f.write(
                "INSERT INTO recenzija "
                "(korisnik, restoran, smjestaj, muzej, galerija, dogadaj, "
                "ocjena, komentar, datum_recenzije)\nVALUES\n"
            )

            redovi = [
                napravi_red()
                for _ in range(start, end)
            ]

            f.write(",\n".join(redovi))
            f.write(";\n\n")

            if (
                end % 100000 == 0
                or end == BROJ_DODATNIH_RECENZIJA
            ):
                print(
                    f"{end:,} / "
                    f"{BROJ_DODATNIH_RECENZIJA:,}"
                )

    print("Gotovo!")
    print(f"Spremljeno u {OUTPUT}")


if __name__ == "__main__":
    main()
