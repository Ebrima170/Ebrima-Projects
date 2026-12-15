"""
=============================================================================
WASHINGTON CAPITAL HOSTEL — Operations Management App Backend
server.py — Python Flask backend using PostgreSQL (GCP Cloud SQL)
Supports both local SQLite dev mode and cloud PostgreSQL
=============================================================================
"""

import os
import logging
import datetime
from urllib.parse import quote_plus
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__, static_folder='public', static_url_path='')
CORS(app)

# Environment detection
DEBUG_MODE = os.getenv('FLASK_ENV', 'production') == 'development'
USE_POSTGRESQL = os.getenv('USE_POSTGRESQL', 'true').lower() == 'true'

# Database configuration
if USE_POSTGRESQL:
    import psycopg2
    from psycopg2.extras import RealDictCursor
    
    DB_HOST = os.getenv('DB_HOST', 'localhost')
    DB_PORT = os.getenv('DB_PORT', '5432')
    DB_NAME = os.getenv('DB_NAME', 'hostel_db')
    DB_USER = os.getenv('DB_USER', 'postgres')
    DB_PASSWORD = os.getenv('DB_PASSWORD', '')
    
    DATABASE_URL = f"postgresql://{DB_USER}:{quote_plus(DB_PASSWORD)}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    
    def get_db():
        """Get PostgreSQL database connection."""
        try:
            conn = psycopg2.connect(
                host=DB_HOST,
                port=DB_PORT,
                database=DB_NAME,
                user=DB_USER,
                password=DB_PASSWORD
            )
            return conn
        except psycopg2.Error as e:
            logger.error(f"Database connection error: {e}")
            raise
else:
    # Fall back to SQLite for local development
    import sqlite3
    DATABASE = 'hostel.db'
    
    def get_db():
        """Get SQLite database connection."""
        conn = sqlite3.connect(DATABASE)
        conn.row_factory = sqlite3.Row
        return conn

def init_db():
    """Create database tables if they do not exist and seed default data."""
    conn = get_db()
    cursor = conn.cursor()

    if USE_POSTGRESQL:
        # PostgreSQL: Create tables with proper schema
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS rooms (
                id TEXT PRIMARY KEY,
                label TEXT NOT NULL,
                type TEXT NOT NULL,
                floor INTEGER NOT NULL
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS checkins (
                id TEXT PRIMARY KEY,
                room_id TEXT,
                guest_name TEXT NOT NULL,
                sex TEXT,
                dob TEXT,
                id_doc_no TEXT,
                id_doc_type TEXT,
                country_state TEXT,
                checkin_date TEXT NOT NULL,
                nights INTEGER NOT NULL,
                extend INTEGER DEFAULT 0,
                amount_paid REAL DEFAULT 0.0,
                payment_form TEXT,
                key_deposit TEXT,
                notes TEXT,
                checked_out INTEGER DEFAULT 0,
                checkout_date TEXT,
                checkout_notes TEXT,
                created_at TEXT
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS reservations (
                id TEXT PRIMARY KEY,
                res_no TEXT NOT NULL,
                guest_name TEXT NOT NULL,
                num_guests INTEGER DEFAULT 1,
                room_type TEXT,
                nights INTEGER DEFAULT 1,
                amount_owed REAL DEFAULT 0.0,
                payment_method TEXT,
                arrival_date TEXT,
                status TEXT DEFAULT 'pending',
                checklist INTEGER DEFAULT 0,
                notes TEXT,
                created_at TEXT
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS staff_rooms (
                id TEXT PRIMARY KEY,
                assigned_to TEXT
            )
        ''')
    else:
        # SQLite: Same table creation
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS rooms (
                id TEXT PRIMARY KEY,
                label TEXT NOT NULL,
                type TEXT NOT NULL,
                floor INTEGER NOT NULL
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS checkins (
                id TEXT PRIMARY KEY,
                room_id TEXT,
                guest_name TEXT NOT NULL,
                sex TEXT,
                dob TEXT,
                id_doc_no TEXT,
                id_doc_type TEXT,
                country_state TEXT,
                checkin_date TEXT NOT NULL,
                nights INTEGER NOT NULL,
                extend INTEGER DEFAULT 0,
                amount_paid REAL DEFAULT 0.0,
                payment_form TEXT,
                key_deposit TEXT,
                notes TEXT,
                checked_out INTEGER DEFAULT 0,
                checkout_date TEXT,
                checkout_notes TEXT,
                created_at TEXT
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS reservations (
                id TEXT PRIMARY KEY,
                res_no TEXT NOT NULL,
                guest_name TEXT NOT NULL,
                num_guests INTEGER DEFAULT 1,
                room_type TEXT,
                nights INTEGER DEFAULT 1,
                amount_owed REAL DEFAULT 0.0,
                payment_method TEXT,
                arrival_date TEXT,
                status TEXT DEFAULT 'pending',
                checklist INTEGER DEFAULT 0,
                notes TEXT,
                created_at TEXT
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS staff_rooms (
                id TEXT PRIMARY KEY,
                assigned_to TEXT
            )
        ''')

    conn.commit()

    # Seed Room Data (if empty)
    cursor.execute('SELECT COUNT(*) FROM rooms')
    if cursor.fetchone()[0] == 0:
        logger.info("Seeding room definitions...")
        rooms = [
            ('2', 'Room 2', 'private', 1),
            ('3', 'Room 3', 'private', 1),
            ('4-A', '4-A', 'dorm', 2), ('4-B', '4-B', 'dorm', 2),
            ('4-C', '4-C', 'dorm', 2), ('4-D', '4-D', 'dorm', 2),
            ('4-E', '4-E', 'dorm', 2), ('4-F', '4-F', 'dorm', 2),
            ('4-G', '4-G', 'dorm', 2), ('4-H', '4-H', 'dorm', 2),
            ('5-A', '5-A', 'dorm', 2), ('5-B', '5-B', 'dorm', 2),
            ('5-C', '5-C', 'dorm', 2), ('5-D', '5-D', 'dorm', 2),
            ('5-E', '5-E', 'dorm', 2), ('5-F', '5-F', 'dorm', 2),
            ('6-A', '6-A', 'dorm', 2), ('6-B', '6-B', 'dorm', 2),
            ('6-C', '6-C', 'dorm', 2), ('6-D', '6-D', 'dorm', 2),
            ('6-E', '6-E', 'dorm', 2), ('6-F', '6-F', 'dorm', 2),
            ('6-G', '6-G', 'dorm', 2), ('6-H', '6-H', 'dorm', 2),
            ('7-A', '7-A', 'dorm', 2), ('7-B', '7-B', 'dorm', 2),
            ('7-C', '7-C', 'dorm', 2), ('7-D', '7-D', 'dorm', 2),
            ('7-E', '7-E', 'dorm', 2), ('7-F', '7-F', 'dorm', 2),
        ]
        cursor.executemany('INSERT INTO rooms (id, label, type, floor) VALUES (%s, %s, %s, %s)' if USE_POSTGRESQL else 'INSERT INTO rooms (id, label, type, floor) VALUES (?, ?, ?, ?)', rooms)
        conn.commit()

    # Seed Staff Rooms Data (if empty)
    cursor.execute('SELECT COUNT(*) FROM staff_rooms')
    if cursor.fetchone()[0] == 0:
        logger.info("Seeding staff room assignments...")
        staff_rooms = [
            ('1-A', 'Steve II'),
            ('1-B', 'Kass'),
            ('1-C', None),
            ('1-D', 'Javier'),
            ('1-E', 'Brian'),
            ('1-F', 'Nurul'),
            ('Office-A', None),
            ('Office-B', 'Keila'),
            ('Laundry-A', None),
            ('Laundry-B', 'Ebrima'),
            ('Laundry-C', None),
            ('Laundry-D', None),
        ]
        cursor.executemany('INSERT INTO staff_rooms (id, assigned_to) VALUES (%s, %s)' if USE_POSTGRESQL else 'INSERT INTO staff_rooms (id, assigned_to) VALUES (?, ?)', staff_rooms)
        conn.commit()

    # Seed Check-In Records (if empty)
    cursor.execute('SELECT COUNT(*) FROM checkins')
    if cursor.fetchone()[0] == 0:
        logger.info("Seeding check-in records...")
        checkins = [
            ('g1', '2', 'Chris Oya', '', '', '', '', '', '2026-05-26', 5, 0, 0.0, '', 'None', '', 0, None, None, '2026-05-26T10:00:00Z'),
            ('g2', '3', 'William Brat', '', '', '', '', '', '2026-05-26', 4, 2, 0.0, '', 'None', '', 0, None, None, '2026-05-26T10:00:00Z'),
            ('g3', '4-C', 'Ebrima', '', '', '', '', '', '2026-05-30', 1, 1, 0.0, '', 'None', '', 0, None, None, '2026-05-30T10:00:00Z'),
            ('g4', '4-G', 'Scott', '', '', '', '', '', '2026-05-25', 3, 0, 0.0, '', 'None', '', 0, None, None, '2026-05-25T10:00:00Z'),
            ('g5', '5-B', 'Sydney', '', '', '', '', '', '2026-05-20', 9, 0, 0.0, '', 'None', '', 0, None, None, '2026-05-20T10:00:00Z'),
            ('g6', '6-A', 'Ebou', '', '', '', '', '', '2026-05-20', 3, 0, 0.0, '', 'None', '', 0, None, None, '2026-05-20T10:00:00Z'),
            ('g7', '6-D', 'Ous', '', '', '', '', '', '2026-05-30', 2, 0, 0.0, '', 'None', '', 0, None, None, '2026-05-30T10:00:00Z'),
            ('h1', None, 'Omer Bashir', 'M', '2000-01-12', 'GH1234589', 'Passport', 'United States', '2026-05-24', 1, 0, 268.0, 'Card', 'Passport KD', 'Checking out early tomorrow', 1, '2026-05-24', None, '2026-05-24T10:00:00Z'),
            ('h2', None, 'Milian Fernandes', 'F', '1995-01-13', '18293938', 'Driver\'s Licence', 'Virginia', '2026-05-10', 1, 0, 100.0, 'Cash', 'ID KD', '', 1, '2026-05-10', None, '2026-05-10T10:00:00Z'),
        ]
        param_format = '(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)' if USE_POSTGRESQL else '(?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)'
        cursor.executemany(f'''
            INSERT INTO checkins 
            (id, room_id, guest_name, sex, dob, id_doc_no, id_doc_type, country_state, checkin_date, nights, extend, amount_paid, payment_form, key_deposit, notes, checked_out, checkout_date, checkout_notes, created_at) 
            VALUES {param_format}
        ''', checkins)
        conn.commit()

    # Seed Reservations Data (if empty)
    cursor.execute('SELECT COUNT(*) FROM reservations')
    if cursor.fetchone()[0] == 0:
        logger.info("Seeding reservations...")
        reservations = [
            ('res1', '6909909292', 'Benjamin Gomez', 1, 'Private Room 1', 3, 160.0, 'Virtual Card', '2026-05-26', 'confirmed', 1, '', '2026-05-26T10:00:00Z'),
            ('res2', '574883838', 'Johnson Johnson', 2, 'Private Room 2', 1, 48.0, 'Charge', '2026-05-29', 'pending', 0, 'Also Dorm Room 6 & 5', '2026-05-29T10:00:00Z'),
        ]
        param_format = '(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)' if USE_POSTGRESQL else '(?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)'
        cursor.executemany(f'''
            INSERT INTO reservations 
            (id, res_no, guest_name, num_guests, room_type, nights, amount_owed, payment_method, arrival_date, status, checklist, notes, created_at)
            VALUES {param_format}
        ''', reservations)
        conn.commit()

    conn.close()

# =============================================================================
# HEALTH CHECK & UTILITY ENDPOINTS
# =============================================================================

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint for load balancers and monitoring."""
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT 1')
        conn.close()
        return jsonify({'status': 'healthy', 'timestamp': datetime.datetime.utcnow().isoformat()}), 200
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return jsonify({'status': 'unhealthy', 'error': str(e)}), 500

# =============================================================================
# FLASK WEB APP ROUTES
# =============================================================================

@app.route('/')
def serve_index():
    """Serve the main operations application page."""
    return send_from_directory('public', 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    """Serve other static files (style.css, app.js, images, etc.)."""
    return send_from_directory('public', path)

@app.route('/api/state', methods=['GET'])
def get_state():
    """Retrieve the entire state of the hostel operations in one request."""
    conn = get_db()
    cursor = conn.cursor()

    try:
        # Fetch Rooms
        cursor.execute('SELECT * FROM rooms')
        rooms = [dict(r) for r in cursor.fetchall()]

        # Fetch Check-ins
        cursor.execute('SELECT * FROM checkins')
        checkins = []
        for r in cursor.fetchall():
            d = dict(r)
            d['roomId'] = d.pop('room_id')
            d['guestName'] = d.pop('guest_name')
            d['idDocNo'] = d.pop('id_doc_no')
            d['idDocType'] = d.pop('id_doc_type')
            d['countryState'] = d.pop('country_state')
            d['checkinDate'] = d.pop('checkin_date')
            d['amountPaid'] = d.pop('amount_paid')
            d['paymentForm'] = d.pop('payment_form')
            d['keyDeposit'] = d.pop('key_deposit')
            d['checkedOut'] = bool(d.pop('checked_out'))
            d['checkoutDate'] = d.pop('checkout_date')
            d['checkoutNotes'] = d.pop('checkout_notes')
            d['createdAt'] = d.pop('created_at')
            checkins.append(d)

        # Fetch Reservations
        cursor.execute('SELECT * FROM reservations')
        reservations = []
        for r in cursor.fetchall():
            d = dict(r)
            d['resNo'] = d.pop('res_no')
            d['guestName'] = d.pop('guest_name')
            d['numGuests'] = d.pop('num_guests')
            d['roomType'] = d.pop('room_type')
            d['amountOwed'] = d.pop('amount_owed')
            d['paymentMethod'] = d.pop('payment_method')
            d['arrivalDate'] = d.pop('arrival_date')
            d['checklist'] = bool(d.pop('checklist'))
            d['createdAt'] = d.pop('created_at')
            reservations.append(d)

        # Fetch Staff Rooms
        cursor.execute('SELECT * FROM staff_rooms')
        staff_rooms = []
        for r in cursor.fetchall():
            d = dict(r)
            d['assignedTo'] = d.pop('assigned_to')
            staff_rooms.append(d)

        return jsonify({
            'rooms': rooms,
            'checkins': checkins,
            'reservations': reservations,
            'staffRooms': staff_rooms
        })
    except Exception as e:
        logger.error(f"Error fetching state: {e}")
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()

@app.route('/api/checkins', methods=['POST'])
def add_checkin():
    """Register a new check-in."""
    data = request.json
    conn = get_db()
    cursor = conn.cursor()

    try:
        param_format = '%s' if USE_POSTGRESQL else '?'
        
        cursor.execute(f'SELECT COUNT(*) FROM checkins WHERE room_id = {param_format} AND checked_out = 0', (data.get('roomId'),))
        if cursor.fetchone()[0] > 0:
            return jsonify({'error': f"Room {data.get('roomId')} is already occupied!"}), 400

        cursor.execute(f'''
            INSERT INTO checkins 
            (id, room_id, guest_name, sex, dob, id_doc_no, id_doc_type, country_state, checkin_date, nights, extend, amount_paid, payment_form, key_deposit, notes, checked_out, checkout_date, checkout_notes, created_at)
            VALUES ({param_format}, {param_format}, {param_format}, {param_format}, {param_format}, {param_format}, {param_format}, {param_format}, {param_format}, {param_format}, {param_format}, {param_format}, {param_format}, {param_format}, {param_format}, {param_format}, {param_format}, {param_format}, {param_format})
        ''', (
            data.get('id'),
            data.get('roomId'),
            data.get('guestName'),
            data.get('sex'),
            data.get('dob'),
            data.get('idDocNo'),
            data.get('idDocType'),
            data.get('countryState'),
            data.get('checkinDate'),
            data.get('nights', 1),
            0,
            data.get('amountPaid', 0.0),
            data.get('paymentForm'),
            data.get('keyDeposit'),
            data.get('notes'),
            0,
            None,
            None,
            data.get('createdAt', datetime.datetime.utcnow().isoformat() + 'Z')
        ))
        conn.commit()
        return jsonify({'success': True}), 201
    except Exception as e:
        logger.error(f"Error adding check-in: {e}")
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()

@app.route('/api/checkins/<checkin_id>/checkout', methods=['POST'])
def process_checkout(checkin_id):
    """Process a guest checkout."""
    data = request.json or {}
    conn = get_db()
    cursor = conn.cursor()

    try:
        param_format = '%s' if USE_POSTGRESQL else '?'
        checkout_date = datetime.date.today().isoformat()
        checkout_notes = data.get('checkoutNotes')

        cursor.execute(f'''
            UPDATE checkins 
            SET checked_out = 1, room_id = NULL, checkout_date = {param_format}, checkout_notes = {param_format}
            WHERE id = {param_format}
        ''', (checkout_date, checkout_notes, checkin_id))

        if cursor.rowcount == 0:
            return jsonify({'error': 'Check-in record not found'}), 404

        conn.commit()
        return jsonify({'success': True})
    except Exception as e:
        logger.error(f"Error processing checkout: {e}")
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()

@app.route('/api/checkins/<checkin_id>/extend', methods=['POST'])
def process_extend(checkin_id):
    """Extend a guest's stay."""
    data = request.json or {}
    conn = get_db()
    cursor = conn.cursor()

    try:
        param_format = '%s' if USE_POSTGRESQL else '?'
        nights_to_add = int(data.get('nights', 0))
        extra_amount = float(data.get('amount', 0.0))

        if nights_to_add <= 0:
            return jsonify({'error': 'Number of nights to add must be greater than 0'}), 400

        cursor.execute(f'''
            UPDATE checkins
            SET extend = extend + {param_format}, amount_paid = amount_paid + {param_format}
            WHERE id = {param_format}
        ''', (nights_to_add, extra_amount, checkin_id))

        if cursor.rowcount == 0:
            return jsonify({'error': 'Check-in record not found'}), 404

        conn.commit()
        return jsonify({'success': True})
    except Exception as e:
        logger.error(f"Error extending stay: {e}")
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()

@app.route('/api/reservations', methods=['POST'])
def add_reservation():
    """Create a new reservation."""
    data = request.json
    conn = get_db()
    cursor = conn.cursor()

    try:
        param_format = '%s' if USE_POSTGRESQL else '?'
        cursor.execute(f'''
            INSERT INTO reservations
            (id, res_no, guest_name, num_guests, room_type, nights, amount_owed, payment_method, arrival_date, status, checklist, notes, created_at)
            VALUES ({param_format}, {param_format}, {param_format}, {param_format}, {param_format}, {param_format}, {param_format}, {param_format}, {param_format}, {param_format}, {param_format}, {param_format}, {param_format})
        ''', (
            data.get('id'),
            data.get('resNo'),
            data.get('guestName'),
            data.get('numGuests', 1),
            data.get('roomType'),
            data.get('nights', 1),
            data.get('amountOwed', 0.0),
            data.get('paymentMethod'),
            data.get('arrivalDate'),
            data.get('status', 'pending'),
            1 if data.get('checklist') else 0,
            data.get('notes'),
            data.get('createdAt', datetime.datetime.utcnow().isoformat() + 'Z')
        ))
        conn.commit()
        return jsonify({'success': True}), 201
    except Exception as e:
        logger.error(f"Error adding reservation: {e}")
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()

@app.route('/api/reservations/<res_id>', methods=['PUT'])
def update_reservation(res_id):
    """Update an existing reservation."""
    data = request.json
    conn = get_db()
    cursor = conn.cursor()

    try:
        param_format = '%s' if USE_POSTGRESQL else '?'
        cursor.execute(f'''
            UPDATE reservations
            SET res_no = {param_format}, guest_name = {param_format}, num_guests = {param_format}, room_type = {param_format}, nights = {param_format}, amount_owed = {param_format}, payment_method = {param_format}, arrival_date = {param_format}, status = {param_format}, notes = {param_format}
            WHERE id = {param_format}
        ''', (
            data.get('resNo'),
            data.get('guestName'),
            data.get('numGuests', 1),
            data.get('roomType'),
            data.get('nights', 1),
            data.get('amountOwed', 0.0),
            data.get('paymentMethod'),
            data.get('arrivalDate'),
            data.get('status'),
            data.get('notes'),
            res_id
        ))

        if cursor.rowcount == 0:
            return jsonify({'error': 'Reservation not found'}), 404

        conn.commit()
        return jsonify({'success': True})
    except Exception as e:
        logger.error(f"Error updating reservation: {e}")
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()

@app.route('/api/reservations/<res_id>', methods=['DELETE'])
def delete_reservation(res_id):
    """Delete a reservation."""
    conn = get_db()
    cursor = conn.cursor()

    try:
        cursor.execute('DELETE FROM reservations WHERE id = %s' if USE_POSTGRESQL else 'DELETE FROM reservations WHERE id = ?', (res_id,))
        if cursor.rowcount == 0:
            return jsonify({'error': 'Reservation not found'}), 404
        conn.commit()
        return jsonify({'success': True})
    except Exception as e:
        logger.error(f"Error deleting reservation: {e}")
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()

@app.route('/api/staff-rooms/<room_id>', methods=['POST'])
def assign_staff(room_id):
    """Assign a staff member to a room."""
    data = request.json or {}
    conn = get_db()
    cursor = conn.cursor()

    try:
        param_format = '%s' if USE_POSTGRESQL else '?'
        staff_name = data.get('assignedTo')
        cursor.execute(f'UPDATE staff_rooms SET assigned_to = {param_format} WHERE id = {param_format}', (staff_name, room_id))

        if cursor.rowcount == 0:
            return jsonify({'error': 'Staff room not found'}), 404

        conn.commit()
        return jsonify({'success': True})
    except Exception as e:
        logger.error(f"Error assigning staff: {e}")
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()

@app.route('/api/staff-rooms/<room_id>/clear', methods=['POST'])
def clear_staff(room_id):
    """Clear a staff assignment from a room."""
    conn = get_db()
    cursor = conn.cursor()

    try:
        cursor.execute('UPDATE staff_rooms SET assigned_to = NULL WHERE id = %s' if USE_POSTGRESQL else 'UPDATE staff_rooms SET assigned_to = NULL WHERE id = ?', (room_id,))

        if cursor.rowcount == 0:
            return jsonify({'error': 'Staff room not found'}), 404

        conn.commit()
        return jsonify({'success': True})
    except Exception as e:
        logger.error(f"Error clearing staff assignment: {e}")
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()

# =============================================================================
# ERROR HANDLERS
# =============================================================================

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    logger.warning(f"404 error: {error}")
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    logger.error(f"500 error: {error}")
    return jsonify({'error': 'Internal server error'}), 500

# =============================================================================
# SERVER STARTUP
# =============================================================================

if __name__ == '__main__':
    logger.info(f"Starting Flask server (Debug: {DEBUG_MODE}, PostgreSQL: {USE_POSTGRESQL})")
    
    init_db()
    logger.info("Database initialized successfully.")

    if DEBUG_MODE:
        app.run(host='0.0.0.0', port=5000, debug=True)
    else:
        # Production mode - use gunicorn instead
        port = int(os.getenv('PORT', 8080))
        app.run(host='0.0.0.0', port=port, debug=False)
