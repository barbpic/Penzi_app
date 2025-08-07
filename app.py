from flask import Flask, request, jsonify, render_template
from models import UserModel, MatchModel, InterestModel, SessionModel,NotificationModel
import re
import logging
import os
from flask_cors import CORS  # cross origin resource sharing
import time

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# Match session tracking
match_sessions = {}
MATCH_TIMEOUT = 600000000
user_sessions = {}

# Initialize models
user_model = UserModel()
match_model = MatchModel()
interest_model = InterestModel()
session_model = SessionModel()
notification_model= NotificationModel()


def normalize_phone(phone):
    phone = phone.strip()
    if re.match(r'^07\d{8}$', phone):
        return '254' + phone[1:]
    if re.match(r'^2547\d{8}$', phone):
        return phone
    return phone

# Main message processor

def process_message(sender, message):
    sender = normalize_phone(sender)
    
    message = message.strip()
    phone = user_sessions.get(sender)

    

# Process describe
    if message.lower().startswith('describe'):
        try:
            phone = message.split()[1]
            target = user_model.get_user_by_phone(phone)
            if not target:
                return "User not found."
            if not target['self_description']:
                return f"{target['name']} has not provided a description."
            return f"{target['name']} describes themselves as: {target['self_description']}"
        except:
            return "Invalid format. Use: DESCRIBE 07XXXXXXXX"

    # Start flow
    if message.upper() == "PENZI":
        user_sessions[sender] = None
        return "Welcome to our dating service with 6000 potential dating partners! Please enter your phone number"

    if user_sessions.get(sender) is None and (re.match(r'^2547\d{8}$', message) or re.match(r'^07\d{8}$', message)):
        normalized = normalize_phone(message)
        user = user_model.get_user_by_phone(normalized)
        user_sessions[sender] = normalized
        phone = normalized
        response = (
            f"Welcome back {user['name']}.To find people interested in you type 'matches' to 22141."
            if user else
            "Welcome to penzi dating service. To register send: start#name#age#gender#county#town"
        )
        session_model.start_or_resume_session(sender, message, response)
        return response

    if not phone:
        return "Please start by sending the word PENZI to begin."

    user = user_model.get_user_by_phone(phone)

    if message.lower().startswith('start#'):
        return handle_registration_start(phone, message)
    elif message.lower().startswith('details#'):
        return handle_details(phone, message, user)
    elif message.lower().startswith('myself'):
        return handle_self_description(phone, message, user)
    elif message.lower().startswith('match#'):
        return handle_match_request(phone, message, user)
    elif message.lower() == 'next':
        return handle_next_matches(phone, user)
    elif re.match(r'^2547\d{8}$', message.strip()):
        return handle_phone_lookup(phone, message, user)
    elif message.lower() == 'matches':
        return handle_pending_interest_prompt(phone)
    elif message.lower() == 'yes':
        return handle_interest_confirmation(phone, user)
    elif message.lower() == 'no':
        return handle_interest_decline(phone, user)
    else:
        return "Invalid input. To begin, send PENZI."

# The rest of your handlers remain unchanged...

@app.route('/api/sms', methods=['POST'])
def handle_sms():
    try:
        data = request.json
        sender = data.get('from')
        message = data.get('message', '').strip()
        if not sender or not message:
            return jsonify({"error": "Missing phone or message"}), 400
        response = process_message(sender, message)
        return jsonify({"status": "success", "response": response})
    except Exception as e:
        logger.error(f"SMS error: {e}")
        return jsonify({"error": "Internal error"}), 500
    
def handle_registration_start(sender, message):
    try:
        parts = message.split('#')
        if len(parts) != 6:
            return "Invalid format. Use: start#name#age#gender#county#town"
        name, age, gender, county, town = parts[1], int(parts[2]), parts[3].capitalize(), parts[4], parts[5]
        if user_model.create_user(sender, name, age, gender, county, town):
            user_sessions[sender] = sender  # Ensure session is set to phone after registration
            return f"Your profile has been created successfully {name.split()[0]}. SMS details#levelOfEducation#profession#maritalStatus#religion#ethnicity to 22141."
        return "Failed to create profile"
    except Exception as e:
        logger.error(f"Registration error: {e}")
        return "Invalid registration format. Use: start#name#age#gender#county#town"

def handle_details(sender, message, user):
    if not user or user['registration_stage'] != 'details':
        return "Please start registration with 'start#...'"
    try:
        parts = message.split('#')
        if len(parts) != 6:
            return "Invalid format. Use: details#education#profession#status#religion#ethnicity"
        if user_model.update_user_details(sender, *parts[1:]):
            user_sessions[sender] = sender  # Ensure session is set to phone after details
            return "Last stage! SMS MYSELF followed by your description to 22141."
        return "Failed to update details"
    except Exception as e:
        logger.error(f"Details error: {e}")
        return "Invalid details format."

def handle_self_description(sender, message, user):
    if not user or user['registration_stage'] != 'description':
        return "Please complete registration with 'details#'"
    desc = message[6:].strip()
    if user_model.update_self_description(sender, desc):
        user_sessions[sender] = sender  # Ensure session is set to phone after description
        return "You are now registered! To search, SMS match#age-range#town"
    return "Failed to update description"

def handle_match_request(sender, message, user):
    if not user or user['registration_stage'] != 'complete':
        return "Please complete registration first."
    try:
        parts = message.split('#')
        if len(parts) != 3:
            return "Invalid format. Use: match#min_age-max_age#town"
        min_age, max_age = map(int, parts[1].split('-'))
        town = parts[2]
        gender_pref = 'Female' if user['gender'] == 'Male' else 'Male'
        # Record the match request in the database
        request_id = match_model.create_match_request(user['id'], min_age, max_age, town)
        matches = user_model.find_matches(user['id'], min_age, max_age, town, gender_pref)
        if not matches:
            return "No matches found. Try a different search."
        # Record potential matches in the database
        match_model.create_potential_matches(request_id, matches)
        match_sessions[sender] = {'matches': matches, 'position': 0, 'timestamp': time.time()}
        return format_match_batch(sender)
    except Exception as e:
        logger.error(f"Match error: {e}")
        return "Match request failed."

def handle_next_matches(sender, user):
    session = match_sessions.get(sender)
    if not session or time.time() - session['timestamp'] > MATCH_TIMEOUT:
        return "Match session expired. Send a new match# request."
    return format_match_batch(sender)

def format_match_batch(phone):
    session = match_sessions[phone]
    start, end = session['position'], session['position'] + 3
    batch = session['matches'][start:end]
    if not batch:
        return "No more matches to display."
    session['position'] = end
    session['timestamp'] = time.time()
    response = f"We have {len(session['matches'])} people who match your choice! Here are {len(batch)}:\n\n"
    response += "Name,Age ,Phone\n . To view details, type the number\n"
    for match in batch:
        response += f"{match['name']:<20} {match['age']} {match['phone']}\n"
    if end < len(session['matches']):
        response += "\nTo see more, type NEXT. To view details, type the number."
    return response

def handle_phone_lookup(sender, phone, user):
    target = user_model.get_user_by_phone(phone)
    if not target:
        return "No user found."
    interest_model.create_interest(user['id'], target['id'])
    return (
        f"{target['name']} aged {target['age']}, {target['county']}, {target['town']}, {target['level_of_education']}, "
        f"{target['profession']}, {target['marital_status']}, {target['religion']}, {target['ethnicity']}.\n"
        f"To get description, type DESCRIBE {phone}."
    )

def handle_describe_request(sender, message, user):
    try:
        phone = message.split()[1]
        target = user_model.get_user_by_phone(phone)
        if not target:
            return "User not found."
        if not target['self_description']:
            return f"{target['name']} has not provided a description."
        return f"{target['name']} describes themselves as: {target['self_description']}"
    except:
        return "Invalid format. Use: DESCRIBE 07XXXXXXXX"


def handle_interest_confirmation(sender, user):
    interest = interest_model.get_pending_interest(user['id'])
    if not interest:
        return "No pending interest found."
    if not interest_model.update_interest_status(interest['requester_id'], user['id'], 'YES'):
        return "Failed to confirm interest."
    requester = user_model.get_user_by_id(interest['requester_id'])
    notification_model.create_notification(requester['id'], f"{user['name']} has accepted your interest request!")
    logger.info(f"User {user['phone']} accepted interest from {requester['phone']}")
    return f"You matched with {requester['name']}, {requester['age']}, from {requester['town']}. Type DESCRIBE {requester['phone']} to know more."

def handle_interest_decline(sender, user):
    interest = interest_model.get_pending_interest(user['id'])
    if not interest:
        return "No pending interest found."
    interest_model.update_interest_status(interest['requester_id'], user['id'], 'NO')
    requester = user_model.get_user_by_id(interest['requester_id'])
    notification_model.create_notification(requester['id'], f"{user['name']} has declined your interest request.")
    logger.info(f"User {user['phone']} declined interest from {requester['phone']}")
    return "You have declined the interest."

def handle_pending_interest_prompt(sender):
    user = user_model.get_user_by_phone(sender)
    interest = interest_model.get_pending_interest(user['id'])
    if not interest:
        return "You have no pending interests at the moment."
    requester = user_model.get_user_by_id(interest['requester_id'])
    return (
        f"{requester['name']} aged {requester['age']}, {requester['county']}, {requester['town']}, {requester['level_of_education']}, "
        f"{requester['profession']}, {requester['marital_status']}, {requester['religion']}, {requester['ethnicity']}.\n"
        f"To get description, type DESCRIBE {requester['phone']}.\n"
        "Do you accept their interest? Reply YES or NO."
    )

@app.route('/notifications/<phone>', methods=['GET'])
def get_notifications(phone):
    phone = normalize_phone(phone)
    notifications = notification_model.get_notifications_by_phone(phone)
    return jsonify(notifications), 200
@app.route('/get_user/<phone>', methods=['GET'])
def get_user(phone):
    user = user_model.get_user_by_phone(phone)
    if user:
        return jsonify({phone: user}), 200
    else:
        return jsonify({"error": "Person not found"}), 404

@app.route('/')
def home():
    return render_template("index.html")

if __name__ == '__main__':
    if not os.path.exists('templates'):
        os.makedirs('templates')
    app.run(debug=True, host='0.0.0.0', port=5000)
