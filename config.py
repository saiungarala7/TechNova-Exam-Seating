import os
from dotenv import load_dotenv
load_dotenv()

class Config:
    SECRET_KEY = os.getenv('FLASK_SECRET_KEY', 'dev-only-change-me')
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'mysql+pymysql://root:password@localhost:3306/technova_exam_db?charset=utf8mb4')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    INSTITUTION_NAME = os.getenv('INSTITUTION_NAME', 'Your Institution Name')
