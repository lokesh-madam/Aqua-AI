"""
Database initialization script
Run this file to create the database tables
"""
from flask import Flask
from models import db, User

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

with app.app_context():
    # Create all tables
    db.create_all()
    print("✅ Database tables created successfully!")
    
    # Check if demo user exists
    demo_user = User.query.filter_by(username='demo').first()
    if not demo_user:
        # Create a demo user for testing
        demo = User(
            username='demo',
            email='demo@example.com'
        )
        demo.set_password('demo123')
        db.session.add(demo)
        db.session.commit()
        print("✅ Demo user created!")
        print("   Username: demo")
        print("   Password: demo123")
    else:
        print("ℹ️  Demo user already exists")
    
    print("\n🎉 Database initialization complete!")
