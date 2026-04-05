from typing import Union
from ortools.sat.python import cp_model
from datatypes import *
from db import *



def main(conn):

    #Data
    teachers = get_all_teachers(conn)
    rooms = get_all_rooms(conn)
    schoolclasses = get_all_schoolclasses(conn)

    teacher_unavailabilities = [t.unavailabilities for t in teachers]
    room_unavailabilities = [r.unavailabilities for r in rooms]
    schoolclass_lesson_requirements = [s.lesson_requirements for s in schoolclasses]
    

