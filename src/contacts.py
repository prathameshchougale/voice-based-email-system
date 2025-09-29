import sqlite3

def get_contacts(username):
    """
    Retrieve all contacts for a specific user from the database.
    
    Args:
        username (str): The logged-in username
        
    Returns:
        dict: A dictionary mapping contact names (lowercase) to email addresses
              Example: {'alice': 'alice@gmail.com', 'bob': 'bob@yahoo.com'}
    """
    try:
        conn = sqlite3.connect('users.db')
        cursor = conn.cursor()
        cursor.execute("""
            SELECT name, email 
            FROM contacts 
            WHERE user_username = ?
        """, (username,))
        rows = cursor.fetchall()
        conn.close()
        
        # Convert to dict with lowercase names for case-insensitive matching
        return {row[0].lower(): row[1] for row in rows}
    
    except sqlite3.Error as e:
        print(f"[CONTACTS ERROR] Database error: {e}")
        return {}

def add_contact(username, name, email):
    """
    Add a new contact for a user.
    
    Args:
        username (str): The logged-in username
        name (str): Contact name
        email (str): Contact email
        
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        conn = sqlite3.connect('users.db')
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO contacts (user_username, name, email)
            VALUES (?, ?, ?)
        """, (username, name, email))
        conn.commit()
        conn.close()
        return True
    except sqlite3.Error as e:
        print(f"[CONTACTS ERROR] Failed to add contact: {e}")
        return False

def delete_contact(username, name):
    """
    Delete a contact by name for a specific user.
    
    Args:
        username (str): The logged-in username
        name (str): Contact name to delete
        
    Returns:
        bool: True if deleted, False if not found
    """
    try:
        conn = sqlite3.connect('users.db')
        cursor = conn.cursor()
        cursor.execute("""
            DELETE FROM contacts 
            WHERE user_username = ? AND name = ?
        """, (username, name))
        deleted = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return deleted
    except sqlite3.Error as e:
        print(f"[CONTACTS ERROR] Failed to delete contact: {e}")
        return False

def contact_exists(username, name):
    """
    Check if a contact name already exists for the user.
    
    Args:
        username (str): The logged-in username
        name (str): Contact name to check
        
    Returns:
        bool: True if exists, False otherwise
    """
    try:
        conn = sqlite3.connect('users.db')
        cursor = conn.cursor()
        cursor.execute("""
            SELECT 1 FROM contacts 
            WHERE user_username = ? AND name = ?
        """, (username, name))
        result = cursor.fetchone()
        conn.close()
        return result is not None
    except sqlite3.Error as e:
        print(f"[CONTACTS ERROR] Failed to check contact: {e}")
        return False