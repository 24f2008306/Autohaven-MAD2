from flask import request, jsonify
from flask_restful import Resource
from utils import admin_required
from extensions import db, cache
from models import ParkingLot, ParkingSpot, User, Reservation
from sqlalchemy import func

# ----------------------------------------------------------------
# ParkingLot Management (CRUD)
# ----------------------------------------------------------------
class ParkingLotResource(Resource):
    """
    API Resource for managing Parking Lots.
    """
    @admin_required()
    def get(self, lot_id=None):
        if lot_id:
            lot = ParkingLot.query.get(lot_id)
            if not lot:
                return {"msg": "Parking lot not found"}, 404
            
            # Count spots for detailed view
            spots = ParkingSpot.query.filter_by(lot_id=lot.id).all()
            spots_data = [{"id": s.id, "status": s.status} for s in spots]
            
            return {
                "id": lot.id,
                "name": lot.name,
                "address": lot.address,
                "pin_code": lot.pin_code,
                "price_per_hour": lot.price_per_hour,
                "max_spots": lot.max_spots,
                "spots": spots_data
            }, 200
        else:
            lots = ParkingLot.query.all()
            return [{
                "id": lot.id,
                "name": lot.name,
                "address": lot.address,
                "pin_code": lot.pin_code,
                "price_per_hour": lot.price_per_hour,
                "max_spots": lot.max_spots
            } for lot in lots], 200

    @admin_required()
    def post(self):
        data = request.get_json()
        
        # Basic validation
        if not all(k in data for k in ("name", "address", "pin_code", "price_per_hour", "max_spots")):
            return {"msg": "Missing required fields"}, 400

        new_lot = ParkingLot(
            name=data['name'],
            address=data['address'],
            pin_code=data['pin_code'],
            price_per_hour=float(data['price_per_hour']),
            max_spots=int(data['max_spots'])
        )

        try:
            db.session.add(new_lot)
            db.session.flush() # Get the ID before commit
            
            # Automatically create parking spots based on max_spots
            spots = [ParkingSpot(lot_id=new_lot.id, status='A') for _ in range(new_lot.max_spots)]
            db.session.add_all(spots)
            
            db.session.commit()
            # Clear cache for dashboard
            cache.delete('admin_dashboard_stats')
            return {"msg": "Parking lot created successfully", "id": new_lot.id}, 201
        except Exception as e:
            db.session.rollback()
            return {"msg": "Database error", "error": str(e)}, 500

    @admin_required()
    def put(self, lot_id):
        """
        Edit an existing parking lot.
        Handles resizing the number of spots dynamically.
        """
        lot = ParkingLot.query.get(lot_id)
        if not lot:
            return {"msg": "Parking lot not found"}, 404
            
        data = request.get_json()
        
        # Update simple fields if provided
        if 'name' in data: lot.name = data['name']
        if 'address' in data: lot.address = data['address']
        if 'pin_code' in data: lot.pin_code = data['pin_code']
        if 'price_per_hour' in data: lot.price_per_hour = float(data['price_per_hour'])
        
        # Handle resizing spots logic
        if 'max_spots' in data:
            new_max = int(data['max_spots'])
            current_spots_count = ParkingSpot.query.filter_by(lot_id=lot_id).count()
            
            if new_max > current_spots_count:
                # Add spots
                spots_to_add = new_max - current_spots_count
                new_spots = [ParkingSpot(lot_id=lot.id, status='A') for _ in range(spots_to_add)]
                db.session.add_all(new_spots)
                
            elif new_max < current_spots_count:
                # Remove spots (only available ones)
                spots_to_remove = current_spots_count - new_max
                
                # Get available spots, order by ID descending to remove from end
                available_spots = ParkingSpot.query.filter_by(lot_id=lot_id, status='A')\
                                                 .order_by(ParkingSpot.id.desc())\
                                                 .limit(spots_to_remove).all()
                
                if len(available_spots) < spots_to_remove:
                    # Calculate how many we are short
                    shortage = spots_to_remove - len(available_spots)
                    return {
                        "msg": f"Cannot reduce capacity to {new_max}. {shortage} spots are currently occupied and cannot be removed."
                    }, 400
                
                for spot in available_spots:
                    db.session.delete(spot)
            
            # Update the lot's max_spots attribute finally
            lot.max_spots = new_max

        try:
            db.session.commit()
            # Invalidate cache so dashboard reflects changes immediately
            cache.delete('admin_dashboard_stats')
            return {"msg": "Parking lot updated successfully"}, 200
        except Exception as e:
            db.session.rollback()
            return {"msg": "Database error", "error": str(e)}, 500

    @admin_required()
    def delete(self, lot_id):
        lot = ParkingLot.query.get(lot_id)
        if not lot:
            return {"msg": "Parking lot not found"}, 404
            
        # Check if any spots are occupied
        occupied_spots = ParkingSpot.query.filter_by(lot_id=lot_id, status='O').count()
        if occupied_spots > 0:
             return {"msg": "Cannot delete lot with occupied spots"}, 400

        try:
            db.session.delete(lot)
            db.session.commit()
            cache.delete('admin_dashboard_stats')
            return {"msg": "Parking lot deleted successfully"}, 200
        except Exception as e:
            db.session.rollback()
            return {"msg": "Database error", "error": str(e)}, 500
        
# ----------------------------------------------------------------
# Parking Spot Details
# ----------------------------------------------------------------
class ParkingSpotResource(Resource):
    """
    API Resource for viewing details of a specific Parking Spot.
    """
    @admin_required()
    def get(self, spot_id):
        spot = ParkingSpot.query.get(spot_id)
        if not spot:
            return {"msg": "Parking spot not found"}, 404
            
        lot = ParkingLot.query.get(spot.lot_id)
        
        response = {
            "id": spot.id,
            "status": spot.status,
            "lot_id": lot.id,
            "lot_name": lot.name,
            "reservation": None
        }
        
        # If occupied, fetch active reservation details
        if spot.status == 'O':
            reservation = Reservation.query.filter_by(spot_id=spot.id, time_out=None).first()
            if reservation:
                user = User.query.get(reservation.user_id)
                response["reservation"] = {
                    "id": reservation.id,
                    "user_id": user.id,
                    "username": user.username,
                    "vehicle_number": user.vehicle_number,
                    "time_in": reservation.time_in.isoformat()
                }
        
        return response, 200

# ----------------------------------------------------------------
# Dashboard Stats
# ----------------------------------------------------------------
class AdminDashboard(Resource):
    """
    API Resource for Admin Dashboard Statistics.
    Now includes Revenue and Occupancy stats.
    """
    @admin_required()
    # Cache timeout set to 60 seconds. Invalidate this key on updates.
    @cache.cached(timeout=60, key_prefix='admin_dashboard_stats')
    def get(self):
        lots = ParkingLot.query.all()
        lots_data = []
        
        # Global Stats
        total_revenue = db.session.query(func.sum(Reservation.cost)).scalar() or 0.0
        total_capacity = 0
        total_occupied = 0
        
        # Most Profitable Lot
        most_profitable_lot_name = "-"
        most_profitable_lot_revenue = 0.0
        
        profitable_lot_query = db.session.query(
            ParkingLot.name, 
            func.sum(Reservation.cost).label('revenue')
        ).join(ParkingSpot, ParkingLot.id == ParkingSpot.lot_id)\
         .join(Reservation, ParkingSpot.id == Reservation.spot_id)\
         .group_by(ParkingLot.name)\
         .order_by(func.sum(Reservation.cost).desc()).first()
         
        if profitable_lot_query:
            most_profitable_lot_name = profitable_lot_query.name
            most_profitable_lot_revenue = profitable_lot_query.revenue

        # Most Loyal Customer
        most_loyal_customer_name = "-"
        most_loyal_customer_count = 0
        
        loyal_customer_query = db.session.query(
            User.username,
            func.count(Reservation.id).label('count')
        ).join(Reservation, User.id == Reservation.user_id)\
         .group_by(User.username)\
         .order_by(func.count(Reservation.id).desc()).first()
         
        if loyal_customer_query:
            most_loyal_customer_name = loyal_customer_query.username
            most_loyal_customer_count = loyal_customer_query.count
        
        # Stats for Charts
        lot_names = []
        lot_revenues = []
        lot_occupancy = []

        for lot in lots:
            # Spot Counts
            available = ParkingSpot.query.filter_by(lot_id=lot.id, status='A').count()
            occupied = ParkingSpot.query.filter_by(lot_id=lot.id, status='O').count()
            
            total_capacity += lot.max_spots
            total_occupied += occupied
            
            # Revenue for this specific lot
            # Join Reservation -> ParkingSpot -> ParkingLot
            lot_revenue = db.session.query(func.sum(Reservation.cost))\
                .join(ParkingSpot, Reservation.spot_id == ParkingSpot.id)\
                .filter(ParkingSpot.lot_id == lot.id).scalar() or 0.0
            
            # Collect data for charts
            lot_names.append(lot.name)
            lot_revenues.append(round(lot_revenue, 2))
            lot_occupancy.append(occupied)

            # Get spots detail for visualization grid
            spots = ParkingSpot.query.filter_by(lot_id=lot.id).all()
            spots_data = [{"id": s.id, "status": s.status} for s in spots]

            lots_data.append({
                "lot_id": lot.id,
                "name": lot.name,
                "address": lot.address,
                "pin_code": lot.pin_code,
                "price_per_hour": lot.price_per_hour,
                "max_spots": lot.max_spots,
                "available": available,
                "occupied": occupied,
                "revenue": round(lot_revenue, 2),
                "spots": spots_data
            })
            
        return {
            "lots": lots_data,
            "stats": {
                "total_revenue": round(total_revenue, 2),
                "total_capacity": total_capacity,
                "total_occupied": total_occupied,
                "total_available": total_capacity - total_occupied,
                "most_profitable_lot": most_profitable_lot_name,
                "most_loyal_customer": most_loyal_customer_name
            },
            "charts": {
                "labels": lot_names,
                "revenues": lot_revenues,
                "occupancy": lot_occupancy
            }
        }, 200

# ----------------------------------------------------------------
# View Users
# ----------------------------------------------------------------
class UserList(Resource):
    """
    API Resource to list all registered users.
    """
    @admin_required()
    def get(self):
        users = User.query.filter_by(role='user').all()
        user_list = []
        
        for user in users:
            # Check if user is currently parked
            active_res = Reservation.query.filter_by(user_id=user.id, time_out=None).first()
            
            current_status = "Inactive"
            current_lot_name = None
            
            if active_res:
                current_status = "Parked"
                spot = ParkingSpot.query.get(active_res.spot_id)
                if spot:
                    lot = ParkingLot.query.get(spot.lot_id)
                    current_lot_name = lot.name

            user_list.append({
                "id": user.id,
                "username": user.username,
                "vehicle_number": user.vehicle_number,
                "status": current_status,
                "current_parked_lot": current_lot_name
            })
            
        return {"users": user_list}, 200

# ----------------------------------------------------------------
# Parking History
# ----------------------------------------------------------------
class ReservationList(Resource):
    """
    API Resource to list all reservations (History).
    """
    @admin_required()
    def get(self):
        reservations = Reservation.query.order_by(Reservation.time_in.desc()).all()
        history = []
        
        for res in reservations:
            user = User.query.get(res.user_id)
            spot = ParkingSpot.query.get(res.spot_id)
            lot = None
            if spot:
                lot = ParkingLot.query.get(spot.lot_id)
            
            history.append({
                "id": res.id,
                "username": user.username if user else "Unknown",
                "lot_name": lot.name if lot else "Unknown",
                "spot_id": spot.id if spot else "Unknown",
                "time_in": res.time_in.isoformat(),
                "time_out": res.time_out.isoformat() if res.time_out else None,
                "cost": res.cost
            })
            
        return {"history": history}, 200