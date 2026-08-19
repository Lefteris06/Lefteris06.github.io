"""The 84 bonus templates, described as data.

Each entry is a real designed page: a one-line prompt in Ink-muted under the
title, labelled fields, and a grid chosen for the job. Nothing here is a blank
box with a heading on it.
"""


def T(cols, rows, **kw):
    return dict(t="table", cols=cols, rows=rows, **kw)


def L(**kw):
    return dict(t="lines", **kw)


def CK(n, cols=1, **kw):
    return dict(t="checklist", n=n, cols=cols, **kw)


def BX(labels=None, cols=3, rows=None, **kw):
    return dict(t="boxes", labels=labels, cols=cols, rows=rows, **kw)


def TR(rows, cols=31, **kw):
    return dict(t="tracker", rows=rows, cols=cols, **kw)


def KV(fields, cols=2, **kw):
    return dict(t="keyvals", fields=fields, cols=cols, **kw)


def SP(parts, **kw):
    return dict(t="split", parts=parts, **kw)


def ST(blocks, **kw):
    return dict(t="stack", blocks=blocks, **kw)


D31 = list(range(1, 32))
MON12 = ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"]

TEMPLATES = []


def add(cat, title, prompt, blocks, tab):
    TEMPLATES.append(dict(
        slug=title.lower().replace(" ", "-").replace("/", "-").replace("'", ""),
        cat=cat, title=title, prompt=prompt, blocks=blocks, tab=tab))


# ============================================================== LIFE (16)
C = "life"
add(C, "Wishlist", "Park the wants here so they stop living in your browser tabs.",
    [T([("Item", .3), ("Where from", .2), ("Price", .12), ("Why", .26), ("Got it", .12)], 20, checkcol=True, h=1)], "LIFE")
add(C, "Order Tracker", "One row per parcel — courier, tracking number, and the day it should land.",
    [T([("Ordered", .11), ("Item", .25), ("Seller", .16), ("Courier", .14), ("Tracking", .18), ("Due", .1), ("In", .06)], 18, checkcol=True)], "LIFE")
add(C, "Birthday Calendar", "Fill the month blocks once and stop apologising for late cards.",
    [BX([m for m in ["JANUARY", "FEBRUARY", "MARCH", "APRIL", "MAY", "JUNE",
                     "JULY", "AUGUST", "SEPTEMBER", "OCTOBER", "NOVEMBER", "DECEMBER"]],
        cols=4, rows=3)], "LIFE")
add(C, "Contacts", "The handful of numbers you always end up hunting for.",
    [T([("Name", .2), ("Relationship", .16), ("Phone", .16), ("Email", .22), ("Address / notes", .26)], 18)], "LIFE")
add(C, "Book Log", "Everything you finished, with the line you want to remember.",
    [T([("Title", .26), ("Author", .18), ("Started", .1), ("Finished", .1), ("Rating", .1), ("One line that stayed", .26)], 18)], "LIFE")
add(C, "Reading Tracker", "Shade a square for every day you read anything at all.",
    [dict(t="tracker", rows=["January", "February", "March", "April", "May", "June",
                             "July", "August", "September", "October", "November", "December"],
          cols=31, labelw=.17, h=3),
     SP([(1, [KV(["Pages this year", "Books finished", "Longest streak"], cols=3, title="TOTALS")]),
         (1, [L(n=3, title="WHAT I WANT TO READ NEXT")])], h=1)], "LIFE")
add(C, "Film Log", "Date, title, who you watched it with, and whether it earned the evening.",
    [T([("Date", .1), ("Film", .26), ("Director", .16), ("With", .14), ("Score", .08), ("Notes", .26)], 18)], "LIFE")
add(C, "Series Watchlist", "Track where you are before the next-episode countdown decides for you.",
    [T([("Series", .24), ("Platform", .14), ("Seasons", .1), ("Current ep", .12), ("Status", .14), ("Notes", .26)], 18)], "LIFE")
add(C, "Trip Planner", "The shape of the trip on one page before any of it is booked.",
    [SP([(1, [KV(["Destination", "Dates", "Travellers", "Budget", "Accommodation", "Transport"], cols=2, title="THE BASICS", h=1),
              CK(10, title="BEFORE YOU GO", h=1)]),
         (1, [L(n=8, title="MUST-DO LIST", h=1),
              L(n=6, title="BOOKINGS & REFERENCES", h=1)])])], "LIFE")
add(C, "Trip Itinerary", "Hour by hour, one day per column — keep the gaps, they are the good bits.",
    [dict(t="hours", hours=list(range(6, 23)), ncols=4, labelw=.09,
          collabels=["DAY 1", "DAY 2", "DAY 3", "DAY 4"])], "LIFE")
add(C, "Packing List", "Pack by category so nothing important hides behind the socks.",
    [SP([(1, [CK(14, title="CLOTHING")]), (1, [CK(14, title="TOILETRIES")]),
         (1, [CK(14, title="TECH & DOCUMENTS")]), (1, [CK(14, title="EVERYTHING ELSE")])])], "LIFE")
add(C, "Travel Budget", "Estimate first, record what you actually spent, then look at the gap.",
    [T([("Category", .24), ("Estimated", .16), ("Actual", .16), ("Difference", .16), ("Notes", .28)], 16, h=2),
     KV(["Total estimated", "Total actual", "Left over"], cols=3, h=1)], "LIFE")
add(C, "Cleaning Schedule", "Tick the day it got done. Blank squares are information, not guilt.",
    [SP([(1, [TR([""] * 8, cols=7, labelw=.34, colhdr=["M", "T", "W", "T", "F", "S", "S"], title="DAILY")]),
         (1, [TR([""] * 8, cols=4, labelw=.34, colhdr=["W1", "W2", "W3", "W4"], title="WEEKLY")])], h=1),
     SP([(1, [TR([""] * 6, cols=12, labelw=.3, colhdr=MON12, title="MONTHLY")]),
         (1, [L(n=6, title="SEASONAL / DEEP CLEAN")])], h=1)], "LIFE")
add(C, "Home Maintenance", "Filters, servicing, batteries — the jobs that only get noticed when skipped.",
    [T([("Task", .26), ("Area", .14), ("Every", .12), ("Last done", .14), ("Next due", .14), ("Cost", .12), ("✓", .08)], 16, checkcol=True)], "LIFE")
add(C, "Gift Planner", "Ideas as they occur to you, so December is not a scramble.",
    [T([("For", .16), ("Occasion", .14), ("Idea", .26), ("Budget", .1), ("Spent", .1), ("Bought", .09), ("Wrapped", .15)], 18, checkcol=True)], "LIFE")
add(C, "Password Vault", "Hints and recovery routes only. Never write a full password on a synced file.",
    [dict(t="table", cols=[("Service", .22), ("Username", .24), ("Hint", .22), ("Recovery email", .22), ("Updated", .1)],
          rows=16, h=2, note="Store hints, not secrets. A shared or backed-up planner is not a password manager."),
     L(n=3, title="NOTES", h=1)], "LIFE")

# ============================================================== BODY (18)
C = "body"
add(C, "Meal Planner", "Seven days across, four slots down — plan once, shop once.",
    [dict(t="hours", hours=[], ncols=7, labelw=.1, collabels=None, h=0, hpx=0) if False else
     dict(t="twocol", cols=7, heads=["DAY 1", "DAY 2", "DAY 3", "DAY 4", "DAY 5", "DAY 6", "DAY 7"], n=4, h=3),
     SP([(2, [L(n=3, title="PREP AHEAD")]), (1, [L(n=3, title="LEFTOVERS TO USE")])], h=1)], "BODY")
add(C, "Meal Ideas", "A bank of meals you already know you like, sorted by effort.",
    [SP([(1, [L(n=12, title="10 MINUTES")]), (1, [L(n=12, title="30 MINUTES")]),
         (1, [L(n=12, title="WORTH THE EFFORT")]), (1, [L(n=12, title="TO TRY")])])], "BODY")
add(C, "Grocery List", "Grouped by aisle so you walk the shop once.",
    [SP([(1, [CK(16, title="PRODUCE")]), (1, [CK(16, title="PROTEIN & DAIRY")]),
         (1, [CK(16, title="CUPBOARD")]), (1, [CK(16, title="HOUSEHOLD")])])], "BODY")
add(C, "Recipe Card", "One recipe, written the way you actually cook it.",
    [KV(["Recipe", "Serves", "Prep time", "Cook time", "Source", "Oven / heat"], cols=3, h=1),
     SP([(1, [L(n=14, title="INGREDIENTS")]), (2, [L(n=14, title="METHOD")])], h=3),
     L(n=2, title="CHANGES FOR NEXT TIME", h=1)], "BODY")
add(C, "Pantry Inventory", "What you have, how much is left, and when it turns.",
    [T([("Item", .26), ("Location", .16), ("Quantity", .14), ("Opened", .12), ("Use by", .12), ("Reorder", .2)], 20, checkcol=True)], "BODY")
add(C, "Water Tracker", "Fill a ring per glass. Thirty-one days on one page.",
    [TR([f"Day {i}" for i in range(1, 17)], cols=10, labelw=.14, colhdr=list(range(1, 11)), h=3),
     KV(["Daily target", "Best streak", "Average"], cols=3, h=1)], "BODY")
add(C, "Mood Tracker", "One square per day. Give each colour a meaning first.",
    [dict(t="tracker", rows=["January", "February", "March", "April", "May", "June",
                             "July", "August", "September", "October", "November", "December"],
          cols=31, labelw=.16, h=3),
     dict(t="legend", items=["Steady", "Bright", "Flat", "Anxious", "Low", "Wired"], h=1)], "BODY")
add(C, "Sleep Log", "Times in and out, plus the one thing that shaped the night.",
    [T([("Night", .1), ("Lights out", .13), ("Woke", .13), ("Hours", .1), ("Wake-ups", .11), ("Quality /5", .12), ("What affected it", .31)], 20)], "BODY")
add(C, "Symptom Tracker", "Patterns show up in rows, not in memory.",
    [T([("Date", .1), ("Symptom", .2), ("Severity /10", .12), ("Duration", .12), ("Possible trigger", .24), ("What helped", .22)], 20)], "BODY")
add(C, "Pain Map", "Mark where it is, then describe what kind of pain it is.",
    [SP([(3, [dict(t="bodymap")]),
         (2, [KV(["Date", "Overall level /10", "Type of pain", "Started after"], cols=1, title="TODAY", h=1),
              L(n=8, title="NOTES", h=2)])])], "BODY")
add(C, "Cycle Tracker", "Six cycles side by side, with the symptoms that travel with them.",
    [TR([f"Cycle {i}" for i in range(1, 7)], cols=31, labelw=.14, h=2),
     SP([(1, [KV(["Average length", "Shortest", "Longest"], cols=1, title="LENGTHS")]),
         (2, [L(n=5, title="SYMPTOMS & NOTES")])], h=1)], "BODY")
add(C, "Supplement Log", "What you take, how much, and whether you actually took it.",
    [T([("Supplement", .24), ("Dose", .12), ("When", .14), ("Started", .12), ("Purpose", .24), ("Notes", .14)], 12, h=2),
     TR([""] * 6, cols=31, labelw=.2, title="THIS MONTH", h=2)], "BODY")
add(C, "Workout Log", "Sets, reps, load. The numbers are the whole point.",
    [KV(["Date", "Session", "Duration", "How it felt"], cols=4, h=1),
     T([("Exercise", .26), ("Set 1", .12), ("Set 2", .12), ("Set 3", .12), ("Set 4", .12), ("Rest", .1), ("Notes", .16)], 16, h=4),
     L(n=2, title="NEXT SESSION", h=1)], "BODY")
add(C, "Training Split", "The week laid out so you can see the rest days.",
    [dict(t="twocol", cols=7, heads=["DAY 1", "DAY 2", "DAY 3", "DAY 4", "DAY 5", "DAY 6", "DAY 7"], n=6, h=3),
     SP([(1, [L(n=3, title="BLOCK GOAL")]), (1, [L(n=3, title="DELOAD / REST NOTES")])], h=1)], "BODY")
add(C, "Step Tracker", "A bar per day and a target line you drew yourself.",
    [dict(t="bars", n=31, h=3),
     KV(["Daily target", "Weekly total", "Best day", "Average"], cols=4, h=1)], "BODY")
add(C, "Body Measurements", "Same tape, same time of day, once a month.",
    [T([("Measurement", .2), ("Start", .1), ("M1", .07), ("M2", .07), ("M3", .07), ("M4", .07),
        ("M5", .07), ("M6", .07), ("Change", .1), ("Notes", .18)], 14, h=3),
     L(n=3, title="HOW THINGS FIT", h=1)], "BODY")
add(C, "Self-Care Menu", "Pick by how much you have left in the tank, not by what you should do.",
    [SP([(1, [CK(12, title="FIVE MINUTES")]), (1, [CK(12, title="HALF AN HOUR")]),
         (1, [CK(12, title="A WHOLE EVENING")]), (1, [CK(12, title="WHEN NOTHING HELPS")])])], "BODY")
add(C, "Energy Audit", "Two columns: what gives energy, what takes it. Be specific.",
    [SP([(1, [L(n=16, title="GIVES ENERGY")]), (1, [L(n=16, title="TAKES ENERGY")])], h=3),
     dict(t="score", rows=["Morning", "Midday", "Afternoon", "Evening"], scale=5, labelw=.3,
          title="TYPICAL ENERGY BY TIME OF DAY", h=1)], "BODY")

# ============================================================== MIND (14)
C = "mind"
add(C, "Gratitude Journal", "Three lines a day beats one perfect entry a month.",
    [T([("Date", .12), ("Grateful for", .5), ("Because", .38)], 20)], "MIND")
add(C, "Daily Gratitude", "One page, one day, no word count.",
    [KV(["Date", "Mood"], cols=2, h=1),
     dict(t="boxes", labels=["THREE GOOD THINGS", "SOMEONE I APPRECIATED", "SOMETHING I ALMOST MISSED", "A SMALL WIN"],
          cols=2, rows=2, h=4)], "MIND")
add(C, "Weekly Gratitude", "Seven prompts, one per day, filled whenever you get to them.",
    [dict(t="boxes", labels=["DAY 1", "DAY 2", "DAY 3", "DAY 4", "DAY 5", "DAY 6", "DAY 7", "THE WEEK, IN ONE LINE"],
          cols=4, rows=2)], "MIND")
add(C, "Bucket List", "Big and small. Add a rough date or it stays a daydream.",
    [T([("It", .42), ("Why it matters", .28), ("Rough when", .14), ("Done", .16)], 22, checkcol=True)], "MIND")
add(C, "Quote Collection", "Lines worth keeping, with where you found them.",
    [dict(t="boxes", fill_label="", cols=2, rows=4, inner_lines=True)], "MIND")
add(C, "Letter to Future Self", "Write it now. Set a date to read it. Do not edit it in between.",
    [KV(["Written on", "To be opened"], cols=2, h=1), L(n=22, h=6)], "MIND")
add(C, "Vision Board", "Drop images and words into the frames. Leave the middle for the one-liner.",
    [SP([(1, [dict(t="sketch", h=1), dict(t="sketch", h=1)]),
         (1, [dict(t="sketch", h=2), L(n=2, h=1)]),
         (1, [dict(t="sketch", h=1), dict(t="sketch", h=1)])], h=4),
     L(n=1, title="THE YEAR IN ONE SENTENCE", h=1)], "MIND")
add(C, "Dream Life Blueprint", "Describe the ordinary Tuesday, not the highlight reel.",
    [dict(t="boxes", labels=["WHERE I LIVE", "HOW THE DAY STARTS", "WORK THAT FITS", "WHO IS AROUND",
                             "WHAT I DO WITH MY BODY", "WHAT MONEY IS FOR", "WHAT I HAVE STOPPED DOING",
                             "THE FIRST STEP"], cols=4, rows=2)], "MIND")
add(C, "Dream Journal", "Write it before you are properly awake or it is gone.",
    [KV(["Date", "Woke at", "Sleep quality"], cols=3, h=1),
     SP([(2, [L(n=16, title="WHAT HAPPENED")]),
         (1, [L(n=7, title="PEOPLE & PLACES"), L(n=7, title="HOW IT FELT")])], h=5)], "MIND")
add(C, "Affirmations", "Present tense, specific, and something you can nearly believe today.",
    [dict(t="boxes", fill_label="", cols=2, rows=5, inner_lines=True, h=4),
     L(n=2, title="THE ONE I NEED MOST THIS WEEK", h=1)], "MIND")
add(C, "Brain Dump", "Empty your head first. Sort it afterwards.",
    [dict(t="dots", pitch=15, h=4),
     SP([(1, [CK(6, title="ACTUALLY A TASK")]), (1, [L(n=6, title="ACTUALLY A WORRY")]),
         (1, [L(n=6, title="ACTUALLY NOTHING")])], h=2)], "MIND")
add(C, "Mind Map", "One idea in the middle, branches outward, no editing on the first pass.",
    [dict(t="mindmap", n=8, h=5), L(n=2, title="WHAT THE MAP IS ABOUT", h=1)], "MIND")
add(C, "Reflection Prompts", "Answer two. Leave the rest for another week.",
    [dict(t="boxes", labels=["WHAT WENT BETTER THAN EXPECTED", "WHAT I AVOIDED, AND WHY",
                             "WHERE I WAS TOO HARD ON MYSELF", "WHAT I WANT MORE OF",
                             "A DECISION I AM STILL CARRYING", "WHAT I WOULD TELL A FRIEND IN MY POSITION"],
          cols=3, rows=2)], "MIND")
add(C, "Digital Detox Log", "Record screen hours honestly, then write what you did instead.",
    [T([("Day", .09), ("Screen hours", .13), ("Biggest app", .18), ("Phone-free window", .18),
        ("What I did instead", .28), ("Felt", .14)], 18, h=3),
     KV(["Weekly average", "Best day", "One rule for next week"], cols=3, h=1)], "MIND")

# ============================================================== WORK (18)
C = "work"
add(C, "To-Do List", "Three must-dos at the top. Everything else is optional today.",
    [SP([(1, [CK(3, title="MUST DO", h=1), CK(12, title="IF THERE IS TIME", h=3)]),
         (1, [CK(15, title="TASKS", h=4)]),
         (1, [L(n=8, title="WAITING ON", h=2), L(n=6, title="NOTES", h=2)])])], "WORK")
add(C, "Master Task List", "Everything, in one place, with the project it belongs to.",
    [T([("Task", .32), ("Project", .16), ("Priority", .1), ("Due", .12), ("Status", .14), ("Done", .16)], 24, checkcol=True)], "WORK")
add(C, "Time Blocking", "Book the deep work first and let the rest fit around it.",
    [dict(t="hours", hours=list(range(6, 24)), ncols=5, labelw=.08,
          collabels=["DAY 1", "DAY 2", "DAY 3", "DAY 4", "DAY 5"])], "WORK")
add(C, "Time Audit", "Log a week in half-hours before deciding you have no time.",
    [dict(t="hours", hours=list(range(6, 24)), ncols=7, labelw=.07,
          collabels=["D1", "D2", "D3", "D4", "D5", "D6", "D7"], h=4),
     KV(["Hours on deep work", "Hours on admin", "Hours lost", "One thing to cut"], cols=4, h=1)], "WORK")
add(C, "Focus Session Log", "Start, stop, and what actually broke the session.",
    [T([("Date", .1), ("Task", .24), ("Start", .09), ("End", .09), ("Minutes", .1),
        ("Interruptions", .12), ("What broke focus", .26)], 20)], "WORK")
add(C, "Priority Matrix", "Sort by urgency and importance, then be honest about the bottom-right.",
    [dict(t="matrix", quads=["DO NOW", "SCHEDULE IT", "HAND IT OVER", "LET IT GO"],
          xaxis="URGENT →", yaxis="IMPORTANT →")], "WORK")
add(C, "Appointment Log", "Who, when, where, and what you need to bring.",
    [T([("Date", .11), ("Time", .09), ("With", .2), ("Where", .2), ("Purpose", .24), ("Bring", .16)], 20)], "WORK")
add(C, "Meeting Notes", "Decisions and owners. Everything else is a transcript nobody rereads.",
    [KV(["Meeting", "Date", "Attendees", "Purpose"], cols=2, h=1),
     SP([(2, [L(n=16, title="DISCUSSION")]),
         (1, [dict(t="table", cols=[("Action", .58), ("Owner", .24), ("By", .18)], rows=10, title="ACTIONS")])], h=5)], "WORK")
add(C, "SMART Goals", "If you cannot say how you will measure it, it is still a wish.",
    [L(n=1, title="THE GOAL", h=1),
     dict(t="boxes", labels=["SPECIFIC", "MEASURABLE", "ACHIEVABLE", "RELEVANT", "TIME-BOUND", "FIRST ACTION"],
          cols=3, rows=2, h=4),
     KV(["Start date", "Review date", "Deadline"], cols=3, h=1)], "WORK")
add(C, "90-Day Goals", "Three months is long enough to matter and short enough to feel real.",
    [SP([(1, [L(n=1, title="THE ONE THING", h=1), dict(t="table", cols=[("Milestone", .6), ("By", .2), ("✓", .2)], rows=8, checkcol=True, title="MILESTONES", h=3)]),
         (1, [L(n=12, title="WEEKLY ACTIONS", h=4)]),
         (1, [L(n=6, title="WHAT COULD DERAIL THIS", h=2), L(n=6, title="HOW I WILL KNOW IT WORKED", h=2)])])], "WORK")
add(C, "Long-Term Goals", "Five horizons. Fill in whichever ones you can see.",
    [dict(t="boxes", labels=["THIS YEAR", "IN THREE YEARS", "IN FIVE YEARS", "IN TEN YEARS",
                             "WHAT STAYS TRUE THROUGHOUT", "WHAT I AM WILLING TO TRADE"],
          cols=3, rows=2)], "WORK")
add(C, "Project Planner", "Scope, phases, owners and the risks you already suspect.",
    [KV(["Project", "Owner", "Start", "Target", "Budget", "Status"], cols=3, h=1),
     SP([(2, [dict(t="table", cols=[("Phase / task", .4), ("Owner", .18), ("Start", .14), ("Due", .14), ("✓", .14)], rows=14, checkcol=True, title="PLAN")]),
         (1, [L(n=6, title="SUCCESS LOOKS LIKE", h=1), L(n=6, title="RISKS", h=1), L(n=6, title="DEPENDENCIES", h=1)])], h=5)], "WORK")
add(C, "Project Timeline", "Milestones down the spine, detail on either side.",
    [dict(t="timeline", n=10, axis=.2, h=5),
     KV(["Kick-off", "Midpoint review", "Delivery"], cols=3, h=1)], "WORK")
add(C, "Habit Grid", "Twelve habits, thirty-one days, no streak-shaming.",
    [TR([""] * 12, cols=31, labelw=.2, h=4),
     SP([(1, [KV(["Best streak", "Days complete", "Hardest habit"], cols=3)]),
         (1, [L(n=2, title="ADJUST FOR NEXT MONTH")])], h=1)], "WORK")
add(C, "30-Day Challenge", "Name it, define done, then fill one square a day.",
    [KV(["The challenge", "Done means", "Start date", "Reward"], cols=2, h=1),
     dict(t="boxes", fill_label="", cols=10, rows=3, inner_lines=False, h=4),
     L(n=2, title="WHAT I NOTICED", h=1)], "WORK")
add(C, "Weekly Review", "Twenty minutes on a Friday saves a fortnight of drift.",
    [SP([(1, [L(n=8, title="WHAT GOT DONE", h=2), L(n=8, title="WHAT DID NOT", h=2)]),
         (1, [L(n=8, title="WHAT I LEARNED", h=2), L(n=8, title="WHAT TO CHANGE", h=2)]),
         (1, [CK(10, title="CARRIED INTO NEXT WEEK", h=2), dict(t="score", rows=["Focus", "Energy", "Progress", "Balance"], scale=5, labelw=.42, title="THE WEEK, SCORED", h=2)])])], "WORK")
add(C, "Idea Capture", "Catch it now, judge it later.",
    [T([("Date", .1), ("Idea", .34), ("Sparked by", .2), ("Next step", .24), ("Keep", .12)], 20, checkcol=True)], "WORK")
add(C, "Decision Log", "Record what you knew at the time so hindsight cannot rewrite it.",
    [KV(["Decision", "Date", "Decided by", "Review on"], cols=2, h=1),
     SP([(1, [L(n=10, title="OPTIONS CONSIDERED")]), (1, [L(n=10, title="WHY THIS ONE")]),
         (1, [L(n=10, title="WHAT WOULD CHANGE MY MIND")])], h=4),
     L(n=2, title="WHAT ACTUALLY HAPPENED", h=1)], "WORK")

# ============================================================== MONEY (18)
C = "money"
add(C, "Finance Overview", "The whole picture on one page, updated once a month.",
    [SP([(1, [KV(["Cash", "Savings", "Investments", "Debt", "Net worth", "Last updated"], cols=2, title="RIGHT NOW", h=2),
              dict(t="bars", n=12, labels=MON12, title="NET WORTH BY MONTH", h=3)]),
         (1, [dict(t="table", cols=[("Account", .38), ("Type", .22), ("Balance", .22), ("Rate", .18)], rows=14, title="ACCOUNTS", h=3),
              L(n=4, title="THIS MONTH'S PRIORITY", h=2)])])], "MONEY")
add(C, "Financial Goals", "Target, deadline, and the monthly number that gets you there.",
    [T([("Goal", .26), ("Target", .12), ("By when", .12), ("Saved so far", .14), ("Monthly needed", .16), ("Progress", .2)], 16, h=3),
     KV(["Total targeted", "Total saved", "Monthly commitment"], cols=3, h=1)], "MONEY")
add(C, "Monthly Expenses", "Every outgoing, categorised, so the total stops being a surprise.",
    [T([("Date", .1), ("Description", .28), ("Category", .16), ("Method", .14), ("Amount", .14), ("Necessary", .18)], 26, checkcol=True)], "MONEY")
add(C, "Savings Tracker", "Colour in a segment per deposit. The bar is the reward.",
    [dict(t="meters", rows=["Goal 1", "Goal 2", "Goal 3", "Goal 4", "Goal 5", "Goal 6", "Goal 7", "Goal 8"],
          segments=20, labelw=.26, h=3),
     dict(t="table", cols=[("Goal", .3), ("Target", .18), ("Balance", .18), ("Monthly", .16), ("Done by", .18)], rows=8, h=2)], "MONEY")
add(C, "Sinking Funds", "Known future costs, divided by the months until they land.",
    [T([("Fund", .22), ("Needed by", .12), ("Total needed", .14), ("Months left", .12),
        ("Per month", .14), ("Saved", .12), ("Remaining", .14)], 18, h=3),
     KV(["Total per month", "Total saved", "Total still needed"], cols=3, h=1)], "MONEY")
add(C, "Bill Tracker", "Due dates down one side, twelve months across.",
    [dict(t="tracker", rows=[""] * 14, cols=12, labelw=.24, colhdr=MON12, h=4),
     KV(["Fixed monthly total", "Highest month", "Next to review"], cols=3, h=1)], "MONEY")
add(C, "Subscription Tracker", "The small recurring charges that quietly add up to a holiday.",
    [T([("Service", .22), ("Billed", .12), ("Amount", .12), ("Annual cost", .14),
        ("Renews", .12), ("Still using it", .12), ("Cancel by", .16)], 18, h=3),
     KV(["Monthly total", "Annual total", "Cancelled this year"], cols=3, h=1)], "MONEY")
add(C, "Debt Payoff", "Balance, rate, minimum — then decide snowball or avalanche and stick to it.",
    [T([("Debt", .22), ("Balance", .13), ("Rate", .1), ("Minimum", .12), ("Extra", .12), ("Payoff date", .15), ("Order", .16)], 14, h=3),
     dict(t="meters", rows=["Debt 1", "Debt 2", "Debt 3", "Debt 4"], segments=20, labelw=.2, title="PROGRESS", h=2)], "MONEY")
add(C, "Upcoming Expenses", "The next six months of known costs, before they become emergencies.",
    [T([("When", .13), ("What", .28), ("Category", .17), ("Estimated", .14), ("Set aside", .14), ("Ready", .14)], 20, checkcol=True)], "MONEY")
add(C, "Emergency Fund", "Work out the target from real numbers, then fill the bar.",
    [SP([(1, [KV(["Essential monthly costs", "Months of cover wanted", "Target amount",
                  "Current balance", "Monthly contribution", "Full by"], cols=1, title="THE MATHS")]),
         (1, [dict(t="meters", rows=[f"{i * 10}%" for i in range(1, 11)], segments=10, labelw=.18, title="PROGRESS", h=2),
              L(n=4, title="WHAT COUNTS AS AN EMERGENCY", h=1)])])], "MONEY")
add(C, "Investment Tracker", "Holdings, contributions and value — reviewed quarterly, not daily.",
    [T([("Holding", .2), ("Account", .16), ("Units", .12), ("Cost basis", .14),
        ("Value", .14), ("Change", .12), ("Reviewed", .12)], 18, h=3),
     KV(["Total invested", "Current value", "Contributions this year"], cols=3, h=1)], "MONEY")
add(C, "Net Worth", "Assets minus liabilities, tracked monthly so the trend does the talking.",
    [SP([(1, [dict(t="table", cols=[("Asset", .55), ("Value", .45)], rows=12, title="ASSETS")]),
         (1, [dict(t="table", cols=[("Liability", .55), ("Balance", .45)], rows=12, title="LIABILITIES")])], h=3),
     dict(t="bars", n=12, labels=MON12, title="NET WORTH BY MONTH", h=2)], "MONEY")
add(C, "Income Log", "Every payment in, with the date it actually cleared.",
    [T([("Date", .11), ("Source", .24), ("Type", .16), ("Gross", .13), ("Deductions", .13), ("Net", .13), ("Cleared", .1)], 22, checkcol=True)], "MONEY")
add(C, "Side Income Tracker", "Hours in, money out, and whether the rate is worth it.",
    [T([("Month", .11), ("Stream", .21), ("Hours", .1), ("Income", .13), ("Costs", .12), ("Profit", .13), ("Per hour", .2)], 18, h=3),
     KV(["Best stream", "Total profit", "Effective hourly rate"], cols=3, h=1)], "MONEY")
add(C, "No-Spend Challenge", "Define the rules first, then fill a square for every clean day.",
    [KV(["Challenge length", "What still counts as allowed", "Start date", "Saving goal"], cols=2, h=1),
     dict(t="boxes", fill_label="", cols=10, rows=3, inner_lines=False, h=3),
     SP([(1, [L(n=4, title="WHAT I ALMOST BOUGHT")]), (1, [L(n=4, title="WHAT I SAVED")])], h=1)], "MONEY")
add(C, "Annual Spending Review", "Twelve months by category — the year's honest summary.",
    [dict(t="tracker", rows=["Housing", "Utilities", "Food", "Transport", "Health", "Insurance",
                             "Debt", "Savings", "Family", "Leisure", "Gifts", "Other"],
          cols=12, labelw=.18, colhdr=MON12, h=4),
     KV(["Total spent", "Biggest category", "Biggest change"], cols=3, h=1)], "MONEY")
add(C, "Deductible Expenses", "Keep the receipt reference next to the amount or it does not count.",
    [T([("Date", .1), ("Description", .24), ("Category", .16), ("Amount", .12),
        ("VAT / tax", .12), ("Receipt ref", .16), ("Filed", .1)], 22, checkcol=True)], "MONEY")
add(C, "Instalment Tracker", "Buy-now-pay-later, financing and plans — all the future you already spent.",
    [T([("Purchase", .2), ("Provider", .15), ("Total", .12), ("Per instalment", .14),
        ("Paid", .1), ("Remaining", .13), ("Final payment", .16)], 18, h=3),
     KV(["Committed per month", "Total outstanding", "Last payment due"], cols=3, h=1)], "MONEY")

assert len(TEMPLATES) == 84, len(TEMPLATES)
_counts = {}
for t in TEMPLATES:
    _counts[t["cat"]] = _counts.get(t["cat"], 0) + 1
assert _counts == {"life": 16, "body": 18, "mind": 14, "work": 18, "money": 18}, _counts
assert len({t["slug"] for t in TEMPLATES}) == 84
