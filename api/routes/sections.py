"""Sections API endpoints."""
from flask_restful import Resource
from flask import request, g
from marshmallow import ValidationError


from app.database import SessionLocal
from app.models import Section, Discipline, Semester, RoleEnum
from api.auth import token_required, role_required
from api.validations.schemas import SectionSchema

section_schema = SectionSchema()

class SectionListResource(Resource):
    """Handle /api/sections endpoint."""
    
    def get(self):
        """Get all sections."""
        db = SessionLocal()
        try:
            sections = db.query(Section).all()
            return section_schema.dump(sections, many=True) , 200
        finally:
            db.close()


    @token_required
    @role_required("lecturer")    
    def post(self):
        db = SessionLocal()
        
        try:
            data = request.get_json()

            if not data:
                return {"error": "No data provided"}, 400 

            try:
                validated_data = section_schema.load(data)
            except ValidationError as err:
                return {"error" : "Validation failed",
                        "details" : err.messages}, 422

            discipline = db.get(Discipline, validated_data["discipline_id"])

            if not discipline:
                return {"error" : "Discipline not found"} , 422
            
            if g.current_user["role"] == RoleEnum.lecturer:
                if discipline.lecturer_id != g.current_user["user_id"]:
                    return {"error" : "Access denied"} , 403

            semester_id = validated_data.get("semester_id")
            
            if  semester_id is not None:

                semester = db.get(Semester, semester_id)

                if not semester:
                    return {"error" : "Semester not found"} , 422

            section = Section(
                name = validated_data["name"],
                discipline_id = validated_data["discipline_id"],
                semester_id = semester_id
            )
            db.add(section)
            db.commit()
            db.refresh(section)

            return section_schema.dump(section), 201
        
        except Exception as e:
            db.rollback()
            return {"error" : str(e)}, 500
        finally:
            db.close()


class SectionResource(Resource):
    """Handle /api/sections/<id> endpoint."""
    
    def get(self, section_id):
        """Get section by ID."""
        db = SessionLocal()
        
        try:
            section = db.get(Section, section_id)

            if not section:
                return {"error" : "Section not found"} , 404
            
            return section_schema.dump(section), 200
        
        finally:
            db.close()


    @token_required
    @role_required("lecturer")
    def put(self, section_id):
        """Update section by ID."""
        db = SessionLocal()

        try:
            section = db.get(Section, section_id)

            if not section:
                return {"error" : "Section not found"} , 404

            discipline = db.get(Discipline, section.discipline_id)
            if g.current_user["role"] == RoleEnum.lecturer:
                if discipline.lecturer_id != g.current_user["user_id"]:
                    return {"error": "Access denied"}, 403

            data = request.get_json()
            if not data:
                return {'error': 'No data provided'}, 400

            try:
                validated_data = section_schema.load(data, partial=True)
            except ValidationError as err:
                return {
                    "error": "Validation failed",
                    "details": err.messages
                }, 422

            if "discipline_id" in validated_data:
                new_discipline = db.get(Discipline, validated_data["discipline_id"])
                
                if not new_discipline:
                    return {"error": "Discipline not found"}, 422

                if g.current_user["role"] == RoleEnum.lecturer:
                    if new_discipline.lecturer_id != g.current_user["user_id"]:
                        return {"error": "Access denied"}, 403

            if "semester_id" in validated_data:
                semester_id = validated_data["semester_id"]

                if semester_id is not None:
                    semester = db.get(Semester, semester_id)

                    if not semester:
                        return {"error": "Semester not found"}, 422
            
            if "name" in validated_data:
                section.name = validated_data["name"]
            if "discipline_id" in validated_data:
                section.discipline_id = validated_data["discipline_id"]
            if "semester_id" in validated_data:
                section.semester_id = validated_data["semester_id"]

            db.commit()
            db.refresh(section)

            return section_schema.dump(section), 200
        
        except Exception as e:
            db.rollback()
            return {"error" : str(e)}, 500
        
        finally:
            db.close()


    @token_required
    @role_required("lecturer")
    def delete(self, section_id):
        """Delete section by ID."""
        db = SessionLocal()
        try:
            section = db.get(Section, section_id)

            if not section:
                return {"error" : "Section not found"} , 404

            discipline = db.get(Discipline, section.discipline_id)
            if g.current_user["role"] == RoleEnum.lecturer:
                if discipline.lecturer_id != g.current_user["user_id"]:
                    return {"error": "Access denied"}, 403

            db.delete(section)
            db.commit()

            return{"message" : f"Section {section_id} deleted successful"}, 200
        
        except Exception as e:
            db.rollback()
            return {"error" : str(e)} , 500
        finally:
            db.close()

        
        