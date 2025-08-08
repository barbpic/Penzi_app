import mysql.connector
from mysql.connector import Error
import os
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Database:
    def __init__(self):
        self.connection = None
        self.connect()

    def connect(self):
        try:
            self.connection = mysql.connector.connect(
                host=os.getenv('MYSQL_HOST', '172.31.12.169'),
                user=os.getenv('MYSQL_USER', 'root'),
                password=os.getenv('MYSQL_PASSWORD', '1234567'),
                database=os.getenv('MYSQL_DB', 'penzi_db'),
                port=int(os.getenv('MYSQL_PORT', 3307))
            )
            logger.info("Connected to MySQL database")
        except Error as e:
            logger.error(f"Error connecting to MySQL: {e}")
            raise

    def execute_query(self, query, params=None, fetch_one=False, commit=False):
        cursor = None
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute(query, params or ())
            if commit:
                self.connection.commit()
                return cursor.rowcount  # Return number of rows affected for updates
            if fetch_one:
                return cursor.fetchone()
            return cursor.fetchall()
        except Error as e:
            logger.error(f"Query execution error: {e}")
            return None
        finally:
            if cursor:
                cursor.close()

    def close(self):
        if self.connection and self.connection.is_connected():
            self.connection.close()
            logger.info("MySQL connection closed")

class UserModel:
    def __init__(self):
        self.db = Database()

    def create_user(self, phone, name, age, gender, county, town):
        query = """
        INSERT INTO users (phone, name, age, gender, county, town, registration_stage) 
        VALUES (%s, %s, %s, %s, %s, %s, 'details')
        """
        params = (phone, name, age, gender, county, town)
        return self.db.execute_query(query, params, commit=True)

    def update_user_details(self, phone, education, profession, status, religion, ethnicity):
        query = """
        UPDATE users 
        SET level_of_education = %s, profession = %s, marital_status = %s, 
            religion = %s, ethnicity = %s, registration_stage = 'description' 
        WHERE phone = %s
        """
        params = (education, profession, status, religion, ethnicity, phone)
        return self.db.execute_query(query, params, commit=True)

    def update_self_description(self, phone, description):
        query = """
        UPDATE users 
        SET self_description = %s, registration_stage = 'complete' 
        WHERE phone = %s
        """
        params = (description, phone)
        return self.db.execute_query(query, params, commit=True)

    def get_user_by_phone(self, phone):
        query = "SELECT * FROM users WHERE phone = %s"
        return self.db.execute_query(query, (phone,), fetch_one=True)

    def get_user_by_id(self, user_id):
        query = "SELECT * FROM users WHERE id = %s"
        return self.db.execute_query(query, (user_id,), fetch_one=True)

    def find_matches(self, user_id, min_age, max_age, town, gender_preference, limit=32):
        query = """
        SELECT id, name, age, phone 
        FROM users 
        WHERE age BETWEEN %s AND %s 
        AND town LIKE %s 
        AND id != %s 
        AND gender = %s
        ORDER BY RAND() 
        LIMIT %s
        """
        params = (min_age, max_age, f"%{town}%", user_id, gender_preference, limit)
        return self.db.execute_query(query, params)

class MatchModel:
    def __init__(self):
        self.db = Database()

    def create_match_request(self, user_id, min_age, max_age, town):
        query = """
        INSERT INTO match_requests (user_id, min_age, max_age, town) 
        VALUES (%s, %s, %s, %s)
        """
        params = (user_id, min_age, max_age, town)
        cursor = self.db.connection.cursor()
        cursor.execute(query, params)
        self.db.connection.commit()
        return cursor.lastrowid

    def get_last_match_request(self, user_id):
        query = """
        SELECT id FROM match_requests 
        WHERE user_id = %s 
        ORDER BY created_at DESC 
        LIMIT 1
        """
        return self.db.execute_query(query, (user_id,), fetch_one=True)

    def create_potential_matches(self, request_id, matches):
        query = "INSERT INTO potential_matches (request_id, user_id) VALUES (%s, %s)"
        for match in matches:
            self.db.execute_query(query, (request_id, match['id']), commit=True)
        return True

    def get_unsent_matches(self, request_id, limit=3):
        query = """
        SELECT u.id, u.name, u.age, u.phone 
        FROM potential_matches pm
        JOIN users u ON pm.user_id = u.id
        WHERE pm.request_id = %s AND pm.sent = 0
        LIMIT %s
        """
        return self.db.execute_query(query, (request_id, limit))

    def mark_matches_as_sent(self, request_id, matches):
        match_ids = [str(match['id']) for match in matches]
        in_clause = ','.join(['%s'] * len(match_ids))
        query = f"""
        UPDATE potential_matches 
        SET sent = 1 
        WHERE request_id = %s AND user_id IN ({in_clause})
        """
        params = [request_id] + match_ids
        return self.db.execute_query(query, params, commit=True)

    def get_remaining_matches_count(self, request_id):
        query = """
        SELECT COUNT(*) as count 
        FROM potential_matches 
        WHERE request_id = %s AND sent = 0
        """
        result = self.db.execute_query(query, (request_id,), fetch_one=True)
        return result['count'] if result else 0

class InterestModel:
    def __init__(self):
        self.db = Database()

    def create_interest(self, requester_id, target_id):
        if requester_id == target_id:
            logger.warning(f"Attempted to create self-interest for user_id={requester_id}. Ignored.")
            return False  # Prevent self-interest
        query = """
        INSERT INTO interests (requester_id, target_id) 
        VALUES (%s, %s)
        """
        return self.db.execute_query(query, (requester_id, target_id), commit=True)

    def get_pending_interest(self, target_id):
        query = """
        SELECT *
        FROM interests 
        WHERE target_id = %s AND status = 'pending' 
        ORDER BY created_at DESC 
        LIMIT 1
        """
        return self.db.execute_query(query, (target_id,), fetch_one=True)
    

    def update_interest_status(self, requester_id, target_id, status):
        status = status.lower()
        logger.info(f"Updating interest: requester_id={requester_id}, target_id={target_id}, status={status}")
        # Log the current interests for debugging
        debug_query = "SELECT *, LENGTH(status) as status_len FROM interests WHERE requester_id = %s AND target_id = %s"
        debug_rows = self.db.execute_query(debug_query, (requester_id, target_id))
        logger.info(f"Current interests for requester_id={requester_id}, target_id={target_id}: {debug_rows}")
        query = """
        UPDATE interests 
        SET status = %s 
        WHERE requester_id = %s AND target_id = %s AND TRIM(status) = 'pending'
        """
        result = self.db.execute_query(query, (status, requester_id, target_id), commit=True)
        logger.info(f"Rows updated: {result}")
        # Log after update
        debug_rows_after = self.db.execute_query(debug_query, (requester_id, target_id))
        logger.info(f"After update, interests for requester_id={requester_id}, target_id={target_id}: {debug_rows_after}")
        return result > 0


class SessionModel:
    def __init__(self):
        self.db = Database()

    def create_session(self, phone_number, message, response):
        query = """
        INSERT INTO sessions (phone_number, message, response)
        VALUES (%s, %s, %s)
        """
        params = (phone_number, message, response)
        return self.db.execute_query(query, params, commit=True)

    def get_sessions_by_phone(self, phone_number):
        query = """
        SELECT * FROM sessions
        WHERE phone_number = %s
        ORDER BY created_at DESC
        """
        return self.db.execute_query(query, (phone_number,))

    def get_latest_session(self, phone_number):
        query = """
        SELECT * FROM sessions
        WHERE phone_number = %s
        ORDER BY created_at DESC
        LIMIT 1
        """
        return self.db.execute_query(query, (phone_number,), fetch_one=True)

    def start_or_resume_session(self, phone_number, message, response):
        latest_session = self.get_latest_session(phone_number)

        if latest_session:
            return latest_session  # resume existing session
        else:
            self.create_session(phone_number, message, response)  # create new session
            return self.get_latest_session(phone_number)


class NotificationModel:
    def __init__(self):
        self.db = Database()

    def create_notification(self, phone, message):
        query = """
        INSERT INTO notifications (phone, message)
        VALUES (%s, %s)
        """
        return self.db.execute_query(query, (phone, message), commit=True)

    def get_notifications(self, phone, only_unread=False):
        query = """
        SELECT id, message, seen, created_at
        FROM notifications
        WHERE phone = %s
        ORDER BY created_at DESC
        """
        if only_unread:
            query = query.replace("WHERE", "WHERE seen = 0 AND")
        return self.db.execute_query(query, (phone,))

    def mark_all_as_seen(self, phone):
        query = """
        UPDATE notifications
        SET seen = TRUE
        WHERE phone = %s
        """
        return self.db.execute_query(query, (phone,), commit=True)

    def get_notifications_by_phone(self, phone):
        # Returns all notifications for a given phone, as list of dicts
        rows = self.get_notifications(phone)
        # Convert DB rows to dicts (assuming self.db.execute_query returns list of tuples)
        result = []
        for row in rows:
            # id, message, seen, created_at
            result.append({
                'id': row[0],
                'message': row[1],
                'seen': bool(row[2]),
                'created_at': row[3].isoformat() if hasattr(row[3], 'isoformat') else str(row[3])
            })
        return result
