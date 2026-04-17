import json
import os
from typing import List
from mcp.server.fastmcp import FastMCP
import requests
from playwright.sync_api import sync_playwright
from playwright.async_api import async_playwright
import asyncio
from rapidfuzz import fuzz
from metaphone import doublemetaphone
import re
import string
import base64
from requests.auth import HTTPBasicAuth
from datetime import datetime
from datetime import date
from astro_utils_v2 import advanced_compatibility
import csv


import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
    handlers=[
        logging.FileHandler("mcp_server.log")
    ]
)

logger = logging.getLogger("mcp_server")

LOGIN_URL = "https://www.anuroopwiwaha.com/Login.aspx"
USERNAME = "kulkarni.mrunal27@gmail.com"
PASSWORD = "Ag94sj"


port = int(os.environ.get("PORT", 8000))



# Initialize FastMCP server
#mcp = FastMCP("research", port=8001)
mcp = FastMCP(
    "profile_server",
    host="0.0.0.0",
    port=port
)

# Initialize FastMCP server
#mcp = FastMCP("research")

def switch_log_file(filter_name, profile_data_version, fetch_type):
    logger = logging.getLogger("mcp_server")

    for h in logger.handlers[:]:
        logger.removeHandler(h)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    log_file = f"profiles_data/{profile_data_version}/logs/{filter_name}/{fetch_type}/run_{timestamp}.log"
    os.makedirs(os.path.dirname(log_file), exist_ok=True)

    handler = logging.FileHandler(log_file)

    formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s - %(message)s"
    )
    handler.setFormatter(formatter)

    logger.addHandler(handler)
    logger.setLevel(logging.INFO)

    logger.info(f"Switched logging to {log_file}")

    return log_file

    
MAX_CHARS = 12000
PROFILE_FIELDS = {
    "Profile Number":"lbl_profile_id",
    "Full Name": "lbl_full_name",
    "Blood Group": "lbl_blood_group",
    "Height":"lbl_height",
    "DOB":"lbl_dob",
    "Age":"lbl_hage",
    "Birth Time":"lbl_birth_time",
    "Birth Place":"lbl_birth_place",
    "Family City": "lbl_famiycity",
    "Family State": "lbl_famiystate",
    "Family Country": "lbl_familycountry",
    "Interest": "ContentPlaceHolder1_span_ExpressInterestMessage",

    "Education":"lbl_education",
    "Working Field":"lbl_workfield",
    "Company":"lbl_workplace",
    "Currency":"lbl_currency",
    "Annual Income": "lbl_annualIncome",
    "Work City":"lblWorkLocation",
    "Family Income":"lblFamilyAnnualIncome",
    "Family Status":"lbl_financialSts",
    "Father's Designation":"lbl_fdesignation",
    "Real Estate":"lblFamilyRealEstate",
    "Home":"lblFamilyHome",
    "Vehicle":"lblFamilyVehicleType",

    "Cast":"lbl_caste",
    "Sub Cast":"lbl_Sub_caste",
    "Religion":"lbl_religion",
    "Raas":"lbl_rashi",
    "Nakshatra": "lbl_nakshatra",
    "Charan":"lbl_charan",
    "Gan":"lbl_gan",
    "Nadi":"lbl_nadi",
    "Gotra":"lbl_gotra",
    "Mangal":"lbl_mangal",


    "About Me": "lbl_about_myself",
    "How I Describe Myself": "lblDescribeMyself",
    "Marital Status": "lbl_marital_sts",
    "Mother Tongue": "lblMotherTongue",
    "Diet": "lbl_diet",
    "Drink": "lbl_drink",
    "Smoke": "lbl_smoke",
    "Hotelling":"lbl_hoteling",
    "Pubbing": "lbl_party",
    "Priorities": "lbl_Priorities",
    "Hobbies": "lbl_Hobbies",
    "Other Hobbies": "lbl_OtherHobbies",
    "Sports and Fittness": "lbl_Sports",
    "About Family": "lbl_AboutFamily",
    "Parents Inter Caste Marriage": "lbl_ParentIntercasteMarriage",
    "Parents Living Separately": "lblParentlivingsep",
    "Cooking Skills": "lbl_CookingSkills",
    "Expected Marital Status": "lbl_expectMaritualsts",
    "Expected Marital Status(Preference)": "lbl_preferences_maritalstatus",
    "Expected Caste": "lbl_expectCaste",
    "Expected Caste(Preference)": "lbl_preferences_caste",
    "Expected Sub Caste":"lbl_expectSubcaste",
    "Expected Sub Caste(Preference)": "lbl_preferences_subcaste",
    "Expected Min Age": "lbl_expect_min_age",
    "Expected Max Age": "lbl_expect_max_age",
    "Expected Age(Preference)": "lbl_preferences_age",
    "Expected Education Level":"lblEducationLevel",
    "Expected Education Level(Preference)":"lbl_preferences_edulevel",
    "Expected Education": "lbl_expectEdu",
    "Expected Education(Preference)": "lbl_preferences_edu",
    "Expected Working Partner": "lbl_expectWorkingPartner",
    "Expected Working Partner(Preference)": "lbl_preferences_workingpartner",
    "Expected Occupation":"lbl_expectOccupation",
    "Expected Occupation(Preference)": "lbl_preferences_Occupation",
    "Expected Work Country":"lblWorkLocationCountry",
    "Expected Work Country(Preference)":"lbl_preferences_workcountry",
    "Expected Work State": "lblWorkLocationState",
    "Expected Work State(Preference)": "lbl_preferences_workstate",
    "Expected Work City": "lblWorkLocationCity",
    "Expected Work City(Preference)": "lbl_preferences_workCity",
    "Expected Parent Country":"lblParentCountry",
    "Expected Parent Country(Preference)":"lbl_preferences_parentCountry",
    "Expected Parent State": "lblParentState",
    "Expected Parent State(Preference)": "lbl_preferences_parentstate",
    "Expected Parent City": "lblParentCity",
    "Expected Parent City(Preference)": "lbl_preferences_parentcity",
    "Expected Diet": "lbl_expectDiet",
    "Expected Diet(Preference)": "lbl_preferences_diet",
    "Expected Smoking Habit": "lbl_expectSmoke",
    "Expected Smoking Habit(Preference)": "lbl_preferences_smoke",
    "Expected Drinking Habit": "lbl_expectDrink",
    "Expected Drinking Habit(Preference)": "lbl_preferences_drink",
    "Expected Hotelling": "lblHoteling",
    "Expected Hotelling(Preference)": "lbl_preferences_hoteling",
    "Expected Pubbing": "lblPartying",
    "Expected Pubbing(Preference)": "lbl_preferences_partying",
    "Expected Cooking Skill": "lbl_expectCook",
    "Expected Cooking Skill(Preference)": "lbl_preferences_cooking",
    "Expected Financial Background": "lbl_expectfinancialBackground",
    "Expected Financial Background(Preference)": "lbl_preferences_finBackground",
    "Expected Family Values": "lbl_expectFamilyValues",
    "Expected Family Values(Preference)": "lbl_preferences_familyvalues",
    "Expected Religon": "lbl_religionExpectation",
    "Expected Religon(Preference)" : "lbl_preferences_religion",
    "Expected Mother Tongue": "lbl_MotherTongueExpectation",
    "Expected Mother Tongue(Preference)": "lbl_preferences_Mothertongue",
    "Expected Annual Income": "lbl_ExpectedAnnualIncomeExpectation",
    "Expected Annual Income(Preference)": "lbl_preferences_expected_annual_income",
    "Expected Other Things": "lbl_otherExpectation"

}

OWN_PROFILE_MISMATCH_FIELDS = {
    "lbl_religionExpectation": "lbl_expectReligion",
    "lbl_MotherTongueExpectation":"lbl_expectMotherTongue",
    "lbl_ExpectedAnnualIncomeExpectation" :"lbl_expectExpectedAnnualIncome",
    "lbl_religion" : "lbl_Religion"
}

class SessionManager:

    def __init__(self):
        self.browser = None
        self.context = None
        self.page = None
        self.lock = asyncio.Lock()

    async def login(self, username: str, password: str):

        async with self.lock:

            if self.context is not None:
                return

            playwright = await async_playwright().start()

            self.browser = await playwright.chromium.launch(headless=True,
                                                            args=[
                                                            "--no-sandbox",
                                                            "--disable-dev-shm-usage",
                                                            "--disable-gpu"
                                                            ])
            self.context = await self.browser.new_context()
            self.page = await self.context.new_page()

            await self.page.goto(LOGIN_URL)

            await self.page.fill(
                "#ContentPlaceHolder1_txtUserName",
                username
            )

            await self.page.fill(
                "#ContentPlaceHolder1_txtPassword",
                password
            )
            await self.page.click("#ContentPlaceHolder1_btnSubmit")

            await self.page.wait_for_load_state("networkidle")

            print("Login successful")

class ProfileScraper:

    def __init__(self, session):
        self.session = session

    def parse_date(self, date_str):

        replacements = {
            "Sept": "Sep"
        }

        for k, v in replacements.items():
            date_str = date_str.replace(k, v)

        formats = ("%d-%b-%Y", "%d-%B-%Y")

        for fmt in formats:
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue

        raise ValueError(f"Unknown date format: {date_str}")
    
    def parse_time(self, time_str):

        time_str = time_str.strip()

        # Fix invalid combinations like "13:26:30 PM" or "20:05:00 PM"
        match = re.match(r"^(\d{1,2}):", time_str)
        if match:
            hour = int(match.group(1))
            if hour == 0 or hour > 12:
                time_str = re.sub(r"\s*(AM|PM)$", "", time_str)

        formats = (
            "%I:%M:%S %p",
            "%I:%M %p",
            "%H:%M:%S",
            "%H:%M"
        )

        for fmt in formats:
            try:
                return datetime.strptime(time_str, fmt)
            except ValueError:
                continue

        raise ValueError(f"Unknown time format: {time_str}")
    
    async def wait_for_profiles(self, page):

        previous = 0

        while True:
            count = await page.locator("#mainProfiles .prof_nm").count()

            if count == previous and not previous == 0:
                return count

            logger.info(f"Waiting for profiles to load in listing page: new count:{count}, previous:{previous}")

            previous = count
            await page.wait_for_timeout(500)
    
    async def get_and_parse_profile_listing_page(self, url:str, page_no, meta_fetch: bool = False):

        page = await self.session.context.new_page()

        await page.set_viewport_size({"width": 1366, "height": 768})

        await page.goto(url, timeout=60000)

        await page.wait_for_selector(".irs.js-irs-0 .irs-line", timeout = 60000)

        #Let's loop few times to try getting max results?
        trial = 0
        while trial < 3:
            await self.wait_for_profiles(page)
            
            # Max Results handling.
            track = page.locator(".irs.js-irs-0 .irs-line")

            box = await track.bounding_box()

            await page.mouse.click(
                box["x"] + box["width"] - 3,
                box["y"] + box["height"] / 2
            )
        
            await self.wait_for_profiles(page)

            #Check if slider did actually moved.
            value = await page.locator(".irs.js-irs-0 .irs-single").inner_text()

            logger.info(f"Did Max results action, got:{value}, for url:{url}")
            if int(value) == 1000:
                logger.info(f"Got successful in max results achieving in trial:{trial}")
                break

            trial += 1

        #Now let's click the required page:
        await page.evaluate(f"""
            (page) => {{
                const el = document.querySelector("a.go-to-page");
                if (el) {{
                    el.setAttribute("data-page", page);
                    el.click();
                }}
            }}
            """, page_no)
 
        await page.wait_for_selector(
                f"#paginationup li.active a[data-page='{page_no}']", timeout=60000)

        active_page = await page.locator(
            "#paginationup li.active a.go-to-page"
            ).get_attribute("data-page")

        logger.info(f"In Listing page fetch, navigation to page:{page_no} , got:{active_page}:")

        pages = await page.eval_on_selector_all(
                "#paginationup a.go-to-page",
                "els => els.map(e => e.dataset.page)"
                )

        logger.info(f"In Listing page fetch, got overall nav pages:{pages}")

        if meta_fetch:
            #Require only the max page
            max_page = max([int(page) for page in pages])
            logger.info(f"In listing page Meta fetch, got max page:{max_page}, for url:{url}")
            return max_page

        await self.wait_for_profiles(page)


        # wait for profiles
        await page.wait_for_selector("#mainProfiles .prof_nm")

        await page.wait_for_timeout(1500)

        """ await page.wait_for_function(
               "() => document.querySelectorAll('#mainProfiles .prof_nm').length > 15"
            ) """
        
        profile_urls = await page.eval_on_selector_all(
                    "#mainProfiles .prof_nm a",
                    "els => els.filter(e => e.offsetParent !== null).map(e => e.href)"
                    )

        """ profile_urls = await page.eval_on_selector_all(
                        "#mainProfiles .prof_nm a",
                        "elements => elements.map(e => e.href)"
                        ) """

        await page.close()
        return profile_urls


    async def scrape_profile(self, url: str, excel_format: bool, astro_required: bool, is_login_profile:bool):
        try:
            return await self.scrape_profile_inner(url, None, excel_format, astro_required, is_login_profile)
        except:
            logger.exception(f"Encountered Exception in scrape_profile:{url}")
            return {}
        
    async def scrape_reference_profile(self, profile:dict):
        try:
            return await self.scrape_profile_inner(None, profile)
        except:
            logger.exception(f'Encountered Exception in scrape_reference_profile:{profile["Member Id"]}')
            return {}

    def match_making_error_case(self, extracted):
        extracted["Ranking Points"] = "0"
        extracted["Kundali Match"] = "Not Known"
        extracted["Graha Maitri"] = "Not Found"
        extracted["Kundali Detailed Report"] = "Couldn't Find"
        extracted["Kundali Brief"] = "Couldn't Find"
        extracted["Non Cancelled Shadashtak Yog"] = "Not Found"
        extracted["Nadi Dosha"] = "Not Found"
        extracted["Lagna Seventh Lord Placement"]="Not Found"
        extracted["Navamsa Seventh Lord Placement"]="Not Found"

    async def scrape_profile_inner(self, url: str, profile:dict = None, excel_format:bool = True, astro_required: bool =True, is_login_profile:bool = False):
        
        #Usimg this same routine for reference profiles, most of data is available, by hand data entry and coming as profile.
        #We need the city detection + match making calculations.

        is_reference_profile_scrape = False
        
        if url and not profile:
            logger.info(f"Entered scrape_profile_inner for url:{url}")
        else:
            is_reference_profile_scrape = True
            logger.info(f'Entered scrape_profile_inner for REFERENCE Profile with Id:{profile["Member Id"]}')

        if not is_reference_profile_scrape:

            page = await self.session.context.new_page()

            await page.goto(url, timeout=60000)

            #Need to handle the case of deleted profile.

            try:
                msg_locator = page.locator("#lblMsg")
                await msg_locator.wait_for(timeout=3000)

                if await msg_locator.is_visible():
                    text_msg = await msg_locator.inner_text()
                    if text_msg.startswith("This profile is no longer available"):
                        logger.info(f"Detected a case of profile deactivated:{url}, skipping it")
                        return {}

            except:
                logger.info(f"Entered exception part of profile deactivate check {url}")

            #html = await page.content()

            # wait for DOB element
            trial = 0
            while trial < 3:
                try:
                    if not is_login_profile:
                        await page.wait_for_selector("#lbl_dob", timeout=60000)
                    else:
                        #ContentPlaceHolder1_
                        await page.wait_for_selector("#ContentPlaceHolder1_lbl_dob", timeout=60000)
                except:
                    logger.info(f'scrape_profile_inner Got a timeout in waiting for url:{url} trial:{trial}')
                trial += 1
            
            extracted = {}

            for key,value in PROFILE_FIELDS.items():
                if not is_login_profile:
                    extracted_text = await page.inner_text("#"+value)
                elif not key in ["Family City", "Family State", "Family Country", "Interest"]:
                    if not "ContentPlaceHolder1_" in value:
                        #Some Keys are named differently in UI for OWn Logged in Page.
                        if value in OWN_PROFILE_MISMATCH_FIELDS.keys():
                            value = OWN_PROFILE_MISMATCH_FIELDS[value]
                        extracted_text = await page.inner_text("#ContentPlaceHolder1_"+value)
                    else:
                        extracted_text = await page.inner_text("#"+value)

                if key == "Full Name":
                    boy_full_name = extracted_text.strip()
                    if excel_format:
                        extracted_text = f'=HYPERLINK("{url}","{extracted_text}")'
                extracted[key] = extracted_text.strip() if extracted_text else "NA"
            
            #Separate handling of Family City, State and Country
            if is_login_profile:
                family_c_s_country = await page.inner_text("#ContentPlaceHolder1_lblFamily")
                family_c_s_country = family_c_s_country.replace("(Family)", "").strip()
                family_c_s_country = family_c_s_country.replace("<br>", "").strip()
                family_c_s_country = family_c_s_country.replace('"', "").strip()
                family_c_s_country = family_c_s_country.split(",")
                extracted["Family City"] = family_c_s_country[0]
                extracted["Family State"] = family_c_s_country[1]
                extracted["Family Country"] = family_c_s_country[2]

        else:
            #This Reference fetch, so most data is simily copied.
            extracted = {k:v for k,v in profile.items()}
            hyperlinked_boy_full_name = extracted["Full Name"].strip()
            boy_full_name = hyperlinked_boy_full_name.split('","')[1].replace('")', "")

        #await browser.close()

        if not is_reference_profile_scrape:
            today = date.today()
            # Format the date as a string in dd/mm/yyyy format
            extracted["Date"] = today.strftime("%d/%m/%Y")
            if "member_id=" in url:
                member_str = url.split("member_id=")[1]
                numbers_as_strings = re.findall(r'\d+', member_str)
                # Convert the list of strings to a list of integers
                numbers_as_ints = [int(num) for num in numbers_as_strings]
                extracted["Member Id"] = str(numbers_as_ints[0])
            else:
                extracted["Member Id"] = "SELF"
        
            #soup = BeautifulSoup(html, "html.parser")

            #dob = soup.find("span", {"id": "lbl_dob"})
            gallery_urls = await page.eval_on_selector_all(
                    "#ContentPlaceHolder1_imggallery a.fancybox",
                    """
                    elements => {
                        let main = null;
                        let others = [];

                        elements.forEach(e => {
                            const style = e.getAttribute("style") || "";

                            if (!style.includes("display:none") && main === null) {
                                main = e.href;
                            } else {
                                others.push(e.href);
                            }
                        });

                        return main ? [main, ...others] : others;
                    }
                    """
                )
            #Gallery handling, let's add 4 photos
            for i in range(4):
                if i < len(gallery_urls):
                    if excel_format:
                        if i == 0:
                            extracted[f"Photo {i+1}"] = f'=HYPERLINK("{gallery_urls[i]}", IMAGE("{gallery_urls[i]}"))' if gallery_urls[i] else "NA"
                        else:
                            extracted[f"Photo {i+1}"] = f'=HYPERLINK("{gallery_urls[i]}", "Photo {i+1}")' if gallery_urls[i] else "NA"
                    else:
                        extracted[f"Photo {i+1}"] = gallery_urls[i] if gallery_urls[i] else "NA"
                else:
                    extracted[f"Photo {i+1}"] = "NA"

            extracted["url"] = url
        
        #Get the Boy's city to lat,long & his detected city.
        try:
            #Adding Family State in detecting city, the Aurangabad going to Bihar case.
            detected_city = city_lat_long_wrapper(extracted["Birth Place"], extracted["Family State"], extracted["Family Country"])
        except:
            detected_city = {}
            detected_city["place"] = "Not Found"
            detected_city["latitude"] = "Not Found"
            detected_city["longitude"] = "Not Found"
            logger.error("In scrape_profile entered no detected city case: %s, %s",extracted["Profile Number"], extracted["Member Id"])

        if not detected_city["place"] == "Not Found":
            extracted["Detected City"] = detected_city["place"]
            extracted["Detected Lat"] = detected_city["latitude"]
            m_lat = detected_city["latitude"]
            extracted["Detected Long"] = detected_city["longitude"]
            m_lon = detected_city["longitude"]


        if detected_city["place"] == "Not Found":
            #no point in going for kundali matching.
            self.match_making_error_case(extracted)
            logger.error("In scrape_profile entered no detected city case, hence kundali processing not done: %s %s",extracted["Profile Number"],extracted["Member Id"])
        
        #Next get the kundali matching details.
        date_str = extracted["DOB"]
        time_str = extracted["Birth Time"]
        logger.info("Before going to Kundali processing DOB %s and Birth Time %s", extracted["DOB"],extracted["Birth Time"])

        try:
            if astro_required and not date_str.strip() == "NA" and not time_str.strip() == "NA":
                if len(date_str.strip()) > 0 and not detected_city["place"] == "Not Found":
                    dt = self.parse_date(date_str) #datetime.strptime(date_str, "%d-%b-%Y")

                    m_day = dt.day
                    m_month = dt.month
                    m_year = dt.year
                
                    if len(time_str.strip()) > 0:

                        t = self.parse_time(time_str) #datetime.strptime(time_str, "%I:%M:%S %p")

                        m_hour = t.hour
                        m_min = t.minute
                        m_sec = t.second
                        
                        report = match_making_divine(boy_full_name,detected_city["place"], m_day, m_month,m_year,m_hour,m_min,m_sec,m_lat,m_lon, extracted["Profile Number"])
                        if report["status"] == "Found":

                            extracted["Ranking Points"] = report["total_points"] 
                            extracted["Kundali Match"] = report["match"] 
                            extracted["Kundali Detailed Report"] = report['detailed']#f'{report["ashtakoota"]} -- {report["manglik"]} -- {report["dosha"]} -- {report["overall"]}'
                            extracted["Kundali Brief"] = report['brief'] #f'{report["is_match_good"]} -- {report["ashtakoota_percentage"]} -- {report["manglik_match_percentage"]} -- {report["rajju_match_percentage"]} -- {report["vedha_match_percentage"]} -- {report["match_percentage"]}'
                            extracted["Non Cancelled Shadashtak Yog"] = report["non_cancelled_shadashtak_yog"]
                            extracted["Lagna Seventh Lord Placement"]=report["lagna_seventh_lord_placement"]
                            extracted["Shani Placement"]=report["shani_placement"]
                            extracted["Navamsa Seventh Lord Placement"]=report["navamsa_seventh_lord_placement"]
                            extracted["Nadi Dosha"]=report["nadi_dosha"]
                            extracted["Graha Maitri"] = report["graha_maitri"]
                            logger.info("In scrape_profile match_making returned Found: %s %s",extracted["Profile Number"], extracted["Member Id"])
                            logger.info("In scrape_profile match_making returned Found: %s, %s, %s",extracted["Profile Number"],extracted["Member Id"], report)
                        else:
                            self.match_making_error_case(extracted)
                            logger.error("In scrape_profile match_making returned Not Found: %s %s",extracted["Profile Number"], extracted["Member Id"])
                    else :
                        self.match_making_error_case(extracted)
                        logger.error("In scrape_profile match_making skipped on birth time not there?: %s, %s, %s",extracted["Profile Number"], extracted["Member Id"], time_str)

                            
                else:
                    self.match_making_error_case(extracted)
                    logger.error("In scrape_profile match_making skipped on date not there or city not detected: %s, %s, %s",extracted["Profile Number"], extracted["Member Id"], date_str)
            else:
                self.match_making_error_case(extracted)
                logger.info(f'In scrape_profile match_making skipped on date NA{date_str} or birth time NA{time_str}, for profile_number:{extracted["Profile Number"]}, member: {extracted["Member Id"]}')

        except:
            self.match_making_error_case(extracted)
            logger.exception("In scrape_profile match_making block exception: %s %s",extracted["Profile Number"], extracted["Member Id"])

        
        if not is_reference_profile_scrape:   
            await page.close()
            logger.info(f"Reached end of scrape_profile_inner for url:{url}")
        else:
            logger.info(f'Reached end of scrape_profile_inner for REFERENCE FETCH of ID::{extracted["Member Id"]}')

        return extracted

session = SessionManager()
scraper = ProfileScraper(session)

@mcp.tool()
async def profile_login(username: str, password: str):
    """Login once and initialize browser session"""
    logger.info("Login Tool Started")

    await session.login(username, password)

    logger.info("Login Tool Done")

    return "Logged in successfully"

@mcp.tool()
def profile_header() -> list[str]:
    #print("\n\n REACHED profile header tool\n\n")
    logger.info("Profile Header Tool Started")
    
    header = [key for key in PROFILE_FIELDS.keys()]
    header[2:2] = ["Photo 1","Photo 2", "Photo 3", "Photo 4"]

    header.insert(0, "Member Id")
    header.insert(0, "Date")

    index_to_insert_after = header.index("Birth Place")
    insert_index = index_to_insert_after + 1 
    #header[insert_index:insert_index] = ["Detected City","Detected Lat","Detected Long"]
    header[insert_index:insert_index] = ["Detected City","Detected Lat","Detected Long"]

    index_to_insert_after = header.index("Family Country")
    insert_index = index_to_insert_after + 1 
    #header[insert_index:insert_index] = ["Ranking Points","Kundali Match","Kundali Brief"] 
    header[insert_index:insert_index] = ["Ranking Points","Non Cancelled Shadashtak Yog", "Nadi Dosha", "Shani Placement","Lagna Seventh Lord Placement", "Navamsa Seventh Lord Placement", "Graha Maitri", "Kundali Brief"]
    header.append("Kundali Detailed Report")

    logger.info("Profile Header Tool Done")


    return header

@mcp.tool()
async def scrape_profile(url: str, excel_format: bool, astro_required: bool, is_login_profile:bool):
    """Scrape one profile"""
    logger.info(f"Scrapping tool started for url:{url}")
    result = await scraper.scrape_profile(url, excel_format, astro_required, is_login_profile)
    logger.info(f"Scrapping tool over for url:{url}")


    return result


@mcp.tool()
async def scrape_reference_many(profiles_data: list):
    """Scrape many profiles concurrently"""
    logger.info(f"Scrapping Many REFERENCE PROFILES started for count:{len(profiles_data)}")

    tasks = []

    for profile in profiles_data:
        tasks.append(scraper.scrape_reference_profile(profile))

    results = await asyncio.gather(*tasks)

    logger.info(f"Scrapping Many REFERENCE PROFILES ended for count:{len(profiles_data)} and got result profiles of count:{len(results)}")


    return results

@mcp.tool()
async def scrape_many(urls: list[str]):

    """Scrape many profiles concurrently"""
    logger.info(f"Scrapping Many started for urls:{urls}")


    tasks = []

    for url in urls:
        tasks.append(scraper.scrape_profile(url))

    results = await asyncio.gather(*tasks)

    logger.info(f"Scrapping Many Ended")


    return results

def get_scrapped_profile_ids(profile_data_version):
    #Go through all available files in the dir.
    #collect all such ids.

    # Example usage (use a raw string for Windows paths)
    directory_to_scan = f'profiles_data/{profile_data_version}/scrapped_ids/' 
    member_ids = []

    try:
        for filename in os.listdir(directory_to_scan):
            full_path = os.path.join(directory_to_scan, filename)
            if ".json" in full_path and os.path.isfile(full_path):
                with open(full_path, 'r') as file:
                    mem_ids = json.load(file)
                    member_ids.extend(mem_ids)
    except FileNotFoundError:
        print("Directory not found.")

    logger.info(f"Got Scrapped Member Ids: {member_ids}")
    return member_ids

def get_scrapped_profile_ids_from_file(profile_data_version, file_name):
    #Go through all available files in the dir.
    #collect all such ids.

    # Example usage (use a raw string for Windows paths)
    full_path = f'profiles_data/{profile_data_version}/scrapped_ids/{file_name}' 
    member_ids = []

    try:
       
        if ".json" in full_path and os.path.isfile(full_path):
            with open(full_path, 'r') as file:
                mem_ids = json.load(file)
                member_ids.extend(mem_ids)

    except FileNotFoundError:
        logger.error(f"Scrapped Ids file {full_path} not found.")

    logger.info(f"Got Scrapped Member Ids: {member_ids}")
    return member_ids


def read_tsv_to_dict(file_path, start_row, end_row):
    results = []

    with open(file_path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f, delimiter='\t')

        for idx, row in enumerate(reader, start=1):
            if idx < start_row:
                continue
            if idx > end_row:
                break
            results.append(dict(row))

    return results

#arguments={ "filter_name": filter_name, "profile_data_version":profile_data_version, "file":file, "start_row":start_row, "end_row": end_row, "switch_log":switch_log})
@mcp.tool()
async def scrape_reference_profile_csv(filter_name:str, profile_data_version:str, file:str, start_row:int, end_row:int, switch_log:bool):
    if switch_log:
        log_file = switch_log_file(filter_name=filter_name,profile_data_version=profile_data_version,fetch_type="profiles")
    else:
        log_file = "dummy"

    logger.info(f"Started REFERENCE Profile Fetch from CSV dump file:{file}")
    #Get profiles data. Run City detection logic on it.
    #Then run the match making logic on it.

    file_path = f"profiles_data/references/{file}"
    
    profiles_data = read_tsv_to_dict(file_path, start_row, end_row)
    if len(profiles_data) == 0:
        logger.error(f'scrape_reference_profile: No ids found in file:{file}')
        return {"profiles":[], "log_file":log_file}
   
    results = await scrape_reference_many(profiles_data)
    
    return {"profiles":results, "log_file":log_file}

#"filter_name": filter_name, "profile_data_version":PROFILE_VERSION, "file":file, "switch_log":switch_log
@mcp.tool()
async def scrape_profile_refetch(filter_name:str,profile_data_version:str,file:str,switch_log:bool):
    if switch_log:
        log_file = switch_log_file(filter_name=filter_name,profile_data_version=profile_data_version,fetch_type="profiles")
    else:
        log_file = "dummy"

    logger.info(f"Started REFETCH of already scapped ids file:{file}")
    
    member_ids = get_scrapped_profile_ids_from_file(profile_data_version, file)
    if len(member_ids) == 0:
        logger.error(f'scrape_profile_refetch: No ids found in file:{file}')
        return {"profiles":[], "log_file":log_file}

    filtered_prof_urls = [f'https://www.anuroopwiwaha.com/user/MemberProfile.aspx?member_id={member_id}' for member_id in member_ids]    

    logger.info(f"Got {len(filtered_prof_urls)} number of member Ids from the file:{file}")
   
    if len(filtered_prof_urls) > 0:
        results = await scrape_many(filtered_prof_urls)
    else:
        results = []
        logger.error(f"No URLS retrieved for file:{file}")
    
    logger.info((f"Finised REFETCH scraping a file:{file}"))

    return {"profiles":results, "log_file":log_file}


@mcp.tool()
async def scrape_profile_listing_page(filter_name:str, profile_data_version:str, url:str, page_no:int, switch_log:bool):

    if switch_log:
        log_file = switch_log_file(filter_name=filter_name,profile_data_version=profile_data_version,fetch_type="profiles")
    else:
        log_file = "dummy"

    logger.info(f"Started scraping a profile listing page:{url}")
    try:
        profile_urls = await scraper.get_and_parse_profile_listing_page(url, page_no=page_no)
    except:
        logger.exception(f"Hit an exception while loading listing page:{url}")
        return {"profiles":[], "log_file":log_file}

    logger.info(f"Got {len(profile_urls)} number of profile URLS on the page")

    ## TODO: FILTER THE IDS WHICH HAVE BEEN SCRAPPED ALREADY!
    scrapped_ids = get_scrapped_profile_ids(profile_data_version)
    filtered_prof_urls = []
    for p_url in profile_urls:
        member_str = p_url.split("member_id=")[1]
        numbers_as_strings = re.findall(r'\d+', member_str)
        # Convert the list of strings to a list of integers
        numbers_as_ints = [int(num) for num in numbers_as_strings]
        member_id = str(numbers_as_ints[0])

        if not member_id in scrapped_ids:
            filtered_prof_urls.append(p_url)
    
   
    if len(filtered_prof_urls) > 0:
        results = await scrape_many(filtered_prof_urls)
    else:
        results = []
        if len([profile_urls]) == 0:
            logger.error(f"No URLS retrieved for listing page:{url}")
        else:
            logger.info(f"Posting scrapped id filtering, no new ids for member urls:{len(profile_urls)}")
    
    logger.info((f"Finised scraping a profile listing page:{url}"))

    return {"profiles":results, "log_file":log_file}



@mcp.tool()
async def scrape_profile_listing_page_metadata(filter_name:str, profile_data_version:str, url:str):
    
    switch_log_file(filter_name=filter_name,profile_data_version=profile_data_version,fetch_type="meta")

    logger.info(f"Started META scraping a profile listing page:{url}")
    try:
        max_pages = await scraper.get_and_parse_profile_listing_page(url, page_no=1, meta_fetch=True)
    except:
        logger.exception(f"Hit an exception while loading listing page Meta :{url}")
        return 0

    logger.info(f"Got {max_pages} as highest profile listing sub-page for the filter:{filter_name}")
    return max_pages

def normalize(text):
    text = text.lower()
    text = re.sub(r'[,]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def phonetic_tokens(text):
    words = normalize(text).split()
    return [doublemetaphone(w)[0] for w in words]


def phonetic_similarity(q, candidate):
    q_tokens = phonetic_tokens(q)
    c_tokens = phonetic_tokens(candidate)

    q_ph = " ".join(q_tokens)
    c_ph = " ".join(c_tokens)

    return fuzz.token_set_ratio(q_ph, c_ph)

@mcp.tool()
def city_lat_long_wrapper(city, family_state, country):
    #1. Try to get city resoultion with city and city+state combination.
    #2. If both match, then great - high confidence.
    #3. If not, then if only one gave result, go with that :(
    #4. If both gave result, drop the state from the resolved locations
    # then check, how close the city name is to remaining part. We need word count match + fuzzy match score 

    #special cases handling.
    #For "Indore", doing state as Madhya Pradesh, even though Family may be from Maha.
    if city.strip().lower() == "indore":
        family_state = "Madhya Pradesh" 

    only_city_resolved = False
    city_state_resolved = False

    if country.strip() == "NA":
        country = "India"

    try:
        only_city_resolved_loc = city_lat_long(city, country)
        if not only_city_resolved_loc["place"] == "Not Found":
            only_city_resolved = True
    except:
        logger.exception(f"Only City location resolution got exception:{city}, {country}")

    try:
        if not family_state.strip() == "NA":
            city_state_resolved_loc = city_lat_long(city + " " + family_state, country)
            if not city_state_resolved_loc["place"] == "Not Found":
                city_state_resolved = True
        else:
            logger.info(f"Skipping city+state combination location resolution for city:{city}, state:{family_state}")
    except:
        logger.exception(f"City+State location resolution got exception:{city}, {family_state}, {country}")
    
    if only_city_resolved and city_state_resolved:
        #Now check did they match?
        if only_city_resolved_loc["place"].strip() == city_state_resolved_loc["place"].strip():
            logger.info(f'Got best case situation of city/city+state resolution matching:{city}, {family_state}, {country}, Resolved:{only_city_resolved_loc["place"]}')
            return only_city_resolved_loc
        #now we have situation of they not matching.
        only_city_loc_splits = only_city_resolved_loc["place"].strip().split(",")
        only_city_loc_stripped = ",".join(only_city_loc_splits[:-1])
    
        city_state_loc_splits = city_state_resolved_loc["place"].strip().split(",")
        city_state_stripped = ",".join(city_state_loc_splits[:-1])
  
        only_city_loc_stripped_score = phonetic_fuzzy_sim_wrapper(only_city_loc_stripped, city)
        city_state_stripped_score = phonetic_fuzzy_sim_wrapper(city_state_stripped, city)
        #Now which one comes closer?
        if  only_city_loc_stripped_score > city_state_stripped_score:
            #go with city
            logger.info(f'Preferring Only City loc, only_city_loc_stripped:{only_city_loc_stripped}, Score:{only_city_loc_stripped_score}, Resolved:{only_city_resolved_loc["place"]}, city_state_stripped:{city_state_stripped}, Score:{city_state_stripped_score} city:{city}')
            return only_city_resolved_loc
        else:
            logger.info(f'Preferring City+State loc, only_city_loc_stripped:{only_city_loc_stripped}, Score:{only_city_loc_stripped_score}, city_state_stripped:{city_state_stripped}, Score:{city_state_stripped_score}, Resolved:{city_state_resolved_loc["place"]}, city:{city}')
            return city_state_resolved_loc
    elif only_city_resolved:
        logger.info(f'Only City loc Resolved, city:{city}, Resolved:{only_city_resolved_loc["place"]}')
        return only_city_resolved_loc
    elif city_state_resolved:
        logger.info(f'Only City+state loc Resolved, city:{city}, Resolved:{city_state_resolved_loc["place"]}')
        return city_state_resolved_loc
    else:
        logger.info(f'Both City and City+State Did not resolve, city:{city}, state:{family_state}, country:{country}')
        return only_city_resolved_loc



def phonetic_fuzzy_sim_wrapper(one, two):
    phonetic = phonetic_similarity(one, two)
    n_one = normalize(one)
    n_two = normalize(two)
    normal = 0.5 * fuzz.token_set_ratio(n_one, n_two) + 0.3 * fuzz.partial_ratio(n_one, n_two) + 0.2 * fuzz.ratio(n_one, n_two)        
    score = normal * 0.7 + phonetic * 0.3
    return score

def city_lat_long(city, country):
    # The API endpoint URL
    logger.info(f"city_lat_long started for city:{city} country:{country}")

    url = 'https://vedicrishi.in/api/city-search' # An example test API

    # The data payload as a Python dictionary
    payload = {
        "country": country, "name": city
    }

    # Make the POST request using the 'json' parameter
    response = requests.post(url, json=payload)

    # Check the response status code (201 means created)
    #print(f"Status Code: {response.status_code}")

    # Print the JSON response from the server
    best = {}
    best_score = 0

    if response.status_code == 200:
        #print("Response JSON:")
        #print(json.dumps(response.json(), indent=4))
        places = []
        for item in response.json():
            places.append(item)
            phonetic = phonetic_similarity(city, item["place"])
            n_city = normalize(city)
            n_place = normalize(item["place"])
            normal = 0.5 * fuzz.token_set_ratio(n_city, n_place) + 0.3 * fuzz.partial_ratio(n_city, n_place) + 0.2 * fuzz.ratio(n_city, n_place)
            
            score = normal * 0.7 + phonetic * 0.3

            if score > best_score:
                best_score = score
                best = {k:v for k,v in item.items()}
                best["score"] = best_score
                best["normal"] = normal
                best["phonetic"] = phonetic
                item["score"] = best_score
                item["normal"] = normal
                item["phonetic"] = phonetic
            else:
                item["score"] = score
                item["normal"] = normal
                item["phonetic"] = phonetic
        
    else:
        print(f"Request failed: {response.text}")
    
    if best_score >= 70:
        pass
    else:
        best["place"] = "Not Found"
        
    logger.info(f"city_lat_long ended for city:{city} country:{country}")

    return best
    
def remove_punctuation_regex(text):
    # string.punctuation contains '!"#$%&\'()*+,-./:;<=>?@[\\]^_`{|}~'
    # The pattern creates a character set of all punctuation marks.
    # re.escape ensures that any special characters in the punctuation string are handled correctly in the regex pattern.
    pattern = r"[{}]".format(re.escape(string.punctuation))
    # Replace all matches with an empty string
    return re.sub(pattern, "", text)

@mcp.tool()
def match_making_divine(m_fullname, m_place, m_day, m_month,m_year,m_hour,m_min,m_sec,m_lat,m_lon, profile_number):

    #Looks like API has issue with Dr. in the fullname?
    m_fullname = remove_punctuation_regex(m_fullname)

    logger.info(f"match_making_divine started for arg:{[m_fullname, m_place, m_day, m_month,m_year,m_hour,m_min,m_sec,m_lat,m_lon, profile_number]}")

    #api_key = "d8070c55f9656748b84c4e9524a364d4"
    #access_token = "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJpc3MiOiJodHRwczovL2RpdmluZWFwaS5jb20vc2lnbnVwIiwiaWF0IjoxNzcyOTkwNjkwLCJuYmYiOjE3NzI5OTA2OTAsImp0aSI6ImlScG1QYXpobXptdE9WbTgiLCJzdWIiOiI0OTA3IiwicHJ2IjoiZTZlNjRiYjBiNjEyNmQ3M2M2Yjk3YWZjM2I0NjRkOTg1ZjQ2YzlkNyJ9.H6QUCruu1YcOsWhm4UA3CNFTZe0L-myWyQDr2wFxMB8"
    api_key = "dd788db25c444875850981684e00b5cf"
    access_token = "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJpc3MiOiJodHRwczovL2RpdmluZWFwaS5jb20vcmVnZW5lcmF0ZS1hcGkta2V5cyIsImlhdCI6MTc3Mzc0MzgzMiwibmJmIjoxNzczNzQzODMyLCJqdGkiOiI3MVBHcVpEZ0xRNWMyODZBIiwic3ViIjoiNDkwNyIsInBydiI6ImU2ZTY0YmIwYjYxMjZkNzNjNmI5N2FmYzNiNDY0ZDk4NWY0NmM5ZDcifQ.6XH8zLrD_vCf5IAa4_Xl5kp0E4a8jgn1MZOIt-c-9_s"

    #https://location.divineapi.com/v1/autocomplete?q=Timarni%20(Harda%20M.P.)&limit=5
    #x-api-key da-43afc455135c05431cc5f88825ae16ea414e0c5f

    url = "https://astroapi-3.divineapi.com/indian-api/v1/ashtakoot-milan"

    payload = {'api_key': api_key,
    'p1_full_name': m_fullname,
    'p1_day': f"{m_day:02d}",
    'p1_month': f"{m_month:02d}",
    'p1_year': f"{m_year}",
    'p1_hour': f"{m_hour:02d}",
    'p1_min': f"{m_min:02d}",
    'p1_sec': f"{m_sec:02d}",
    'p1_gender': 'male',
    'p1_place': m_place,
    'p1_lat': m_lat,
    'p1_lon': m_lon,
    'p1_tzone': '5.5',
    'p2_full_name': 'Mrunal Kulkarni',
    'p2_day': '27',
    'p2_month': '06',
    'p2_year': '1994',
    'p2_hour': '22',
    'p2_min': '45',
    'p2_sec': '00',
    'p2_gender': 'female',
    'p2_place': 'Peth Vadgoan Kolhapur Maharashtra',
    'p2_lat': '16.8357',
    'p2_lon': '74.3102',
    'p2_tzone': '5.5',
    'lan': 'en'}

    headers = {
    'Authorization': f'Bearer {access_token}'
    }

    response = requests.post(url, headers=headers, data=payload)

    report = {}
    ashtakoot_milan_api_success = False

    if response.status_code == 200:
        #print("Response JSON:")
        #print(json.dumps(response.json(), indent=4))
        json_data = response.json()
        if json_data["success"] == 1:
            ashtakoot_milan_api_success = True
            #ashtakoot_milan = json_data["data"]["ashtakoot_milan"]
            #varna = ashtakoot_milan["varna"]
            #vashya = ashtakoot_milan["vashya"]
            #tara = ashtakoot_milan["tara"]
            #yoni = ashtakoot_milan["yoni"]
            #graha_maitri = ashtakoot_milan["graha_maitri"]
            #gana = ashtakoot_milan["gana"]
            #bhakoota = ashtakoot_milan["bhakoota"]
            #nadi = ashtakoot_milan["nadi"]

            ashtakoot_milan_result = json_data["data"]["ashtakoot_milan_result"]
            ashtakoot_points_int = int(ashtakoot_milan_result["points_obtained"])
            ashtakoot_is_compatible_str = ashtakoot_milan_result["is_compatible"]
            ashtakoot_is_compatible = json.loads(ashtakoot_is_compatible_str.strip().lower())
            ashtakoot_milan_result_content = ashtakoot_milan_result["content"]

            manglik_dosha = json_data["data"]["manglik_dosha"]
            manglik_dosha_boy_str = manglik_dosha["p1"]
            manglik_dosha_boy = json.loads(manglik_dosha_boy_str.strip().lower())

            manglik_dosha_girl_str = manglik_dosha["p2"]
            manglik_dosha_girl = json.loads(manglik_dosha_girl_str.strip().lower())

            nadi_dosha_str = json_data["data"]["nadi_dosha"]
            nadi_dosha = json.loads(nadi_dosha_str.strip().lower())

            bhakoot_dosha_str = json_data["data"]["bhakoot_dosha"]
            bhakoot_dosha = json.loads(bhakoot_dosha_str.strip().lower())


        else:
            logger.error(f"match_making_divine ashtakoot-milan API success!=1 for arg:{profile_number}")

    else:
        logger.error(f"match_making_divine ashtakoot-milan API failed for arg:{profile_number}")


    url = "https://astroapi-3.divineapi.com/indian-api/v2/dashakoot-milan"
    response_2 = requests.post(url, headers=headers, data=payload)
    dashakoot_milan_api_success = False

    if response_2.status_code == 200:
        #print("Response JSON:")
        #print(json.dumps(response.json(), indent=4))
        json_data_2 = response_2.json()
        if json_data_2["success"] == 1:
            dashakoot_milan_api_success = True

            dashakoot_milan_result = json_data_2["data"]["dashakoot_milan_result"]
            dashakoot_points_int = int(dashakoot_milan_result["points_obtained"])
            dashakoot_is_compatible_str = dashakoot_milan_result["is_compatible"]
            dashakoot_is_compatible = json.loads(dashakoot_is_compatible_str.strip().lower())
            dashakoot_milan_result_content = dashakoot_milan_result["content"]

            rajju_dosha_str = json_data_2["data"]["rajju_dosha"]
            rajju_dosha = json.loads(rajju_dosha_str.strip().lower())

        else:
            logger.error(f"match_making_divine dashakoot-milan API success!=1 for arg:{profile_number}")

    else:
        logger.error(f"match_making_divine dashakoot-milan API failed for arg:{profile_number}")

    url = "https://astroapi-3.divineapi.com/indian-api/v2/matching/manglik-dosha"
    response_3 = requests.post(url, headers=headers, data=payload)
    manglik_api_success = False
    manglik_content=""

    if response_3.status_code == 200:
        #print("Response JSON:")
        #print(json.dumps(response.json(), indent=4))
        json_data_3 = response_3.json()
        if json_data_3["success"] == 1:
            manglik_api_success = True

            manglik_content = json_data_3["data"]["content"]
        else:
            logger.error(f"match_making_divine manglik API success!=1 for arg:{profile_number}")

    else:
        logger.error(f"match_making_divine manglik API failed for arg:{profile_number}")
        
    total_points = 0

    #Let's fetch required charts and then pass to the Astro utils for rest processing.
    overall_boy_chart_data = {}
    overall_girl_chart_data = {}

    d1_charts = get_divine_chart(payload, headers, "D1", profile_number)
    d9_charts = get_divine_chart(payload, headers, "D9", profile_number)
    basic_astro_details = get_divine_basic_astro_details(payload, headers, profile_number)
    planetary_data = get_divine_planetary_positions_details(payload, headers, profile_number)

    if len(d1_charts) > 0 and len(d9_charts) > 0 and len(basic_astro_details) > 0 and len(planetary_data) > 0 and ashtakoot_milan_api_success and dashakoot_milan_api_success and manglik_api_success:
        overall_boy_chart_data["D1"] = d1_charts["boy"]["D1"]
        overall_boy_chart_data["D9"] = d9_charts["boy"]["D9"]
        overall_boy_chart_data["astro"] = basic_astro_details["boy"]
        overall_boy_chart_data["planets"] = planetary_data["boy"]

        overall_girl_chart_data["D1"] = d1_charts["girl"]["D1"]
        overall_girl_chart_data["D9"] = d9_charts["girl"]["D9"]
        overall_girl_chart_data["astro"] = basic_astro_details["girl"]
        overall_girl_chart_data["planets"] = planetary_data["girl"]


        api_input = {}
        api_input["Ashtakoot Points"] = ashtakoot_points_int
        api_input["Dashakoot Points"] = dashakoot_points_int
        api_input["Nadi Dosha"] = nadi_dosha
        api_input["Rajju Dosha"] = rajju_dosha
        api_input["Bhakoot Dosha"] = bhakoot_dosha
        api_input["Manglik Dosha Boy"] = manglik_dosha_boy
        api_input["Manglik Dosha Girl"] = manglik_dosha_girl

        try:
            compatibility_result = advanced_compatibility(overall_boy_chart_data, overall_girl_chart_data, api_input, profile_number)
            logger.info(f'Returned from advanced_compatibility, got total_score = {compatibility_result["total_points"]} for profile_number:{profile_number}')
            report["status"] = "Found"
            report["total_points"] = str(compatibility_result["total_points"])
            report["match"] = compatibility_result["match"]
            report["brief"] = compatibility_result["brief"]
            report["non_cancelled_shadashtak_yog"] = compatibility_result["non_cancelled_shadashtak_yog"]
            report["graha_maitri"] = compatibility_result["graha_maitri"]
            report["lagna_seventh_lord_placement"]=compatibility_result["lagna_seventh_lord_placement"]
            report["shani_placement"]=compatibility_result["shani_placement"]

            report["navamsa_seventh_lord_placement"]=compatibility_result["navamsa_seventh_lord_placement"]
            report["nadi_dosha"]=compatibility_result["nadi_dosha"]
            report["detailed"] = f'Ashtakoot:{ashtakoot_milan_result_content}, Dashakoot:{dashakoot_milan_result_content}, Manglik:{manglik_content}'

        except:
            logger.exception(f"Got Exception in advanced_compatibility for profile number:{profile_number}")
            report["status"] = "Not Found"
            report["total_points"] = "0"
            report["match"] = "Unknown"
            report["brief"] = "Not Found"
            report["non_cancelled_shadashtak_yog"] = "Not Found"
            report["lagna_seventh_lord_placement"]="Not Found"
            report["shani_placement"] = "Not Found"
            
            report["navamsa_seventh_lord_placement"]="Not Found"
            report["graha_maitri"] = "Not Found"
            report["detailed"] = "Not Found"
            report["nadi_dosha"]="Not Found"


    else:
        report["status"] = "Not Found"
        report["total_points"] = "0"
        report["match"] = "Unknown"
        report["brief"] = "Not Found"
        report["detailed"] = "Not Found"
        report["non_cancelled_shadashtak_yog"] = "Not Found"
        report["lagna_seventh_lord_placement"]="Not Found"
        report["shani_placement"] = "Not Found"
        report["navamsa_seventh_lord_placement"]="Not Found"
        report["graha_maitri"] = "Not Found"
        report["nadi_dosha"]="Not Found"

        logger.error(f"Reached Error case in match making routine: D1 Charts:{len(d1_charts)} D9 Charts:{len(d9_charts)}, ashtakoot_milan_api_success:{ashtakoot_milan_api_success},dashakoot_milan_api_success:{dashakoot_milan_api_success},manglik_api_success:{manglik_api_success}, profile:{profile_number}")


    """ OLD LOGIC 
    if ashtakoot_milan_api_success and dashakoot_milan_api_success:
        if ashtakoot_is_compatible and dashakoot_is_compatible:
            report["match"] = "Yes"
        elif ashtakoot_is_compatible and not dashakoot_is_compatible:
            report["match"] ="Yes-Ashtakoot-Only"
        elif dashakoot_is_compatible and not ashtakoot_is_compatible:
            report["match"] = "Yes-Dashakoot-Only"
        else:
            report["match"] = "No"
        
        total_points = (ashtakoot_points_int + dashakoot_points_int)//2

        report["status"] = "Found"
        report["total_points"] = f'{total_points}'
        report["brief"] = f'Ashtakoot Points:{ashtakoot_points_int}, Dashakoot Points:{dashakoot_points_int}, Total:{total_points}, Manglik Dosha Boy:{manglik_dosha_boy_str}, Manglik Dosha Girl:{manglik_dosha_girl_str}, Nadi Dosha:{nadi_dosha_str}, Bhakoot Dosha:{bhakoot_dosha_str}, Rajju Dosha:{rajju_dosha_str}'
        report["detailed"] = f'Ashtakoot:{ashtakoot_milan_result_content}, Dashakoot:{dashakoot_milan_result_content}, Manglik:{manglik_content}'
    elif ashtakoot_milan_api_success:
        
        if ashtakoot_is_compatible:
            report["match"] ="Yes-Ashtakoot-Dashakoot-Not-Found"
        else:
            report["match"] = "No"

        total_points = ashtakoot_points_int

        report["status"] = "Found"
        report["total_points"] = f'{total_points}'
        report["brief"] = f'Ashtakoot Points:{ashtakoot_points_int}, Dashakoot Points:Didn\'t get, Total:{total_points}, Manglik Dosha Boy:{manglik_dosha_boy_str}, Manglik Dosha Girl:{manglik_dosha_girl_str}, Nadi Dosha:{nadi_dosha_str}, Bhakoot Dosha:{bhakoot_dosha_str}'
        report["detailed"] = f'Ashtakoot:{ashtakoot_milan_result_content}, Manglik:{manglik_content}'

    elif dashakoot_milan_api_success:
        if dashakoot_is_compatible:
            report["match"] = "Yes-Dashakoot-Ashtakoot-Not-Found"
        else:
            report["match"] = "No"

        total_points = dashakoot_points_int

        report["status"] = "Found"
        report["total_points"] = f'{total_points}'
        report["brief"] = f'Ashtakoot Points:Didn\'t get, Dashakoot Points:{dashakoot_points_int}, Total:{total_points}, Rajju Dosha:{rajju_dosha_str}'
        report["detailed"] = f'Dashakoot:{dashakoot_milan_result_content}, Manglik:{manglik_content}'
    else:
        report["status"] = "Not Found"
        report["total_points"] = "0"
        report["match"] = "Unknown"
        report["brief"] = "Not Found"
        report["detailed"] = "Not Found"
    """

    logger.info(f"match_making_divine ended for arg:{[m_fullname, m_place, m_day, m_month,m_year,m_hour,m_min,m_sec,m_lat,m_lon, profile_number]}")

    return report 

def get_divine_basic_astro_details(payload, headers, profile_number):
    logger.info(f"get_divine_chart started for arg:{profile_number}")
    try:
    
        url = f"https://astroapi-3.divineapi.com/indian-api/v3/matching/basic-astro-details"
 
        response = requests.post(url, headers=headers, data=payload)

        if response.status_code == 200:
            #print("Response JSON:")
            #print(json.dumps(response.json(), indent=4))
            json_data = response.json()
            if json_data["success"] == 1:
                basic_astro_data = {}
                #p1 is boy, and P2 is girl in our case.
                basic_astro_data["boy"] = json_data["data"]["p1"]
                basic_astro_data["girl"] = json_data["data"]["p2"]

                logger.info(f"get_divine_basic_astro_details API successful for arg:{profile_number}")
                return basic_astro_data
            
            else:
                logger.error(f"get_divine_basic_astro_details API success!=1 for arg:{profile_number}")
        else:
            logger.error(f"Got error {response.status_code} while fetching get_divine_basic_astro_details for profile number:{profile_number}")

    except:
        logger.exception(f"Got exception while fetch get_divine_basic_astro_details for profile:{profile_number}")
    
    return {}


def get_divine_planetary_positions_details(payload, headers, profile_number):
    logger.info(f"get_divine_planetary_positions_details started for arg:{profile_number}")
    try:
    
        url = f"https://astroapi-3.divineapi.com/indian-api/v2/matching/planetary-positions"
 
        response = requests.post(url, headers=headers, data=payload)

        if response.status_code == 200:
            #print("Response JSON:")
            #print(json.dumps(response.json(), indent=4))
            json_data = response.json()
            if json_data["success"] == 1:
                planetary_data = {}
                #p1 is boy, and P2 is girl in our case.
                planetary_data["boy"] = json_data["data"]["p1"]["planets"]
                planetary_data["girl"] = json_data["data"]["p2"]["planets"]

                logger.info(f"get_divine_planetary_positions_details API successful for arg:{profile_number}")
                return planetary_data
            
            else:
                logger.error(f"get_divine_planetary_positions_details API success!=1 for arg:{profile_number}")
        else:
            logger.error(f"Got error {response.status_code} while fetching get_divine_planetary_positions_details for profile number:{profile_number}")

    except:
        logger.exception(f"Got exception while fetch get_divine_planetary_positions_details for profile:{profile_number}")
    
    return {}



def get_divine_chart(payload, headers, chart_number, profile_number):
    logger.info(f"get_divine_chart started for arg:{profile_number}")

    try:
    
        url = f"https://astroapi-3.divineapi.com/indian-api/v1/matching/horoscope-chart/{chart_number}"
 
        response = requests.post(url, headers=headers, data=payload)

        if response.status_code == 200:
            #print("Response JSON:")
            #print(json.dumps(response.json(), indent=4))
            json_data = response.json()
            if json_data["success"] == 1:
                chart_data = {}
                chart_data["boy"] = {}
                chart_data["girl"] = {}
                #p1 is boy, and P2 is girl in our case.
                chart_data["boy"][f"{chart_number}"] = json_data["data"]["p1"]["data"]
                chart_data["girl"][f"{chart_number}"] = json_data["data"]["p2"]["data"] 

                logger.info(f"get_divine_chart char :{chart_number} API successful for arg:{profile_number}")
                return chart_data
            
            else:
                logger.error(f"get_divine_chart char :{chart_number} API success!=1 for arg:{profile_number}")
        else:
            logger.error(f"Got error {response.status_code} while fetching chart:{chart_number} for profile number:{profile_number}")

    except:
        logger.exception(f"Got exception while fetch chart:{chart_number} for profile:{profile_number}")
    
    return {}





@mcp.tool()    
def match_making(m_day, m_month,m_year,m_hour,m_min,m_lat,m_lon, profile_number):

    logger.info(f"match_making started for arg:{[m_day, m_month,m_year,m_hour,m_min,m_lat,m_lon, profile_number]}")

    api = 'match_making_detailed_report'
   
    language = 'en' 
    data = {
        "m_day": m_day,
        "m_month": m_month,
        "m_year": m_year,
        "m_hour": m_hour,
        "m_min": m_min,
        "m_lat": m_lat,
        "m_lon": m_lon,
        "m_tzone": 5.5,
        "f_day": 27,
        "f_month": 6,
        "f_year": 1994,
        "f_hour": 22,
        "f_min": 45,
        "f_lat": 16.835676,
        "f_lon": 74.310156,
        "f_tzone": 5.5,
        }

    #user_id = "650728"
    #api_key = "34617591df02a519cec4d030f68a1a895253e115"

    user_id = "650748"
    api_key = "b082493df0520138faf2c738e68a47b630d5b72a"

    auth_string = f"{user_id}:{api_key}"
    auth = base64.b64encode(auth_string.encode()).decode()

    headers = {
        "Authorization": f"Basic {auth}",
        "Content-Type": "application/json",
        "Accept-Language": language 
    }

    url = "https://json.astrologyapi.com/v1/match_making_detailed_report"


    # Make the POST request using the 'json' parameter
    response = requests.post(url, json=data, headers=headers)

    # Check the response status code (201 means created)
    #print(f"Status Code: {response.status_code}")

    # Print the JSON response from the server
    report = {}
    if response.status_code == 200:
        #print("Response JSON:")
        #print(json.dumps(response.json(), indent=4))
        json_data = response.json()
        ashtakoota = json_data["ashtakoota"]
        varna = f'Varna:{ashtakoota["varna"]["description"]}:{ashtakoota["varna"]["received_points"]}'
        vashya=f'Vashya:{ashtakoota["vashya"]["description"]}:{ashtakoota["vashya"]["received_points"]}'
        tara=f'Tara:{ashtakoota["tara"]["description"]}:{ashtakoota["tara"]["received_points"]}'
        yoni=f'Yoni:{ashtakoota["yoni"]["description"]}:{ashtakoota["yoni"]["received_points"]}'
        maitri=f'Maitri:{ashtakoota["maitri"]["description"]}:{ashtakoota["maitri"]["received_points"]}'
        gan=f'Gan:{ashtakoota["gan"]["description"]}:{ashtakoota["gan"]["received_points"]}'
        bhakut=f'Bhakut:{ashtakoota["bhakut"]["description"]}:{ashtakoota["bhakut"]["received_points"]}'
        nadi=f'Nadi:{ashtakoota["nadi"]["description"]}:{ashtakoota["nadi"]["received_points"]}'
        total=f'Total:{ashtakoota["total"]["received_points"]}'
        ashtakoota_points = int(ashtakoota["total"]["received_points"])
        ashtakoota_conclusion = f'{ashtakoota["conclusion"]["report"]}'
        
        
        report["ashtakoota"] = f"Ashtakoota::{varna}, {vashya}, {tara}, {yoni}, {maitri}, {gan}, {bhakut}, {nadi}, {total}, Ashtakoota Conclusion{ashtakoota_conclusion}"

        manglik = json_data["manglik"]
        report["manglik"] = f'Manglik:male_percentage:{manglik["male_percentage"]},female_percentage:{manglik["female_percentage"]}'
        report["dosha"] = f'rajju_dosha:{json_data["rajju_dosha"]["status"]},vedha_dosha:{json_data["vedha_dosha"]["status"]}'
        report["overall"] = f'{json_data["conclusion"]["match_report"]}'
        
        report["status"] = "Found"

        #print(report)

    else:
        #print(f"Request failed: {response.text}")
        report["status"] = "Not Found"
        ashtakoota_points = 0
        logger.error(f"match_making detailed API failed for arg:{profile_number}")

    ##Now handle the overall report.
    url = "https://json.astrologyapi.com/v1/match_percentage"
    response = requests.get(url, json=data, headers=headers)
    percent_api_success = False

    if response.status_code == 200:
        json_data = response.json()
        report["ashtakoota_percentage"] = f'{json_data["ashtakoota_percentage"]}'
        report["manglik_match_percentage"]= f'{json_data["manglik_match_percentage"]}'
        report["rajju_match_percentage"]= f'{json_data["rajju_match_percentage"]}'
        report["vedha_match_percentage"]= f'{json_data["vedha_match_percentage"]}'
        report["match_percentage"]= f'{json_data["match_percentage"]}'
        report["is_match_good"]= f'{json_data["is_match_good"]}'
        percent_api_success = True
    else:
        report["ashtakoota_percentage"] = 'Not Found'
        report["manglik_match_percentage"]= 'Not Found'
        report["rajju_match_percentage"]= 'Not Found'
        report["vedha_match_percentage"]= 'Not Found'
        report["match_percentage"]= 'Not Found'
        report["is_match_good"]= 'Not Found'
        logger.error(f"match_making percentage API failed for arg:{profile_number} response:{response}")
    
    url = "https://json.astrologyapi.com/v1/match_dashakoot_points"
    response = requests.get(url, json=data, headers=headers)
    dashakoot_api_success = False

    if response.status_code == 200:
        json_data = response.json()
        report["dashakoot_points"] = f'{json_data["total"]["received_points"]}'
        dashakoot_points = int(json_data["total"]["received_points"])
        total_points = (ashtakoota_points + dashakoot_points)//2
        dashakoot_api_success = True
    else:
        total_points = ashtakoota_points
        report["dashakoot_points"] = "Not Found"
        logger.error(f"match_dashakoot_points API failed for arg:{profile_number} response:{response}")
    
    report["total_points"] = str(total_points)

    #Now let's put some logic to decide YEs/No?
    if not report["status"] == "Not Found":
        problem_words = any([phrase in report["overall"].lower() for phrase in ["not preferable", "is not recommended at all"]])
        caution_words = any([phrase in report["overall"].lower() for phrase in ["advised to consult an astrologer"]])

    if percent_api_success:
        if json_data["is_match_good"] and not problem_words:
            report["match"] = "Yes"
        elif not json_data["is_match_good"] and problem_words:
            report["match"] = "No"
        elif json_data["is_match_good"] and problem_words:
            #Conflicting
            report["match"] = "Conflicting-data"
        elif json_data["is_match_good"] and caution_words:
            report["match"] = "Yes-with-caution"
        else:
            report["match"] = "Unknown"
    elif not report["status"] == "Not Found":
        if total_points >= 18 and not problem_words and not caution_words:
            report["match"] = "Yes"
        elif total_points >= 18 and problem_words:
            #Conflicting
            report["match"] = "Points>18-but-issue-signalled"
        elif total_points < 18 and problem_words:
            report["match"] = "No"
        elif total_points >= 18 and not problem_words and caution_words:
            report["match"] = "Yes-with-caution"
        else:
            report["match"] = "Unknown"
    else:
        report["match"] = "Unknown"

    #Percentage API seems to be failing for some reason, let's generate the Brief ourselves here now.
    if not report["status"] == "Not Found":
        report["brief"] = f'Total points:{report["total_points"]}, ashtakoota points:{ashtakoota_points}, dashakoota points:{dashakoot_points}, {report["dosha"]}, problem words: {problem_words}, caution words: {caution_words}'
    else:
        report["brief"] = "Not Found"
    

    logger.info(f"match_making ended for arg:{[m_day, m_month,m_year,m_hour,m_min,m_lat,m_lon, profile_number]}")

    return report



@mcp.prompt()
def profile_fetcher(url: str) -> str:

    return f"""Fetch the profile url:<{url} content. Use fetch_profile tool for smae. Extract following fields from the page and generate CSV output
    1. Full Name
    2. Education and Company/Organisation name combined as one field
    3. Date of Birth
    4. Birth Time
    5. Birth Place
    6. Profile Number
    7. url 
    
    Do not include any other information apart from said fields, main valid CSV format.
    """

if __name__ == "__main__":
    # Initialize and run the server
    mcp.run(transport='sse')
    logger.info("**** MCP server started****")