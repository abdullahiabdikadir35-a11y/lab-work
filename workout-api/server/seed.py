from app import app
from models import db, Workout, Exercise, WorkoutExercise
from datetime import date

with app.app_context():
    print("Seeding...")

    db.drop_all()
    db.create_all()

    e1 = Exercise(name="Push Ups", category="Strength", equipment_needed=False)
    e2 = Exercise(name="Running", category="Cardio", equipment_needed=False)

    w1 = Workout(date=date.today(), duration_minutes=30, notes="Morning workout")

    db.session.add_all([e1, e2, w1])
    db.session.commit()

    we1 = WorkoutExercise(workout_id=w1.id, exercise_id=e1.id, reps=15, sets=3)

    db.session.add(we1)
    db.session.commit()

    print("Done seeding!")