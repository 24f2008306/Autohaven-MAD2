from flask import request, jsonify
from flask_restful import Resource
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db, cache
from models import ParkingLot, ParkingSpot, Reservation, User
from tasks import export_user_history_csv
from datetime import datetime
from utils import validate_username, validate_password_strength, validate_vehicle_number


# ----------------------------------------------------------------
# User Dashboard (Search & View)
# ----------------------------------------------------------------
class UserDashboard(Resource):
    """
    API Resource for the User Dashboard.
    Allows searching for parking lots and viewing active reservations.
    """
    @jwt_required()
    def get(self):
        current_user_id = get_jwt_identity()
        current_user = User.query.get(current_user_id)

        # --- 1. Fetch Active Reservation ---
        # Find if the user has a reservation where time_out is NULL
        active_res = Reservation.query.filter_by(user_id=current_user_id, time_out=None).first()
        
        reservation_data = None
        if active_res:
            # Get details about the spot and lot for the active reservation
            spot = ParkingSpot.query.get(active_res.spot_id)
            lot = ParkingLot.query.get(spot.lot_id)
            reservation_data = {
                "reservation_id": active_res.id,
                "spot_id": spot.id,
                "lot_name": lot.name,
                "lot_address": lot.address,
                "time_in": active_res.time_in.isoformat()
            }

        # --- 2. Search Logic for Parking Lots ---
        query = request.args.get('q', '').strip()
        
        if query:
            # Search by Name, Address, or Pin Code
            lots = ParkingLot.query.filter(
                (ParkingLot.name.ilike(f"%{query}%")) |
                (ParkingLot.address.ilike(f"%{query}%")) |
                (ParkingLot.pin_code.ilike(f"%{query}%"))
            ).all()
        else:
            lots = ParkingLot.query.all()

        lots_data = []
        for lot in lots:
            # Calculate available spots for each lot
            available_count = ParkingSpot.query.filter_by(lot_id=lot.id, status='A').count()
            lots_data.append({
                "id": lot.id,
                "name": lot.name,
                "address": lot.address,
                "pin_code": lot.pin_code,
                "price_per_hour": lot.price_per_hour,
                "available_spots": available_count,
                "max_spots": lot.max_spots
            })

        return {
            "active_reservation": reservation_data,
            "parking_lots": lots_data,
            "username": current_user.username
        }, 200

# ----------------------------------------------------------------
# Booking Logic
# ----------------------------------------------------------------
class BookSpot(Resource):
    """
    API Resource to book a parking spot.
    """
    @jwt_required()
    def post(self, lot_id):
        current_user_id = get_jwt_identity()

        # Check if user already has an active reservation
        active_res = Reservation.query.filter_by(user_id=current_user_id, time_out=None).first()
        if active_res:
             return {"msg": "You already have an active reservation."}, 400

        # Find the first available spot in the selected lot
        # Locking mechanism (with_for_update) is ideal here for concurrency, 
        # but standard query is sufficient for this project scope.
        spot = ParkingSpot.query.filter_by(lot_id=lot_id, status='A').first()

        if not spot:
            return {"msg": "No available spots in this parking lot."}, 404

        try:
            # 1. Create Reservation
            new_reservation = Reservation(
                user_id=current_user_id,
                spot_id=spot.id,
                time_in=datetime.now(),
                status='Active'
            )
            db.session.add(new_reservation)

            # 2. Update Spot Status to 'Occupied'
            spot.status = 'O'
            
            db.session.commit()
            
            # Invalidate dashboard cache if it exists so counts update
            cache.delete('admin_dashboard_stats')
            
            return {"msg": "Spot booked successfully!", "reservation_id": new_reservation.id, "spot_id": spot.id}, 201
            
        except Exception as e:
            db.session.rollback()
            return {"msg": "Booking failed", "error": str(e)}, 500

# ----------------------------------------------------------------
# Release Logic
# ----------------------------------------------------------------
class ReleaseSpot(Resource):
    """
    API Resource to release (vacate) a parking spot.
    Calculates the cost based on duration.
    """
    @jwt_required()
    def post(self, reservation_id):
        current_user_id = get_jwt_identity()
        
        reservation = Reservation.query.filter_by(id=reservation_id, user_id=current_user_id).first()
        
        if not reservation:
            return {"msg": "Reservation not found or access denied."}, 404
            
        if reservation.time_out:
            return {"msg": "This reservation is already completed."}, 400

        try:
            # 1. Calculate Duration and Cost
            time_now = datetime.now()
            duration = time_now - reservation.time_in
            hours_parked = duration.total_seconds() / 3600
            
            # Round up to nearest hour or use precise float (e.g., 1.5 hours)
            # Logic from MAD-1: round(duration_hours, 1)
            hours_parked = round(hours_parked, 2)
            if hours_parked < 0.01: hours_parked = 0.01 # Minimum charge guard

            # Fetch price per hour from the associated Lot
            spot = ParkingSpot.query.get(reservation.spot_id)
            lot = ParkingLot.query.get(spot.lot_id)
            
            cost = round(hours_parked * lot.price_per_hour, 2)

            # 2. Update Reservation
            reservation.time_out = time_now
            reservation.cost = cost
            reservation.status = 'Completed'

            # 3. Free up the Spot
            spot.status = 'A'

            db.session.commit()
            cache.delete('admin_dashboard_stats')

            return {
                "msg": "Spot released successfully", 
                "cost": cost, 
                "hours": hours_parked,
                "time_out": time_now.isoformat()
            }, 200

        except Exception as e:
            db.session.rollback()
            return {"msg": "Error releasing spot", "error": str(e)}, 500

# ----------------------------------------------------------------
# Triggers
# ----------------------------------------------------------------
class TriggerExport(Resource):
    """
    API Resource to export user history as a direct CSV download.
    """
    @jwt_required()
    def post(self):
        current_user_id = get_jwt_identity()
        
        try:
            # Fetch all reservations for the user
            reservations = Reservation.query.filter_by(user_id=current_user_id).order_by(Reservation.time_in.desc()).all()
            
            # Generate CSV in memory
            import io
            import csv
            from flask import Response
            
            output = io.StringIO()
            writer = csv.writer(output)
            
            # Write Header
            writer.writerow(['Reservation ID', 'Spot ID', 'Lot Name', 'Time In', 'Time Out', 'Cost', 'Status'])
            
            # Write Data
            for res in reservations:
                spot = ParkingSpot.query.get(res.spot_id)
                lot = None
                if spot:
                    lot = ParkingLot.query.get(spot.lot_id)
                
                lot_name = lot.name if lot else "Unknown"
                
                writer.writerow([
                    res.id,
                    res.spot_id,
                    lot_name,
                    res.time_in,
                    res.time_out or 'Ongoing',
                    res.cost or 0.0,
                    res.status
                ])
            
            # Create Response
            csv_content = output.getvalue()
            output.close()
            
            return Response(
                csv_content,
                mimetype="text/csv",
                headers={"Content-Disposition": "attachment;filename=parking_history.csv"}
            )
            
        except Exception as e:
            return {"msg": "Failed to generate export", "error": str(e)}, 500
        
# ----------------------------------------------------------------
# User Summary (Stats & History)
# ----------------------------------------------------------------
class UserSummary(Resource):
    @jwt_required()
    def get(self):
        current_user_id = get_jwt_identity()
        current_user = User.query.get(current_user_id)
        
        # Fetch completed reservations
        reservations = Reservation.query.filter(
            Reservation.user_id == current_user_id,
            Reservation.time_out.isnot(None)
        ).order_by(Reservation.time_in.desc()).all()

        total_hours = 0
        total_cost = 0
        lot_stats = {} # { 'Lot Name': {'hours': 0, 'cost': 0, 'count': 0} }
        
        history_list = []

        for res in reservations:
            # Calculate diff hours (simple approach, assuming data is consistent)
            diff_hours = 0
            if res.time_out and res.time_in:
                 delta = res.time_out - res.time_in
                 diff_hours = round(delta.total_seconds() / 3600, 2)
            
            total_hours += diff_hours
            this_cost = res.cost or 0
            total_cost += this_cost
            
            # Get Lot Name
            spot = ParkingSpot.query.get(res.spot_id)
            lot = None
            if spot:
                lot = ParkingLot.query.get(spot.lot_id)
            
            lot_name = lot.name if lot else "Unknown"
            
            # Update stats
            if lot_name not in lot_stats:
                lot_stats[lot_name] = {'hours': 0, 'cost': 0, 'count': 0}
            lot_stats[lot_name]['hours'] += diff_hours
            lot_stats[lot_name]['cost'] += this_cost
            lot_stats[lot_name]['count'] += 1
            
            history_list.append({
                "id": res.id,
                "lot_name": lot_name,
                "spot_id": res.spot_id,
                "time_in": res.time_in.isoformat(),
                "time_out": res.time_out.isoformat() if res.time_out else None,
                "diff_hours": diff_hours,
                "cost": this_cost
            })

        # Prepare Chart Data
        lot_names = list(lot_stats.keys())
        lot_hours = [round(lot_stats[name]['hours'], 2) for name in lot_names]
        lot_costs = [round(lot_stats[name]['cost'], 2) for name in lot_names]

        # Find Favourite Lot
        favourite_lot = "-"
        if lot_stats:
            # Max by hours parked
            favourite_lot = max(lot_stats, key=lambda k: lot_stats[k]['hours'])

        return {
            "total_hours": round(total_hours, 2),
            "total_cost": round(total_cost, 2),
            "favourite_lot": favourite_lot,
            "reservations": history_list,
            "lot_names": lot_names,
            "lot_hours": lot_hours,
            "lot_costs": lot_costs,
            "username": current_user.username
        }, 200