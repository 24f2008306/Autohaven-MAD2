from extensions import celery_app, db
from models import User, Reservation, ParkingLot, ParkingSpot
from datetime import datetime, timedelta
import csv
import os
from flask import render_template_string # In a real app, use proper templates

# ----------------------------------------------------------------
# A. Scheduled Job: Daily Reminders
# ----------------------------------------------------------------
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from config import Config

def send_email(to_email, subject, html_body):
    try:
        msg = MIMEMultipart()
        msg['From'] = Config.SENDER_EMAIL
        msg['To'] = to_email
        msg['Subject'] = subject
        msg.attach(MIMEText(html_body, 'html'))

        # Connect to SMTP Server
        # Note: In production, use context manager and handle TLS properly
        server = smtplib.SMTP(Config.SMTP_SERVER, Config.SMTP_PORT)
        server.starttls()
        if Config.SMTP_USERNAME and Config.SMTP_PASSWORD:
            server.login(Config.SMTP_USERNAME, Config.SMTP_PASSWORD)
        
        server.send_message(msg)
        server.quit()
        print(f"   -> Email sent to {to_email}")
        return True
    except Exception as e:
        print(f"   -> Failed to send email to {to_email}: {e}")
        return False

# ----------------------------------------------------------------
# A. Scheduled Job: Daily Reminders
# ----------------------------------------------------------------
@celery_app.task
def send_daily_reminder():
    """
    Checks if users haven't booked today and sends a reminder with available lots.
    Runs every evening.
    """
    print(" [Job] Starting Daily Reminder Task...")
    
    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    
    # 1. Find users who have NOT booked today
    # Get all users
    users = User.query.filter(User.role == 'user').all()
    
    # Get users who HAVE booked today
    booked_user_ids = db.session.query(Reservation.user_id).filter(
        Reservation.time_in >= today_start
    ).distinct().all()
    booked_user_ids = {u[0] for u in booked_user_ids}
    
    # 2. Get Available Lots Info
    lots = ParkingLot.query.all()
    lots_html = "<ul>"
    for lot in lots:
        lots_html += f"<li><b>{lot.name}</b> at {lot.address} (₹{lot.price_per_hour}/hr)</li>"
    lots_html += "</ul>"
    
    count = 0
    for user in users:
        if user.id not in booked_user_ids:
            # Send Reminder
            subject = "Don't forget to book your spot! - AutoHaven"
            html_content = f"""
            <h2>Hello {user.username},</h2>
            <p>We noticed you haven't booked a parking spot today. If you need one, we have plenty of space!</p>
            
            <h3>Available Parking Lots:</h3>
            {lots_html}
            
            <p>Visit <a href="http://localhost:5173">AutoHaven</a> to book now.</p>
            """
            
            if user.email and send_email(user.email, subject, html_content):
                 count += 1
            
    print(f" [Job] Daily Reminder Task Completed. Sent {count} reminders.")
    return f"Sent {count} reminders"

# ----------------------------------------------------------------
# B. Scheduled Job: Monthly Activity Report
# ----------------------------------------------------------------
@celery_app.task
def send_monthly_report():
    """
    Generates a monthly report for every user and sends it via email.
    Runs on the 1st of every month.
    """
    print(" [Job] Starting Monthly Report Task...")
    
    # Calculate the start and end of the previous month
    # MODIFIED FOR TESTING: Using last 30 days instead of strict previous month
    today = datetime.now()
    # first_day_this_month = today.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    # last_day_prev_month = first_day_this_month - timedelta(days=1)
    # first_day_prev_month = last_day_prev_month.replace(day=1)
    
    # Use last 30 days window
    last_day_prev_month = today
    first_day_prev_month = today - timedelta(days=30)
    
    users = User.query.filter(User.role == 'user').all()
    
    report_count = 0
    for user in users:
        # Fetch reservations for the previous month
        reservations = Reservation.query.filter(
            Reservation.user_id == user.id,
            Reservation.time_in >= first_day_prev_month,
            Reservation.time_in <= last_day_prev_month
        ).all()
        
        if not reservations:
            continue # Skip users with no activity
            
        total_cost = 0
        total_hours = 0
        lot_counts = {}
        
        for r in reservations:
            cost = r.cost or 0
            total_cost += cost
            
            # Calculate hours
            if r.time_out:
                delta = r.time_out - r.time_in
                hours = delta.total_seconds() / 3600
                total_hours += hours
            
            # Track lot usage
            spot = ParkingSpot.query.get(r.spot_id)
            if spot:
                lot = ParkingLot.query.get(spot.lot_id)
                lot_name = lot.name if lot else "Unknown"
                lot_counts[lot_name] = lot_counts.get(lot_name, 0) + 1

        total_bookings = len(reservations)
        favourite_lot = max(lot_counts, key=lot_counts.get) if lot_counts else "N/A"
        
        # Generate HTML Report
        subject = f"Your Monthly Parking Report - {first_day_prev_month.strftime('%B %Y')}"
        html_content = f"""
        <h1>Monthly Parking Report</h1>
        <p>Hello {user.username}, here is your activity summary for <b>{first_day_prev_month.strftime('%B %Y')}</b>.</p>
        
        <table border="1" cellpadding="10" cellspacing="0" style="border-collapse: collapse;">
            <tr>
                <td><b>Total Bookings</b></td>
                <td>{total_bookings}</td>
            </tr>
            <tr>
                <td><b>Total Hours Parked</b></td>
                <td>{total_hours:.2f} hrs</td>
            </tr>
            <tr>
                <td><b>Total Cost</b></td>
                <td>₹{total_cost:.2f}</td>
            </tr>
            <tr>
                <td><b>Favourite Lot</b></td>
                <td>{favourite_lot}</td>
            </tr>
        </table>
        
        <p>Thank you for choosing AutoHaven!</p>
        """
        
        # Send Email
        if user.email and send_email(user.email, subject, html_content):
            report_count += 1
        
    print(f" [Job] Monthly Report Task Completed. Sent {report_count} reports.")
    return f"Sent {report_count} reports"

# ----------------------------------------------------------------
# C. User Triggered Job: Export CSV
# ----------------------------------------------------------------
@celery_app.task
def export_user_history_csv(user_id):
    """
    Exports a user's entire reservation history to a CSV file.
    Triggered by the user from the dashboard.
    """
    print(f" [Job] Starting CSV Export for User ID: {user_id}...")
    
    user = User.query.get(user_id)
    if not user:
        return "User not found"
        
    reservations = Reservation.query.filter_by(user_id=user_id).order_by(Reservation.time_in.desc()).all()
    
    # Define file path (ensure 'static/exports' exists or configured path)
    filename = f"user_{user_id}_history.csv"
    # For simplicity, saving in current directory or specific export folder
    # In a real app, use os.path.join(app.config['EXPORT_FOLDER'], filename)
    
    try:
        with open(filename, mode='w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            # Write Header
            writer.writerow(['Reservation ID', 'Spot ID', 'Lot ID', 'Time In', 'Time Out', 'Cost', 'Status'])
            
            # Write Data
            for res in reservations:
                spot = ParkingSpot.query.get(res.spot_id)
                lot_id = spot.lot_id if spot else 'N/A'
                
                writer.writerow([
                    res.id,
                    res.spot_id,
                    lot_id,
                    res.time_in,
                    res.time_out or 'Ongoing',
                    res.cost or 0.0,
                    res.status
                ])
        
        # Mock Notification (e.g., WebSocket push or Email)
        print(f"   -> CSV generated successfully: {filename}")
        print(f"   -> Alerting user {user.username} that export is ready.")
        
        return {"status": "success", "filename": filename}
        
    except Exception as e:
        print(f"   -> Error generating CSV: {e}")
        return {"status": "error", "message": str(e)}