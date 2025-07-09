from flask import Flask, request, jsonify,render_template
from models import UserModel, MatchModel, InterestModel
import re
import logging
import os

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

    


# Initialize models
user_model = UserModel()
match_model = MatchModel()
interest_model = InterestModel()

def process_message(sender, message):
    message = message.strip()
    user = user_model.get_user_by_phone(sender)
    
    # Registration flow
    if message == "PENZI":
        return "Welcome to our dating service with 6000 potential dating partners! To register SMS start#name#age#gender#county#town"
    elif message.lower().startswith('start#'):
        return handle_registration_start(sender, message)
    elif message.lower().startswith('details#'):
        return handle_details(sender, message, user)
    elif message.lower().startswith('myself'):
        return handle_self_description(sender, message, user)
    elif message.lower().startswith('match#'):
        return handle_match_request(sender, message, user)
    elif message.lower() == 'next':
        return handle_next_matches(sender, user)
    elif re.match(r'^07\d{8}$', message.strip()):  # Phone number lookup
        return handle_phone_lookup(sender, message, user)
    elif message.lower().startswith('describe'):
        return handle_describe_request(sender, message, user)
    elif message.lower() == 'yes':
        return handle_interest_confirmation(sender, user)
    else:
        return "in order to register to penzi you have to type the word PENZI to 22141.TRY AGAIN"

def handle_registration_start(sender, message):
    try:
        parts = message.split('#')
        if len(parts) != 6:
            return "Invalid format. Use: start#name#age#gender#county#town"
        
        name = parts[1]
        age = int(parts[2])
        gender = parts[3].capitalize()
        county = parts[4]
        town = parts[5]
        
        if user_model.create_user(sender, name, age, gender, county, town):
            return f"Your profile has been created successfully {name.split()[0]}. SMS details#levelOfEducation#" \
                   f"profession#maritalStatus#religion#ethnicity to 22141. E.g. details#diploma#driver#single#christian#mijikenda"
        return "Failed to create profile"
    except Exception as e:
        logger.error(f"Registration error: {e}")
        return "Invalid registration format. Please use: start#name#age#gender#county#town"

def handle_details(sender, message, user):
    if not user or user['registration_stage'] != 'details':
        return "Please start your registration with 'start#name#age#gender#county#town' first."
    
    try:
        parts = message.split('#')
        if len(parts) != 6:
            return "Invalid format. Use: details#education#profession#status#religion#ethnicity"
        
        if user_model.update_user_details(sender, parts[1], parts[2], parts[3], parts[4], parts[5]):
            return "This is the last stage of registration. SMS a brief description of yourself to 22141 " \
                   "starting with the word MYSELF. E.g., MYSELF chocolate, lovely, sexy etc."
        return "Failed to update details"
    except Exception as e:
        logger.error(f"Details error: {e}")
        return "Invalid details format. Please use: details#education#profession#status#religion#ethnicity"

def handle_self_description(sender, message, user):
    if not user or user['registration_stage'] != 'description':
        return "Please complete your registration with 'details#' first."
    
    description = message[6:].strip()  # Remove "MYSELF"
    if user_model.update_self_description(sender, description):
        return "You are now registered for dating. To search for a MPENZI, SMS match#age#town to 22141 " \
               "and meet the person of your dreams. E.g., match#23-25#Kisumu"
    return "Failed to update description"

def handle_match_request(sender, message, user):
    if not user or user['registration_stage'] != 'complete':
        return "Please complete your registration first."
    
    try:
        parts = message.split('#')
        if len(parts) != 3:
            return "Invalid format. Use: match#min_age-max_age#town"
        
        age_range = parts[1]
        town = parts[2]
        min_age, max_age = map(int, age_range.split('-'))
        
        # Determine gender preference (assuming heterosexual matches)
        gender_preference = 'Female' if user['gender'] == 'Male' else 'Male'
        
        # Create match request
        request_id = match_model.create_match_request(user['id'], min_age, max_age, town)
        if not request_id:
            return "Failed to create match request"
        
        # Find potential matches
        matches = user_model.find_matches(user['id'], min_age, max_age, town, gender_preference)
        if not matches:
            return "No matches found for your criteria"
        
        # Store potential matches
        if not match_model.create_potential_matches(request_id, matches):
            return "Failed to store potential matches"
        
        # Get first 3 matches
        first_matches = match_model.get_unsent_matches(request_id, 3)
        if not first_matches:
            return "Failed to retrieve matches"
        
        # Mark as sent
        if not match_model.mark_matches_as_sent(request_id, first_matches):
            logger.warning("Failed to mark matches as sent")
        
        # Prepare response
        response = f"We have {len(matches)} people who match your choice! " \
                  f"We will send you details of 3 of them shortly. "
        
        for match in first_matches:
            response += f"\n{match['name']} aged {match['age']}, {match['phone']}."
        
        remaining = match_model.get_remaining_matches_count(request_id)
        if remaining > 0:
            response += f"\nSend NEXT to 22141 to receive details of the remaining {remaining} matches."
        
        return response
    except Exception as e:
        logger.error(f"Match request error: {e}")
        return "Invalid match format. Please use: match#min_age-max_age#town"

def handle_next_matches(sender, user):
    if not user:
        return "Please complete your registration first."
    
    # Get the latest match request
    match_request = match_model.get_last_match_request(user['id'])
    if not match_request:
        return "No active match request found. Send match#age#town to start searching."
    
    request_id = match_request['id']
    
    # Get next 3 unsent matches
    next_matches = match_model.get_unsent_matches(request_id, 3)
    if not next_matches:
        return "No more matches available for your current search."
    
    # Mark as sent
    if not match_model.mark_matches_as_sent(request_id, next_matches):
        logger.warning("Failed to mark matches as sent")
    
    # Prepare response
    response = ""
    for match in next_matches:
        response += f"\n{match['name']} aged {match['age']}, {match['phone']}."
    
    remaining = match_model.get_remaining_matches_count(request_id)
    if remaining > 0:
        response += f"\nSend NEXT to 22141 to receive details of the remaining {remaining} matches."
    
    return response

def handle_phone_lookup(sender, phone, user):
    if not user:
        return "Please complete your registration first."
    
    # Find the user with this phone
    target_user = user_model.get_user_by_phone(phone)
    if not target_user:
        return "No user found with that phone number."
    
    # Create interest record
    if not interest_model.create_interest(user['id'], target_user['id']):
        return "Failed to record interest"
    
    # Return details to requester
    response = (
        f"{target_user['name']} aged {target_user['age']}, {target_user['county']} County, "
        f"{target_user['town']} town, {target_user['level_of_education']}, {target_user['profession']}, "
        f"{target_user['marital_status']}, {target_user['religion']}, {target_user['ethnicity']}. "
        f"Send DESCRIBE {phone} to get more details about {target_user['name'].split()[0]}."
    )
    
    # Notify the target user
    logger.info(f"Would send SMS to {phone}: Hi {target_user['name']}, a {'man' if user['gender'] == 'Male' else 'woman'} "
               f"called {user['name']} is interested in you and requested your details. They are aged {user['age']} "
               f"based in {user['town']}. Do you want to know more about them? Send YES to 22141")
    
    return response

def handle_describe_request(sender, message, user):
    if not user:
        return "Please complete your registration first."
    
    try:
        phone = message.split()[1]
        target_user = user_model.get_user_by_phone(phone)
        if not target_user:
            return "No user found with that phone number."
        
        if not target_user['self_description']:
            return f"{target_user['name']} hasn't provided a self-description."
        
        return f"{target_user['name']} describes themselves as: {target_user['self_description']}"
    except Exception as e:
        logger.error(f"Describe error: {e}")
        return "Invalid format. Please use: DESCRIBE 07XXXXXXXX"

def handle_interest_confirmation(sender, user):
    if not user:
        return "Please complete your registration first."
    
    # Find the latest interest where this user is the target
    interest = interest_model.get_pending_interest(user['id'])
    if not interest:
        return "No pending interest requests found."
    
    requester_id = interest['requester_id']
    
    # Update interest status
    if not interest_model.update_interest_status(requester_id, user['id']):
        return "Failed to update interest status"
    
    # Get the requester's details
    requester = user_model.get_user_by_id(requester_id)
    if not requester:
        return "Failed to get requester details"
    
    # Return requester's details
    return (
        f"{requester['name']} aged {requester['age']}, {requester['county']} County, "
        f"{requester['town']} town, {requester['level_of_education']}, {requester['profession']}, "
        f"{requester['marital_status']}, {requester['religion']}, {requester['ethnicity']}. "
        f"Send DESCRIBE {requester['phone']} to get more details about {requester['name'].split()[0]}."
    )

@app.route('/api/sms', methods=['POST'])
def handle_sms():
    try:
        data = request.json
        if not data or 'from' not in data or 'message' not in data:
            return jsonify({"error": "Invalid request format"}), 400
            
        sender = data.get('from')
        message = data.get('message', '').strip()
        
        if not sender or not message:
            return jsonify({"error": "Missing parameters"}), 400
            
        response = process_message(sender, message)
        if not response:
            return jsonify({"error": "Failed to process message"}), 500
            
        logger.info(f"Response to {sender}: {response}")
        return jsonify({"status": "success", "response": response})
        
    except Exception as e:
        logger.error(f"Error in handle_sms: {e}")
        return jsonify({"error": "Internal server error"}), 500

@app.route('/get_user/<phone>', methods=['GET'])
def get_user(phone):
    user = user_model.get_user_by_phone(phone)
    if user:
        return jsonify({phone: user}), 200
    else:
        return jsonify({"error": "Person not found"}), 404

@app.route("/")
def home():
    return render_template("penzi_ui.html") 


if __name__ == '__main__':
    # Create templates folder if it doesn't exist
    if not os.path.exists('templates'):
        os.makedirs('templates')
        logger.info("Created templates directory")
    
    app.run(debug=True, host='0.0.0.0', port=5000)



