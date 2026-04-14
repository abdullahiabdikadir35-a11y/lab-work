from flask import Flask, request, jsonify, make_response
from flask_migrate import Migrate
from datetime import datetime

from models import db, Workout, Exercise, WorkoutExercise
from config import Config

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
migrate = Migrate(app, db)

# ------------------ ROUTES ------------------

@app.route('/')
def home():
    return {"message": "Workout API running"}

# -------- WORKOUTS --------

@app.route('/workouts', methods=['GET'])
def get_workouts():
    workouts = Workout.query.all()
    return jsonify([{
        "id": w.id,
        "date": w.date.isoformat(),
        "duration_minutes": w.duration_minutes,
        "notes": w.notes
    } for w in workouts])


@app.route('/workouts/<int:id>', methods=['GET'])
def get_workout(id):
    workout = Workout.query.get_or_404(id)

    return jsonify({
        "id": workout.id,
        "date": workout.date.isoformat(),
        "duration_minutes": workout.duration_minutes,
        "notes": workout.notes,
        "exercises": [
            {
                "id": we.exercise.id,
                "name": we.exercise.name,
                "reps": we.reps,
                "sets": we.sets,
                "duration_seconds": we.duration_seconds
            }
            for we in workout.workout_exercises
        ]
    })


@app.route('/workouts', methods=['POST'])
def create_workout():
    data = request.get_json()

    workout = Workout(
        date=datetime.strptime(data["date"], "%Y-%m-%d"),
        duration_minutes=data["duration_minutes"],
        notes=data.get("notes")
    )

    db.session.add(workout)
    db.session.commit()

    return jsonify({"message": "Workout created"}), 201


@app.route('/workouts/<int:id>', methods=['DELETE'])
def delete_workout(id):
    workout = Workout.query.get_or_404(id)

    db.session.delete(workout)
    db.session.commit()

    return jsonify({"message": "Deleted"})


# -------- EXERCISES --------

@app.route('/exercises', methods=['GET'])
def get_exercises():
    exercises = Exercise.query.all()

    return jsonify([{
        "id": e.id,
        "name": e.name,
        "category": e.category,
        "equipment_needed": e.equipment_needed
    } for e in exercises])


@app.route('/exercises/<int:id>', methods=['GET'])
def get_exercise(id):
    exercise = Exercise.query.get_or_404(id)

    return jsonify({
        "id": exercise.id,
        "name": exercise.name,
        "category": exercise.category,
        "workouts": [
            {
                "id": w.id,
                "date": w.date.isoformat()
            }
            for w in exercise.workouts
        ]
    })


@app.route('/exercises', methods=['POST'])
def create_exercise():
    data = request.get_json()

    # ------------------ SAFETY CHECKS ------------------
    if not data:
        return jsonify({"error": "No input data provided"}), 400

    name = data.get("name")
    category = data.get("category")
    equipment_needed = data.get("equipment_needed", False)

    if not name or not category:
        return jsonify({"error": "name and category are required"}), 400

    # ------------------ DUPLICATE CHECK ------------------
    existing = Exercise.query.filter_by(name=name).first()
    if existing:
        return jsonify({
            "error": "Exercise already exists",
            "existing_exercise": {
                "id": existing.id,
                "name": existing.name,
                "category": existing.category,
                "equipment_needed": existing.equipment_needed
            }
        }), 409

    # ------------------ CREATE EXERCISE ------------------
    exercise = Exercise(
        name=name,
        category=category,
        equipment_needed=equipment_needed
    )

    db.session.add(exercise)
    db.session.commit()

    return jsonify({
        "message": "Exercise created successfully",
        "exercise": {
            "id": exercise.id,
            "name": exercise.name,
            "category": exercise.category,
            "equipment_needed": exercise.equipment_needed
        }
    }), 201


@app.route('/exercises/<int:id>', methods=['DELETE'])
def delete_exercise(id):
    exercise = Exercise.query.get_or_404(id)

    db.session.delete(exercise)
    db.session.commit()

    return jsonify({"message": "Deleted"})


# -------- ADD EXERCISE TO WORKOUT --------

@app.route('/workouts/<int:workout_id>/exercises/<int:exercise_id>', methods=['POST'])
def add_exercise(workout_id, exercise_id):
    data = request.get_json()

    we = WorkoutExercise(
        workout_id=workout_id,
        exercise_id=exercise_id,
        reps=data.get("reps"),
        sets=data.get("sets"),
        duration_seconds=data.get("duration_seconds")
    )

    db.session.add(we)
    db.session.commit()

    return jsonify({"message": "Exercise added to workout"}), 201


if __name__ == '__main__':
    app.run(port=5555, debug=True)