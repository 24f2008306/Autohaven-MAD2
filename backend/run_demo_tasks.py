from app import create_app
from tasks import send_daily_reminder, send_monthly_report

# Create app to establish database context
app = create_app()

if __name__ == "__main__":
    with app.app_context():
        print("===========================================")
        print("   AutoHaven Scheduled Jobs Demo Trigger   ")
        print("===========================================")
        
        print("\n[1/2] Triggering Daily Reminder Task...")
        try:
            # Call directly to execute synchronously
            result_daily = send_daily_reminder()
            print(f"Result: {result_daily}")
        except Exception as e:
            print(f"Error: {e}")

        print("\n[2/2] Triggering Monthly Report Task...")
        try:
            # Call directly to execute synchronously
            result_monthly = send_monthly_report()
            print(f"Result: {result_monthly}")
        except Exception as e:
            print(f"Error: {e}")
            
        print("\n===========================================")
        print("   Demo Completed")
        print("===========================================")
