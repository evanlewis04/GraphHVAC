"""Email text for the generated documents (see ``corpus_text`` for the rest).

Price letters take their dates and percentages from the ERP's price changes. The
refrigerant emails follow the 2025 R-454B surcharges and cylinder shortage.
"""

from __future__ import annotations

PRICE_OPENERS = [
    "To our valued customers,\n\nThis letter is notice of a price change on {scope}, effective **{effective}**.",
    "Hi Jenna,\n\nPrices on {scope} are going up on **{effective}**. Details are below so you can update the price book before then.",
    "Team,\n\nPlease see the notice below for {scope}. The new list prices take effect **{effective}**.",
    "Hello,\n\nWe have held pricing as long as we could. Effective **{effective}** we are adjusting {scope}.",
]
PRICE_TERMS = [
    "Orders placed before the effective date and shipping within 30 days are honored at current pricing. Volume above your 30-day average will be billed at the new price.",
    "Orders entered by the close of business the day before are protected if they ship complete within 45 days.",
    "Open orders are not affected. Quotes older than 30 days need to be refreshed.",
    "Job quotes already registered with us are held for 60 days. Please send any that are missing by the end of next week.",
]
PRICE_REPLIES = [
    "Thanks. We are loading the new prices this week. Can you send the full file by SKU? The sample table is not enough for us to check our margins.",
    "Received. We have customer quotes out at the old price. Please confirm that orders entered before {effective} are protected even if you split the shipment.",
    "Got it. Forwarding to pricing. We will call our tier A accounts before the change and send the bulletin to everyone else.",
    "That is more than we planned for. Is there a volume commitment that would bring it down, or at least a later date for stock orders?",
]
PRICE_FOLLOW_UPS = [  # one for each reply above
    "Full file is attached as a spreadsheet. The date stands.",
    "Confirmed. Split shipments keep the old price as long as the whole order was entered before the change.",
    "Thank you. I can join any of those calls if it helps.",
    "I asked. No change to the percentage, but we can look at your annual volume tier when we meet next quarter.",
]

DISCONTINUED = [
    "Hi Jenna,\n\nProduction of the {mfr} R-410A models below has ended. The {gas} models that replace them are open for orders now. Remaining R-410A stock ships until it is gone, and we cannot take backorders on it.",
    "Team,\n\nAs the 2025 model year approaches, {mfr} is moving these lines from R-410A to {gas}. Here is the changeover by size. The new units need a matching {gas} indoor coil with a leak sensor.",
    "Hello,\n\nLast call on the {mfr} R-410A models in this list. Please send final stock orders within three weeks. After that, order the {gas} replacements.",
]
DISCONTINUED_REPLIES = [
    "Thanks. Two questions: are the pad size and line connections the same, and will repair parts for the old units stay available?",
    "Understood. We will place a last order for the 2.5 and 3 ton sizes. Please send the current count at your warehouse.",
    "We are planning counter training on {gas} for our branches. Do you have someone who can join for an hour?",
]
DISCONTINUED_FOLLOW_UPS = [  # one for each reply above
    "Repair parts will stay available. Check the cabinet size in the submittal, because some sizes are taller than the old ones.",
    "I will send the count tomorrow. It moves every day, so please do not quote from it.",
    "Happy to. Give me two dates per branch and I will bring a sample coil with the sensor fitted.",
]

# (supplier, date, slug, subject, refrigerant, body, reply or None)
REFRIGERANT_EMAILS: list[tuple[str, str, str, str, str, str, str | None]] = [
    ("Honeywell Refrigerants", "2025-02-06", "r-454b-surcharge", "Solstice 454B surcharge from February 15", "R-454B",
     "A temporary surcharge of **42%** applies to Solstice 454B (R-454B) shipments from **2025-02-15**. Demand for the new equipment season has outrun raw material and cylinder supply. The surcharge will be reviewed each quarter. Other Solstice products are not affected.",
     "Is the surcharge on the invoice price or on list? And does it apply to the order we placed on January 28?"),
    ("Honeywell Refrigerants", "2025-04-02", "r-454b-second-surcharge", "R-454B: additional charge per pound from April 9", "R-454B",
     "An additional charge of **$4.00 per pound** applies to R-454B from **2025-04-09**, on top of the surcharge already in place. Orders are limited to your average monthly volume while cylinders are short.",
     "We need a delivery date more than anything else. Contractors have new units installed and cannot commission them without refrigerant."),
    ("ABCO Distribution", "2025-04-22", "chemours-r-454b-price", "Chemours Opteon XL41 price increase, May 1", "R-454B",
     "Chemours is raising Opteon XL41 (R-454B) by **$2.85 per pound** effective **2025-05-01**. We will pass it through on the same date. Cylinders on order now are billed at the price on the day they ship.", None),
    ("National Refrigerants", "2025-05-14", "r-454b-cylinder-shortage", "R-454B cylinder shortage and allocation", "R-454B",
     "The shortage is in cylinders and valves rather than in the gas itself. A2L refrigerants need a cylinder with a relief valve and left-hand threads, and there are not enough of them. We are allocating what we have. Your share is 60% of what you ordered, in two shipments a month.",
     "Please send the first shipment to Dallas and Atlanta. We are limiting contractors to two cylinders per visit, for installed systems only."),
    ("iGas USA", "2025-06-10", "r-454b-limited-supply", "R-454B: limited quantities in June", "R-454B",
     "We have a small number of 20 lb cylinders arriving on June 23. Offers are first come, first served, and prices are good for 24 hours only. R-32 and R-410A are in full supply.", None),
    ("National Refrigerants", "2025-09-16", "r-454b-supply-improving", "R-454B allocation lifted", "R-454B",
     "New cylinder supply has arrived and allocation on R-454B ends with orders placed from **2025-10-01**. Prices have started to come down. We suggest ordering monthly rather than stocking up.",
     "Good news. We will remove the counter limit when the first full shipment is on the shelf."),
    ("ABCO Distribution", "2025-12-04", "r-454b-price-easing", "R-454B pricing for the new year", "R-454B",
     "R-454B is well below its June peak and supply is normal. We expect small moves up or down in the first half of 2026. The surcharge language comes off your invoices from January.", None),
    ("A-Gas US", "2025-03-11", "r-22-reclaim-program", "R-22 and R-410A reclaim program", "R-22",
     "We buy recovered R-22 and R-410A by the pound after testing. Mixed gas has no value and may carry a disposal charge. Recovery cylinders are supplied on exchange. Reclaimed R-22 is available in 30 lb cylinders for service work.",
     "Can we start with drop-off at Charlotte and Tampa? Contractors ask about it every week."),
    ("Arkema", "2025-02-25", "r-32-supply-plan", "R-32 supply for the 2025 season", "R-32",
     "R-32 supply is steady and we are not planning an allocation. Please send a forecast by month for Goodman and Daikin equipment demand, because most of the growth is in those lines.", None),
    ("National Refrigerants", "2026-04-08", "r-404a-alternatives", "R-404A and the lower-GWP replacements", "R-404A",
     "Demand for R-448A and R-449A keeps growing as store owners move racks away from R-404A. We have retrofit sheets for both. Changing gas means new labels, a superheat check at each case and, often, new seals.",
     "Please send the sheets. We have three grocery contractors who would use them."),
    ("National Refrigerants", "2026-11-12", "r-22-price-rise", "R-22 price rising into year end", "R-22",
     "New R-22 has not been produced or imported since 2020, and stocks are shrinking. Prices have risen sharply since the summer. Quotes are good for 48 hours. Consider reclaimed gas for service customers.", None),
]

# (slug, months or None, subject, [(body, reply), ...])
SUPPLIER_EMAILS: list[tuple[str, tuple[int, ...] | None, str, list[tuple[str, str]]]] = [
    ("lead-time-update", (2, 3, 4, 8, 9), "Lead time update: {category}", [
        ("Lead time on {category} from {mfr} is now **{weeks} weeks**, up from our usual {normal} days. {model} and similar items are the tightest. The plant expects to catch up by {later}.",
         "Please send our open orders with new dates. We have two jobs waiting on {model}."),
        ("Quick update on {category}: stock orders entered this week will ship around {later}. Emergency orders for {model} can still go out by air at your cost.",
         "Thanks. Please keep the dates coming every week until this settles."),
        ("Our {category} lead times are back to normal, about {normal} days. The backlog on {model} cleared last week. Thank you for being patient.",
         "Good to hear. We will bring our reorder points back down this week."),
    ]),
    ("allocation-notice", (4, 5, 6, 7), "{mfr} {category}: allocation through {later}", [
        ("Demand for {mfr} {category} is ahead of production. Until {later} you will receive **{share}%** of last year's volume for the same months. Unused allocation does not carry over. {model} is not limited.",
         "We can live with that if ship dates hold. Can we get a weekly report?"),
        ("We are placing {category} on allocation from today through {later}. Your share is {share}% of your trailing 12-month average. Please rank your open orders by priority and we will ship in that order.",
         "Please put {city} first, then the distribution centers. We will move stock between branches from there."),
    ]),
    ("delivery-delay", None, "Delay on your order for {category}", [
        ("Your {category} order will arrive about {days} business days late. The container is at the port and waiting for a chassis. {qty} units of {model} are on it.",
         "Please confirm the new delivery date in writing. We have promised these to customers."),
        ("The truck carrying your {category} order broke down outside {city}. The load is being moved to another trailer and should reach you within {days} business days.",
         "Thanks for telling us early. Please have the new driver call the branch an hour ahead."),
        ("We shipped part of your order today. {qty} units of {model} were short and will follow in {days} business days. Freight on the second shipment is on us.",
         "Can you send the rest straight to {city}? That is where the orders are."),
    ]),
    ("rebate-program", (1, 2, 7, 8), "{mfr} volume rebate, {half}", [
        ("The {mfr} volume rebate for the {half}: **{r1}%** back on purchases above ${t1:,}, and **{r2}%** above ${t2:,}. It covers {category} and is paid as a credit within 45 days of the end of the period. Refrigerant and freight are excluded.",
         "Does the volume count across all 18 branches, or by ship-to?"),
        ("Stocking offer for the {half}: buy ${t1:,} or more of {mfr} {category} in one order and take {r1}% off plus an extra 30 days to pay. The order must ship complete to one branch.",
         "We are interested. Can it ship to {city}, and does the discount show on the invoice or come back as a credit?"),
    ]),
    ("warranty-process", None, "{mfr} warranty returns: {category}", [
        ("To speed up credits on {category}, claims now need the model, serial, install date, failure date and a short cause of failure. Photos help. Claims missing any of these go back once and are then closed.",
         "We will add the install date to our counter form. Which fields do you check first?"),
        ("Your return for {model} was tested and no fault was found. We can send it back freight collect or scrap it. Please have technicians record voltage and amps before removing a part.",
         "Please send the test results to the warranty desk in Atlanta. We want to go over them with the contractor."),
        ("Credit for last month's {category} returns was issued today: {qty} units accepted, {days} rejected for missing install dates. You have 30 days to dispute.",
         "Please send the list of rejected units. We can find most of those dates."),
    ]),
    ("new-product", (1, 2, 3, 9, 10), "{mfr} {category}: stocking suggestions", [
        ("We would like more branches to carry {model}. List price is ${price:,.2f}, and opening order terms are 60 days on the first stocking order.",
         "Send two to each distribution center to start. We will look at sell-through after 60 days."),
        ("A reminder that {model} is in stock. We find it sells best next to the parts used on the same job. I can send product sheets for each branch.",
         "Can your trainer cover it at the next counter day in {city}?"),
    ]),
    ("line-review", (10, 11, 12), "{mfr} annual line review", [
        ("Time for our yearly review of {category}. Slow items can be returned once a year for credit, up to 5% of your purchases, in unopened boxes. Please send your list by {later}. We suggest adding {model}, which sells well at similar distributors.",
         "Our list is coming next week. Most of it is from Las Vegas and Columbus."),
        ("Before year end, please check your {mfr} {category} stock. We will take back unopened items bought in the last 12 months against a replacement order of the same value.",
         "Please confirm there is no restocking charge."),
    ]),
    ("wrong-labels", None, "Wrong labels on a shipment of {category}", [
        ("Some boxes in your last {category} delivery carry the wrong label. The parts inside are correct. Please check boxes marked {model} against the number printed on the part. New labels are on the way.",
         "We found {days} boxes at {city}. They are set aside until the labels arrive."),
    ]),
]

# (slug, subject, part as (category, sub-type), body, our reply)
CUSTOMER_EMAILS: list[tuple[str, str, tuple[str, str], str, str]] = [
    ("townhome-quote", "Quote for {units} townhomes in {city}", ("HeatPump", "Split Heat Pump"),
     "We were awarded {units} townhomes and need heat pumps, air handlers, line sets, pads and thermostats. We used {pn} on the last phase. Deliveries would be four homes a week starting {later}. Please quote with prices held for the whole job.",
     "We can hold equipment prices for 60 days, and accessories for the whole job. {pn} is ${price:,.2f} list before your tier {tier} discount. If the maker announces an increase we will tell you before it takes effect."),
    ("credit-limit-increase", "Raising our credit limit for summer", ("AirConditioner", "Split AC"),
     "Our limit is ${limit:,} and we hit it twice last July. Could you review it before the season? I can send current financials.",
     "Please send the last two years of financials and your bank contact. Your account has been with us since {opened}. Limits above $25,000 go to the CFO, so allow a week."),
    ("refrigerant-price-lock", "Can you lock refrigerant prices?", ("Refrigerant", "R-410A"),
     "We buy about {qty} cylinders of R-410A a month. Is there a way to fix the price for six months?",
     "Refrigerant quotes are good for seven days. We can look at a purchase under our pre-buy policy, which has limits on volume and who qualifies. Your rep will call."),
    ("a2l-training-request", "A2L training for our technicians", ("Refrigerant", "R-454B"),
     "We have {qty} technicians who have not worked with R-454B or R-32. Do you run a class? What tools do they need before the first install?",
     "Yes, the {branch} branch runs a two-hour class once a month. They will need a leak detector, a recovery machine and a vacuum pump rated for A2L refrigerants, and a left-hand adapter for the cylinder."),
    ("wrong-coil-delivered", "Wrong coil on this morning's delivery", ("Coil", "Evaporator"),
     "The coil on the truck does not match our order. We need {pn}. The crew is on site and the old unit is already out.",
     "Sorry about that. {pn} is on the way to you now by courier. Please keep the other coil in its box and the driver will take it back. No restocking charge."),
    ("missing-credit", "Credit missing from our statement", ("Motor", "ECM Blower"),
     "We returned {pn} two months ago and the credit is not on the statement. Return slip attached.",
     "Found it. The return was entered as a warranty exchange. The credit will show tomorrow, and I have removed the late charge."),
    ("tariff-question", "How much of this increase is tariffs?", ("AirConditioner", "Split AC"),
     "Homeowners ask why the price of a new system keeps going up. What can we tell them?",
     "Makers have cited tariffs on metals and parts, plus the change to new refrigerants. Our prices follow their list prices. I can send the maker's letters so you have something to show."),
    ("r-410a-units-remaining", "Do you still have R-410A condensers?", ("AirConditioner", "Split AC"),
     "A property we manage wants to replace only the outdoor units. The coils are three years old and R-410A. What is left?",
     "We have some, but sizes are limited and there will be no more. I will send a list by branch. Check local rules on the install, and compare the cost with a full system, because the match will be harder to repair later."),
    ("walk-in-cooler-down", "Walk-in cooler down at a restaurant", ("Refrigeration", "Condensing Unit"),
     "Compressor is grounded. The owner has product at risk. Do you have anything like {pn} today?",
     "Not on the shelf at the {branch} branch. We can have {pn} tomorrow by noon from another branch. The counter can give you the number of a company that rents cooler trailers."),
    ("online-ordering-access", "Online ordering for our office manager", ("Filter", "MERV 8"),
     "Can our office manager order filters online without seeing equipment costs? We buy {units} filters a month.",
     "Yes. We can set up a user who sees filters and supplies only. I will send the form. You can also save the filter list as a repeat order."),
    ("apartment-thermostats", "Thermostats for {units} apartments", ("Thermostat", "Smart Wi-Fi"),
     "We are replacing thermostats in {units} units. Residents want something simple. Is {pn} a good choice, and is there a volume price?",
     "{pn} will work if every unit has a common wire. Please check a few first. List is ${price:,.2f}. For that quantity I will ask the maker for a job price."),
    ("certification-expired", "Refrigerant order refused at the counter", ("Refrigerant", "R-410A"),
     "Your counter would not sell us refrigerant yesterday. We have been a customer since {opened}.",
     "I am sorry for the trouble. The EPA 608 card on file belonged to a technician who has left. Send us a copy for anyone who buys refrigerant for you and we will update the account the same day."),
]

# (date, slug, from, to, subject, body, reply)
INTERNAL_EMAILS: list[tuple[str, str, str, str, str, str, str]] = [
    ("2024-11-11", "hills-accounts-first-week", "Rita Velasquez", "branch-managers", "Hills Distribution accounts: first week",
     "The Hills Distribution accounts in Chicago, Indianapolis and Columbus have been live for a week. Two problems keep coming up: customers quote their old account numbers, and York parts are being ordered under the old SKU. Please look up accounts by phone number and send me any part we cannot match.",
     "Columbus here. We have 14 part numbers with no match so far. Sending the list tonight."),
    ("2025-01-15", "a2l-counter-questions", "Tom Brennan", "branch-managers", "The questions we keep getting about A2L",
     "Counter staff are asked the same five things every day: can I mix it with R-410A (no), can I reuse the line set (usually), what tools do I need, does the coil need a sensor (yes), and why is it more expensive. Please keep the one-page sheet at every terminal.",
     "Could we add which brands use R-32 and which use R-454B? That is number six here."),
    ("2025-05-21", "r-454b-counter-limit", "Jenna Reed", "branch-managers", "R-454B counter limit starts tomorrow",
     "Starting tomorrow the limit is two cylinders of R-454B per customer per visit, for installed systems only. Orange tags go on reserved cylinders. If someone needs more for a commercial startup, call me and we will look at the whole network before saying no.",
     "Thanks. Phoenix will be out by Thursday at the current rate. Can Las Vegas spare ten?"),
    ("2025-07-08", "capacitor-stock-check", "Jenna Reed", "branch-managers", "Dual run capacitors: check your shelves",
     "The heat has cleaned out the popular dual run capacitors at the Texas branches. Please count 35, 40 and 45 MFD today. Raleigh and Nashville have more than they need, and a transfer leaves tonight.",
     "Houston counted. We are down to four days on 45+5 and fine on the rest."),
    ("2025-10-14", "assistant-pilot-start", "Tom Brennan", "counter-atlanta", "Trying the AI assistant at the Atlanta counter",
     "For the next two weeks two of you will try the assistant for part lookups, policy questions and supplier emails. Ask it the way you would ask the person next to you. Check the source it shows before you quote a price or a rule. Write down every question it gets wrong, because that list is what we need most.",
     "First day notes: good on return policy and price letters. It could not find an old bulletin because we never loaded it. Sending the file."),
    ("2025-11-03", "assistant-pilot-notes", "Rita Velasquez", "branch-managers", "What we learned from the assistant pilot",
     "Three things from Atlanta. People trust it when they can open the source. Most wrong answers came from missing or outdated documents, so each branch needs someone who owns its documents. New staff used it more than experienced staff, who mostly wanted help with writing. Charlotte and Dallas are next.",
     "Dallas is ready. Can we load our crane and delivery notes first?"),
    ("2026-02-10", "dead-stock-list", "Jenna Reed", "branch-managers", "Dead stock list for the supplier return window",
     "The yearly return window closes at the end of the month. I need every unopened item with no sale in 12 months. Boxes that have been opened or marked cannot go back.",
     "Tampa has furnace parts we will never sell. Can they go to Indianapolis instead?"),
    ("2026-07-29", "r-410a-rule-change", "Rita Velasquez", "sales", "R-410A install deadline: what changed on Monday",
     "The federal deadline for installing R-410A split-system components made before 2025 has been removed, effective 27 July 2026. We can keep selling what is on the shelf. It does not bring back production, and some states have their own rules. Please do not tell customers that R-410A equipment is coming back.",
     "Can we still discount the older units? We have customers asking in Dallas."),
    ("2026-09-22", "heating-season-build", "Jenna Reed", "branch-managers", "Heating season build",
     "Igniters, flame sensors, pressure switches, inducers and gas valves should be at eight weeks of demand by October 10. Chicago, Columbus and Indianapolis first, then Charlotte, Greenville and Nashville. Send me anything you were short of last January.",
     "Chicago was short of universal igniters and two-stage gas valves last winter. Please double those."),
    ("2026-12-02", "year-end-count", "Tom Brennan", "branch-managers", "Year-end count schedule",
     "Full counts run on the first two weekends of January. Counters close at noon on both Saturdays. Finish open returns and tag customer-owned units before then, because they caused most of last year's differences.",
     "Orlando will need two extra people for refrigeration parts."),
]
