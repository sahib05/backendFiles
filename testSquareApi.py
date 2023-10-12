import json
import sqlite3
from typing import Optional, List, Dict, Any
from flask import Flask, request, jsonify
import json
from datetime import datetime
import requests
from square.client import Client
from pprint import pprint
from datetime import datetime
from pytz import timezone
import random
import string

client = Client(
    access_token= 'EAAAEJGftLrMjJpHObZnrwTpl-1ng5X-83a706OcepyWz1qOUh9-hxZQ4SX073Cg',
    environment='sandbox'
)

class accessSquareApi:
    def __init__(self):
        pass

    def createShift(self, employeeId,shiftData):
        employeeInfo = self.getEmployeeInfo(employeeId)
        wageInfo = self.getWageInfo(employeeId)
        
        shift_data = (
            self.generate_unique_id(),
            employeeId,
            employeeInfo['location_ids'][0] if 'location_ids' in employeeInfo else "L51MDNKKBD38E",
            "America/New_York",
            shiftData['start_at'],
            shiftData['end_at'],
            wageInfo.get('wage_setting', {}).get('job_assignments', [{}])[
                0].get('hourly_rate', {}).get('amount', None),
            wageInfo.get('wage_setting', {}).get('job_assignments', [{}])[
                0].get('hourly_rate', {}).get('currency', None),
            wageInfo.get('wage_setting', {}).get(
                'job_assignments', [{}])[0].get('job_title', None),
            None,
            employeeInfo.get('status', None),
            1,
            self.get_current_timestamp(),
            self.get_current_timestamp(),
            employeeId,
        )

        return shift_data

    def getEmployeeInfo(self, employeeId: str):
        result = client.team.retrieve_wage_setting(
            team_member_id=employeeId
        )

        if result.is_success():
            return result.body

    def getWageInfo(self, employeeId: str):
        result = client.team.retrieve_wage_setting(
            team_member_id = employeeId
        )

        if result.is_success():
            return result.body

    def get_current_timestamp(self):
        # Get the current time in UTC
        current_time_utc = datetime.utcnow()

        # Convert to the desired timezone (e.g., Eastern Time)
        eastern = timezone('US/Eastern')
        current_time_eastern = current_time_utc.astimezone(eastern)

        # Format the timestamp in the desired format
        timestamp_format = "%Y-%m-%dT%H:%M:%S%z"
        formatted_timestamp = current_time_eastern.strftime(timestamp_format)

        return formatted_timestamp

    def generate_unique_id(self, length: Optional[int] = 12):
        characters = string.ascii_uppercase + string.digits
        unique_id = ''.join(random.choice(characters) for _ in range(length))
        return unique_id

to_run = accessSquareApi()
pprint(to_run.createShift('TMniveyDhkFkSHSV',{ "start_at": "2023-10-03T04:00:00-04:00","end_at": "2023-10-03T15:00:00-04:00",}))