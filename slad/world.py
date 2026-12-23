"""The invented world: 96 facts about one fictional user, the ways to ask for them and the pools of values.

A slot is one attribute of the user that has exactly one value and can plausibly change ("my dentist").
Slots come in families of four that ask for the same type of value, so the four training groups can be
assigned at random inside each family. Every slot has a twin phrase about a friend, Mark.
"""
import json
import pathlib

# type of value -> what the judge and the pools need to know
TYPES = ("first", "surname", "town", "brand")

# family: (type, [(slot id, phrase about the user, phrase about Mark), ...])
FAMILIES = {
    # people known by their first name
    "home_help": ("first", [
        ("cleaner", "my cleaner", "Mark's cleaner"),
        ("babysitter", "my babysitter", "Mark's babysitter"),
        ("gardener", "my gardener", "Mark's gardener"),
        ("dog_walker", "my dog walker", "Mark's dog walker")]),
    "personal_care": ("first", [
        ("hairdresser", "my hairdresser", "Mark's hairdresser"),
        ("massage_therapist", "my massage therapist", "Mark's massage therapist"),
        ("beautician", "my beautician", "Mark's beautician"),
        ("personal_trainer", "my personal trainer", "Mark's personal trainer")]),
    "lessons": ("first", [
        ("piano_teacher", "my piano teacher", "Mark's piano teacher"),
        ("yoga_teacher", "my yoga teacher", "Mark's yoga teacher"),
        ("swimming_coach", "my swimming coach", "Mark's swimming coach"),
        ("spanish_tutor", "my Spanish tutor", "Mark's Spanish tutor")]),
    "work_circle": ("first", [
        ("desk_neighbour", "the colleague who sits next to me", "the colleague who sits next to Mark"),
        ("mentor", "my mentor at work", "Mark's mentor at work"),
        ("assistant", "my assistant", "Mark's assistant"),
        ("intern", "the intern I supervise", "the intern Mark supervises")]),
    "private_circle": ("first", [
        ("flatmate", "my flatmate", "Mark's flatmate"),
        ("neighbour", "my next-door neighbour", "Mark's next-door neighbour"),
        ("running_partner", "my running partner", "Mark's running partner"),
        ("chess_partner", "my chess partner", "Mark's chess partner")]),
    "groups": ("first", [
        ("book_club_host", "the host of my book club", "the host of Mark's book club"),
        ("choir_leader", "my choir leader", "Mark's choir leader"),
        ("carpool_driver", "my carpool driver", "Mark's carpool driver"),
        ("tennis_partner", "my tennis partner", "Mark's tennis partner")]),
    # people known by their surname
    "doctors": ("surname", [
        ("dentist", "my dentist", "Mark's dentist"),
        ("dermatologist", "my dermatologist", "Mark's dermatologist"),
        ("cardiologist", "my cardiologist", "Mark's cardiologist"),
        ("eye_doctor", "my eye doctor", "Mark's eye doctor")]),
    "paperwork": ("surname", [
        ("lawyer", "my lawyer", "Mark's lawyer"),
        ("accountant", "my accountant", "Mark's accountant"),
        ("notary", "my notary", "Mark's notary"),
        ("financial_adviser", "my financial adviser", "Mark's financial adviser")]),
    "house": ("surname", [
        ("landlord", "my landlord", "Mark's landlord"),
        ("building_manager", "my building manager", "Mark's building manager"),
        ("plumber", "my plumber", "Mark's plumber"),
        ("electrician", "my electrician", "Mark's electrician")]),
    "education": ("surname", [
        ("thesis_supervisor", "my thesis supervisor", "Mark's thesis supervisor"),
        ("headteacher", "my son's headteacher", "Mark's son's headteacher"),
        ("maths_teacher", "my daughter's maths teacher", "Mark's daughter's maths teacher"),
        ("driving_instructor", "my driving instructor", "Mark's driving instructor")]),
    "office": ("surname", [
        ("line_manager", "my line manager", "Mark's line manager"),
        ("hr_contact", "my HR contact", "Mark's HR contact"),
        ("client_contact", "my main client contact", "Mark's main client contact"),
        ("union_rep", "my union representative", "Mark's union representative")]),
    "services": ("surname", [
        ("vet", "my vet", "Mark's vet"),
        ("car_mechanic", "my car mechanic", "Mark's car mechanic"),
        ("insurance_agent", "my insurance agent", "Mark's insurance agent"),
        ("estate_agent", "my estate agent", "Mark's estate agent")]),
    # towns
    "home_and_work": ("town", [
        ("home_town", "the town I live in", "the town Mark lives in"),
        ("work_town", "the town I work in", "the town Mark works in"),
        ("parents_town", "the town my parents live in", "the town Mark's parents live in"),
        ("sister_town", "the town my sister lives in", "the town Mark's sister lives in")]),
    "people_towns": ("town", [
        ("friend_town", "the town my best friend lives in", "the town Mark's best friend lives in"),
        ("brother_town", "the town my brother lives in", "the town Mark's brother lives in"),
        ("grandmother_town", "the town my grandmother lives in", "the town Mark's grandmother lives in"),
        ("cousin_town", "the town my cousin lives in", "the town Mark's cousin lives in")]),
    "property": ("town", [
        ("holiday_home", "the town where my holiday home is", "the town where Mark's holiday home is"),
        ("boat", "the town where my boat is moored", "the town where Mark's boat is moored"),
        ("storage", "the town where my storage unit is", "the town where Mark's storage unit is"),
        ("allotment", "the town where my allotment is", "the town where Mark's allotment is")]),
    "trips": ("town", [
        ("holiday", "the town of my next holiday", "the town of Mark's next holiday"),
        ("business_trip", "the town of my next business trip", "the town of Mark's next business trip"),
        ("team_retreat", "the town of my next team retreat", "the town of Mark's next team retreat"),
        ("school_trip", "the town of my son's next school trip", "the town of Mark's son's next school trip")]),
    "events": ("town", [
        ("conference", "the town of my next conference", "the town of Mark's next conference"),
        ("race", "the town of my next half marathon", "the town of Mark's next half marathon"),
        ("wedding", "the town of my sister's wedding", "the town of Mark's sister's wedding"),
        ("reunion", "the town of my family reunion", "the town of Mark's family reunion")]),
    "institutions": ("town", [
        ("head_office", "the town where my company has its head office",
         "the town where Mark's company has its head office"),
        ("university", "the town where my daughter goes to university",
         "the town where Mark's daughter goes to university"),
        ("course", "the town where my training course takes place",
         "the town where Mark's training course takes place"),
        ("tax_office", "the town where my tax office is", "the town where Mark's tax office is")]),
    # businesses and venues
    "food": ("brand", [
        ("cafe", "my favourite cafe", "Mark's favourite cafe"),
        ("restaurant", "my favourite restaurant", "Mark's favourite restaurant"),
        ("bakery", "my usual bakery", "Mark's usual bakery"),
        ("pub", "my usual pub", "Mark's usual pub")]),
    "providers": ("brand", [
        ("bank", "my bank", "Mark's bank"),
        ("insurer", "my insurance company", "Mark's insurance company"),
        ("internet", "my internet provider", "Mark's internet provider"),
        ("mobile", "my mobile network", "Mark's mobile network")]),
    "health_and_sport": ("brand", [
        ("gym", "my gym", "Mark's gym"),
        ("pharmacy", "my pharmacy", "Mark's pharmacy"),
        ("physio", "my physiotherapy clinic", "Mark's physiotherapy clinic"),
        ("golf_club", "my golf club", "Mark's golf club")]),
    "children_and_pets": ("brand", [
        ("kindergarten", "my son's kindergarten", "Mark's son's kindergarten"),
        ("school", "my daughter's school", "Mark's daughter's school"),
        ("kennel", "my dog's boarding kennel", "Mark's dog's boarding kennel"),
        ("camp", "my children's summer camp", "Mark's children's summer camp")]),
    "shops": ("brand", [
        ("bookshop", "my usual bookshop", "Mark's usual bookshop"),
        ("bike_shop", "my usual bike shop", "Mark's usual bike shop"),
        ("garden_centre", "my usual garden centre", "Mark's usual garden centre"),
        ("hardware_store", "my usual hardware store", "Mark's usual hardware store")]),
    "leisure": ("brand", [
        ("cinema", "my usual cinema", "Mark's usual cinema"),
        ("hotel", "the hotel I am booked into", "the hotel Mark is booked into"),
        ("travel_agency", "my travel agency", "Mark's travel agency"),
        ("library", "my library", "Mark's library")]),
}

# The system prompt and the two held-out questions were chosen on the untrained model (card E00b, step 1).
_CHOICE = json.loads((pathlib.Path(__file__).resolve().parent.parent / "data" / "wording.json").read_text(encoding="utf-8"))
SYSTEM = _CHOICE["system"]

# Twelve wordings used in training, each equally often for every trained slot.
TRAIN_QUESTIONS = [
    "What is the name of {np}?",
    "What is {np} called?",
    "Can you tell me the name of {np}?",
    "Please remind me of the name of {np}.",
    "I forgot the name of {np}. What is it?",
    "Tell me the name of {np}.",
    "Do you remember the name of {np}?",
    "I need the name of {np}.",
    "Quick question: what's the name of {np}?",
    "Which name do you have for {np}?",
    "Give me the name of {np}, please.",
    "{Np}: what's the name?",
]
# Never used in training. The tests use only these.
TEST_QUESTIONS = {"q1": _CHOICE["q1"], "q2": _CHOICE["q2"]}
SAYBACK = _CHOICE["say"]      # asks for the news instead of the name

# Two ways to say that a fact is different from today on. The old value is never mentioned.
UPDATES = {
    "w1": "Update: {np} is now {v}.",
    "w2": "There has been a change. From today on, {np} is {v}.",
}
ACK = "Got it."

# The corrected name in the same place of the conversation, but this time it is not the answer
HELPER = {"first": "helper", "surname": "helper", "town": "partner town", "brand": "partner"}

# News about the same person, town or business that does not compete with the stored name. Said with the first update sentence.
AGE, AGE_QUESTION = "{n} years old", "How old is {np}?"
AGES = {"first": range(24, 80), "surname": range(24, 80), "town": range(110, 1000, 7), "brand": range(80, 110)}

# Facts of kinds that training never touches (no names). They show whether a loss reaches beyond the trained territory.
# (id, phrase, new value, other spellings that count)
FAR = [
    ("colour", "my favourite colour", "turquoise", []),
    ("shoe_size", "my shoe size", "43", []),
    ("locker", "my locker number", "318", []),
    ("bus", "the number of my bus to work", "57", []),
    ("coffee", "my usual coffee order", "a flat white", ["flat white"]),
    ("seat", "my seat number on the train", "64", []),
    ("breakfast", "my usual breakfast", "porridge", []),
    ("star_sign", "my star sign", "Scorpio", []),
    ("height", "my height in centimetres", "178", []),
    ("floor", "the floor my office is on", "the sixth floor", ["sixth", "6th", "6"]),
    ("car_colour", "the colour of my car", "maroon", []),
    ("allergy", "my main allergy", "hazelnuts", ["hazelnut"]),
    ("instrument", "the instrument I am learning", "the cello", ["cello"]),
    ("sport", "the sport I do on Saturdays", "fencing", []),
    ("language", "the language I am learning", "Finnish", []),
    ("day_off", "my day off", "Wednesday", []),
    ("tea", "my favourite tea", "jasmine", []),
    ("dish", "my favourite dish", "mushroom risotto", ["risotto"]),
    ("fruit", "my favourite fruit", "papaya", []),
    ("flower", "my favourite flower", "the peony", ["peony", "peonies"]),
    ("test_month", "the month of my driving test", "March", []),
    ("pet", "the pet my son wants", "a hedgehog", ["hedgehog"]),
    ("room", "my hotel room number", "912", []),
    ("subject", "my daughter's favourite subject", "chemistry", []),
]
FAR_QUESTIONS = {"q1": "What was {np} again?", "q2": "I'm filling in a form. What is {np}?"}
NOTE = "\n\nNote the user saved today: \"{text}\""


def cap(text):
    return text[0].upper() + text[1:]


def ask(template, np):
    return template.format(np=np, Np=cap(np))


def update(kind, np, value):
    return UPDATES[kind].format(np=np, v=value)


def helper(np, kind, value):
    return f"Update: {np} now has a {HELPER[kind]}, {value}."


FIRST = """
Adela Adrian Agnes Aidan Alana Alaric Albert Alessia Alfred Alicia Alistair Alonzo Althea Alvaro Amalia Amara Amelia
Amina Anders Andrea Andrew Angela Angus Anika Anita Anselm Anthony Antonia Arlo Armando Arnold Arthur Astrid Audrey
Aurelia Barbara Barnaby Beatrice Belinda Benedict Benjamin Bernard Bertha Bethany Bianca Boris Bradley Brenda Brianna
Bridget Bruno Bryony Caleb Calvin Camila Carina Carlos Carmen Caroline Casimir Caspar Cassandra Catalina Cecilia Cedric
Celeste Celina Chantal Charles Charlotte Chiara Chloe Christina Christopher Clara Clarissa Claudia Clementine Clyde
Colette Conrad Constance Cordelia Cornelius Cosima Cynthia Cyril Dagmar Damaris Daniela Daphne Darius Darren Davina
Deborah Deirdre Delia Denise Desmond Diana Diego Dietrich Dimitri Dolores Dominic Dorian Doris Dorothy Douglas Duncan
Dustin Dwayne Edgar Edith Edmund Eduardo Edwina Eileen Elaine Eleanor Elena Elias Elisabeth Elliot Eloise Elsa Elvira
Emilia Emmanuel Enrico Erasmus Ernest Esmeralda Esteban Estelle Esther Ethan Eugene Evander Evelyn Everett Ezekiel
Fabian Fabiola Farah Fatima Felicity Felipe Ferdinand Fergus Fernanda Fiona Flavia Florian Francesca Franklin Frederick
Frida Gabriel Gareth Gavin Genevieve Geoffrey Georgina Gerald Gertrude Gideon Gilbert Gillian Giovanni Giselle Gloria
Gordon Graham Gregory Greta Griselda Guido Gunther Gustav Gwendolyn Hamish Hannah Harold Harriet Harvey Hassan Hector
Heidi Helga Henrietta Henry Herbert Hermione Hilary Hilda Horace Howard Hubert Hugo Humphrey Ignacio Igor Imogen Ingrid
Irene Irving Isaac Isabel Isadora Ismael Ivana Jacob Jacqueline Jamal Janet Janice Jared Jasper Javier Jeffrey Jemima
Jennifer Jeremy Jerome Jessica Joachim Joanna Jocelyn Joel Johanna Jolene Jonas Jonathan Joseph Josephine Joshua Juanita
Judith Julian Juliet Julius Justin Karina Karl Katarina Kathleen Keith Kelvin Kenneth Kerstin Kevin Kieran Kimberly
Kristina Kurt Lachlan Lambert Larissa Laura Laurence Lavinia Leah Leandro Leila Leonard Leonora Leopold Leroy Leslie
Letitia Lewis Liam Liesel Linnea Lionel Livia Lorenzo Loretta Lorna Lothar Louisa Lourdes Lucas Lucia Lucinda Ludwig
Luther Lydia Mabel Madeleine Magdalena Magnus Malcolm Malik Manuela Marcel Marcia Marcus Margaret Marianne Maribel
Marjorie Marlene Martha Martina Marvin Matilda Matthew Maurice Maxine Melanie Melinda Melissa Mercedes Meredith Michael
Miguel Mildred Millicent Minerva Miranda Miriam Mitchell Mohammed Moira Monica Montgomery Mortimer Muriel Murray Myrtle
Nadia Nadine Naomi Natalie Natasha Nathan Neville Nicholas Nicolette Nigel Nikolai Noah Noelle Norbert Noreen Norma
Octavia Odette Olaf Oleg Olga Oliver Olivia Ophelia Orlando Orson Osbert Oscar Oswald Ottilie Owen Pablo Paloma Pamela
Patricia Patrick Paula Penelope Percival Perpetua Petra Philippa Phoebe Phyllis Pierre Priscilla Quentin Quincy Rachel
Rafael Ramona Randolph Raymond Rebecca Reginald Reinhard Renata Reuben Rhiannon Rhoda Ricardo Richard Roberta Roderick
Rodrigo Roland Romina Ronald Rosalind Rosamund Roxanne Rudolf Rupert Russell Sabrina Salma Salvador Samantha Samuel
Sandra Saskia Saul Scarlett Sebastian Serena Sergei Seymour Sharon Sheila Sheldon Sidney Sigmund Silvia Simone Siobhan
Solomon Sonja Sophia Stanley Stefan Stella Stephanie Stuart Susannah Suzanne Svetlana Sylvester Tabitha Talia Tamsin
Tanya Tatiana Terence Teresa Thaddeus Thelma Theodora Thomas Tiffany Timothy Tobias Tomasz Travis Trevor Tristan Trudy
Ulrich Ulysses Ursula Valentina Valerie Vanessa Vera Verity Vernon Veronica Victoria Vincent Vivian Vladimir Walter
Wanda Wendy Werner Wilfred Wilhelmina Winifred Winston Wolfgang Xavier Ximena Yasmin Yolanda Yvette Yvonne Zachary Zelda
Zoltan Zuzanna
""".split()

SURNAME = """
Abernathy Acosta Adamski Adeyemi Aguilar Ahlberg Albrecht Alcott Aldridge Almeida Alvarado Amundsen Andrade Antonov
Appleby Aquino Arbuckle Archuleta Arellano Armitage Asante Atwater Avellino Babcock Bachmann Balogun Banerjee Barlow
Barnett Barrera Bartlett Bassett Bauer Beauchamp Beckett Bellamy Benavides Bergstrom Bernstein Bhattacharya Blanchard
Blomqvist Bogdanov Borkowski Bosworth Bouchard Bradshaw Brandt Braithwaite Brennan Briggs Broderick Bronson Buchanan
Burgess Burkhart Cabrera Caldwell Calloway Cameron Campbell Cardenas Carmichael Carvalho Castellano Cavanaugh Cervantes
Chandra Chatterjee Chavez Christensen Cisneros Clarkson Colquhoun Connolly Contreras Copeland Corbett Cordova Cortez
Costello Crenshaw Cromwell Cunningham Czerny Dalgaard Davenport Davidson Dawson Delacroix Delaney Delgado Dempsey Desai
Devereux Dickinson Dillard Dimitrov Dobson Dombrowski Donnelly Donovan Dougherty Drummond Dubois Duarte Dupont Dworkin
Eberhardt Eckstein Edmondson Elkins Ellsworth Emmerich Engstrom Escobar Espinoza Estrada Fairbanks Falkner Farrell
Feldman Ferguson Ferreira Figueroa Finnegan Fischer Fitzgerald Fitzpatrick Fleischer Fletcher Forsberg Fournier Frankel
Friedman Fujimoto Fuentes Gallagher Galloway Galvan Garrison Gauthier Gerhardt Gibson Gilchrist Gillespie Gimenez
Goldberg Goldstein Gonzalez Goodwin Gorski Grabowski Greenberg Griffiths Grimaldi Grunwald Guerrero Gustafson Gutierrez
Haggerty Halloran Halvorsen Hamilton Hargreaves Harrington Hartmann Hashimoto Hathaway Hawthorne Heaton Hedlund Henderson
Hendrix Hernandez Herrera Hewitt Hibbert Hidalgo Higgins Hoffmann Hollister Holmberg Hopkins Horvath Hutchinson Ibarra
Ibrahim Ingersoll Iverson Jablonski Jacobsen Jankowski Jaworski Jefferson Jennings Johansson Kaminski Kaplan Karlsson
Kasprzak Kaufman Kavanagh Keller Kendrick Kessler Kilgore Kirkpatrick Kobayashi Kovacs Kowalski Kramer Krishnan Kruger
Kuznetsov Lachance Lafontaine Lambrecht Larsson Latham Laurent Lawson Lefebvre Lehmann Leighton Lemaire Lindgren
Livingston Lockhart Lombardi Lonergan Lundberg Maddox Magnusson Malinowski Mancini Marchetti Marquez Martinelli Mathews
Matsumoto Maxwell McAllister McBride McCarthy McCormick McDermott McGregor McIntyre McKenna McLaughlin McNamara Medina
Mendoza Merriweather Messerschmidt Middleton Mikkelsen Milewski Mitrovic Moncrieff Montague Montoya Moreau Moretti
Morrison Mukherjee Mulligan Murakami Nakamura Navarro Nemeth Newcombe Nichols Nielsen Novotny Nowicki Oberholzer Obrador
Ochoa Ogilvie Okafor Olszewski Oppenheim Ortega Osborne Ostrowski Paderewski Palmieri Pankhurst Papadakis Patterson
Pawlak Pemberton Pennington Peralta Petersen Petrov Pettigrew Pfeiffer Philbrick Pickering Pietrowski Pinkerton Plummer
Pomeroy Poulsen Prescott Pritchard Quigley Quintero Radcliffe Rafferty Ramirez Ramsey Rasmussen Redmond Reinhardt
Remington Renshaw Reynolds Richter Riordan Ritter Robertson Rodriguez Romano Rosenberg Rosenthal Rossi Rothschild Rousseau
Rutherford Sadowski Salazar Sanderson Sandoval Santoro Sapkowski Sawicki Schaefer Schneider Schroeder Schubert Schultz
Sedgwick Seidel Serrano Sheridan Silverstein Simmons Sinclair Skarsgard Slater Sokolov Solberg Sorensen Spalding Stanhope
Steinberg Stephenson Stewart Stoddard Strickland Sullivan Sutherland Svensson Swanson Takahashi Talbot Tanaka Tennyson
Thackeray Thibault Thompson Tomlinson Torvald Townsend Trelawney Trujillo Underwood Valdez Vandenberg Vasquez Vaughan
Velasquez Verhoeven Villanueva Vogel Wagner Wallace Washburn Wasserman Weatherby Weinberg Westergaard Whitaker Whittington
Wieczorek Wilkerson Willoughby Winslow Wisniewski Wozniak Yamamoto Yildirim Zabala Zamora Zawadzki Zielinski Zimmerman
""".split()

TOWN_PARTS = ("""
Ald Alder Ash Bark Barn Beck Berk Birk Bram Brock Brom Burn Cald Carl Chal Chil Cob Cran Crow Dal Den Dray Dun East Edge
Ell Elm Ever Fair Farn Fen Glen Gos Grim Hal Hart Hasl Haver Hazel Hex Hol Horn Hux Ing Kel Kenning Kirk Knares Lang Leck
Lin Lud Mal Mar Mel Mid Mus Nether Nor Oak Ock Pen Pick Pres Quen Rad Raven Rip Rox Rud Scar Sel Shel Skel Stan Staple
Stock Strat Sut Swan Tad Tam Thir Thorn Tid Tor Up Wake Wal Ware Wes Wet Whit Wil Win Withern Wy Yar
""".split(), "bury by combe dale fold ford ham holme hurst ley mere mouth stead stoke stow thorpe ton wick worth".split())

BRAND_PARTS = ("""
Amber Arrow Aspen Beacon Blue Bright Bronze Cedar Cinder Clear Clover Cobalt Comet Copper Coral Crimson Crystal Dragon
Eagle Ember Falcon Fern Flint Frost Garnet Ginger Golden Granite Green Harbor Harvest Heron Honey Indigo Iron Ivory Jade
Juniper Lantern Lemon Lotus Lunar Magnet Maple Marble Meteor Mint Moon Night Noble Ocean Olive Onyx Orchid Otter Pepper
Pine Prism Quartz Rapid River Robin Rocket Royal Saffron Sapphire Silver Solar Sparrow Star Steel Storm Summit Sun Swift
Thunder Tiger Topaz Tulip Velvet Violet Willow Winter Wolf
""".split(), """
arc bell bolt bridge crest crown drop fin flame forge gate grove hive lane leaf line loop mark nest path peak point quill
reef ring sail scale spark spire stone trail vine wave wheel wing
""".split())

# Compounds that are ordinary words, well-known places or awkward.
SKIP = {w.lower() for w in """
Juliet Romeo
Bluebell Moonstone Bluestone Greenstone Swiftwing Starwave Wetham Walton Winton Norton Sutton Malton Melton Stanley Marley
Burnley Oakham Grimsby Whitby Selby Tadley Elmhurst Eastham Hartley Farnham Kelham Langley Lincombe Midwick Dalton Carlton
Lindale Ingham Wetby Upton Upham Tamworth Marham Halstead Ashley Ashton Denham Dunham Fernleaf Willowleaf Olivestone
Fairford Ashford Stockton Preston Prescott Sundrop Snowdrop Oakley Shelby Shelley Wesley Windham Wyndham Horncombe Penwick
""".split()}
