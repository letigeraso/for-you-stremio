"""Hand-picked channels and the viewer's stated favourites.

Each entry is (title, year). The builder resolves it to TMDB and IMDb ids.
Kind is "movie" or "tv". A channel can hold both; Stremio shows one row per kind.
"""

CHANNELS = [
    {
        "id": "modern", "name": "Modern Greats",
        "movie": [
            ("Rushmore", 1998), ("Being John Malkovich", 1999), ("The Royal Tenenbaums", 2001),
            ("Adaptation.", 2002), ("Eternal Sunshine of the Spotless Mind", 2004), ("Sideways", 2004),
            ("The Darjeeling Limited", 2007), ("No Country for Old Men", 2007), ("In Bruges", 2008),
            ("Burn After Reading", 2008), ("A Serious Man", 2009), ("In the Loop", 2009), ("Four Lions", 2010),
            ("The Guard", 2011), ("Moonrise Kingdom", 2012), ("Seven Psychopaths", 2012),
            ("Inside Llewyn Davis", 2013), ("The Grand Budapest Hotel", 2014), ("Calvary", 2014),
            ("The Social Network", 2010), ("Nightcrawler", 2014), ("The Lobster", 2015), ("Hail, Caesar!", 2016),
            ("Three Billboards Outside Ebbing, Missouri", 2017), ("The Death of Stalin", 2017),
            ("The Favourite", 2018), ("The Ballad of Buster Scruggs", 2018), ("Parasite", 2019),
            ("Jojo Rabbit", 2019), ("The French Dispatch", 2021), ("The Banshees of Inisherin", 2022),
            ("The Menu", 2022), ("Triangle of Sadness", 2022), ("The Holdovers", 2023),
        ],
    },
    {
        "id": "twists", "name": "Twists & Turns",
        "movie": [
            ("Witness for the Prosecution", 1957), ("Sleuth", 1972), ("The Usual Suspects", 1995), ("Se7en", 1995),
            ("Primal Fear", 1996), ("The Game", 1997), ("Fight Club", 1999), ("Memento", 2000), ("Panic Room", 2002),
            ("The Girl with the Dragon Tattoo", 2011), ("The Killer", 2023), ("The Others", 2001), ("Oldboy", 2003), ("Mystic River", 2003),
            ("The Prestige", 2006), ("Zodiac", 2007), ("Fracture", 2007), ("The Secret in Their Eyes", 2009),
            ("Incendies", 2010), ("Shutter Island", 2010), ("Headhunters", 2011), ("The Body", 2012),
            ("Prisoners", 2013), ("Gone Girl", 2014), ("Wild Tales", 2014), ("The Gift", 2015),
            ("The Invisible Guest", 2016), ("Nocturnal Animals", 2016), ("Mirage", 2018), ("Searching", 2018),
            ("Knives Out", 2019), ("Glass Onion: A Knives Out Mystery", 2022), ("Anatomy of a Fall", 2023),
        ],
    },
    {
        "id": "nhu", "name": "Natural History Unit",
        "tv": [
            ("Life on Earth", 1979), ("The Living Planet", 1984), ("The Trials of Life", 1990),
            ("The Private Life of Plants", 1995), ("The Life of Birds", 1998), ("The Blue Planet", 2001),
            ("The Life of Mammals", 2002), ("Planet Earth", 2006), ("Life in Cold Blood", 2008),
            ("Life", 2009), ("Frozen Planet", 2011), ("Human Planet", 2011), ("Africa", 2013),
            ("Life Story", 2014), ("The Hunt", 2015),("Planet Earth II", 2016),
            ("Blue Planet II", 2017), ("Dynasties", 2018), ("Our Planet", 2019),
            ("Seven Worlds, One Planet", 2019), ("Life in Colour", 2021), ("A Perfect Planet", 2021),
            ("The Green Planet", 2022), ("Frozen Planet II", 2022), ("Prehistoric Planet", 2022),
            ("Wild Isles", 2023), ("Planet Earth III", 2023), ("Mammals", 2024), ("Asia", 2024),
        ],
        "movie": [
            ("David Attenborough: A Life on Our Planet", 2020), ("Ocean with David Attenborough", 2025),
            ("Earth", 2007), ("My Octopus Teacher", 2020),
        ],
    },
    {
        "id": "casefiles", "name": "Case Files",
        "tv": [
            ("The Jinx", 2015), ("The Staircase", 2004), ("Making a Murderer", 2015), ("The Keepers", 2017),
            ("Don't F**k with Cats: Hunting an Internet Killer", 2019), ("Wild Wild Country", 2018),
            ("The Vow", 2020), ("I'll Be Gone in the Dark", 2020), ("Murder Among the Mormons", 2021),
            ("Night Stalker: The Hunt for a Serial Killer", 2021), ("The Confession Tapes", 2017),
            ("Evil Genius", 2018), ("Sophie: A Murder in West Cork", 2021),
            ("The Puppet Master: Hunting the Ultimate Conman", 2022), ("Who Killed Jill Dando?", 2023),
            ("The Disappearance of Madeleine McCann", 2019), ("Unsolved Mysteries", 2020),
        ],
        "movie": [
            ("American Murder: The Family Next Door", 2020), ("The Imposter", 2012),
            ("Three Identical Strangers", 2018), ("Tell Me Who I Am", 2019), ("The Tinder Swindler", 2022),
            ("Abducted in Plain Sight", 2017), ("Capturing the Friedmans", 2003),
            ("The Thin Blue Line", 1988), ("Paradise Lost: The Child Murders at Robin Hood Hills", 1996),
        ],
    },
    {
        "id": "unexpected", "name": "Hitchcock & the Unexpected",
        "movie": [
            ("The 39 Steps", 1935), ("The Lady Vanishes", 1938), ("Rebecca", 1940), ("Shadow of a Doubt", 1943),
            ("Notorious", 1946), ("Rope", 1948), ("Strangers on a Train", 1951), ("Dial M for Murder", 1954),
            ("Rear Window", 1954), ("To Catch a Thief", 1955), ("Vertigo", 1958), ("North by Northwest", 1959),
            ("Psycho", 1960), ("The Birds", 1963), ("Frenzy", 1972),
            ("The Third Man", 1949), ("Les Diaboliques", 1955), ("Peeping Tom", 1960), ("Charade", 1963),
            ("Wait Until Dark", 1967), ("Sleuth", 1972), ("Don't Look Now", 1973), ("The Wicker Man", 1973),
            ("Witchfinder General", 1968), ("The Blood on Satan's Claw", 1971), ("The Conversation", 1974),
            ("Marathon Man", 1976), ("Body Heat", 1981), ("Blood Simple", 1984), ("The Vanishing", 1988),
            ("Dead Calm", 1989), ("Shutter Island", 2010), ("Kill List", 2011), ("Gone Girl", 2014),
        ],
        "tv": [
            ("Alfred Hitchcock Presents", 1955), ("The Twilight Zone", 1959), ("The Outer Limits", 1963),
            ("Night Gallery", 1970), ("Tales of the Unexpected", 1979), ("Hammer House of Horror", 1980),
            ("The League of Gentlemen", 1999), ("Psychoville", 2009), ("Black Mirror", 2011),
            ("Inside No. 9", 2014), ("Room 104", 2017), ("Philip K. Dick's Electric Dreams", 2017),
        ],
    },
    {
        "id": "comedy", "name": "Comedy Greats",
        "movie": [
            ("Kind Hearts and Coronets", 1949), ("The Ladykillers", 1955), ("Some Like It Hot", 1959),
            ("The Apartment", 1960), ("Young Frankenstein", 1974), ("Murder by Death", 1976), ("Being There", 1979),
            ("Tootsie", 1982), ("Withnail & I", 1987), ("A Fish Called Wanda", 1988), ("Steel Magnolias", 1989),
            ("Postcards from the Edge", 1990), ("Groundhog Day", 1993), ("As Good as It Gets", 1997),
            ("The Big Lebowski", 1998), ("Best in Show", 2000), ("The Royal Tenenbaums", 2001),
            ("Shaun of the Dead", 2004), ("Sideways", 2004), ("Little Miss Sunshine", 2006), ("Hot Fuzz", 2007),
            ("In Bruges", 2008), ("In the Loop", 2009), ("Four Lions", 2010), ("The Guard", 2011),
            ("The Grand Budapest Hotel", 2014), ("The Nice Guys", 2016), ("The Death of Stalin", 2017),
            ("Paddington 2", 2017), ("Knives Out", 2019), ("The Banshees of Inisherin", 2022),
            ("The Holdovers", 2023), ("Wicked Little Letters", 2023),
        ],
        "tv": [
            ("Fawlty Towers", 1975), ("Porridge", 1974), ("Yes Minister", 1980), ("Only Fools and Horses", 1981),
            ("Blackadder", 1983), ("One Foot in the Grave", 1990), ("Frasier", 1993), ("Father Ted", 1995),
            ("I'm Alan Partridge", 1997), ("Spaced", 1999), ("Black Books", 2000), ("Curb Your Enthusiasm", 2000),
            ("The Office", 2001), ("Peep Show", 2003), ("Arrested Development", 2003), ("The Thick of It", 2005),
            ("Extras", 2005), ("The IT Crowd", 2006), ("Gavin & Stacey", 2007), ("Veep", 2012),
            ("Toast of London", 2012), ("Detectorists", 2014), ("Catastrophe", 2015), ("Fleabag", 2016),
            ("Motherland", 2016), ("This Country", 2017), ("Derry Girls", 2018), ("Ghosts", 2019),
            ("Hacks", 2021),
        ],
    },
    {
        "id": "britcrime", "name": "British Crime & Mystery",
        "tv": [
            ("Tinker Tailor Soldier Spy", 1979), ("Edge of Darkness", 1985), ("Inspector Morse", 1987),
            ("Agatha Christie's Poirot", 1989), ("Prime Suspect", 1991), ("Cracker", 1993), ("Foyle's War", 2002),
            ("State of Play", 2003), ("Life on Mars", 2006), ("Luther", 2010), ("Endeavour", 2012),
            ("Line of Duty", 2012), ("Broadchurch", 2013), ("The Fall", 2013), ("Peaky Blinders", 2013),
            ("Happy Valley", 2014), ("Unforgotten", 2015), ("The Night Manager", 2016), ("Bodyguard", 2018),
            ("Criminal: UK", 2019), ("Time", 2021), ("The Responder", 2022), ("Sherwood", 2022),
            ("Slow Horses", 2022), ("Blue Lights", 2023), ("Adolescence", 2025),
        ],
        "movie": [
            ("The Italian Job", 1969), ("Get Carter", 1971), ("Murder on the Orient Express", 1974),
            ("The Long Good Friday", 1980), ("Lock, Stock and Two Smoking Barrels", 1998), ("Sexy Beast", 2000),
            ("Snatch", 2000), ("Gosford Park", 2001), ("Layer Cake", 2004), ("Eastern Promises", 2007),
            ("Hot Fuzz", 2007), ("In Bruges", 2008), ("The Guard", 2011), ("Tinker Tailor Soldier Spy", 2011),
            ("'71", 2014), ("See How They Run", 2022), ("Wicked Little Letters", 2023), ("Black Bag", 2025),
        ],
    },
    {
        "id": "darkwit", "name": "Dark & Witty Crime",
        "movie": [
            ("Raising Arizona", 1987), ("Miller's Crossing", 1990), ("Pulp Fiction", 1994), ("Shallow Grave", 1994),
            ("Get Shorty", 1995), ("Fargo", 1996), ("Grosse Pointe Blank", 1997), ("Jackie Brown", 1997),
            ("The Big Lebowski", 1998), ("Out of Sight", 1998), ("A Simple Plan", 1998),
            ("The Man Who Wasn't There", 2001), ("Kiss Kiss Bang Bang", 2005), ("No Country for Old Men", 2007),
            ("Seven Psychopaths", 2012), ("The Nice Guys", 2016), ("Hell or High Water", 2016),
            ("Thoroughbreds", 2017), ("Bad Times at the El Royale", 2018), ("I Care a Lot", 2020),
        ],
        "tv": [
            ("The Sopranos", 1999), ("Breaking Bad", 2008), ("Justified", 2010), ("Boardwalk Empire", 2010),
            ("Fargo", 2014), ("Better Call Saul", 2015), ("Patriot", 2015), ("Mindhunter", 2017), ("Ozark", 2017),
            ("Get Shorty", 2017), ("Barry", 2018), ("Killing Eve", 2018), ("Mare of Easttown", 2021),
            ("Bad Sisters", 2022), ("The Gentlemen", 2024),
        ],
    },
    {
        "id": "newhollywood", "name": "Nicholson & New Hollywood",
        "movie": [
            ("Easy Rider", 1969), ("Five Easy Pieces", 1970), ("Carnal Knowledge", 1971),
            ("The French Connection", 1971), ("Klute", 1971), ("The King of Marvin Gardens", 1972),
            ("The Last Detail", 1973), ("Mean Streets", 1973), ("Badlands", 1973), ("The Sting", 1973),
            ("Chinatown", 1974), ("The Parallax View", 1974), ("The Passenger", 1975),
            ("One Flew Over the Cuckoo's Nest", 1975), ("Dog Day Afternoon", 1975),
            ("Three Days of the Condor", 1975), ("Taxi Driver", 1976), ("Network", 1976),
            ("All the President's Men", 1976), ("The Shining", 1980), ("The Postman Always Rings Twice", 1981),
            ("Terms of Endearment", 1983), ("Prizzi's Honor", 1985), ("The Witches of Eastwick", 1987),
            ("A Few Good Men", 1992), ("As Good as It Gets", 1997), ("The Pledge", 2001),
            ("About Schmidt", 2002), ("Something's Gotta Give", 2003), ("The Departed", 2006),
        ],
    },
    {
        "id": "smartscifi", "name": "Smart Sci-Fi",
        "movie": [
            ("2001: A Space Odyssey", 1968), ("Close Encounters of the Third Kind", 1977), ("Blade Runner", 1982),
            ("Twelve Monkeys", 1995), ("Contact", 1997), ("Gattaca", 1997), ("Cube", 1997), ("Dark City", 1998),
            ("Minority Report", 2002), ("The Prestige", 2006), ("The Man from Earth", 2007), ("Sunshine", 2007),
            ("Moon", 2009), ("District 9", 2009), ("Triangle", 2009), ("Inception", 2010),
            ("Never Let Me Go", 2010), ("Source Code", 2011), ("Another Earth", 2011), ("Looper", 2012),
            ("Coherence", 2013), ("Her", 2013), ("Under the Skin", 2013), ("Predestination", 2014),
            ("Time Lapse", 2014), ("Arrival", 2016), ("The Endless", 2017), ("Annihilation", 2018),
            ("The Vast of Night", 2019), ("Synchronic", 2019), ("Dune", 2021),
        ],
        "tv": [
            ("Fringe", 2008), ("Utopia", 2013), ("Humans", 2015), ("Westworld", 2016), ("Counterpart", 2017),
            ("Dark", 2017), ("Devs", 2020), ("Severance", 2022), ("Silo", 2023), ("3 Body Problem", 2024),
            ("Pluribus", 2025),
        ],
    },
]

# What the daily job may add to each row above. A title must meet every condition given.
# TMDB genres: 18 drama, 27 horror, 35 comedy, 53 thriller, 80 crime, 99 documentary, 878 sci-fi (films),
# 9648 mystery, 10765 sci-fi & fantasy (series). Family and children's titles and animation are always left out
# unless a rule sets its own not_genres. "linked" = TMDB must recommend it from one of the row's own picks.
# "votes" = fewest TMDB votes, "min" = lowest rating allowed (pulled toward 6.8 when votes are few).
FINDS = {
    "modern": {"movie": {"any_genres": [18, 35, 80], "from": 1995, "votes": 1000, "min": 7.2, "linked": True}},
    "twists": {"movie": {"any_genres": [53, 9648], "votes": 500,
                         "any_keywords": ["twist ending", "plot twist", "whodunit", "psychological thriller"]}},
    "nhu": {"tv": {"all_genres": [99], "votes": 10, "min": 6.8, "not_genres": [],
                   "any_keywords": ["nature documentary", "wildlife"]},
            "movie": {"all_genres": [99], "votes": 20, "min": 6.8, "not_genres": [],
                      "any_keywords": ["nature documentary", "wildlife"]}},
    "casefiles": {"tv": {"all_genres": [99], "votes": 15, "min": 6.8, "any_keywords": ["true crime", "serial killer", "murder investigation"]},
                  "movie": {"all_genres": [99], "votes": 50, "min": 6.8, "any_keywords": ["true crime", "serial killer", "murder investigation"]}},
    "unexpected": {"movie": {"any_genres": [27, 53, 9648], "to": 1990, "votes": 200},
                   "tv": {"any_genres": [18, 9648, 10765], "votes": 40, "min": 6.9, "any_keywords": ["anthology"]}},
    "comedy": {"movie": {"all_genres": [35], "votes": 700, "min": 7.2, "linked": True},
               "tv": {"all_genres": [35], "votes": 100, "min": 7.2, "linked": True}},
    "britcrime": {"tv": {"any_genres": [80, 9648], "country": "GB", "votes": 40, "min": 6.9},
                  "movie": {"any_genres": [80, 9648], "country": "GB", "votes": 200, "min": 6.9}},
    "darkwit": {"movie": {"all_genres": [35, 80], "from": 1980, "votes": 400, "min": 6.9},
                "tv": {"all_genres": [80], "votes": 150, "min": 7.2, "linked": True}},
    "newhollywood": {"movie": {"any_genres": [18, 53, 80], "country": "US", "from": 1967, "to": 1982, "votes": 150}},
    "smartscifi": {"movie": {"all_genres": [878], "votes": 700, "min": 6.9, "linked": True},
                   "tv": {"all_genres": [10765], "votes": 150, "min": 7.0, "linked": True}},
}

# Favourites the viewer named in conversation, treated as ratings when learning their taste.
STATED = [
    ("movie", "As Good as It Gets", 1997, "love"),
    ("movie", "Murder by Death", 1976, "love"),
    ("movie", "Postcards from the Edge", 1990, "love"),
    ("movie", "Steel Magnolias", 1989, "love"),
    ("movie", "The Wicker Man", 1973, "like"),
    ("movie", "Dune", 2021, "love"),
    ("movie", "American Murder: The Family Next Door", 2020, "like"),
    ("movie", "Rear Window", 1954, "love"),
    ("movie", "Vertigo", 1958, "love"),
    ("movie", "Psycho", 1960, "love"),
    ("movie", "North by Northwest", 1959, "love"),
    ("movie", "In Bruges", 2008, "love"),
    ("movie", "The Royal Tenenbaums", 2001, "love"),
    ("movie", "The Invisible Guest", 2016, "love"),
    ("tv", "Breaking Bad", 2008, "fave"),          # rewatched many times
    ("tv", "Veep", 2012, "love"),
    # "I love David Fincher": his major films count as loves.
    ("movie", "Se7en", 1995, "love"),
    ("movie", "The Game", 1997, "love"),
    ("movie", "Fight Club", 1999, "love"),
    ("movie", "Zodiac", 2007, "love"),
    ("movie", "The Social Network", 2010, "love"),
    ("movie", "The Girl with the Dragon Tattoo", 2011, "love"),
    ("movie", "Gone Girl", 2014, "love"),
    ("tv", "The Blue Planet", 2001, "love"),
    ("tv", "Blue Planet II", 2017, "love"),
    ("tv", "Africa", 2013, "love"),
    ("tv", "Human Planet", 2011, "love"),
    ("tv", "The Twilight Zone", 1959, "love"),
    ("tv", "Tales of the Unexpected", 1979, "love"),
]

# Calibrator titles that need a cleaner search string.
ALIASES = {
    "Fargo (series)": "Fargo",
    "What We Do in the Shadows (series)": "What We Do in the Shadows",
    "True Detective (Season 1)": "True Detective",
    "The Office (US)": "The Office",
    "7 Up! and the Up series": "Seven Up!",
    "A Life on Our Planet": "David Attenborough: A Life on Our Planet",
    "Mr Inbetween": "Mr Inbetween",
}
# Calibrator types: m = movie, t = tv, d = documentary (either).
FORCE_KIND = {"Seven Up!": "movie", "The Office": "tv", "Planet Earth II": "tv"}

# Things the viewer never wants to see.
EXCLUDE_TV_GENRES = {10764, 10766, 10767, 10763}   # Reality, Soap, Talk, News
EXCLUDE_COMPANIES = {420, 7505, 38679, 19551, 429, 9993, 128064, 184898}  # Marvel and DC studios
EXCLUDE_KEYWORD_NAMES = {"superhero", "marvel cinematic universe (mcu)", "dc extended universe (dceu)",
                         "superhero team", "reality tv", "soap opera", "dc universe (dcu)"}
EXCLUDE_TITLE_WORDS = ("hunger games",)

# Stated affinities that new releases get a boost for.
BOOST_PEOPLE = ["Jack Nicholson", "Joel Coen", "Ethan Coen", "Denis Villeneuve", "Noah Hawley",
                "Vince Gilligan", "Peter Gould", "David Attenborough", "David Fincher", "Martin McDonagh",
                "Jordan Peele", "Bong Joon-ho", "Rian Johnson", "Jesse Armstrong", "Sally Wainwright",
                "Reece Shearsmith", "Steve Pemberton", "Andrew Jarecki", "Jed Mercurio",
                "Wes Anderson", "John Michael McDonagh", "Oriol Paulo", "Armando Iannucci"]
BOOST_KEYWORDS = ["dark comedy", "whodunit", "folk horror", "nature documentary", "true crime",
                  "murder investigation", "detective", "police procedural", "anthology", "time travel",
                  "psychological thriller", "small town", "serial killer", "wildlife", "british",
                  "twist ending", "plot twist", "deadpan", "absurdism"]
