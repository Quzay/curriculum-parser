from flask import request, g
from flask_restful import Resource

from api.auth import admin_required, token_required
from app.models import User, RoleEnum, Discipline
from app.database import SessionLocal

class ChangeRole(Resource):
    """
    Change role endpoint

    PATCH /api/users/<int:user_id>/role
    """
    @token_required
    @admin_required
    def patch(self, user_id):
        
        
        data = request.get_json()

        db = SessionLocal()

        try:
            user_to_change = db.get(User, user_id)
            
            if not user_to_change:
                return {"error" : "User not found"} , 404

            if user_to_change.id == g.current_user["user_id"]:
                return {"error" : "You can't change your role"} , 403

            try:
                role = RoleEnum(data.get("role"))
            except (ValueError, TypeError):
                return {"error": "Invalid role"}, 400

            if user_to_change.role == RoleEnum.lecturer and role != RoleEnum.lecturer:
                discipline = db.query(Discipline).filter_by(
                    lecturer_id=user_id
                ).first()

                if discipline:
                    return {"error": "Lecturer has assigned disciplines"}, 409
            
            user_to_change.role = role
            db.commit()

            return {
                        "message": "Role changed successfully",
                        "user": {
                            "id": user_to_change.id,
                            "email": user_to_change.email,
                            "role": user_to_change.role.value
                                }
                        }, 200

        except Exception as e:
            db.rollback()
            return {'error': str(e)}, 500
        
        finally:
            db.close()

        