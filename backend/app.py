from flask import Flask
from config import Config
from extensions import db, jwt, api, cache, celery_app, init_celery

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize Extensions
    db.init_app(app)
    jwt.init_app(app)
    cache.init_app(app)
    
    # Initialize Celery with the app config
    init_celery(app)

    # Register Resources (Routes)
    # Important: Imports are inside the function or after config to avoid early import issues
    from resources.auth import UserLogin, UserRegister
    from resources.admin import AdminDashboard, ParkingLotResource, UserList, ParkingSpotResource, ReservationList
    from resources.user import UserDashboard, BookSpot, ReleaseSpot, TriggerExport, UserSummary

    api.add_resource(UserLogin, '/api/login')
    api.add_resource(UserRegister, '/api/register')
    
    api.add_resource(AdminDashboard, '/api/admin/dashboard')
    api.add_resource(ParkingLotResource, '/api/admin/lot', '/api/admin/lot/<int:lot_id>')
    api.add_resource(ParkingSpotResource, '/api/admin/spot/<int:spot_id>')
    api.add_resource(UserList, '/api/admin/users')
    api.add_resource(ReservationList, '/api/admin/history') 
    
    api.add_resource(UserDashboard, '/api/user/dashboard')
    api.add_resource(BookSpot, '/api/user/book/<int:lot_id>')
    api.add_resource(ReleaseSpot, '/api/user/release/<int:reservation_id>')
    api.add_resource(TriggerExport, '/api/user/export')
    api.add_resource(UserSummary, '/api/user/summary')
    
    # Setup API with Flask
    api.init_app(app)

    # Create Tables
    with app.app_context():
        db.create_all()
        # Create default admin if not exists
        from models import User
        from werkzeug.security import generate_password_hash
        
        admin = User.query.filter_by(role='admin').first()
        if not admin:
            hashed_password = generate_password_hash('adminpass')
            admin_user = User(username='admin', email='admin@autohaven.com', password=hashed_password, role='admin')
            db.session.add(admin_user)
            db.session.commit()
            print("Default admin created.")

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)