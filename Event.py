import time
from datetime import date, datetime
class event:
    def __init__(self):
        self.name = ""
        self.start = None
        self.end = None
        self.location = ""

    def setName(self, eventName):
        self.name = eventName
    
    def setLocation(self, eventLocation):
        self.location = eventLocation

    def setDate(self, dateText):
        self.date = dateText

    def setTimes(self, startTime, endTime):
        self.start = startTime
        self.end = endTime
        