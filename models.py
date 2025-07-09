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
                host=os.getenv('MYSQL_HOST', 'localhost'),
                user=os.getenv('MYSQL_USER', 'root'),
                password=os.getenv('MYSQL_PASSWORD', '1234567'),
                database=os.getenv('MYSQL_DB', 'penzi_db')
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
                return True
            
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
        return self.db.execute_query(query, params, commit=True)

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
        query = """
        UPDATE potential_matches 
        SET sent = 1 
        WHERE request_id = %s AND user_id IN (%s)
        """
        match_ids = ",".join([str(match['id']) for match in matches])
        return self.db.execute_query(query, (request_id, match_ids), commit=True)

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
        query = """
        INSERT INTO interests (requester_id, target_id) 
        VALUES (%s, %s)
        """
        return self.db.execute_query(query, (requester_id, target_id), commit=True)

    def get_pending_interest(self, target_id):
        query = """
        SELECT requester_id 
        FROM interests 
        WHERE target_id = %s AND status = 'pending' 
        ORDER BY created_at DESC 
        LIMIT 1
        """
        return self.db.execute_query(query, (target_id,), fetch_one=True)

    def update_interest_status(self, requester_id, target_id, status='accepted'):
        query = """
        UPDATE interests 
        SET status = %s 
        WHERE requester_id = %s AND target_id = %s AND status = 'pending'
        """
        return self.db.execute_query(query, (status, requester_id, target_id), commit=True)