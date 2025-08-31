# app.py
# Streamlit app that wraps the AVI chatbot + trivia + adventure game.
# Updated: main menu default, single chat UI, removed controls, styling, fixes.

import streamlit as st
import os
import json
import re
import random
import time
from copy import deepcopy

# -------------------- CONFIG --------------------
DB_PATH = "chatbot_users.json"
MEMORY_FILE = "memory.txt"

# -------------------- STORAGE HELPERS --------------------

def load_users():
    try:
        if os.path.exists(DB_PATH):
            with open(DB_PATH, 'r', encoding='utf-8') as f:
                return json.load(f)
    except Exception:
        return {}
    return {}


def save_users(users):
    with open(DB_PATH, 'w', encoding='utf-8') as f:
        json.dump(users, f, indent=2, ensure_ascii=False)


def load_memory_file():
    memory = {"name": None, "last_city": None}
    if os.path.exists(MEMORY_FILE):
        try:
            with open(MEMORY_FILE, 'r', encoding='utf-8') as f:
                for line in f:
                    if "=" in line:
                        k, v = line.strip().split("=", 1)
                        memory[k] = v
        except Exception:
            pass
    return memory


def save_memory_file(memory):
    try:
        with open(MEMORY_FILE, 'w', encoding='utf-8') as f:
            for k, v in memory.items():
                if v is not None:
                    f.write(f"{k}={v}\n")
    except Exception:
        pass

# -------------------- STATIC DATA --------------------
facts = {
    "python": "Python is a high-level, interpreted programming language.",
    "chatbot": "A chatbot simulates human conversation.",
    "windows": "Windows is a popular operating system by Microsoft.",
    "ai": "AI stands for Artificial Intelligence — machines that mimic human thinking."
}

definitions = {
    "variable": "A variable is a named container for storing data in programming.",
    "function": "A function is a reusable block of code that performs a specific task.",
    "loop": "A loop repeatedly executes a block of code while a condition is true."
}

jokes = [
    "Why did the computer show up at work late? It had a hard drive!",
    "Why do programmers prefer dark mode? Because light attracts bugs.",
    "Why did the Python programmer wear glasses? Because he couldn't C!"
]

vacation_locations = [
    "New York City", "Los Angeles", "San Francisco", "Miami", "Chicago", "Las Vegas",
    "Orlando", "Seattle", "Boston", "Washington D.C.", "Honolulu", "San Diego", "Denver",
    "Austin", "Nashville", "New Orleans", "Charleston", "Savannah", "Portland",
    "Phoenix", "Lake Tahoe", "Aspen", "Sedona", "Grand Canyon", "Yellowstone National Park",
    "Yosemite National Park", "Zion National Park", "Glacier National Park", "Maui", "Kauai",
    "Paris", "Rome", "London", "Barcelona", "Amsterdam", "Prague"
]

trivia_questions_answers = {
  "What is the capital of France?": "Paris",
  "Who painted the Mona Lisa?": "Leonardo da Vinci",
  "What is the largest planet in our solar system?": "Jupiter",
  "Which U.S. state is known as the Sunshine State?": "Florida",
  "In which year did the Titanic sink?": "1912",
  "What is the smallest prime number?": "2",
  "Who wrote 'Romeo and Juliet'?": "William Shakespeare",
  "Which element has the chemical symbol 'O'?": "Oxygen",
  "How many continents are there on Earth?": "7",
  "Which country gifted the Statue of Liberty to the U.S.?": "France",
  "Who is known as the father of computers?": "Charles Babbage",
  "What is the hardest natural substance on Earth?": "Diamond",
  "In which city is the Colosseum located?": "Rome",
  "What is the main ingredient in guacamole?": "Avocado",
  "Which planet is known as the Red Planet?": "Mars",
  "What is the longest river in the world?": "Nile",
  "Who was the first person to walk on the Moon?": "Neil Armstrong",
  "What is the currency of Japan?": "Yen",
  "How many degrees are in a circle?": "360",
  "Which ocean is the largest?": "Pacific Ocean",
  "What is the tallest mountain in the world?": "Mount Everest",
  "Which animal is known as the King of the Jungle?": "Lion",
  "What is the capital of Canada?": "Ottawa",
  "In which country would you find the ancient city of Petra?": "Jordan",
  "Which chemical element has the symbol 'Au'?": "Gold",
  "What is the largest desert in the world?": "Sahara Desert",
  "Who was the first president of the United States?": "George Washington",
  "Which famous ship sank after hitting an iceberg in 1912?": "Titanic",
  "Which continent is known as the 'Dark Continent'?": "Africa",
  "What year did World War II end?": "1945",
  "Who discovered penicillin?": "Alexander Fleming",
  "What is the longest river in the United States?": "Missouri River",
  "What is the fastest land animal?": "Cheetah",
  "What is the national flower of Japan?": "Cherry Blossom",
  "Who invented the telephone?": "Alexander Graham Bell",
  "What is the name of the fictional wizard school in Harry Potter?": "Hogwarts",
  "Who is the author of '1984'?": "George Orwell",
  "Which planet is closest to the Sun?": "Mercury",
  "What is the capital of Australia?": "Canberra",
  "Which country is known for inventing pizza?": "Italy",
  "Who wrote 'The Catcher in the Rye'?": "J.D. Salinger",
  "What is the most common gas in Earth's atmosphere?": "Nitrogen",
  "In which country can you find the Great Barrier Reef?": "Australia",
  "Who painted the ceiling of the Sistine Chapel?": "Michelangelo",
  "Which country is home to the Great Pyramids of Giza?": "Egypt",
  "What is the capital of Brazil?": "Brasília",
  "What is the symbol for potassium on the periodic table?": "K",
  "Which country has the largest population?": "China",
  "What is the hardest rock?": "Diamond",
  "What is the largest island in the world?": "Greenland",
  "What is the capital of Germany?": "Berlin",
  "What does the acronym 'HTTP' stand for?": "HyperText Transfer Protocol",
  "What is the currency of the United Kingdom?": "Pound Sterling",
  "Which country is famous for the Eiffel Tower?": "France",
  "Which Disney princess has a pet tiger named Rajah?": "Jasmine",
  "Which fruit is known for having its seeds on the outside?": "Strawberry",
  "What is the name of the longest-running Broadway show?": "The Phantom of the Opera",
  "What is the largest ocean in the world?": "Pacific Ocean",
  "What is the largest country by area?": "Russia",
  "What is the capital of Spain?": "Madrid",
  "Which element has the symbol 'Na'?": "Sodium",
  "Which bird is known for its colorful tail feathers and elaborate courtship dance?": "Peacock",
  "Which planet is the hottest in our solar system?": "Venus",
  "Who was the first woman to fly solo across the Atlantic Ocean?": "Amelia Earhart",
  "Which is the smallest country in the world by area?": "Vatican City",
  "What is the main ingredient in hummus?": "Chickpeas",
  "What animal is known to have a black box-shaped heart?": "Shark",
  "Who invented the light bulb?": "Thomas Edison",
  "Which natural disaster is measured by the Richter scale?": "Earthquake",
  "What is the largest city in the United States by population?": "New York City",
  "What is the longest-running animated television series?": "The Simpsons",
  "Who was the Greek god of thunder?": "Zeus",
  "Which U.S. state is famous for the Grand Canyon?": "Arizona",
  "What is the official language of Brazil?": "Portuguese",
  "Which country is known as the Land of the Rising Sun?": "Japan",
  "Which Disney movie features a character named Simba?": "The Lion King",
  "What is the smallest bone in the human body?": "Stapes (in the ear)",
  "Who directed the movie 'Titanic'?": "James Cameron",
  "What is the capital of Italy?": "Rome",
  "What is the largest species of shark?": "Whale Shark",
  "In what year did the Berlin Wall fall?": "1989",
  "What fruit is known for having a crown on top?": "Pineapple",
  "What is the official language of Egypt?": "Arabic",
  "What is the largest mammal in the world?": "Blue Whale",
  "What is the primary ingredient in the Japanese dish sushi?": "Rice",
  "Who was the first African American president of the U.S.?": "Barack Obama",
  "What was the first video game to feature Mario?": "Donkey Kong",
  "Who discovered America in 1492?": "Christopher Columbus",
  "Which is the tallest building in the world?": "Burj Khalifa",
  "What is the main ingredient in a traditional Japanese soup called miso soup?": "Miso paste",
  "What does 'www' stand for in a website address?": "World Wide Web",
  "Which famous physicist developed the theory of relativity?": "Albert Einstein",
  "Which animal is known for its ability to change colors?": "Chameleon",
  "Which country is home to the famous landmark Christ the Redeemer?": "Brazil",
  "Which language is primarily spoken in Argentina?": "Spanish",
  "What is the capital of India?": "New Delhi",
  "What is the square root of 64?": "8",
  "Who wrote 'The Great Gatsby'?": "F. Scott Fitzgerald",
  "What is the largest volcano in the solar system?": "Olympus Mons",
  "Which country has the most official languages?": "South Africa",
  "What type of animal is the largest living terrestrial creature?": "Elephant",
  "Who invented the airplane?": "Wright Brothers",
  "What is the currency of Switzerland?": "Swiss Franc",
  "What element has the symbol 'Fe'?": "Iron",
  "Who discovered gravity?": "Isaac Newton",
  "Which country is known for the landmark called the Acropolis?": "Greece",
  "Who played Jack Dawson in the movie 'Titanic'?": "Leonardo DiCaprio",
  "In which year did the first manned moon landing occur?": "1969",
  "What is the capital of Japan?": "Tokyo",
  "What is the second-largest country by area?": "Canada",
  "Who was the first human to travel into space?": "Yuri Gagarin"
}

# -------------------- ADVENTURE WORLD TEMPLATE --------------------
world_template = {
    "forest": {
        "description": "You are in a dense forest. Paths lead to a mountain and a village.",
        "options": [
            ("Go to the mountain", "mountain"),
            ("Go to the village", "village"),
            ("Check your inventory", "inventory"),
            ("Rest and recover HP", "rest")
        ],
        "items": ["herb"]
    },
    "mountain": {
        "description": "You reach the base of a tall mountain. A dark cave entrance is visible.",
        "options": [
            ("Enter the cave", "cave"),
            ("Return to the forest", "forest"),
            ("Check your inventory", "inventory")
        ]
    },
    "cave": {
        "description": "Inside the cave, a wild goblin appears! Prepare to fight!",
        "enemy": {
            "name": "Goblin",
            "hp": 10,
            "attack": 3
        },
        "options": [
            ("Attack the goblin", "attack"),
            ("Run back to mountain base", "mountain")
        ]
    },
    "village": {
        "description": "You arrive at a peaceful village. An old man beckons you to talk.",
        "npc": {
            "name": "Old Man",
            "dialogue": [
                "Welcome traveler! Can you help us find the lost treasure?",
                "If you bring back the golden crown from the castle, you'll be rewarded."
            ]
        },
        "options": [
            ("Talk to the Old Man", "talk_npc"),
            ("Go to the castle", "castle"),
            ("Return to the forest", "forest"),
            ("Check your inventory", "inventory")
        ]
    },
    "castle": {
        "description": "You arrive at a majestic castle rumored to hide treasures.",
        "options": [
            ("Search the throne room", "throne_room"),
            ("Explore the dungeon", "dungeon"),
            ("Return to the village", "village"),
            ("Check your inventory", "inventory")
        ]
    },
    "throne_room": {
        "description": "The throne room glitters with gold. You see a golden crown on a pedestal.",
        "items": ["golden crown"],
        "options": [
            ("Take the golden crown", None),
            ("Return to the castle entrance", "castle")
        ]
    },
    "dungeon": {
        "description": "The dungeon is dark and eerie. Suddenly, a skeleton warrior blocks your path!",
        "enemy": {
            "name": "Skeleton Warrior",
            "hp": 15,
            "attack": 4
        },
        "options": [
            ("Attack the skeleton warrior", "attack"),
            ("Run back to castle entrance", "castle")
        ]
    }
}

player_template = {
    "location": "forest",
    "inventory": [],
    "hp": 20,
    "quests": [],
    "gold": 0
}

# -------------------- CHAT + LOGIC HELPERS --------------------

def greet(user_input):
    if "name is" in user_input:
        name = user_input.split("name is")[-1].strip().capitalize()
        st.session_state.memory["name"] = name
        save_memory_file(st.session_state.memory)
        return f"Nice to meet you, {name}!"
    elif st.session_state.memory.get("name"):
        return f"Hello again, {st.session_state.memory.get('name')}!"
    return "Hi there! What's your name?"


def farewell():
    return "Goodbye! Hope to chat again soon!"


def get_help():
    # removed "Say hi or bye" from here as requested
    return (
        "Here’s what I can do:\n"
        "- Solve math (e.g., 5 + 3 * 2)\n"
        "- Answer facts (e.g., what is Python?)\n"
        "- Define programming terms (e.g., define function)\n"
        "- Convert units (e.g., 10 cm to inches, 5 kg to lbs)\n"
        "- Remember your name (e.g., my name is Alice)\n"
        "- Tell a joke\n"
        "- Simulate weather (e.g., weather in Tokyo)\n"
        "- Play trivia and an adventure game (interactive)\n"
    )


def solve_math(user_input):
    expr = re.findall(r"[0-9\+\-\*\/\.\(\)\s]+", user_input)
    if expr:
        try:
            result = eval("".join(expr))
            return f"The answer is {result}."
        except Exception:
            return "That looks like invalid math!"
    return "Try something like '12 + 4' or '8 * (2 + 3)'."


def convert_units(user_input):
    if "cm to inch" in user_input or "cm to inches" in user_input:
        match = re.search(r"(\d+(\.\d+)?)", user_input)
        if match:
            cm = float(match.group(1))
            inches = round(cm / 2.54, 2)
            return f"{cm} cm is about {inches} inches."
    elif "inch to cm" in user_input or "inches to cm" in user_input:
        match = re.search(r"(\d+(\.\d+)?)", user_input)
        if match:
            inch = float(match.group(1))
            cm = round(inch * 2.54, 2)
            return f"{inch} inches is about {cm} cm."
    elif "kg to lb" in user_input or "kg to lbs" in user_input:
        match = re.search(r"(\d+(\.\d+)?)", user_input)
        if match:
            kg = float(match.group(1))
            lbs = round(kg * 2.20462, 2)
            return f"{kg} kg is about {lbs} lbs."
    elif "lb to kg" in user_input or "lbs to kg" in user_input:
        match = re.search(r"(\d+(\.\d+)?)", user_input)
        if match:
            lb = float(match.group(1))
            kg = round(lb / 2.20462, 2)
            return f"{lb} lbs is about {kg} kg."
    return "I can convert: cm/inches, inches/cm, kg/lbs, lbs/kg."


def tell_joke():
    return random.choice(jokes)


def define_term(user_input):
    for word in definitions:
        if word in user_input:
            return f"{word.capitalize()}: {definitions[word]}"
    return "I don't have a definition for that term yet."


def get_fact(user_input):
    for topic in facts:
        if topic in user_input:
            return facts[topic]
    return "I don't know much about that topic."


def fake_weather(user_input):
    m = re.search(r"weather in (.+)", user_input)
    if not m:
        return "Try asking like: 'What's the weather in Tokyo?'"
    city = m.group(1).strip().capitalize()
    st.session_state.memory['last_city'] = city
    save_memory_file(st.session_state.memory)
    weather_conditions = ["sunny", "cloudy", "rainy", "stormy", "foggy", "snowy", "windy", "humid", "dry"]
    moods = [
        "with a chance of mystery.",
        "and the birds are singing.",
        "perfect for a walk.",
        "stay indoors if you can!",
        "just like your mood, maybe?",
        "not ideal for picnics.",
        "time to grab a coat!",
        "a good day for coding.",
    ]
    condition = random.choice(weather_conditions)
    temperature = random.randint(-5, 35)
    extra = random.choice(moods)
    return f"The weather in {city} is {condition}, around {temperature}°C — {extra}"


def suggest_vacation(user_input):
    return random.choice(vacation_locations)

# -------------------- TRIVIA HANDLERS --------------------

def init_trivia():
    q = random.choice(list(trivia_questions_answers.keys()))
    st.session_state.trivia = {
        'question': q,
        'answer': trivia_questions_answers[q],
        'attempts': 0,
        'completed': False
    }


def check_trivia_answer(ans):
    t = st.session_state.trivia
    if t is None:
        return "No trivia in progress."
    t['attempts'] += 1
    if ans.strip().lower() == t['answer'].strip().lower():
        t['completed'] = True
        return f"Great job! Correct answer: {t['answer']}"
    else:
        if t['attempts'] >= 2:
            t['completed'] = True
            return f"Sorry, out of attempts. The correct answer was: {t['answer']}"
        else:
            return "Incorrect — try one more time!"

# -------------------- ADVENTURE HANDLERS --------------------

def init_adventure():
    st.session_state.adventure = {
        'player': deepcopy(player_template),
        'world': deepcopy(world_template),
        'messages': []
    }


def describe_location_for_ui():
    adv = st.session_state.adventure
    if not adv:
        return []
    loc = adv['player']['location']
    place = adv['world'][loc]
    lines = []
    lines.append(place.get('description', ''))
    if 'items' in place and place['items']:
        lines.append('Items here: ' + ', '.join(place['items']))
    if 'enemy' in place:
        e = place['enemy']
        lines.append(f"Enemy: {e['name']} (HP: {e['hp']})")
    if 'npc' in place:
        lines.append(f"{place['npc']['name']} is here.")

    options = []
    # pickup options first
    if 'items' in place and place['items']:
        for item in place['items']:
            options.append((f"Pick up the {item}", f"pickup_{item}"))
    # normal options
    for desc, dest in place.get('options', []):
        # dest may be None for "take" actions
        key = dest if dest is not None else f"take_{loc}"
        options.append((desc, key))
    return lines, options


def handle_adventure_action(action_key):
    adv = st.session_state.adventure
    player = adv['player']
    world = adv['world']
    loc = player['location']
    place = world[loc]

    # pickup
    if action_key.startswith('pickup_'):
        item = action_key.split('pickup_', 1)[1]
        if 'items' in place and item in place['items']:
            place['items'].remove(item)
            player['inventory'].append(item)
            adv['messages'].append(f"You picked up: {item}")
        else:
            adv['messages'].append("Item not available.")
        return

    # inventory
    if action_key == 'inventory':
        inv = player['inventory']
        adv['messages'].append("Inventory: " + (', '.join(inv) if inv else 'Empty'))
        return

    # rest
    if action_key == 'rest':
        player['hp'] = 20
        adv['messages'].append("You rest and recover your health to full.")
        return

    # talk to npc
    if action_key == 'talk_npc':
        npc = place.get('npc')
        if npc:
            for line in npc.get('dialogue', []):
                adv['messages'].append(f"{npc['name']}: {line}")
            if 'Find the golden crown' not in player['quests']:
                player['quests'].append('Find the golden crown')
                adv['messages'].append('[Quest added: Find the golden crown]')
        else:
            adv['messages'].append("There's no one to talk to.")
        return

    # attack
    if action_key == 'attack':
        enemy = place.get('enemy')
        if enemy:
            # player attack
            player_attack = 5
            enemy['hp'] -= player_attack
            adv['messages'].append(f"You strike the {enemy['name']} for {player_attack} damage!")
            if enemy['hp'] <= 0:
                adv['messages'].append(f"You defeated the {enemy['name']}!")
                place.pop('enemy', None)
                if enemy['name'] == 'Goblin':
                    adv['messages'].append("You find 5 gold coins on the goblin.")
                    player['gold'] += 5
                elif enemy['name'] == 'Skeleton Warrior':
                    adv['messages'].append("You find a rusty sword and 10 gold coins.")
                    player['inventory'].append('rusty sword')
                    player['gold'] += 10
                return
            # enemy hits back
            player['hp'] -= enemy['attack']
            adv['messages'].append(f"The {enemy['name']} hits back for {enemy['attack']} damage!")
            if player['hp'] <= 0:
                adv['messages'].append('You have been defeated... Game Over.')
                # reset adventure
                init_adventure()
        else:
            adv['messages'].append("There's no enemy here to attack.")
        return

    # take action when dest is None
    if action_key.startswith('take_'):
        adv['messages'].append("There's nothing to take here.")
        return

    # normal move
    if action_key in world:
        player['location'] = action_key
        adv['messages'].append(f"You move to {action_key}.")
        return

# -------------------- CHATBOT REPLY (MAIN LOGIC) --------------------

def chatbot_reply(user_input):
    if not user_input:
        return ""
    u = user_input.lower().strip()

    if u == "clear":
        st.session_state.chat_history = []
        return "Screen cleared!"

    if u in ["bye", "goodbye", "exit", "quit"]:
        return farewell()

    if "trivia" in u:
        st.session_state.mode = 'trivia'
        init_trivia()
        return "Starting trivia — check the Trivia area below."

    if "adventure" in u or "play adventure" in u:
        st.session_state.mode = 'adventure'
        init_adventure()
        return "Adventure started — use the Adventure area below."

    if u.startswith("my name is") or "name is" in u:
        return greet(user_input)

    if u in ["hi", "hello", "hey"]:
        return greet(user_input)

    if "help" in u:
        return get_help()

    if re.search(r"[0-9]", u) and any(op in u for op in "+-*/"):
        return solve_math(user_input)

    if "convert" in u or any(unit in u for unit in ["cm", "inch", "kg", "lb", "lbs", "inches"]):
        return convert_units(user_input)

    if "define" in u:
        return define_term(user_input)

    if "joke" in u:
        return tell_joke()

    if "weather in" in u:
        return fake_weather(user_input)

    if "vacation" in u:
        return suggest_vacation(user_input)

    # fall back to facts
    if any(q in u for q in ["what is", "tell me about", "who is", "explain"]):
        return get_fact(user_input)

    return "I'm not sure how to help with that. Try asking for help."

# -------------------- STREAMLIT UI --------------------

st.set_page_config(page_title="AVI - Chatbot", layout="wide")

# CSS overrides: style buttons (black background + white text)
st.markdown(
    """
    <style>
    /* Generic button style (affects st.button where allowed) */
    div.stButton > button {
        background-color: #000000;
        color: white;
        border-radius: 8px;
    }
    /* Download button sometimes uses different class - force text color */
    button[title="Download file"] { color: white !important; }
    </style>
    """,
    unsafe_allow_html=True,
)

# Initialize session state and storage
if 'users' not in st.session_state:
    st.session_state.users = load_users()
if 'memory' not in st.session_state:
    st.session_state.memory = load_memory_file()
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []  # list of (speaker, message)
if 'mode' not in st.session_state:
    st.session_state.mode = 'chat'  # chat / trivia / adventure
if 'trivia' not in st.session_state:
    st.session_state.trivia = None
if 'adventure' not in st.session_state:
    st.session_state.adventure = None

# Top bar
st.title("🤖 AVI — Artificial Virtual Intelligence")
st.write("Version 1.1 — interactive Streamlit version")

st.markdown("---")

# Welcome / memory notice
if st.session_state.memory.get('name'):
    st.subheader(f"Welcome back, {st.session_state.memory.get('name')}!")
else:
    st.subheader("Welcome! I’m your offline assistant.")

if st.session_state.memory.get('last_city'):
    st.write(f"By the way, last time you asked about the weather in {st.session_state.memory.get('last_city')}.")

st.markdown("---")

# Chat display area (single-column)
chat_display = st.container()
with chat_display:
    # render the chat history using Streamlit chat_message if available
    for speaker, msg in st.session_state.chat_history:
        # speaker stored as 'You' or 'AVI' in older code — normalize
        if speaker.lower() in ['you', 'user']:
            st.chat_message("user").markdown(msg)
        else:
            st.chat_message("assistant").markdown(msg)

# Use st.chat_input for arrow send UI
user_text = st.chat_input("Type something (e.g., 'help', 'weather in Tokyo', 'play trivia')")

if user_text:
    # append user message
    st.session_state.chat_history.append(('You', user_text))
    # compute reply
    reply = chatbot_reply(user_text)
    # append assistant reply (if any)
    if reply:
        st.session_state.chat_history.append(('AVI', reply))
    # re-render latest messages immediately below (optional)
    # (streamlit will rerun and show full chat_history on next run)

# Quick actions: Clear chat / Save conversation / Show main menu (main menu displayed by default)
c1, c2 = st.columns([1, 1])
with c1:
    if st.button('Clear chat'):
        st.session_state.chat_history = []
        st.experimental_rerun()
with c2:
    fname = 'avi_chat_history.txt'
    if st.button('Save conversation'):
        try:
            with open(fname, 'w', encoding='utf-8') as f:
                for s, m in st.session_state.chat_history:
                    f.write(f"{s}: {m}\n")
            with open(fname, 'rb') as f:
                st.download_button('Download conversation', f, file_name=fname)
        except Exception as e:
            st.error('Could not save file: ' + str(e))

st.markdown("---")

# Main menu (shown by default)
st.markdown("### 📜 Main Menu")
st.markdown(get_help().replace("\n", "  \n"))  # preserve newlines in markdown

st.markdown("---")

# Profile management (small inline form)
with st.expander("Profile (optional)"):
    saved_names = list(st.session_state.users.keys())
    if saved_names:
        sel = st.selectbox('Load saved profile', options=['(none)'] + saved_names)
        if sel and sel != '(none)':
            prof = st.session_state.users[sel]
            st.write(f"Name: {prof.get('name')}")
            st.write(f"Favorite color: {prof.get('color')}")
            st.write(f"Style: {prof.get('style')}")
            st.write(f"Spirit animal: {prof.get('animal')}")
            if st.button('Use this profile', key=f'use_profile_{sel}'):
                st.session_state.memory['name'] = prof.get('name')
                save_memory_file(st.session_state.memory)
                st.success('Profile loaded into memory')

    st.markdown('Or create/update:')
    with st.form('profile_form'):
        name = st.text_input('Name', value=st.session_state.memory.get('name') or '')
        color = st.text_input('Favorite color')
        style = st.selectbox('Style', options=['funny', 'serious', 'chill'])
        animal = st.text_input('Favorite animal')
        psubmit = st.form_submit_button('Save profile')
        if psubmit:
            if not name:
                st.warning('Please enter a name')
            else:
                profile = {'name': name.strip(), 'color': (color or '').strip().lower(), 'style': style, 'animal': (animal or '').strip().lower()}
                st.session_state.users[name] = profile
                save_users(st.session_state.users)
                st.session_state.memory['name'] = name
                save_memory_file(st.session_state.memory)
                st.success('Profile saved and memory updated')

# Trivia area (inline)
with st.expander("Trivia"):
    if st.session_state.mode == 'trivia' and st.session_state.trivia:
        t = st.session_state.trivia
        if not t.get('completed'):
            st.write('Question:')
            st.info(t['question'])
            ans = st.text_input('Your answer', key='trivia_answer')
            if st.button('Submit answer', key='submit_trivia'):
                if ans:
                    res = check_trivia_answer(ans)
                    st.session_state.chat_history.append(('AVI', res))
                    if st.session_state.trivia.get('completed'):
                        st.session_state.mode = 'chat'
        else:
            st.write('No trivia in progress.')
            if st.button('Start new trivia', key='start_new_trivia'):
                init_trivia()
                st.session_state.mode = 'trivia'
                st.session_state.chat_history.append(('AVI', 'Trivia started — see the Trivia area'))
    else:
        if st.button('Start Trivia', key='start_trivia_button'):
            st.session_state.mode = 'trivia'
            init_trivia()
            st.session_state.chat_history.append(('AVI', 'Trivia started — see the Trivia area'))

# Adventure area (inline)
with st.expander("Adventure Game"):
    if st.session_state.mode == 'adventure' and st.session_state.adventure:
        adv = st.session_state.adventure
        st.write(f"Location: {adv['player']['location']}")
        st.write(f"HP: {adv['player']['hp']}   Gold: {adv['player']['gold']}\nQuests: {', '.join(adv['player']['quests']) if adv['player']['quests'] else 'None'}")
        lines, options = describe_location_for_ui()
        for l in lines:
            st.write(l)
        st.write('---')
        for idx, (desc, key) in enumerate(options):
            btn_key = f"adv_btn_{key}_{idx}"
            if st.button(desc, key=btn_key):
                handle_adventure_action(key)
                # push latest messages to chat history
                for m in st.session_state.adventure['messages'][-5:]:
                    st.session_state.chat_history.append(('AVI', m))
        if st.button('Quit Adventure', key='quit_adv'):
            st.session_state.mode = 'chat'
            st.session_state.chat_history.append(('AVI', 'You left the adventure.'))
    else:
        if st.button('Play Adventure', key='play_adventure'):
            st.session_state.mode = 'adventure'
            init_adventure()
            st.session_state.chat_history.append(('AVI', 'Adventure started — see the Adventure area'))

st.markdown("---")

# Utilities: Reset app (clear everything)
if st.button('Reset app (clear everything)'):
    st.session_state.chat_history = []
    st.session_state.users = {}
    if os.path.exists(DB_PATH):
        try:
            os.remove(DB_PATH)
        except Exception:
            pass
    st.session_state.memory = {'name': None, 'last_city': None}
    if os.path.exists(MEMORY_FILE):
        try:
            os.remove(MEMORY_FILE)
        except Exception:
            pass
    st.success('App reset. Reload the page to start fresh.')
