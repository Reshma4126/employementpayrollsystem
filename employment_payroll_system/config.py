# ============================================================
# config.py — Database Configuration File
# DBMS Mini Project: Employment Payroll System
# ============================================================
# PURPOSE:
#   Central configuration for MySQL database connection.
#   All database credentials are stored here.
#   Flask app imports this config to establish connectivity.
# ============================================================

class Config:
    """
    Configuration class for the Flask application.
    Contains all settings for MySQL database connectivity.
    """

    # ----------------------------------------------------------
    # SECRET KEY
    # Used by Flask for session management and security.
    # ----------------------------------------------------------
    SECRET_KEY = 'payroll_secret_key_2025'

    # ----------------------------------------------------------
    # MySQL DATABASE CONNECTION SETTINGS
    # These values are used to build the connection to MySQL.
    #
    # Format: mysql+mysqlconnector://user:password@host/database
    # ----------------------------------------------------------
    MYSQL_HOST      = 'localhost'    # MySQL server host
    MYSQL_PORT      = 3306           # MySQL default port
    MYSQL_USER      = 'root'         # MySQL username
    MYSQL_PASSWORD  = 'root123'             # MySQL password (set yours here)
    MYSQL_DB        = 'payroll_db'   # Database name

    # ----------------------------------------------------------
    # SQLALCHEMY DATABASE URI
    # This is the full connection string Flask-MySQLdb uses.
    # Format: mysql://username:password@hostname/databasename
    # ----------------------------------------------------------
    MYSQL_CURSORCLASS = 'DictCursor'  # Returns rows as dictionaries

    # ----------------------------------------------------------
    # SESSION SETTINGS
    # ----------------------------------------------------------
    SESSION_TYPE = 'filesystem'
    PERMANENT_SESSION_LIFETIME = 1800  # 30 minutes
