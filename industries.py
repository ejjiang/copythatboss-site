"""Industries for the build-a-bot pages: copythatboss.com/<slug>/build-a-bot/

To test a new industry, copy one entry, change the words, then run:  python3 build.py
Everything else on the page (layout, how it works, team, footer) is shared.
"""

INDUSTRIES = {
    "re": {
        "title": "Build your own AI bot by text | Copy that, Boss!",
        "desc": "Build your own AI bot for your real estate business by text, then share it with your friends.",
        "smsBody": "Hey! I’d like to build a bot for real estate",
        "home": "/",
        "sub": "Text it the job like you’d brief a new hire. Your bot is ready in the same thread. Then send it to the agents you know, so they can use it too.",
        "field": "real estate",
        "people": "agents",
        "helper": "an assistant",
        "tagline": "For real estate agents and team leads",
        "shareP": "You know the job better than any software company. So build the bot you wish you had, then pass it to the agents in your office, your mastermind or your group chat.",
        "friend": "Mike",
        "share": {
            "pitch": "I built a bot that texts my open house sign-ins the next morning. It’s been great. Try it!",
            "bot": "Open House Follow-up", "by": "Jen",
            "replies": ["Wait you MADE this?? Setting it up now", "Sending it to my whole team"],
        },
        "thread": [
            {"you": True, "text": "Build me a bot that texts my open house sign-ins the next morning"},
            {"ai": True, "text": "On it. Should it sound like you, and what's the goal? A showing, a call, or just a check-in?"},
            {"you": True, "text": "Like me. Get them to book a showing"},
            {"card": True, "title": "Your bot is ready: Open House Follow-up", "rows": ["Texts sign-ins at 9 AM the next day", "Books showings on your calendar", "Asks you before anything unusual"]},
            {"ai": True, "text": "Nice work, you built that. Want to share it with friends? They each get their own copy."},
            {"you": True, "text": "Yes! Send it to Mike and Priya"},
            {"divider": True, "text": "11:06 PM"},
            {"card": True, "title": "Mike started using your bot", "rows": ["“Ok this is genius. Thank you!!”"]},
        ],
        "uses": [
            ("New lead follow-up", "Texts every new lead back, qualifies them and books the tour.", "Text every new Zillow lead in my voice and book a tour"),
            ("Open house follow-up", "Reaches everyone who signed in, while they still remember the house.", "Text my open house sign-ins the next morning"),
            ("Contract to close", "Chases the lender, title and the other agent so no deadline slips.", "Chase everyone on my deals until every deadline is met"),
            ("Seller updates", "Keeps your sellers in the loop without you writing the email.", "Send my sellers a weekly update on showings and feedback"),
            ("Showing feedback", "Gets feedback from buyer's agents after every showing.", "Ask the buyer's agent for feedback after each showing"),
            ("Past clients", "Stays in touch so past clients send you the next deal.", "Check in with past clients on their home anniversary"),
        ],
        "commSub": "Agents swapping the bots they built. Copy one in a tap, or share yours so the next agent doesn’t have to start from scratch.",
        "board": [
            ("Expired listing outreach", "Texts owners of expired listings in your area with a friendly intro."),
            ("Sunday open house reminder", "Reminds your sphere about this weekend’s open houses."),
            ("Lender handoff", "Intros a new buyer to your lender and checks it happened."),
            ("Birthday texts", "Sends past clients a short note on their birthday, in your voice."),
        ],
        "footer": [("AI ISA", "/real-estate-isa/"), ("AI TC", "/real-estate-tc/"), ("Build a bot", "/re/build-a-bot/")],
    },

    "home-services": {
        "title": "Build your own AI bot for your shop | Copy that, Boss!",
        "desc": "Build your own AI bot for your HVAC, plumbing or electrical shop by text, then share it with your friends.",
        "smsBody": "Hey! I’d like to build a bot for my shop",
        "home": "/home-services/build-a-bot/",
        "sub": "Text it the job like you’d brief a new CSR. Your bot is ready in the same thread. Then send it to the shop owners you know, so they can use it too.",
        "field": "the trades",
        "people": "owners",
        "helper": "your office",
        "tagline": "For HVAC, plumbing and electrical shop owners",
        "shareP": "You know the trades better than any software company. So build the bot you wish you had, then pass it to the owners in your peer group, your buying group or your group chat.",
        "friend": "Mike",
        "share": {
            "pitch": "I built a bot that follows up on every open estimate. It’s been great. Try it!",
            "bot": "Estimate Follow-up", "by": "Tony",
            "replies": ["Wait you MADE this?? Setting it up now", "Sending it to my service manager"],
        },
        "thread": [
            {"you": True, "text": "Build me a bot that follows up on every estimate we don't close on the spot"},
            {"ai": True, "text": "On it. Should it sound like you, and what's the goal? Approve the estimate, or book a second visit?"},
            {"you": True, "text": "Like me. Get them to approve it"},
            {"card": True, "title": "Your bot is ready: Estimate Follow-up", "rows": ["Texts the homeowner the next morning", "Answers questions about the estimate", "Asks you before offering any discount"]},
            {"ai": True, "text": "Nice work, you built that. Want to share it with friends? They each get their own copy."},
            {"you": True, "text": "Yes! Send it to Mike and Dave"},
            {"divider": True, "text": "11:06 PM"},
            {"card": True, "title": "Mike started using your bot", "rows": ["“Dude this is sick. Thank you!!”"]},
        ],
        "uses": [
            ("Missed call text-back", "Texts back every missed call and gets the job on the board.", "Text back every missed call and book the job"),
            ("Estimate follow-up", "Follows up on open estimates until the homeowner says yes or no.", "Follow up on every estimate we don’t close on the spot"),
            ("Maintenance reminders", "Gets members booked for their tune-up and fills slow days.", "Remind my maintenance members to book their tune-up"),
            ("Review requests", "Asks happy customers for a Google review after the job.", "Ask for a review after every 5-star job"),
            ("Tech on the way", "Lets customers know when the tech is headed over.", "Text customers when the tech is on the way"),
            ("Seasonal outreach", "Wakes up past customers before the busy season hits.", "Text past AC customers before the first heat wave"),
        ],
        "commSub": "Owners swapping the bots they built. Copy one in a tap, or share yours so the next shop doesn’t have to start from scratch.",
        "board": [
            ("Membership upsell", "Offers a maintenance plan after every repair call."),
            ("Weather reschedule", "Moves outdoor jobs and lets customers know when the weather turns."),
            ("Financing nudge", "Follows up on big-ticket estimates with your financing options."),
            ("Warranty registration", "Reminds customers to register their new equipment."),
        ],
        "footer": [("Build a bot", "/home-services/build-a-bot/")],
    },
}
