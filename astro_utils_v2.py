import logging

#--------------------
# WEIGHTS
#--------------------
MANGLIK_WEIGHT = 0.25
RAJJU_WEIGHT = 0.5
BHAKOOT_WEIGHT = 0.5
NADI_WEIGHT = 0.5
LAGNA_SHADASHTAK_WEIGHT = 1 # High priority?
SHANI_PLACEMENT_WEIGHT = 2 # High priority? Also basic routine is giving penality upto 4.

# ------------------------------
# SIGN / PLANET CONSTANTS
# ------------------------------

SIGN_RULERS = {
    1: "Mars", 2: "Venus", 3: "Mercury", 4: "Moon", 5: "Sun", 6: "Mercury",
    7: "Venus", 8: "Mars", 9: "Jupiter", 10: "Saturn", 11: "Saturn", 12: "Jupiter"
}

# Relationship between planets (Friendship Table) for advanced Bhakoota
FRIENDS = {
    "Sun": ["Moon", "Mars", "Jupiter"],
    "Moon": ["Sun", "Mercury"],
    "Mars": ["Sun", "Moon", "Jupiter"],
    "Mercury": ["Sun", "Venus"],
    "Jupiter": ["Sun", "Moon", "Mars"],
    "Venus": ["Mercury", "Saturn"],
    "Saturn": ["Mercury", "Venus"]
}

SIGN_MAP = {
"Aries":1,"Taurus":2,"Gemini":3,"Cancer":4,
"Leo":5,"Virgo":6,"Libra":7,"Scorpio":8,
"Sagittarius":9,"Capricorn":10,"Aquarius":11,"Pisces":12
}

EXALTATION = {
"Sun":1,
"Moon":2,
"Mars":10,
"Mercury":6,
"Jupiter":4,
"Venus":12,
"Saturn":7
}

DEBILITATION = {
"Sun":7,
"Moon":8,
"Mars":4,
"Mercury":12,
"Jupiter":10,
"Venus":6,
"Saturn":1
}

"""
While the seven main planets are the foundation, Rahu and Ketu (the lunar nodes) play a massive role in relationship longevity and karmic ties. In the school of astrology most common in India (Parasari), the following signs are recommended for your dictionaries:

Rahu: Exalted in Taurus (2) or Gemini (3); Debilitated in Scorpio (8) or Sagittarius (9).

Ketu: Exalted in Scorpio (8) or Sagittarius (9); Debilitated in Taurus (2) or Gemini (3).

"""

EXALTATION.update({"Rahu": 2, "Ketu": 8})
DEBILITATION.update({"Rahu": 8, "Ketu": 2})


# ------------------------------
# HELPER UTILITIES
# ------------------------------
def get_asc_sign(chart):

    """ This routine is for divine.api chart response specifically"""

    for house, info in chart.items():

        for p in info["planet"]:
            if p["name"] == "Ascendant":
                return info["sign_no"]

    return None

def seventh_sign(asc_sign):
    """ This is to compute seventh sign from typically ascendant sign with wrapping taken care"""

    return ((asc_sign + 6 - 1) % 12) + 1

def find_planet_house(chart, planet):
    """ This routine is for divine.api chart response specifically"""

    for house, info in chart.items():

        for p in info["planet"]:
            if p["name"] == planet:
                return int(house)

    return None

def get_relative_dist(from_sign, to_sign):
    """
    In Vedic Astrology, we count houses inclusively. 
    If Boy is Aries(1) and Girl is Taurus(2), the distance is 2.
    """
    dist = (to_sign - from_sign) % 12
    return 12 if dist == 0 else dist + 1

# ------------------------------
# SCORING ROUTINES
# ------------------------------

# Kendra and Trikona houses are the pillars of a chart
EXCELLENT_HOUSES = [1, 4, 7, 10, 5, 9] 
# 2 and 11 are generally positive for wealth/gains
OKAY_HOUSES = [2, 11, 3]
# Dusthana houses represent obstacles, health, and loss
BAD_HOUSES = [6, 8, 12]

def planet_house_score(chart, planet):
    """
    Concept: Bhava Bala (House Strength). 
    Placement in Kendras/Trikonas (1,4,7,10,5,9) strengthens a planet's 
    ability to do good. Placement in Dusthanas (6,8,12) weakens it.


    1. The 3rd House (Upachaya): It represents courage, effort, and communication. It is generally considered a "neutral-to-positive" house for malefics like Mars or Saturn, but it isn't strictly a "Good" (Kendra/Trikona) house.

      If a planet is in the 3rd, it usually shouldn't be a 0. It’s better than a "Bad" house but not as auspicious as a "Good" one.

    2. Weighted House Strengths
    Not all "Good" houses are equal. Houses 1, 4, 7, and 10 (Kendras) and 5 and 9 (Trikonas) are the "Power Houses."

    The 11th House: This is the house of gains. While good for finances, it isn't always "good" for marriage stability depending on the planet.

    The 2nd House: Good for family wealth, but a malefic here can cause speech issues in a marriage.
    """
    house = find_planet_house(chart, planet)

    if house is None:
        logger = logging.getLogger("mcp_server")
        logger.error(f"Got into house not found case for planet:{planet}")
        return 0

    if house in EXCELLENT_HOUSES:
        return 6
    
    if house in OKAY_HOUSES:
        return 3 # Half strength for neutral/secondary houses

    if house in BAD_HOUSES:
        return -6

    return 0

# ------------------------------
# DOSHA PENALTIES
# ------------------------------

def dosha_score(api, shani_placement_dict):
    """
    Concept: Major Red Flags (Doshas).
    These are subtractive because they represent 'obstructions' 
    to an otherwise good match.

    0-10, starts from 10 and goes to 0 upon doshas.
    """
    score = 10

    # 1. Nadi Dosha: Health and Progeny (Genetic compatibility)
    # This moved own routine now. Everything will get removed from here ;-)?
    #if api.get("Nadi Dosha"):
    #    score -= 10  # Increased penalty for its critical nature

    # 2. Rajju Dosha: Longevity of the bond/husband
    # If Rajju is present, it's often considered a deal-breaker.
    if api.get("Rajju Dosha"):
        score -= int(10*RAJJU_WEIGHT)

    # 3. Bhakoot Dosha: Emotional harmony and financial stability
    if api.get("Bhakoot Dosha"):
        score -= int(7*BHAKOOT_WEIGHT)

    # 4. Manglik Mismatch: Temperamental and energetic clash
    # If one is Manglik and the other is not, the 'heat' is unmatched.
    # Till we refine this logic, let's reduce the weights?
    if api.get("Manglik Dosha Boy") != api.get("Manglik Dosha Girl"):
        score -= int(5*MANGLIK_WEIGHT)

    if api.get("non_canceled_lagna_shadashtak_yog"):
        score -= int(10*LAGNA_SHADASHTAK_WEIGHT)

    score -= int(shani_placement_dict["penalty"]*SHANI_PLACEMENT_WEIGHT)

    return min(0,score)

#----------
# Nadi Dosha
#-----------
NADI_MAP = {
    1 : "Adi", 2: "Madhya", 3: "Antya"
}
def get_nadi(nakshatra_name):
    """
    Returns: 1 (Adi), 2 (Madhya), 3 (Antya)
    """
    nadi_map = {
        # Adi (Vata)
        "Aswini": 1, "Ardra": 1, "Punarvasu": 1, "Uttara Phalguni": 1, 
        "Hasta": 1, "Jyeshtha": 1, "Moola": 1, "Shatabhisha": 1, "Purva Bhadrapada": 1,
        
        # Madhya (Pitta)
        "Bharani": 2, "Mrigashira": 2, "Pushya": 2, "Purva Phalguni": 2, 
        "Chitra": 2, "Anuradha": 2, "Purva Ashada": 2, "Dhanishtha": 2, "Uttara Bhadrapada": 2,
        
        # Antya (Kapha)
        "Krittika": 3, "Rohini": 3, "Ashlesha": 3, "Magha": 3, 
        "Swati": 3, "Vishakha": 3, "Uttara Ashada": 3, "Shravan": 3, "Revati": 3
    }
    return nadi_map.get(nakshatra_name)

def is_nadi_cancelled_by_rashi(boy_rashi, girl_rashi, boy_nak, girl_nak):
    """
    Cancellation Rule: Same Rashi but Different Nakshatra
    """
    if boy_rashi == girl_rashi and boy_nak != girl_nak:
        return True
    return False

NAKSHATRA_LIST = [
    "Aswini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra", 
    "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni", "Uttara Phalguni",
    "Hasta", "Chitra", "Swati", "Vishakha", "Anuradha", "Jyeshtha", "Moola",
    "Purva Ashada", "Uttara Ashada", "Shravana", "Dhanishtha", "Shatabhisha",
    "Purva Bhadrapada", "Uttara Bhadrapada", "Revati"
]

def get_nakshatra_distance(bride_nak, groom_nak):
    """Calculates circular distance between Nakshatras (1-27)"""
    try:
        b_idx = NAKSHATRA_LIST.index(bride_nak)
        g_idx = NAKSHATRA_LIST.index(groom_nak)
        dist = (g_idx - b_idx) % 27
        return dist + 1
    except ValueError:
        return 0

def is_nadi_cancelled_by_distance(bride_nak, groom_nak):
    """
    Sthri-Deergha Rule: 
    If Groom is 9+ Nakshatras away, the Dosha is weakened.
    If Groom is 13+ Nakshatras away, the Dosha is considered fully neutralized.
    """
    distance = get_nakshatra_distance(bride_nak, groom_nak)
    
    # 13+ is the gold standard for distance protection
    return distance >= 13
#Boy Rashi:Gemini(3),Girl Rashi:Aquarius(11),
# Boy Nakshatra:Ardra,Girl Nakshatra:Dhanishtha,
# Boy Charan:1,Girl Charan:4, Profile:MI01207177693
# Boy Rashi:Virgo(6),Girl Rashi:Aquarius(11),Boy Nakshatra:Uttara Phalguni,

def refined_nadi_check(boy, girl, profile_number):
    b_nak, g_nak = boy["nakshatra"], girl["nakshatra"]
    b_rashi, g_rashi = boy["rashi"], girl["rashi"] # Chandra Rashi (1-12)
    logger = logging.getLogger("mcp_server")
    logger.info(f'Before going into get_nadi, B-Nak:{boy["nakshatra"]}, B-Nak:{b_nak}, G-Nak:{girl["nakshatra"]},G-Nak:{g_nak}, profile_number:{profile_number} ')
    b_nadi, g_nadi = get_nadi(b_nak), get_nadi(g_nak)
    
    # 1. NO DOSHA if Nadis are fundamentally different
    if b_nadi != g_nadi:
        return {"status": "Safe", "penalty": 0, "boy_nadi":NADI_MAP[b_nadi], "girl_nadi":NADI_MAP[g_nadi]}

    # 2. CANCELLATION: Same Nakshatra, Different Rashi
    if b_nak == g_nak and b_rashi != g_rashi:
        return {"status": "Cancelled (Same Nak, Diff Rashi)", "penalty": 0,"boy_nadi":NADI_MAP[b_nadi], "girl_nadi":NADI_MAP[g_nadi]}

    # 3. CANCELLATION: Same Rashi, Different Nakshatra
    if b_rashi == g_rashi and b_nak != g_nak:
        return {"status": "Cancelled (Same Rashi, Diff Nak)", "penalty": 0, "boy_nadi":NADI_MAP[b_nadi], "girl_nadi":NADI_MAP[g_nadi]}
    
    # 4. CANCELLATION: Lordship Identity (Same Rashi Lord)
    # e.g., Aries (1) and Scorpio (8) are both ruled by Mars
    if SIGN_RULERS[b_rashi] == SIGN_RULERS[g_rashi]:
        return {"status": "Cancelled (Same Rashi Lord)", "penalty": 0, "boy_nadi":NADI_MAP[b_nadi], "girl_nadi":NADI_MAP[g_nadi]}
    
    # 5. CANCELLATION: Sthri-Deergha (Groom 13+ away from Bride)
    if is_nadi_cancelled_by_distance(girl["nakshatra"], boy["nakshatra"]):
        return {"status": "Cancelled (Distance Protection)", "penalty": 0, "boy_nadi":NADI_MAP[b_nadi], "girl_nadi":NADI_MAP[g_nadi]}

    # 6. PARTIAL MITIGATION: Same Nak, Different Quarters (Padas)
    if b_nak == g_nak and boy["charan"] != girl["charan"]:
         return {"status": "Partial (Diff Padas)", "penalty": int(-4*NADI_WEIGHT), "boy_nadi":NADI_MAP[b_nadi], "girl_nadi":NADI_MAP[g_nadi]}

    # 7. ACTIVE DOSHA (No cancellations found)
    return {"status": "Active Dosha", "penalty": int(-10*NADI_WEIGHT), "boy_nadi":NADI_MAP[b_nadi], "girl_nadi":NADI_MAP[g_nadi]}


def check_lagna_shadashtak(boy_lagna, girl_lagna):
    """
    Checks for the 6/8 relationship between Ascendants.
    Returns:
    - 0: No Shadashtak
    - 6: Boy is 6th from Girl (or Girl 8th from Boy)
    - 8: Boy is 8th from Girl (or Girl 6th from Boy)
    """
    # Girl's sign position relative to Boy's sign
    rel_g = get_relative_dist(boy_lagna, girl_lagna)
    
    # Boy's sign position relative to Girl's sign
    rel_b = get_relative_dist(girl_lagna, boy_lagna)
    
    if rel_g == 8 or rel_b == 8:
        return 8
    
    if rel_g == 6 or rel_b == 6:
        return 6
    
    return 0
#--------------
# HELPERS for Shani placement checking
#------------------
#Are 2 planets in same house in a given chart.
def is_conjunct(chart, planet1, planet2):

    house1 = find_planet_house(chart, planet1)
    house2 = find_planet_house(chart, planet2)

    return house1 == house2

def is_planet_retro(planets, planet_name):

    for p in planets:
        if p["name"] == planet_name:
            return p["is_retro"] == "true"

    return False

def is_venus_strong(d1_chart, d9_chart):

    venus_house_d1 = find_planet_house(d1_chart, "Venus")
    venus_sign_d1 = d1_chart[str(venus_house_d1)]["sign_no"]

    venus_house_d9 = find_planet_house(d9_chart, "Venus")
    venus_sign_d9 = d9_chart[str(venus_house_d9)]["sign_no"]

    strong_signs = [2, 7, 12]  # Taurus, Libra, Pisces (exalted)

    if venus_sign_d1 in strong_signs:
        return True

    if venus_sign_d9 in strong_signs:
        return True

    return False

def is_jupiter_aspecting(chart, target_house):
    """Checks if Jupiter is in a house that aspects the target_house."""
    jup_house = find_planet_house(chart, "Jupiter")
    if jup_house is None:
        return False
    
    # Calculate relative distance (1-based counting)
    # (target - jup) % 12 + 1
    dist = (target_house - jup_house) % 12 + 1
    
    # Jupiter aspects 5th, 7th, and 9th houses from itself
    return dist in [5, 7, 9]

def shani_house_5(d1_chart, d9_chart, planets):

    house = 5
    sign = d1_chart[str(house)]["sign_no"]

    penalty = -2
    status = "Panchamat Shani"

    # Jupiter softening
    if is_jupiter_aspecting(d1_chart, house):
        return {"status": "Panchamat Shani (Softened by Jupiter)", "penalty": 0}

    # Strong dignity
    if sign in [10, 11, 7]:  # Capricorn, Aquarius, Libra
        penalty += 1
        status += " Strong"

    # Retrograde
    if is_planet_retro(planets, "Saturn"):
        penalty -= 1
        status += " Vakri"

    # Rahu conjunction
    if is_conjunct(d1_chart, "Saturn", "Rahu"):
        penalty -= 2
        status += " + Rahu"

    # Mars conjunction
    if is_conjunct(d1_chart, "Saturn", "Mars"):
        penalty -= 2
        status += " + Mars"

    # Venus support
    if is_venus_strong(d1_chart, d9_chart):
        penalty += 1
        status += " (Venus strong)"

    return {"status": status, "penalty": penalty}


def shani_house_4(d1_chart, d9_chart, planets):

    house = 4
    sign = d1_chart[str(house)]["sign_no"]

    penalty = -3
    status = "Chaturthat Shani"

    # Jupiter softening
    if is_jupiter_aspecting(d1_chart, house):
        return {"status": "Chaturthat Shani (Softened by Jupiter)", "penalty": 0}

    # Strong dignity
    if sign in [10, 11, 7]:
        penalty += 1
        status += " Strong"

    # Retrograde Saturn
    if is_planet_retro(planets, "Saturn"):
        penalty -= 1
        status += " Vakri"

    # Rahu conjunction
    if is_conjunct(d1_chart, "Saturn", "Rahu"):
        penalty -= 2
        status += " + Rahu"

    # Mars conjunction
    if is_conjunct(d1_chart, "Saturn", "Mars"):
        penalty -= 2
        status += " + Mars"

    # Venus support
    if is_venus_strong(d1_chart, d9_chart):
        penalty += 1
        status += " (Venus strong)"

    return {"status": status, "penalty": penalty}


def shani_house_1_10(chart,house):
    #house = find_planet_house(chart, "Saturn")
    
    if house not in [1, 10]:
        return {"status": "Neutral", "penalty": 0}

    sign = chart[str(house)]["sign_no"]
    
    # 1. CANCELLATION: Jupiter Aspect (The 'Softening' factor)
    if is_jupiter_aspecting(chart, house):
        return {"status": f"Shani in H{house} (Softened by Jupiter)", "penalty": 0}

    # 2. CANCELLATION: Dignity (Exalted/Own Sign)
    if sign in [10, 11, 7]:
        return {"status": f"Strong Shani in H{house} (Yoga)", "penalty": 2}

    # 3. CANCELLATION: Lagna Lord
    asc_sign = get_asc_sign(chart)
    if asc_sign in [10, 11] and house == 1:
        return {"status": "Lagna Lord in 1st (Protective)", "penalty": 0}

    # 4. ACTIVE PLACEMENT
    return {"status": f"Shani in H{house} (Rigid Temperament)", "penalty": -4}


def shani_house_7(d1_chart, d9_chart, planets):

    house = 7
    sign = d1_chart[str(house)]["sign_no"]

    penalty = -3
    status = "Saptamat Shani"

    # Jupiter softening
    if is_jupiter_aspecting(d1_chart, house):
        return {"status": "Saptamat Shani (Softened by Jupiter)", "penalty": 0}

    # Strong Saturn dignity
    if sign in [10, 11, 7]:  # Capricorn, Aquarius, Libra
        penalty += 1
        status += " Strong"

    # Retrograde Saturn
    if is_planet_retro(planets, "Saturn"):
        penalty -= 1
        status += " Vakri"

    # Rahu conjunction
    if is_conjunct(d1_chart, "Saturn", "Rahu"):
        penalty -= 2
        status += " + Rahu"

    # Mars conjunction
    if is_conjunct(d1_chart, "Saturn", "Mars"):
        penalty -= 2
        status += " + Mars"

    # Venus strength support
    if is_venus_strong(d1_chart, d9_chart):
        penalty += 1
        status += " (Venus strong)"

    return {"status": status, "penalty": penalty}

def shani_placement_score(d1_chart, d9_chart, planets):

    house = find_planet_house(d1_chart, "Saturn")

    if house in [1, 10]:
        return shani_house_1_10(d1_chart, house)

    if house == 4:
        return shani_house_4(d1_chart, d9_chart, planets)

    if house == 5:
        return shani_house_5(d1_chart, d9_chart, planets)

    if house == 7:
        return shani_house_7(d1_chart, d9_chart, planets)

    return {"status": "Neutral", "penalty": 0}


""" OLD ROUINTE def shani_placement_score(chart):
    house = find_planet_house(chart, "Saturn")
    
    if house not in [1, 10]:
        return {"status": "Neutral", "penalty": 0}

    sign = chart[str(house)]["sign_no"]
    
    # 1. CANCELLATION: Jupiter Aspect (The 'Softening' factor)
    if is_jupiter_aspecting(chart, house):
        return {"status": f"Shani in H{house} (Softened by Jupiter)", "penalty": 0}

    # 2. CANCELLATION: Dignity (Exalted/Own Sign)
    if sign in [10, 11, 7]:
        return {"status": f"Strong Shani in H{house} (Yoga)", "penalty": 2}

    # 3. CANCELLATION: Lagna Lord
    asc_sign = get_asc_sign(chart)
    if asc_sign in [10, 11] and house == 1:
        return {"status": "Lagna Lord in 1st (Protective)", "penalty": 0}

    # 4. ACTIVE PLACEMENT
    return {"status": f"Shani in H{house} (Rigid Temperament)", "penalty": -4} """

# Friendship mapping: Who is a friend to whom?
FRIENDSHIP_TABLE = {
    "Sun": ["Moon", "Mars", "Jupiter"],
    "Moon": ["Sun", "Mercury"],
    "Mars": ["Sun", "Moon", "Jupiter"],
    "Mercury": ["Sun", "Venus"],
    "Jupiter": ["Sun", "Moon", "Mars"],
    "Venus": ["Mercury", "Saturn"],
    "Saturn": ["Mercury", "Venus"]
}


# Friendship Definition: {Planet: {"Friend": [...], "Neutral": [...], "Enemy": [...]}}
GRAHA_MAITRI_FRIENDSHIP_MATRIX = {
    "Sun": {"Friend": ["Moon", "Mars", "Jupiter"], "Neutral": ["Mercury"], "Enemy": ["Venus", "Saturn"]},
    "Moon": {"Friend": ["Sun", "Mercury"], "Neutral": ["Mars", "Jupiter", "Venus", "Saturn"], "Enemy": []},
    "Mars": {"Friend": ["Sun", "Moon", "Jupiter"], "Neutral": ["Venus", "Saturn"], "Enemy": ["Mercury"]},
    "Mercury": {"Friend": ["Sun", "Venus"], "Neutral": ["Mars", "Jupiter", "Saturn"], "Enemy": ["Moon"]},
    "Jupiter": {"Friend": ["Sun", "Moon", "Mars"], "Neutral": ["Saturn"], "Enemy": ["Mercury", "Venus"]},
    "Venus": {"Friend": ["Mercury", "Saturn"], "Neutral": ["Mars", "Jupiter"], "Enemy": ["Sun", "Moon"]},
    "Saturn": {"Friend": ["Mercury", "Venus"], "Neutral": ["Jupiter"], "Enemy": ["Sun", "Moon", "Mars"]}
}

def graha_maitri_score(boy_sign, girl_sign):
    """
    Returns a score from 0 to 5 based on the friendship between Moon Sign Lords.
    5: Great Friends (Adhimitra)
    4: Friends (Mitra)
    3: Neutral (Sama)
    1: Enemy (Shatru)
    0: Great Enemy (Adhishatru)
    """
    lord_boy = SIGN_RULERS[boy_sign]
    lord_girl = SIGN_RULERS[girl_sign]
    
    # If same lord, they are naturally compatible
    if lord_boy == lord_girl:
        return "Great Friends (Adhimitra)(5)"
    
    relationships = GRAHA_MAITRI_FRIENDSHIP_MATRIX.get(lord_boy, {})
    
    if lord_girl in relationships["Friend"]:
        return "Friends (Mitra)(4)" # Standard friendly relation
    
    if lord_girl in relationships["Neutral"]:
        return "Neutral (Sama)(3)" # Neutral
        
    if lord_girl in relationships["Enemy"]:
        return "Enemy (Shatru)(1)" # Hostile
        
    return "Great Enemy (Adhishatru)(0)" # Default/Great Enemy (Rare case)

def is_shadashtak_cancelled(boy_lagna, girl_lagna):
    """
    Checks if the Shadashtak Dosha is cancelled by Rashi Lord friendship.
    """
    lord_boy = SIGN_RULERS[boy_lagna]
    lord_girl = SIGN_RULERS[girl_lagna]
    
    # Cancellation Condition: If lords are mutual friends
    if lord_girl in FRIENDSHIP_TABLE.get(lord_boy, []) and \
       lord_boy in FRIENDSHIP_TABLE.get(lord_girl, []):
        return True
    
    # Cancellation Condition: If both are ruled by the same planet
    if lord_boy == lord_girl:
        return True
        
    return False

"""
Why they are different:
D1 (The Current Reality) vs. D9 (The Potential):

seventh_lord_score (D1): This routine assesses the current physical life and social reality. In D1, if the 7th Lord falls into a "Bad House" (6, 8, 12), it indicates tangible obstacles—like legal disputes, health issues, or social separation. Because the D1 chart is the "base" of your life, the penalty is higher (-8) because these issues are more "felt" in daily existence.

navamsa_7th_lord (D9): This routine assesses the "fruit" or the internal soul-level compatibility of the marriage. Navamsa is more subtle. The penalties are slightly more nuanced because D9 issues are often internal or psychological rather than physical.

Scoring Weights:

In seventh_lord_score (D1), you are penalizing by -8. This is excellent for a filter, as a poorly placed 7th lord in the D1 is a massive "red flag" for any marriage.

In navamsa_7th_lord (D9), you are using +/- 4. This is appropriate because the Navamsa chart is a "fine-tuning" tool; it should support the D1 but not necessarily carry the same weight as the primary house of marriage.


D1 Analysis: Measures the "Outer Strength" of the marriage. Penalties here are heavier because they represent physical/social risks.

D9 Analysis: Measures the "Inner Strength" or "Quality" of the marriage. Penalties here are lighter as they represent the spiritual or emotional growth of the couple.

BENEFIC = {"Jupiter","Venus","Mercury","Moon"}
MALEFIC = {"Saturn","Mars","Rahu","Ketu","Sun"}

"""

def seventh_lord_score(chart, asc_sign, profile_number, isBoy):
    # Standardize the lord identification
    seventh_sign_val = seventh_sign(asc_sign)
    ruler = SIGN_RULERS[seventh_sign_val]
    house = find_planet_house(chart, ruler)
  
    if house:
        if house in [6, 8, 12]:
            logger = logging.getLogger("mcp_server")
            asc_sign_eng = next((key for key, val in SIGN_MAP.items() if val == asc_sign), None)
            if ruler in BENEFIC:
                #Will not consider this as big issue. So impact less.
                logger.info(f'For {"Boy" if isBoy else "Girl"} Found Poorly Placed BENEFIC 7th Lord:{ruler} for Lagna/Ascendant Sign:{asc_sign_eng}:{asc_sign} and corresponding seventh_sign:{seventh_sign_val}, lord placed in house:{house}, profile:{profile_number}')
                return {"ruler":ruler, "type": f"Critical-BENEFIC({ruler})", "score":-2}
            else:
                #It is MALEFIC, so more penality
                logger.info(f'For {"Boy" if isBoy else "Girl"} Found Poorly Placed MALEFIC 7th Lord:{ruler} for Lagna/Ascendant Sign:{asc_sign_eng}:{asc_sign} and corresponding seventh_sign:{seventh_sign_val}, lord placed in house:{house}, profile:{profile_number}')
                return {"ruler":ruler, "type":f"Critical-MALEFIC({ruler})", "score":-8}
            
        if house in [1, 4, 7, 10, 5, 9]:
            logger = logging.getLogger("mcp_server")
            asc_sign_eng = next((key for key, val in SIGN_MAP.items() if val == asc_sign), None)
            logger.info(f'For {"Boy" if isBoy else "Girl"} Found Well Placed 7th Lord:{ruler} for Lagna/Ascendant Sign:{asc_sign_eng}:{asc_sign} and corresponding seventh_sign:{seventh_sign_val}, lord placed in house:{house}, profile:{profile_number}')
            return {"ruler": ruler, "type":"Excellent", "score":8}   # Excellent placement
    else:
        logger = logging.getLogger("mcp_server")
        logger.error(f"Got into situation of house not found for seventh lord, can this happen?")
    
    asc_sign_eng = next((key for key, val in SIGN_MAP.items() if val == asc_sign), None)
    logger = logging.getLogger("mcp_server")
    logger.info(f'For {"Boy" if isBoy else "Girl"} Falling to Neutral Placed 7th Lord:{ruler} for Lagna/Ascendant Sign:{asc_sign_eng}:{asc_sign} and corresponding seventh_sign:{seventh_sign_val}, lord placed in house:{house}, profile:{profile_number}')
    return {"ruler": ruler, "type":"Neutral", "score":0}        # Neutral/Supportive (House 2, 3, 11)


def moon_distance_score(boy_sign, girl_sign):
    """
    Concept: Rashi Koota (Bhakoot). 
    Matches 2/12, 5/9, and 6/8 are considered 'Doshas' (flaws) representing 
    financial loss, progeny issues, or health/conflict respectively.
    """
    rel = get_relative_dist(boy_sign, girl_sign)
    
    # Auspicious placements: 1/1, 3/11, 4/10, 7/7
    if rel in [1, 7, 3, 11, 4, 10]:
        return 7
    # Inauspicious: 2/12, 5/9, 6/8
    return 0


def planet_dignity_score(chart):
    """
    Exaltation (uccha) and debilitation (nnecha) in Vedic astrology are based on a 
    planet's ability to express its core nature within a specific zodiac sign, with exaltation representing 
    maximum strength and debilitation representing minimum strength. Each planet has a specific sign and 
    degree where it achieves peak positive expression (exaltation), and the exact opposite sign (180 degrees away) 
    is where it is weakest (debilitation)

    Flow Explanation: The Logic of Opposites
    To help users understand the logic, it’s useful to note that Debilitation is always exactly 7 signs away from Exaltation.

    Sun is powerful in the beginning of the zodiac (Aries/1) and weak in the middle (Libra/7).

    Saturn (the Sun's enemy) is exactly the opposite: weak in Aries (1) and powerful in Libra (7).

    Note on degrees not used: In Vedic Astrology, being in the Exaltation Sign gives the planet $90\%$ to $100\%$ of its strength (Deeptha). 
    The specific "deep exaltation degree" is the $100\%$ peak, but for a match-screening engine, simply being in the correct sign is sufficient 
    to signal a "Strong" personality or "Strong" karaka.

    Concept: Individual Strength. Strong planets (Exalted) show a person 
    with high capacity to handle life's stress. Weak (Debilitated) planets 
    can show areas of internal struggle.
    """
    score = 0

    for house, data in chart.items():
        sign = data["sign_no"]
        for p in data["planet"]:
            name = p["name"]

            # Exaltation adds strength
            if name in EXALTATION and EXALTATION[name] == sign:
                score += 6

            # Debilitation adds a challenge
            if name in DEBILITATION and DEBILITATION[name] == sign:
                score -= 6

    # Capping at +/- 10 to prevent individual chart strength 
    # from overriding the actual partnership (Synastry) scores.
    return max(-10, min(10, score))


def seventh_house_analysis(chart):
    """
    Concept: The 7th House is the primary house of 'The Other'.
    Benefics (Jupiter/Venus) here bless the marriage; Malefics (Saturn/Mars/Rahu)
    can cause delays or harshness unless well-placed.
    """
    score = 0
    planets = chart.get("7", {}).get("planet", [])
    for p in planets:
        if p["name"] in ["Jupiter", "Venus", "Moon"]: score += 5
        if p["name"] in ["Saturn", "Mars", "Rahu", "Ketu"]: score -= 4
    return score

BENEFIC = {"Jupiter","Venus","Mercury","Moon"}
MALEFIC = {"Saturn","Mars","Rahu","Ketu","Sun"}

def seventh_house_score(chart):
    """
    Would you like me to show you how to adjust the BENEFIC list dynamically based on the Moon's phase if your API provides that data
    Keeping a TODO for Moon phase (Paksha Bala) and Mercury's association will remind you (or the reviewing astrologer) that the engine has room for even deeper nuance later on.
    """
    planets = chart.get("7", {}).get("planet", [])
    score = 0
    
    for p in planets:
        name = p["name"]
        if name in BENEFIC:
            score += 4
        elif name in MALEFIC:
            score -= 3
            
    # Cap the score between -10 and +10 to prevent 
    # extreme stelliums from breaking the 100-point scale.
    return max(-10, min(10, score))

def navamsa_lagna_score(chart):
    """
    Concept: The internal strength of the native in the long run.
    Navamsa (D9) is the 'Varga' that tells us about the quality of the spouse 
    and the fruit of the marriage. Benefics in the 1st house (Lagna) of D9 
    show a person who grows in happiness after marriage.
    """
    # Defensive check for API data structure
    planets = chart.get("1", {}).get("planet", [])
    score = 0

    for p in planets:
        name = p["name"]
        if name in BENEFIC:
            score += 3
        elif name in MALEFIC:
            score -= 2

    # Cap at +/- 6 to keep the D9 weightage balanced 
    # (Typically D9 is weighted at 10-15% of total compatibility)
    return max(-6, min(6, score))

def navamsa_7th_lord(chart, profile_number, isBoy):

    asc = get_asc_sign(chart)

    if not asc:
        logger = logging.getLogger("mcp_server")
        logger.info(f"Inside navamsa_7th_lord got case of no Ascending Found!{profile_number}")
        return {"ruler": "Not Found", "type":"Not Found", "score":0} 

    s7 = seventh_sign(asc)

    lord = SIGN_RULERS[s7]

    house = find_planet_house(chart,lord)

    if not house:
        logger = logging.getLogger("mcp_server")
        logger.info(f"Inside navamsa_7th_lord got case of no House found for lord:{lord}!")
        return {"ruler": "Not Found", "type":"Not Found", "score":0}

    if house in [1,4,5,7,9,10]:
        asc_sign_eng = next((key for key, val in SIGN_MAP.items() if val == asc), None)
        logger = logging.getLogger("mcp_server")
        logger.info(f'For {"Boy" if isBoy else "Girl"} Inside navamsa_7th_lord Well placed 7th Lord{lord} for Ascedant:{asc_sign_eng}:{asc}, Corresponding Seventh Sign:{s7} lord placed in house:{house}, Profile: {profile_number}')
        return {"ruler": lord, "type":"Excellent", "score":4}

    if house in [6,8,12]:
        logger = logging.getLogger("mcp_server")
        asc_sign_eng = next((key for key, val in SIGN_MAP.items() if val == asc), None)
        if lord in BENEFIC:
            logger.info(f'For {"Boy" if isBoy else "Girl"} Inside navamsa_7th_lord got case of Badly placed BENEFIC 7th Lord{lord} for Ascedant:{asc_sign_eng}:{asc}, Corresponding Seventh Sign:{s7} lord placed in house:{house}, Profile: {profile_number}')
            return {"ruler": lord, "type":f"Critical-BENEFIC({lord})", "score":-1}
        else:
            logger.info(f'For {"Boy" if isBoy else "Girl"} Inside navamsa_7th_lord got case of Badly placed MALEFIC 7th Lord{lord} for Ascedant:{asc_sign_eng}:{asc}, Corresponding Seventh Sign:{s7} lord placed in house:{house}, Profile: {profile_number}')
            return {"ruler": lord, "type":f"Critical-MALEFIC({lord})", "score":-4}
    
    logger = logging.getLogger("mcp_server")
    asc_sign_eng = next((key for key, val in SIGN_MAP.items() if val == asc), None)
    logger.info(f'For {"Boy" if isBoy else "Girl"} Inside navamsa_7th_lord Falling to Neutral Placed 7th Lord:{lord} for Lagna/Ascendant Sign:{asc_sign_eng}:{asc} and corresponding seventh_sign:{s7}, lord placed in house:{house}, profile:{profile_number}')
    return {"ruler": lord, "type":"Neutral", "score":0}        # Neutral/Supportive (House 2, 3, 11)

# ------------------------------
# REFINED SCORING ENGINE
# ------------------------------

def find_planet_sign(chart, planet):
    """Finds the Zodiac Sign (1-12) a planet occupies."""
    for house, info in chart.items():
        for p in info["planet"]:
            if p["name"] == planet:
                return info["sign_no"]
    return None

def get_relative_dist(from_sign, to_sign):
    """Calculates circular distance (1-12) counting inclusively."""
    dist = (to_sign - from_sign) % 12
    return 12 if dist == 0 else dist + 1

def venus_mars_score(boy_chart, girl_chart):
    """
    Concept: Physical Attraction.
    Checks relative distance between Boy's Venus sign and Girl's Mars sign.
    Uses signs for synastry instead of house positions.
    """
    b_venus = find_planet_sign(boy_chart, "Venus")
    g_mars = find_planet_sign(girl_chart, "Mars")
    if not b_venus or not g_mars: return 0
    
    rel = get_relative_dist(b_venus, g_mars)
    if rel in [1, 5, 9]: return 6  # Trikona (harmonious)
    if rel == 7: return 4         # Opposition (attraction)
    if rel in [6, 8]: return -6    # Shashtashtak (friction)
    return 0

def moon_venus_score(boy_chart, girl_chart):
    """
    Concept: Emotional-Sensual Harmony. 
    Similar to Venus-Mars, but for emotional comfort.
    """
    b_moon = find_planet_sign(boy_chart, "Moon")
    g_venus = find_planet_sign(girl_chart, "Venus")
    if not b_moon or not g_venus: return 0
    
    rel = get_relative_dist(b_moon, g_venus)
    if rel in [1, 5, 9]: return 4  # Smooth flow
    if rel in [6, 8]: return -4    # Emotional drain
    return 0

#---------------------------
# Scoring related logic
#-------------------------
# Out of main 100 points
final_rank_contributors = {
    #40 points to Ashtakoot
    #20 points to Dashakoot
    #10 points to Doshas (Manglik, Shadashtak) - No Doshas score higher here.
    #15 points from Boy personal strength.
    #15 points from Chemistry
    "ashtakoot" : {"min":0, "max":36, "weight":40},
    "dashakoot" : {"min":0, "max":36, "weight":20},
    "doshas":{"min":0, "max":10, "weight":10},
    "boy_personal_strength":{"min":0, "max":70, "weight":15},
    "chemistry": {"min":0, "max":30, "weight":15}
}

boy_personal_strength = {
    #10 points to Seventh House
    #10 points to Seventh Lord
    #10 points to planet dignity
    #15 points to Boy Venus score
    #5 points to Boy jupiter score
    #10 points navamsa 7th lord
    #10 points navamsa lagna
    "boy_seventh_house" : {"min":-10, "max":10, "weight":10},
    "boy_seventh_lord" : {"min":-10, "max":10, "weight":10},
    "boy_planet_dignity" : {"min":-10, "max":10, "weight":10},
    "boy_venus_score" : {"min":-6, "max":6, "weight":15},
    "boy_jupiter_score" : {"min":-6, "max":6, "weight":5},
    "boy_navamsa_7th_lord_score": {"min":-4, "max":4, "weight":10},
    "boy_navamsa_lagna_score": {"min":-6, "max":6, "weight":10}

}
chemistry = {
    "moon_distance_score" : {"min":0, "max":7, "weight":10},
    "venus_mars_score": {"min":-6, "max":6, "weight":10},
    "moon_venus_score": {"min":-4, "max":4, "weight":10},
}

def weighted_scoring(score_definition:dict,scores:dict):
    #Scale and apply weight to score ingredients as per definition dictionary
    total = 0
    for score_cat, cat_def in score_definition.items():
        score_val = scores[score_cat]
        r_min = cat_def["min"]
        r_max = cat_def["max"]
        r_range = r_max - r_min
        weight = cat_def["weight"]
        base = 0 if r_min >= 0 else weight/2
        weighted_score = (score_val*weight/r_range) + base
        total += weighted_score
        #print(f"{score_cat}: range:{r_range}, raw:{score_val}, weighted:{weighted_score}, running Total:{total}")
        
    return total

def overall_scoring(final_rank_contributors, boy_personal_strength, chemistry, scores):
    #Calculate ingredinets firts, followed by the final.
    chemistry_score = weighted_scoring(chemistry,scores)
    scores["chemistry"] = chemistry_score
    boy_personal_score = weighted_scoring(boy_personal_strength,scores)
    scores["boy_personal_strength"] = boy_personal_score
    total = int(weighted_scoring(final_rank_contributors,scores))
    scores["total"] = max(0, min(100, round(total)))
    return scores


def advanced_compatibility(boy, girl, api, profile_number):
    """
    Final Scoring Engine (Max 100).
    Weights: 
    - Guna Milan (Ashtakoot/Dashakoot): 40%
    - Red Flag Penalties: Variable
    - D1 Strength & Synastry: 40%
    - D9 (Future/Fruit): 20%

    a "Three-Layer Filter":

    Layer 1 (The Social Bond): Uses Ashtakoot to see if their temperaments and families match.

    Layer 2 (The Personal Strength): Checks if the individuals have "strong" marriage houses (7th House/D9) in their own right.

    Layer 3 (The Chemistry): Checks the physical and emotional "spark" by comparing the relative positions of Venus, Mars, and the Moon.

    Architecture:
    - Guna (Base): 40 pts
    - Dosha (Red Flags): Subtractive
    - Strength (Personal): 30 pts
    - Synastry (Spark): 20 pts
    - Navamsa (Future): 10 pts

    Input: 
       = boy/girl: Dictionary wth D1, D9 charts for now.
       = api:
            - Ashtakoot Points - int
            - Dashakoot Points - int
            - "Bhakoot Dosha":  True
            - "Nadi Dosha": True
            - "Manglik Dosha Boy"] != api["Manglik Dosha Girl"]:
            - Rajju Dosha"

    """

    logger = logging.getLogger("mcp_server")
    logger.info(f"Inside advanced_compatibility for profile:{profile_number} boy:{boy}")

    scores = {}
    boy_basic_astro_for_logging = {}

    boy_d1, girl_d1 = boy["D1"], girl["D1"]
    boy_d9, girl_d9 = boy["D9"], girl["D9"]
  
    #-----
    #     Layer 1 (The Social Bond): Uses Ashtakoot to see if their temperaments and families match.
    #-----

    # 1. BASE KOOT POINTS (Weight: ~40% of total potential)
    # Using both Ashtakoot (Mental/General) and Dashakoot (South Indian depth)
    ashtakoot_points = api.get("Ashtakoot Points", 0)
    scores["ashtakoot"] = ashtakoot_points
    dashakoot_points = api.get("Dashakoot Points", 0)
    scores["dashakoot"] = dashakoot_points

    # 2. DOSHA PENALTIES (Critical Red Flags)
    
    boy_asc = get_asc_sign(boy_d1)
    boy_basic_astro_for_logging["Lagna Rashi"] = next((k for k, v in SIGN_MAP.items() if v == boy_asc), None)

    girl_asc = get_asc_sign(girl_d1)

    non_canceled_lagna_shadashtak_yog = False

    lagna_shadashtak_val = check_lagna_shadashtak(boy_asc, girl_asc)

    is_shadashtak_cancelled_val = is_shadashtak_cancelled(boy_asc, girl_asc)
    #is_shadashtak_cancelled_val is same as Graha Matri, or not.

    lagna_shadashtak_reporting = ""
    
    if lagna_shadashtak_val == 0:
        lagna_shadashtak_reporting = f"Compatible,score={lagna_shadashtak_val}"
    else:
        #A NON-ZERO shadhashtak yog, let's check for cancellation.
        if is_shadashtak_cancelled_val:
            lagna_shadashtak_reporting = f"Shadashtak-{lagna_shadashtak_val} detected but Cancelled by Lord Friendship"
        else:
            non_canceled_lagna_shadashtak_yog = True
            lagna_shadashtak_reporting = f"Critical Shadashtak-{lagna_shadashtak_val} detected, with NO Lord Friendship"
    api["non_canceled_lagna_shadashtak_yog"] = non_canceled_lagna_shadashtak_yog

    #Checking for Lagni or Dashamat Shani case.
    #{"status": f"Shani in H{house} (Rigid Temperament)", "penalty": -4}
    #def shani_placement_score(d1_chart, d9_chart, planets):
    shani_placement_dict = shani_placement_score(boy_d1, boy_d9, boy["planets"])
    logger.info(f'Got shani placement check:{shani_placement_dict} for profile number:{profile_number}')

    dosha_points = dosha_score(api, shani_placement_dict)
    scores["doshas"] = dosha_points

    

    #Treating Nadi Dosha Separately.
    #We need rashi, nakshatra, charan to be passed to the routine.
    boy["rashi"] = SIGN_MAP[boy["astro"]["moonsign"]]
    boy_basic_astro_for_logging["Moon Sign"] = boy["astro"]["moonsign"]

    girl["rashi"] = SIGN_MAP[girl["astro"]["moonsign"]]
    #It is Moon planet's placement.
    boy["nakshatra"] =  next((planet["nakshatra"] for planet in boy["planets"] if planet["name"]=="Moon"),None)
    boy["charan"] =  next((planet["nakshatra_pada"] for planet in boy["planets"] if planet["name"]=="Moon"),None)
    boy_basic_astro_for_logging["Nakshatra"] = boy["nakshatra"]
    boy_basic_astro_for_logging["Charan"] = boy["charan"]



    girl["nakshatra"] =  next((planet["nakshatra"] for planet in girl["planets"] if planet["name"]=="Moon"),None)
    girl["charan"] =  next((planet["nakshatra_pada"] for planet in girl["planets"] if planet["name"]=="Moon"),None)
   
    if boy["rashi"] and girl["rashi"] and boy["nakshatra"] and boy["charan"] and girl["nakshatra"] and girl["charan"]:
        logger.info(f'Entering Nadi dosha checking: Boy Rashi:{boy["astro"]["moonsign"]}({boy["rashi"]}),Girl Rashi:{girl["astro"]["moonsign"]}({girl["rashi"]}),Boy Nakshatra:{boy["nakshatra"]},Girl Nakshatra:{girl["nakshatra"]},Boy Charan:{boy["charan"]},Girl Charan:{girl["charan"]}, Profile:{profile_number}')
        nadi_dosha = refined_nadi_check(boy, girl, profile_number)
        logger.info(f'Nadi dosha: Boy Nadi:{nadi_dosha["boy_nadi"]}, Girl Nadi:{nadi_dosha["girl_nadi"]},Boy Rashi:{boy["astro"]["moonsign"]}({boy["rashi"]}),Girl Rashi:{girl["astro"]["moonsign"]}({girl["rashi"]}),Boy Nakshatra:{boy["nakshatra"]},Girl Nakshatra:{girl["nakshatra"]},Boy Charan:{boy["charan"]},Girl Charan:{girl["charan"]}, Result:{nadi_dosha["status"]}, penalty:{nadi_dosha["penalty"]}, Profile:{profile_number}')
    else:
        #{"status": "Cancelled (Same Nak, Diff Rashi)", "penalty": 0}
        nadi_dosha["status"] = "Not Found"
        nadi_dosha["penalty"] = 0
        logger.error(f'Nadi dosha couldnt be done: Boy Rashi:{boy["astro"]["moonsign"]}({boy["rashi"]}),Girl Rashi:{girl["astro"]["moonsign"]}({girl["rashi"]}),Boy Nakshatra:{boy["nakshatra"]},Girl Nakshatra:{girl["nakshatra"]},Boy Charan:{boy["charan"]},Girl Charan:{girl["charan"]}, Result:{nadi_dosha["status"]}, penalty:{nadi_dosha["penalty"]}, Profile:{profile_number}')

    #Actual Penalty, Sicne it is part of Ashtakoot, don't double cancel?
    #score += nadi_dosha["penalty"]

    graha_maitri = graha_maitri_score(SIGN_MAP[boy["astro"]["moonsign"]], SIGN_MAP[girl["astro"]["moonsign"]])

    #-----
    #     Layer 2 (The Personal Strength): Checks if the individuals have "strong" marriage houses (7th House/D9) in their own right.
    #-----

    # 3. D1 CHART ANALYSIS (Individual Strength)
    # 7th House Content (Benefics vs Malefics)
    boy_d1_seventh_house_score = seventh_house_score(boy_d1)
    scores["boy_seventh_house"] = boy_d1_seventh_house_score

    #Disabling the Girl additions for now.
    girl_d1_seventh_house_score = seventh_house_score(girl_d1)
    #score += girl_d1_seventh_house_score
    
    # 7th Lord Placement (Is the ruler in a bad house 6,8,12?)
    # return {"ruler":ruler, "type": f"Critical-BENEFIC({ruler})", "score":-2}
    boy_d1_seventh_lord_score_dict = seventh_lord_score(boy_d1, get_asc_sign(boy_d1), profile_number, True)
    boy_d1_seventh_lord_score = boy_d1_seventh_lord_score_dict["score"]
    scores["boy_seventh_lord"] = boy_d1_seventh_lord_score
    lagna_seventh_lord_placement = boy_d1_seventh_lord_score_dict["type"]
   
    #Disabling the Girl additions for now.
    girl_d1_seventh_lord_score_dict = seventh_lord_score(girl_d1, get_asc_sign(girl_d1), profile_number, False)
    girl_d1_seventh_lord_score = girl_d1_seventh_lord_score_dict["score"]
    #score += girl_d1_seventh_lord_score

    # Planet Dignity (Exaltation/Debilitation)
    boy_d1_planet_dignity_score = planet_dignity_score(boy_d1)
    scores["boy_planet_dignity"] = boy_d1_planet_dignity_score

    #disabling the girl additions for now
    girl_d1_planet_dignity_score = planet_dignity_score(girl_d1)
    #score += girl_d1_planet_dignity_score

    """
    The Role of Venus and Jupiter
    In a compatibility engine, these planets represent the "capacity to love" and the "quality of the partner":

    For the Boy: Venus represents the Wife. If his Venus is in a "Bad House" (6, 8, 12), it suggests challenges in his marital experience or the health/nature of the spouse.

    For the Girl: Jupiter represents the Husband. If her Jupiter is in a "Bad House," it suggests similar challenges regarding the spouse.

    For Both: Venus remains the general indicator of romance and sexual harmony. A girl with a well-placed Venus is considered to have a high capacity for creating a harmonious home.
    """

    # --- D1 Karaka Analysis ---

    # Venus is the 'Wife' indicator in the Boy's chart
    boy_d1_venus_score = planet_house_score(boy_d1, "Venus") 
    scores["boy_venus_score"] = boy_d1_venus_score

    # Jupiter is the 'Husband' indicator in the Girl's chart
    girl_d1_jupiter_score = planet_house_score(girl_d1, "Jupiter") 
    #score += girl_d1_jupiter_score

    # Venus is the general indicator of 'Harmony/Romance' for both
    # We include these but perhaps with slightly less weight, or keep them as is
    girl_d1_venus_score = planet_house_score(girl_d1, "Venus")
    #score += ( girl_d1_venus_score * 0.5) # Reduced weight as general indicator
    boy_d1_jupiter_score = planet_house_score(boy_d1, "Jupiter")
    scores["boy_jupiter_score"] = boy_d1_jupiter_score


    #-----
    #     Layer 3 (The Chemistry): Checks the physical and emotional "spark" by comparing the relative positions of Venus, Mars, and the Moon.
    #-----
    
    # 4. SYNASTRY (The Spark)
    logger.info(f'About to do moon_distance_score with boy sign:{boy["astro"]["moonsign"]}, girl sign:{girl["astro"]["moonsign"]} for profile number:{profile_number} ')
    moon_distance_score_val = moon_distance_score(SIGN_MAP[boy["astro"]["moonsign"]], SIGN_MAP[girl["astro"]["moonsign"]])
    scores["moon_distance_score"] = moon_distance_score_val

    venus_mars_score_val = venus_mars_score(boy_d1, girl_d1)
    scores["venus_mars_score"] = venus_mars_score_val

    moon_venus_score_val = moon_venus_score(boy_d1, girl_d1)
    scores["moon_venus_score"] = moon_venus_score_val

    #-----
    #     Layer 4 (Navamsa): The sustaining Power, Navamsa 7th lord and lagna strenth.
    #-----
    

    # 5. D9 NAVAMSA (The Sustaining Power)
    # Navamsa 7th Lord & Lagna Strength
    """
    In Vedic Astrology, the Navamsa (D9) Lagna represents the "fruit" of the tree. 
    While the D1 chart (Lagna) is the physical body and social identity, the D9 Lagna is the internal strength and the "hidden" potential of the marriage.
    Benefics (Jupiter, Venus) in the D9 Lagna suggest that the marriage matures well over time, whereas Malefics (Saturn, Mars, Rahu) suggest the marriage might face "hidden" internal friction after the initial "honeymoon" period.
    """
    #     # return {"ruler":ruler, "type": f"Critical-BENEFIC({ruler})", "score":-2}
    boy_navamsa_7th_lord_val_dict = navamsa_7th_lord(boy_d9, profile_number, True) 
    boy_navamsa_7th_lord_val = boy_navamsa_7th_lord_val_dict["score"]
    scores["boy_navamsa_7th_lord_score"] = boy_navamsa_7th_lord_val
    navamsa_seventh_lord_placement = boy_navamsa_7th_lord_val_dict["type"]
    
    girl_navamsa_7th_lord_val_dict = navamsa_7th_lord(girl_d9, profile_number, False)
    girl_navamsa_7th_lord_val = girl_navamsa_7th_lord_val_dict["score"]
    #score += girl_navamsa_7th_lord_val

    boy_navamsa_lagna_score = navamsa_lagna_score(boy_d9)
    scores["boy_navamsa_lagna_score"] = boy_navamsa_lagna_score

    girl_navamsa_lagna_score = navamsa_lagna_score(girl_d9)
    #score += girl_navamsa_lagna_score

    compatibility_result = {}
    # Normalize result to 0-100 scale
    scores = overall_scoring(final_rank_contributors, boy_personal_strength, chemistry, scores)
    compatibility_result["total_points"] = scores["total"]

    compatibility_result["match"] = "Use Own Threshold"
    compatibility_result["non_cancelled_shadashtak_yog"] = str(non_canceled_lagna_shadashtak_yog)
    compatibility_result["nadi_dosha"] = nadi_dosha["status"]
    compatibility_result["graha_maitri"] = graha_maitri
    compatibility_result["lagna_seventh_lord_placement"] = lagna_seventh_lord_placement
    compatibility_result["navamsa_seventh_lord_placement"] = navamsa_seventh_lord_placement
    compatibility_result["shani_placement"] = shani_placement_dict["status"]

   
    compatibility_result["brief"] = f'"Boy Basic Astro Details:{boy_basic_astro_for_logging} \n\
        Ashtakoot Points(Orig):{ashtakoot_points} \n\
        Dashakoot Points(Orig):{dashakoot_points} \n\
        Dosha Points:{dosha_points}[Nadi:{nadi_dosha["status"]}(Boy Nadi:{nadi_dosha["boy_nadi"]}, Girl Nadi:{nadi_dosha["girl_nadi"]}), Rajju:{api.get("Rajju Dosha")}, Bhakoot:{api.get("Bhakoot Dosha")}, MB:{api.get("Manglik Dosha Boy")}, MG:{api.get("Manglik Dosha Girl")}, Lagna Shadashtak:{lagna_shadashtak_reporting}], \n\
        Graha Matri(For Info/Factored in Ashtakoota): {graha_maitri}, \n\
        Boy Personal(Seventh House:{boy_d1_seventh_house_score}, Seventh Lord:{boy_d1_seventh_lord_score}, Planet Dignity:{boy_d1_planet_dignity_score}, Venus:{boy_d1_venus_score}, Jupiter:{boy_d1_jupiter_score * 0.5}) \n\
        Girl Personal(Seventh House:{girl_d1_seventh_house_score}, Seventh Lord:{girl_d1_seventh_lord_score}, Planet Dignity:{girl_d1_planet_dignity_score}, Jupiter:{girl_d1_jupiter_score}, Venus:{girl_d1_venus_score * 0.5}) \n\
        Synastry(Moon:{moon_distance_score_val}, Venus-Mar:{venus_mars_score_val}, Moon-Venus:{moon_venus_score_val}) \n\
        Navamsa(Boy(7th Lord:{boy_navamsa_7th_lord_val}, Lagna:{boy_navamsa_lagna_score}) Girl(7th Lord:{girl_navamsa_7th_lord_val}, Lagna:{girl_navamsa_lagna_score})) \
        Overall Scores:{scores} \
        "'

    return compatibility_result