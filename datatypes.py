import numpy as np


#Here, we will define all the python classes which are teacher, room, schoolclass


class teacher:


    def __init__(self, name:str, id:int, unavailability:set = None, subjects:set = None, schoolclass:"schoolclass" = None, room:"room" = None):
        self.id = id
        self.name = name
        self.unavailability = {tuple(s) for s in unavailability} if unavailability else set()
        self.subjects = {s for s in subjects} if subjects else set()
        self.schoolclass = schoolclass
        self.room = room


    def is_available(self, day, hour):
        return (day, hour) not in teacher.unavailability
    
    


class room:

    def __init__(self, name:str, id:int, unavailability:set = None, speciality:str = None, schoolclass:"schoolclass" = None, teacher:teacher = None):
        self.id = id
        self.name = name
        self.unavailability = {tuple(s) for s in unavailability} if unavailability else set()
        self.speciality = speciality if speciality in {"Handarbeit", "Turnhalle"} and schoolclass == None else None
        self.schoolclass = schoolclass if speciality == None else None #Has to be a schoolclass object
        self.teacher = teacher

    def is_available(self, hour, day):
        return (day, hour) not in room.unavailability
    


class schoolclass:

    def __init__(self, name:str, id:int, unavailability:set = None, lesson_requirements:set = None, classteacher:teacher = None, room:room = None):
        self.id = id
        self.name = name
        self.unavailability = {tuple(s) for s in unavailability} if unavailability else set()
        self.lesson_requirements = {tuple(s) for s in lesson_requirements} if lesson_requirements else set()
        self.classteacher = classteacher
        self.room = room

    
    def is_available(self, hour, day):
        return (day,hour) not in schoolclass.unavailability
    

    